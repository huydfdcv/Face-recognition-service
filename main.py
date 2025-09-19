import sys
import os
import traceback


CRITICAL_DIRECTORIES = ['app', 'app/api', 'app/config', 'app/core', 'app/data']

def _setup_app_path():
    app_path = os.path.join(os.path.dirname(__file__), 'app')
    sys.path.insert(0, app_path)
    print(f"[INFO] " + f"App path: {app_path}")
    return app_path

def _check_critical_directories():
    missing_dirs = [d for d in CRITICAL_DIRECTORIES if not os.path.exists(os.path.join(os.path.dirname(__file__), d))]
    if missing_dirs:
        print(f"[ERROR] " + f"Missing critical directories: {missing_dirs}")
        return False
    return True

def _log_error_with_traceback(message, exception):
    print(f"[ERROR] " + f"{message}: {exception}")
    print(f"[ERROR] " + traceback.format_exc())

def _import_api_server():
    try:
        from app.api.app import start_api_server
        print(f"[INFO] " + "API server ready")
        return start_api_server, True
    except ImportError as e:
        _log_error_with_traceback("API server import failed", e)
        return None, False
    except Exception as e:
        _log_error_with_traceback("Unexpected error during API import", e)
        return None, False

def _initialize_system():
    
    print(f"[INFO] " + f"Starting Face Recognition API Server")
    
    _setup_app_path()
    
    if not _check_critical_directories():
        sys.exit(1)
    
    return _import_api_server()

def main():
    print(f"[INFO] " + "=== Face Recognition API Server Starting ===")
    
    start_api_server, api_available = _initialize_system()
    
    if not api_available:
        print(f"[ERROR] " + "API server not available - cannot start")
        return 1
    
    try:
        host, port = _get_server_config()
        _start_server(start_api_server, host, port)
        
    except ImportError as e:
        print(f"[ERROR] " + f"Failed to import configuration: {e}")
        return 1
    except KeyboardInterrupt:
        print(f"[INFO] " + "API server stopped by user (Ctrl+C)")
        return 0
    except Exception as e:
        _log_error_with_traceback("Failed to start API server", e)
        return 1
    
    return 0

def _get_server_config():
    import app.config.constants as constants
    host = constants.AppConstants.HOST
    port = constants.AppConstants.PORT
    return host, port

def _start_server(start_api_server, host, port):
    print(f"[INFO] " + f"Starting server on {host}:{port}")
    start_api_server(host=host, port=port)

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
