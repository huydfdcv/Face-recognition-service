"""
Models for face recognition system
"""

from .face_model import DetectedFace, BoundingBox, RecognitionResult, FrameResults
from .user import User

__all__ = [
    'DetectedFace',
    'BoundingBox', 
    'RecognitionResult',
    'FrameResults',
    'User'
]