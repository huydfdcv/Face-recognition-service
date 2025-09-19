import csv
import io
from flask import Blueprint, jsonify, request, Response
from ..components import ensure_components_initialized, get_user_service, get_database, get_constants
from ...models.user import User
from ..responses.base import success_response, failed_response, error_response
from ..middleware.auth_middleware import require_api_key
from ..utils.validation import validate_user_exists

user_bp = Blueprint('user', __name__)
constants = get_constants()

def _get_services():
    user_service = get_user_service()
    database = get_database()
    return user_service, database


def _format_user_with_face_count(user, user_service):
    face_data_count = user_service.get_face_count(user.id)
    return {
        "id": user.id,
        "name": user.name,
        "department": user.department,
        "face_data_count": face_data_count
    }

def _format_users_list(users, user_service):
    users_list = []
    for user in users:
        users_list.append(_format_user_with_face_count(user, user_service))
    return users_list

def _validate_update_data():
    data = request.json
    if not data:
        return None, jsonify(failed_response(constants.SystemMessages.NO_DATA_PROVIDED, constants.StatusCode.USER_INVALID_DATA)), 400
    return data, None, None

def _update_user_data(user, data):
    name = data.get('name', user.name)
    department = data.get('department', user.department)
    return User(id=user.id, name=name, department=department)

def _validate_csv_file():
    if 'csv_file' not in request.files:
        return None, jsonify(failed_response(constants.SystemMessages.NO_CSV_FILE_PROVIDED, constants.StatusCode.FILE_NOT_PROVIDED)), 400

    file = request.files['csv_file']
    if file.filename == '':
        return None, jsonify(failed_response(constants.SystemMessages.NO_FILE_SELECTED, constants.StatusCode.FILE_NOT_PROVIDED)), 400
    
    return file, None, None

def _process_csv_rows(csv_reader, user_service):
    imported_count = 0
    errors = []
    
    for row_num, row in enumerate(csv_reader, start=2):
        try:
            user_id = row.get('User ID', '').strip()
            name = row.get('Name', '').strip()
            department = row.get('Department', 'Unknown').strip()
            
            if not user_id or not name:
                errors.append(f"Row {row_num}: User ID and Name are required")
                continue
            
            existing_user = user_service.get_user(user_id)
            if existing_user:
                errors.append(f"Row {row_num}: User with ID {user_id} already exists")
                continue
            
            user = User(id=user_id, name=name, department=department)
            user_service.add_user(user)
            imported_count += 1
            
        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")
    
    return imported_count, errors

def _create_csv_response(users, user_service):
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['User ID', 'Name', 'Department', 'Face Data Count'])
    
    for user in users:
        face_count = user_service.get_face_count(user.id)
        writer.writerow([user.id, user.name, user.department or '', face_count])
    
    response_data = output.getvalue()
    output.close()
    
    return Response(
        response_data,
        mimetype='text/csv',
        headers={
            'Content-Disposition': 'attachment; filename=users_export.csv',
            'Content-Type': 'text/csv'
        }
    )

@user_bp.route('/api/users', methods=['GET'])
def get_users():
    try:
        ensure_components_initialized()
        user_service, _ = _get_services()
        
        users = user_service.list_users()
        users_list = _format_users_list(users, user_service)
        
        return jsonify(success_response(
            f"{len(users_list)} Users retrieved successfully",
            constants.StatusCode.SUCCESS,
            users=users_list
        )), 200

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500

@user_bp.route('/api/users/<user_id>', methods=['GET'])
def get_user(user_id):
    try:
        ensure_components_initialized()
        user_service, _ = _get_services()
        
        user, resp, code = validate_user_exists(user_service, user_id)
        if resp:
            return resp, code
        
        user_data = _format_user_with_face_count(user, user_service)
        
        return jsonify(success_response(
            f"User {user.name} retrieved successfully",
            constants.StatusCode.SUCCESS,
            user=user_data
        )), 200

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500

@user_bp.route('/api/users/<user_id>', methods=['PUT'])
@require_api_key
def update_user(user_id):
    try:
        ensure_components_initialized()
        user_service, database = _get_services()
        
        user, resp, code = validate_user_exists(user_service, user_id)
        if resp:
            return resp, code
        
        data, resp, code = _validate_update_data()
        if resp:
            return resp, code
        
        updated_user = _update_user_data(user, data)
        user_service.update_user(updated_user)
        database.load_from_service()
        
        user_data = _format_user_with_face_count(updated_user, user_service)
        
        return jsonify(success_response(
            f"User {updated_user.name} updated successfully",
            constants.StatusCode.USER_UPDATED,
            user=user_data
        )), 200

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500

@user_bp.route('/api/users/<user_id>', methods=['DELETE'])
@require_api_key
def delete_user(user_id):
    try:
        ensure_components_initialized()
        user_service, database = _get_services()
        
        user, resp, code = validate_user_exists(user_service, user_id)
        if resp:
            return resp, code
        
        faces_removed = user_service.remove_all_faces(user.id)
        user_service.delete_user(user.id)
        database.load_from_service()
        
        return jsonify(success_response(
            f"User {user.name} and {faces_removed} face samples deleted successfully",
            constants.StatusCode.USER_DELETED
        )), 200

    except Exception as e:
        return jsonify(failed_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500

@user_bp.route('/api/users/csv', methods=['GET'])
def export_users_csv():
    try:
        ensure_components_initialized()
        user_service, _ = _get_services()
        
        users = user_service.list_users()
        return _create_csv_response(users, user_service)

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500

@user_bp.route('/api/users/csv', methods=['POST'])
@require_api_key
def import_users_csv():
    try:
        ensure_components_initialized()
        user_service, database = _get_services()
        
        file, resp, code = _validate_csv_file()
        if resp:
            return resp, code

        csv_data = file.read().decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(csv_data))
        
        imported_count, errors = _process_csv_rows(csv_reader, user_service)
        
        database.load_from_service()
        
        response_data = {
            "imported_count": imported_count,
            "total_rows": csv_reader.line_num - 1 if hasattr(csv_reader, 'line_num') else 0
        }
        
        if errors:
            response_data["errors"] = errors
        
        return jsonify(success_response(
            f"Successfully imported {imported_count} users from CSV",
            constants.StatusCode.SUCCESS,
            **response_data
        )), 200

    except Exception as e:
        return jsonify(error_response(str(e), constants.StatusCode.SYSTEM_UNKNOWN_ERROR)), 500
