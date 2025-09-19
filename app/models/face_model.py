"""
Data models for face recognition system
"""
from dataclasses import dataclass
from typing import List, Tuple, Optional, Any
import numpy as np

@dataclass
class BoundingBox:
    """Face bounding box coordinates"""
    x: int
    y: int
    width: int
    height: int
    
    @property
    def top(self) -> int:
        return self.y
    
    @property
    def right(self) -> int:
        return self.x + self.width
    
    @property
    def bottom(self) -> int:
        return self.y + self.height
    
    @property
    def left(self) -> int:
        return self.x
    
    @property
    def area(self) -> int:
        return self.width * self.height
    
    def to_opencv_format(self) -> Tuple[int, int, int, int]:
        """Convert to OpenCV format (top, right, bottom, left)"""
        return (self.top, self.right, self.bottom, self.left)

@dataclass
class DetectedFace:
    """A detected face with metadata"""
    bbox: BoundingBox
    confidence: float
    landmarks: Optional[np.ndarray] = None
    raw_data: Optional[Any] = None  # Original detector output
    
    def __post_init__(self):
        if self.landmarks is not None and not isinstance(self.landmarks, np.ndarray):
            self.landmarks = np.array(self.landmarks)

@dataclass
class FaceFeatures:
    """Face feature vector/embedding"""
    features: np.ndarray
    confidence: float = 1.0
    
    def __post_init__(self):
        if not isinstance(self.features, np.ndarray):
            self.features = np.array(self.features)

@dataclass
class KnownPerson:
    """A known person with multiple face samples"""
    name: str
    features: List[FaceFeatures]
    image_paths: List[str]
    
    def add_sample(self, features: FaceFeatures, image_path: str):
        """Add a new face sample for this person"""
        self.features.append(features)
        self.image_paths.append(image_path)
    
    @property
    def sample_count(self) -> int:
        return len(self.features)

@dataclass
class RecognitionResult:
    """Result of face recognition"""
    detected_face: DetectedFace
    person_name: str
    confidence: float
    is_unknown: bool = False
    
    @property
    def bbox(self) -> BoundingBox:
        return self.detected_face.bbox

@dataclass
class FrameResults:
    """Results for a complete frame"""
    recognition_results: List[RecognitionResult]
    
    @property
    def face_count(self) -> int:
        return len(self.recognition_results)
    
    @property
    def known_face_count(self) -> int:
        return sum(1 for result in self.recognition_results if not result.is_unknown)
    
    def get_primary_result(self) -> Optional[RecognitionResult]:
        """Get the primary recognition result (closest known face, or closest unknown)"""
        if not self.recognition_results:
            return None
        
        # First try to find a known face (largest/closest)
        known_faces = [r for r in self.recognition_results if not r.is_unknown]
        if known_faces:
            return max(known_faces, key=lambda x: x.detected_face.bbox.area)
        
        # If no known faces, return largest unknown face
        return max(self.recognition_results, key=lambda x: x.detected_face.bbox.area)
