"""
Flask Application Factory
Main Flask app initialization and configuration
"""
from flask import Flask
from flask_cors import CORS
from .components import initialize_components
from .routes import health_bp, user_bp, registration_bp, recognition_bp, face_data_bp, unknown_faces_bp, config_bp

def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    CORS(app)
    
    app.register_blueprint(health_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(registration_bp)
    app.register_blueprint(recognition_bp)
    app.register_blueprint(face_data_bp)
    app.register_blueprint(unknown_faces_bp)
    app.register_blueprint(config_bp)
    
    return app

def start_api_server(host='0.0.0.0', port=5000):
    """Start the Flask API server."""
    initialize_components()
    app = create_app()
    app.run(host=host, port=port, debug=False)
