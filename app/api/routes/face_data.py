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
import numpy as np
from ..responses.base import success_response, error_response, failed_response
from ..middleware.auth_middleware import require_api_key
from ..utils.validation import validate_user_exists, validate_face_images_exist, validate_image_paths_exist

face_data_bp = Blueprint('face_data', __name__)
constants = get_constants()

def _get_services():
    detector = get_detector()
    recognizer = get_recognizer()
    user_service = get_user_service()
    database = get_database()
    return detector, recognizer, user_service, database

def _process_face_from_path(image_path, detector, recognizer):
    from ..utils.files import join_paths_unknown_faces, file_exists
    
    full_path = join_paths_unknown_faces(image_path)
    
    if not file_exists(full_path):
        return None
    
    image = cv2.imread(full_path)
    if image is None:
        return None
    
    detected_faces = detector.detect_faces(image)
    if len(detected_faces) == 0:
        return None
    
    if len(detected_faces) > 1:
        main_face = max(detected_faces, key=lambda face: face.bbox.width * face.bbox.height)
    else:
        main_face = detected_faces[0]
    
    face_features = recognizer.extract_features(image, main_face)
    if face_features:
        return face_features.features
    return None


def _add_face_samples_from_paths(image_paths, detector, recognizer, user_service, user_id):
    from ..utils.files import join_paths_unknown_faces, delete_file
    
    samples_added = 0
    processed_files = []
    
    for image_path in image_paths:
        features_array = _process_face_from_path(image_path, detector, recognizer)
        if features_array is not None:
            user_service.add_face(user_id, features_array)
            samples_added += 1
            processed_files.append(join_paths_unknown_faces(image_path))
    
    for file_path in processed_files:
        delete_file(file_path)
    
    return samples_added

def _validate_removal_request():
    data = request.json or {}
    remove_all = data.get('remove_all', False)
    sample_indices = data.get('sample_indices', [])
    
    if not remove_all and not sample_indices:
        return None, None, jsonify(failed_response(
            constants.SystemMessages.SPECIFY_REMOVE_ALL_OR_INDICES,
            constants.StatusCode.INVALID_REQUEST
        )), 400
    
    return remove_all, sample_indices, None, None

def _remove_face_samples(user_service, user_id, remove_all, sample_indices):
    if remove_all:
        removed_count = user_service.remove_all_faces(user_id)
        return f"Removed all {removed_count} face samples"
    else:
        removed_count = user_service.remove_faces_by_indices(user_id, sample_indices)
        return f"Removed {removed_count} face samples"

@face_data_bp.route('/api/face-data/<user_id>/add', methods=['POST'])
@require_api_key
def add_face_samples(user_id):
    try:
        ensure_components_initialized()
        detector, recognizer, user_service, database = _get_services()
        
        user, resp, code = validate_user_exists(user_service, user_id)
        if resp:
            return resp, code
        
        image_paths, resp, code = validate_image_paths_exist()
        if resp:
            return resp, code
        
        samples_added = _add_face_samples_from_paths(image_paths, detector, recognizer, user_service, user_id)
        
        database.load_from_service()
        face_count = user_service.get_face_count(user_id)

        return jsonify(success_response(
            f"Added {samples_added} face samples for user {user.name}",
            constants.StatusCode.FACE_DATA_ADDED,
            user={
                "id": user.id,
                "name": user.name,
                "department": user.department,
                "face_data_count": face_count
            }
        )), 200

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500

@face_data_bp.route('/api/face-data/<user_id>', methods=['GET'])
def get_face_data_info(user_id):
    try:
        ensure_components_initialized()
        user_service = get_user_service()
        
        user, resp, code = validate_user_exists(user_service, user_id)
        if resp:
            return resp, code

        face_count = user_service.get_face_count(user_id)
        
        return jsonify(success_response(
            f"User {user.name} has {face_count} face samples",
            constants.StatusCode.SUCCESS,
            user={
                "id": user.id,
                "name": user.name,
                "department": user.department,
                "face_data_count": face_count
            }
        )), 200

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500

@face_data_bp.route('/api/face-data/<user_id>/remove', methods=['DELETE'])
@require_api_key
def remove_face_data(user_id):
    try:
        ensure_components_initialized()
        user_service = get_user_service()
        database = get_database()
        
        user, resp, code = validate_user_exists(user_service, user_id)
        if resp:
            return resp, code

        remove_all, sample_indices, resp, code = _validate_removal_request()
        if resp:
            return resp, code
        
        message = _remove_face_samples(user_service, user_id, remove_all, sample_indices)
        
        database.load_from_service()
        face_count = user_service.get_face_count(user_id)

        return jsonify(success_response(
            f"{message} for user {user.name}",
            constants.StatusCode.SUCCESS,
            user={
                "id": user.id,
                "name": user.name,
                "department": user.department,
                "face_data_count": face_count
            }
        )), 200

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500
