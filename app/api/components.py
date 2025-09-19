from config.config import SystemConfig
import config.constants as constants
from core import FaceDetector, FaceRecognizer, FaceJudge
from core.enhanced_face_database import EnhancedFaceDatabase
from service.user_management_service import UserManagementService
from service.recognition_service import RecognitionService
from service.postgres_history_service import PostgreSQLHistoryService
from service.unknown_face_service import UnknownFaceService

# Global variables for lazy initialization
_config = None
_detector = None
_recognizer = None
_face_judge = None
_user_service = None
_database = None
_recognition_service = None
_history_service = None
_constants = None
_unknown_face_service = None


def initialize_components():
    """Initialize components only when needed (lazy initialization)"""
    global _config, _detector, _recognizer, _face_judge, _user_service, _database, _recognition_service, _history_service, _constants, _unknown_face_service
    
    if _config is None:
        print("[API] Initializing API components...")
        _config = SystemConfig()
        _detector = FaceDetector(_config.detection, _config.yunet_model_path)
        _recognizer = FaceRecognizer(_config.recognition, _config.sface_model_path)
        _face_judge = FaceJudge(_config.quality, _config.ediffiqa_model_path)
        _user_service = UserManagementService(data_dir=_config.data_dir)
        _database = EnhancedFaceDatabase(_user_service, _config.recognition.threshold_dnn)
        _recognition_service = RecognitionService(_detector, _recognizer, _database, _config.recognition)
        _history_service = PostgreSQLHistoryService()
        _constants = constants
        _unknown_face_service = UnknownFaceService(_config)
        
        
def ensure_components_initialized():
    """Ensure components are initialized before use"""
    if _config is None:
        initialize_components()

def _get_component(component_name):
    ensure_components_initialized()
    return globals()[f'_{component_name}']

def get_config():
    return _get_component('config')

def get_detector():
    return _get_component('detector')

def get_recognizer():
    return _get_component('recognizer')

def get_user_service():
    return _get_component('user_service')

def get_database():
    return _get_component('database')

def get_recognition_service():
    return _get_component('recognition_service')

def get_history_service():
    return _get_component('history_service')

def get_face_judge():
    return _get_component('face_judge')

def get_constants():
    return _get_component('constants')

def get_unknown_face_service():
    return _get_component('unknown_face_service')
