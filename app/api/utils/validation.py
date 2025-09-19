from flask import jsonify
from ..responses.base import failed_response

def validate_user_exists(user_service, user_id):
    """
    Common user existence validation used across multiple routes.
    Always returns failed_response for consistency.
    
    Args:
        user_service: User service instance
        user_id: User ID to validate
    
    Returns:
        (user, response, status_code) tuple
    """
    user = user_service.get_user(user_id)
    if not user:
        from ..components import get_constants
        constants = get_constants()
        
        return None, jsonify(failed_response(
            constants.SystemMessages.USER_NOT_FOUND, 
            constants.StatusCode.USER_NOT_FOUND
        )), 404
    
    return user, None, None

def validate_face_images_exist():
    """
    Common face images validation used across multiple routes.
    Always returns failed_response for consistency.
    
    Returns:
        (files, response, status_code) tuple
    """
    from flask import request
    from ..components import get_constants
    
    constants = get_constants()
    
    if 'face_images' not in request.files:
        return None, jsonify(failed_response(
            constants.SystemMessages.NO_FACE_IMAGES_PROVIDED, 
            constants.StatusCode.FILE_NOT_PROVIDED
        )), 400
    
    files = request.files.getlist('face_images')
    if len(files) < 1:
        return None, jsonify(failed_response(
            constants.SystemMessages.AT_LEAST_ONE_FACE_IMAGE_REQUIRED, 
            constants.StatusCode.FILE_NOT_PROVIDED
        )), 400
    
    return files, None, None

def validate_image_paths_exist():
    from flask import request
    from ..components import get_constants
    from .files import validate_unknown_face_files
    
    constants = get_constants()
    data = request.json or {}
    image_paths = data.get('image', [])
    
    if not image_paths or not isinstance(image_paths, list):
        return None, jsonify(failed_response(
            "No image paths provided or invalid format",
            constants.StatusCode.INVALID_REQUEST
        )), 400
    
    valid_paths, missing_files = validate_unknown_face_files(image_paths)
    
    if missing_files:
        return None, jsonify(failed_response(
            f"Files not found in unknown_faces folder: {', '.join(missing_files)}",
            constants.StatusCode.FILE_NOT_PROVIDED
        )), 404
    
    if not valid_paths:
        return None, jsonify(failed_response(
            "No valid image files found",
            constants.StatusCode.FILE_NOT_PROVIDED
        )), 404
    
    return valid_paths, None, None
