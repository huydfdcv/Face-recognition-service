"""
Routes Package
Exports all route blueprints for easy registration
"""
from .health import health_bp
from .user import user_bp
from .registration import registration_bp
from .recognition import recognition_bp
from .face_data import face_data_bp
from .unknown_face import unknown_faces_bp
from .config_routes import config_bp

__all__ = [
    'health_bp',
    'user_bp',
    'registration_bp',
    'recognition_bp',
    'face_data_bp',
    'unknown_faces_bp',
    'config_bp'
]
