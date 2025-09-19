"""
Face Recognition API Package
Modular API structure for face recognition services

Main Components:
- app.py: Flask application factory and server startup
- components.py: Component initialization and management  
- utils.py: Utility functions for image processing and file handling
- routes/: Route handlers organized by functionality
- face_api.py: Backward compatibility entry point

Usage:
    from app.api import start_api_server
    start_api_server(host='0.0.0.0', port=5000)

Or using the new modular approach:
    from app.api.app import create_app, start_api_server
    from app.api.components import initialize_components
"""

# Main exports for backward compatibility
from .app import start_api_server, create_app
from .components import initialize_components

__all__ = [
    'start_api_server',
    'create_app', 
    'initialize_components'
]

__version__ = '2.0.0'
