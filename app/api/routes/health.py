"""
Health Check Routes
Simple health monitoring endpoints
"""
from flask import Blueprint, jsonify
from ..components import ensure_components_initialized, get_constants
from ..responses.base import success_response

health_bp = Blueprint('health', __name__)
constants = get_constants()

@health_bp.route('/api/health', methods=['GET'])
def health_check():
    """API endpoint to check if the service is running."""
    ensure_components_initialized()
    return jsonify(success_response(
        constants.SystemMessages.SERVICE_RUNNING,
        constants.StatusCode.SUCCESS
    )), 200
