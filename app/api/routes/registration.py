import cv2
from flask import Blueprint, request, jsonify
from ..components import (
    ensure_components_initialized, 
    get_detector, 
    get_recognizer, 
    get_user_service, 
    get_database,
    get_constants
)
from ...models.user import User
from ..responses.base import success_response, error_response, failed_response
from ..middleware.auth_middleware import require_api_key
import numpy as np
from ..utils.validation import validate_face_images_exist

registration_bp = Blueprint('registration', __name__)
constants = get_constants()

def _get_services():
    detector = get_detector()
    recognizer = get_recognizer()
    user_service = get_user_service()
    database = get_database()
    return detector, recognizer, user_service, database

def _validate_user_data():
    user_id = request.form.get('user_id')
    name = request.form.get('name')
    department = request.form.get('department', 'Unknown')
    role = request.form.get('role', 'User')
    
    if not user_id or not name:
        return None, jsonify(failed_response(constants.SystemMessages.USER_ID_AND_NAME_REQUIRED, constants.StatusCode.USER_INVALID_DATA)), 400
    
    user = User(id=user_id, name=name, department=department, role=role)
    return user, None, None


def _process_face_image(file, detector, recognizer):
    image = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    detected_faces = detector.detect_faces(image)
    
    if len(detected_faces) == 0:
        return None, jsonify(failed_response(constants.SystemMessages.NO_FACES_DETECTED, constants.StatusCode.NO_FACE_DETECTED)), 400
    
    if len(detected_faces) > 1:
        main_face = max(detected_faces, key=lambda face: face.bbox.width * face.bbox.height)
    else:
        main_face = detected_faces[0]
    
    face_features = recognizer.extract_features(image, main_face)
    if not face_features:
        return None, None, None
    
    return face_features.features, None, None

def _process_face_samples(files, detector, recognizer, user_service, user_id):
    samples_added = 0
    for file in files:
        features_array, resp, code = _process_face_image(file, detector, recognizer)
        if resp:
            return 0, resp, code
        if features_array is not None:
            user_service.add_face(user_id, features_array)
            samples_added += 1
    return samples_added, None, None

@registration_bp.route('/api/register', methods=['POST'])
@require_api_key
def register_user():
    try:
        ensure_components_initialized()
        detector, recognizer, user_service, database = _get_services()
        
        user, resp, code = _validate_user_data()
        if resp:
            return resp, code

        files, resp, code = validate_face_images_exist()
        if resp:
            return resp, code
        
        user_service.add_user(user)
        
        samples_added, resp, code = _process_face_samples(files, detector, recognizer, user_service, user.id)
        if resp:
            return resp, code
        
        database.load_from_service()
        face_count = user_service.get_face_count(user.id)
        
        return jsonify(success_response(
            f"User {user.name} registered successfully with {samples_added} face samples!",
            constants.StatusCode.USER_CREATED,
            user={
                "id": user.id,
                "name": user.name,
                "department": user.department,
                "face_data_count": face_count
            },
        )), 201
        
    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500
