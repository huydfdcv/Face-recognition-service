from ...config.constants import StatusCode

def create_response(success, message, status_code=None, **kwargs):
    if status_code is None:
        status_code = StatusCode.SUCCESS if success else StatusCode.SYSTEM_UNKNOWN_ERROR
    
    response = {
        "success": success,
        "message": message,
        "status": status_code
    }
    
    response.update(kwargs)
    
    return response

def success_response(message, status_code=None, **kwargs):
    if status_code is None:
        status_code = StatusCode.SUCCESS
    return create_response(True, message, status_code, **kwargs)

def failed_response(message, status_code=None, **kwargs):
    if status_code is None:
        status_code = StatusCode.INVALID_REQUEST
    return create_response(False, message, status_code, **kwargs)

def error_response(message, status_code=None, **kwargs):
    if status_code is None:
        status_code = StatusCode.SYSTEM_UNKNOWN_ERROR
    return create_response(False, message, status_code, **kwargs)
