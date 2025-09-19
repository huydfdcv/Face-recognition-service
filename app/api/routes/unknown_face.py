import os
from flask import Blueprint, jsonify, request, send_file
from ..responses.base import success_response, failed_response
from ..components import get_constants, ensure_components_initialized, get_unknown_face_service
from ..middleware.auth_middleware import require_api_key
from ..utils.validation import validate_image_paths_exist

unknown_faces_bp = Blueprint('unknown_faces', __name__)
constants = get_constants()

def _get_service():
    return get_unknown_face_service()

def _validate_pagination_params():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 20
    
    offset = (page - 1) * per_page
    return page, per_page, offset

def _fetch_images(service, per_page, offset):
    result = service.fetch_images_from_unrecognized_faces_paginated(
        limit=per_page,
        offset=offset
    )
    
    if not result['success']:
        return None, jsonify(failed_response(
            result.get('error', constants.SystemMessages.FAILED_TO_FETCH_IMAGES), 
            constants.StatusCode.DATA_PROCESSING_ERROR
        )), 500
    
    return result, None, None

def _format_images(images):
    formatted_images = []
    for image in images:
        filename = image.get('filename') or os.path.basename(image.get('path', ''))
        url = f"/api/unknown-faces/file/{filename}" if filename else None
        formatted_image = {
            'capture_date': image.get('created_at'),
            'image': url
        }
        formatted_images.append(formatted_image)
    return formatted_images

def _calculate_pagination(page, per_page, total_count):
    total_pages = (total_count + per_page - 1) // per_page
    has_next = page < total_pages
    has_prev = page > 1
    
    return {
        'current_page': page,
        'per_page': per_page,
        'total_count': total_count,
        'total_pages': total_pages,
        'has_next': has_next,
        'has_prev': has_prev,
        'next_page': page + 1 if has_next else None,
        'prev_page': page - 1 if has_prev else None
    }

@unknown_faces_bp.route('/api/unknown-faces', methods=['GET'])
@require_api_key
def get_unknown_faces():
    try:
        ensure_components_initialized()
        service = _get_service()
        
        page, per_page, offset = _validate_pagination_params()
        
        result, resp, code = _fetch_images(service, per_page, offset)
        if resp:
            return resp, code
        
        formatted_images = _format_images(result['images'])
        pagination = _calculate_pagination(page, per_page, result.get('total_count', 0))
        
        return jsonify(success_response(
            constants.SystemMessages.UNKNOWN_FACES_RETRIEVED,
            constants.StatusCode.SUCCESS,
            response_data={
                'images': formatted_images,
                'pagination': pagination
            }
        )), 200

    except Exception as e:
        return jsonify(failed_response(
            f"An error occurred: {str(e)}", 
            constants.StatusCode.SYSTEM_UNKNOWN_ERROR
        )), 500

@unknown_faces_bp.route('/api/unknown-faces/', methods=['DELETE'])
@require_api_key
def delete_unknown_faces():
    try:
        ensure_components_initialized()
        
        image_paths, resp, code = validate_image_paths_exist()
        if resp:
            return resp, code
        
        from ..utils.files import delete_unknown_face_files
        deleted_count, failed_deletions = delete_unknown_face_files(image_paths)
        
        message = f"Deleted {deleted_count} images"
        if failed_deletions:
            message += f". {len(failed_deletions)} failed deletions"
        
        return jsonify(success_response(
            message,
            constants.StatusCode.SUCCESS
        )), 200

    except Exception as e:
        return jsonify(failed_response(
            f"An error occurred: {str(e)}", 
            constants.StatusCode.SYSTEM_UNKNOWN_ERROR
        )), 500

@unknown_faces_bp.route('/api/unknown-faces/file/<path:filename>', methods=['GET'])
@require_api_key
def get_unknown_face_file(filename):
    try:
        ensure_components_initialized()
        service = _get_service()
        base_dir = os.path.abspath(service.base_dir)
        requested = os.path.abspath(os.path.join(base_dir, filename))
        
        if not requested.startswith(base_dir):
            return jsonify(failed_response('Invalid path', constants.StatusCode.AUTH_FORBIDDEN)), 403
        
        if not os.path.exists(requested) or not os.path.isfile(requested):
            return jsonify(failed_response('File not found', constants.StatusCode.USER_NOT_FOUND)), 404
        
        return send_file(requested, mimetype='image/jpeg')
    except Exception as e:
        return jsonify(failed_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500
