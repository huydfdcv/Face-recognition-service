#update face_recognizer.py
#add better requirement when uploading face

import traceback
from flask import Blueprint, request, jsonify
from ..components import (
    ensure_components_initialized, 
    get_user_service, 
    get_recognition_service,
    get_history_service,
    get_constants
)
import numpy as np
from ..responses.base import success_response, error_response, failed_response
import cv2
from ..components import get_unknown_face_service
from ..middleware.auth_middleware import require_api_key

recognition_bp = Blueprint('recognition', __name__)
constants = get_constants()

def _get_recent_identifications(history_service):
    try:
        recent_history = history_service.get_recent_recognition_events(seconds=constants.RecognitionConstants.RECOGNITION_TIMEOUT_SECONDS)

        recent_users = set()
        has_recent_unknown = False
        
        for event in recent_history:
            if event.get('user_id'):
                recent_users.add(event['user_id'])
            else:
                has_recent_unknown = True
        
        return recent_users, has_recent_unknown
    except Exception as e:
        print(f"[WARNING] Failed to get recent identifications: {e}")
        return set(), False

def _get_services():
    user_service = get_user_service()
    recognition_service = get_recognition_service()
    history_service = get_history_service()
    unknown_face_service = get_unknown_face_service()
    return user_service, recognition_service, history_service, unknown_face_service

def _get_file_from_request():
    if 'image' not in request.files:
        return None, jsonify(failed_response(constants.SystemMessages.NO_IMAGE_PROVIDED, constants.StatusCode.FILE_NOT_PROVIDED)), 400
    file = request.files['image']
    if file.filename == '':
        return None, jsonify(failed_response(constants.SystemMessages.NO_FILE_SELECTED, constants.StatusCode.FILE_INVALID_FORMAT)), 415
    return file, None, None

def _decode_image(file):
    image = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return None, jsonify(failed_response(constants.SystemMessages.INVALID_IMAGE_FILE, constants.StatusCode.FILE_CORRUPTED)), 400
    return image, None, None

def _process_frame(image, recognition_service):
    frame_results = recognition_service.process_frame(image)
    if not frame_results or not hasattr(frame_results, 'recognition_results'):
        return None, jsonify(error_response(constants.SystemMessages.FAILED_TO_PROCESS_IMAGE, constants.StatusCode.DATA_PROCESSING_ERROR)), 500
    if not frame_results.recognition_results:
        return None, jsonify(failed_response(constants.SystemMessages.NO_FACES_DETECTED, constants.StatusCode.NO_FACE_DETECTED)), 411
    return frame_results, None, None

def _split_results(recognition_results):
    recognized = []
    unrecognized = []
    for r in recognition_results:
        if not getattr(r, 'is_unknown', True) and hasattr(r, 'confidence'):
            recognized.append(r)
        else:
            unrecognized.append(r)
    return recognized, unrecognized

def _handle_recognized(user_service, history_service, unknown_face_service, image, recognized_faces, unrecognized_faces, recent_users, has_recent_unknown):
    best = max(recognized_faces, key=lambda x: x.confidence)
    user = user_service.get_user(best.person_name)
    if not user:
        return None
    should_log_user = user.id not in recent_users
    cooldown = constants.RecognitionConstants.RECOGNITION_TIMEOUT_SECONDS
    recent_upload = unknown_face_service.has_recent_upload(cooldown)
    should_handle_unknown = bool(unrecognized_faces) and should_log_user and not has_recent_unknown and not recent_upload
    if should_log_user:
        history_service.add_recognition_event(user.id)
    if should_handle_unknown:
        unknown_face_service.upload_multiple_unrecognized_faces_async(image, unrecognized_faces)
        unknown_face_service.cleanup_old_images(max_images=constants.QualityConstants.MAX_IMAGES)
    face_count = user_service.get_face_count(user.id)
    return jsonify(success_response(
        f"Found {len(recognized_faces)} recognized and {len(unrecognized_faces)} unrecognized faces",
        constants.StatusCode.SUCCESS,
        user={
            "id": user.id,
            "name": user.name,
            "department": user.department,
            "face_data_count": face_count
        }
    )), 200

def _handle_unrecognized(history_service, unknown_face_service, image, unrecognized_faces, has_recent_unknown):
    if not unrecognized_faces:
        return None
    cooldown = constants.RecognitionConstants.RECOGNITION_TIMEOUT_SECONDS
    recent_upload = unknown_face_service.has_recent_upload(cooldown)
    if not has_recent_unknown:
        history_service.add_recognition_event(None)
    if not recent_upload:
        unknown_face_service.upload_multiple_unrecognized_faces_async(image, unrecognized_faces)
        unknown_face_service.cleanup_old_images(max_images=constants.QualityConstants.MAX_IMAGES)
    return jsonify(failed_response(
        constants.SystemMessages.FACES_UNRECOGNIZED,
        constants.StatusCode.UNRECOGNIZED_FACE,
    )), 400


@recognition_bp.route('/api/recognize', methods=['POST'])
@require_api_key
def recognize_face():
    try:
        ensure_components_initialized()
        user_service, recognition_service, history_service, unknown_face_service = _get_services()
        file, resp, code = _get_file_from_request()
        if resp:
            return resp, code
        image, resp, code = _decode_image(file)
        if resp:
            return resp, code
        frame_results, resp, code = _process_frame(image, recognition_service)
        if resp:
            return resp, code
        recent_users, has_recent_unknown = _get_recent_identifications(history_service)
        recognized_faces, unrecognized_faces = _split_results(frame_results.recognition_results)
        if recognized_faces:
            handled = _handle_recognized(user_service, history_service, unknown_face_service, image, recognized_faces, unrecognized_faces, recent_users, has_recent_unknown)
            if handled:
                return handled
        unrec_resp = _handle_unrecognized(history_service, unknown_face_service, image, unrecognized_faces, has_recent_unknown)
        if unrec_resp:
            return unrec_resp
        return jsonify(failed_response(constants.SystemMessages.NO_FACES_DETECTED, constants.StatusCode.NO_FACE_DETECTED)), 411

    except Exception as e:
        print(f"[ERROR] Recognition API error: {e}")
        traceback.print_exc()
        return jsonify(error_response(f"Internal server error: {str(e)}", constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500
