from functools import wraps
import os
from flask import request, jsonify
from app.api.responses.base import failed_response
from config.constants import StatusCode

def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        bypass_auth = os.getenv('BYPASS_AUTH', 'false').lower() == 'true'
        
        if bypass_auth:
            return f(*args, **kwargs)
        
        api_key = request.headers.get('X-API-Key')
        expected_key = os.getenv('SERVICE_API_KEY', 'springboot-service-key-2024')

        if not api_key or api_key != expected_key:
            return jsonify(failed_response("Valid API key required", StatusCode.AUTH_UNAUTHORIZED)), 401

        return f(*args, **kwargs)
    
    return decorated

