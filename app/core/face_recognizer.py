import cv2
import numpy as np
from typing import Optional, List
import os
from config.constants import ModelConstants
from models.face_model import DetectedFace, FaceFeatures, KnownPerson
from config.config import RecognitionConfig
from .base_model import BaseModel

class FaceRecognizer(BaseModel):
    
    def __init__(self, config: RecognitionConfig, model_path: str):
        self.config = config
        self.model_path = model_path
        self.recognizer = None
        self._initialize()
    
    def _initialize(self):
        self._ensure_model_exists()
        self._create_recognizer()
    
    def _ensure_model_exists(self):
        if not os.path.exists(self.model_path):
            self._download_model()
    
    def _create_recognizer(self):
        try:
            self.recognizer = cv2.FaceRecognizerSF.create(
                model=self.model_path,
                config=""
            )
            print("[SUCCESS] SFace recognizer initialized")
        except Exception as e:
            print(f"[ERROR] SFace initialization failed: {e}")
            self.recognizer = None
    
    def _download_model(self):
        print(f"Downloading SFace model...")
        try:
            self._download_with_headers(ModelConstants.SFACE_MODEL_URL, self.model_path)
            print(f"[SUCCESS] Downloaded SFace model")
        except Exception as e:
            raise Exception(f"Failed to download SFace model: {e}")
    
    def extract_features(self, frame: np.ndarray, detected_face: DetectedFace) -> Optional[FaceFeatures]:
        if not self.is_available():
            return None
        
        try:
            aligned_face = self._align_face(frame, detected_face)
            if aligned_face is None:
                return None
            
            feature_vector = self._extract_feature_vector(aligned_face)
            
            return FaceFeatures(
                features=feature_vector,
                confidence=detected_face.confidence
            )
            
        except Exception as e:
            print(f"SFace feature extraction error: {e}")
            return None
    
    def _align_face(self, frame: np.ndarray, detected_face: DetectedFace) -> Optional[np.ndarray]:
        aligned_face = np.empty((112, 112, 3), dtype=np.uint8)
        
        if detected_face.raw_data is not None:
            return self._align_with_landmarks(frame, detected_face, aligned_face)
        else:
            return self._align_with_bbox(frame, detected_face)
    
    def _align_with_landmarks(self, frame: np.ndarray, detected_face: DetectedFace, aligned_face: np.ndarray) -> np.ndarray:
        self.recognizer.alignCrop(frame, detected_face.raw_data, aligned_face)
        return aligned_face
    
    def _align_with_bbox(self, frame: np.ndarray, detected_face: DetectedFace) -> Optional[np.ndarray]:
        bbox = detected_face.bbox
        x1, y1, x2, y2 = self._get_bbox_coordinates(frame, bbox)
        
        face_region = frame[y1:y2, x1:x2]
        if face_region.size == 0:
            return None
        
        aligned_face = self._resize_face_region(face_region)
        return self._normalize_face(aligned_face)
    
    def _get_bbox_coordinates(self, frame: np.ndarray, bbox):
        x1 = max(0, bbox.x)
        y1 = max(0, bbox.y)
        x2 = min(frame.shape[1], bbox.x + bbox.width)
        y2 = min(frame.shape[0], bbox.y + bbox.height)
        return x1, y1, x2, y2
    
    def _resize_face_region(self, face_region: np.ndarray) -> np.ndarray:
        aligned_face = cv2.resize(face_region, (112, 112), interpolation=cv2.INTER_CUBIC)
        
        if len(aligned_face.shape) == 2:
            aligned_face = cv2.cvtColor(aligned_face, cv2.COLOR_GRAY2BGR)
        
        return aligned_face
    
    def _normalize_face(self, aligned_face: np.ndarray) -> np.ndarray:
        return cv2.normalize(aligned_face, None, 0, 255, cv2.NORM_MINMAX)
    
    def _extract_feature_vector(self, aligned_face: np.ndarray):
        return self.recognizer.feature(aligned_face)
    
    def compare_features(self, features1: FaceFeatures, features2: FaceFeatures) -> float:
        if not self.is_available():
            return 0.0
        
        try:
            feat1, feat2 = self._prepare_features_for_comparison(features1, features2)
            similarity = self._calculate_similarity(feat1, feat2)
            return float(similarity)
        except Exception as e:
            self._log_comparison_error(e, features1, features2)
            return 0.0
    
    def _prepare_features_for_comparison(self, features1: FaceFeatures, features2: FaceFeatures):
        feat1 = self._normalize_feature_array(features1.features)
        feat2 = self._normalize_feature_array(features2.features)
        return feat1, feat2
    
    def _normalize_feature_array(self, features):
        feat = np.array(features, dtype=np.float32)
        if feat.ndim > 1:
            feat = feat.flatten()
        return feat
    
    def _calculate_similarity(self, feat1: np.ndarray, feat2: np.ndarray) -> float:
        return self.recognizer.match(feat1, feat2, 0)
    
    def _log_comparison_error(self, error: Exception, features1: FaceFeatures, features2: FaceFeatures):
        print(f"SFace comparison error: {error}")
        print(f"Features1 type: {type(features1.features)}, shape: {getattr(features1.features, 'shape', 'no shape')}")
        print(f"Features2 type: {type(features2.features)}, shape: {getattr(features2.features, 'shape', 'no shape')}")
    
    def is_available(self) -> bool:
        return self.recognizer is not None
    
    def recognize_person(self, face_features: FaceFeatures, known_people: List[KnownPerson]) -> tuple[str, float]:
        if not known_people:
            return "Unknown", 0.0
        
        best_match_name, best_score = self._find_best_match(face_features, known_people)
        return best_match_name, best_score
    
    def _find_best_match(self, face_features: FaceFeatures, known_people: List[KnownPerson]) -> tuple[str, float]:
        best_match_name = "Unknown"
        best_score = 0.0
        threshold = self._get_recognition_threshold()
        
        for person in known_people:
            person_score = self._calculate_person_score(face_features, person)
            
            if person_score > threshold and person_score > best_score:
                best_score = person_score
                best_match_name = person.name
        
        return best_match_name, best_score
    
    def _get_recognition_threshold(self) -> float:
        return self.config.threshold_dnn
    
    def _calculate_person_score(self, face_features: FaceFeatures, person: KnownPerson) -> float:
        person_scores = self._get_all_person_scores(face_features, person)
        
        if not person_scores:
            return 0.0
        
        return self._combine_scores(person_scores)
    
    def _get_all_person_scores(self, face_features: FaceFeatures, person: KnownPerson) -> List[float]:
        return [self.compare_features(face_features, person_features) for person_features in person.features]
    
    def _combine_scores(self, person_scores: List[float]) -> float:
        person_best_score = max(person_scores)
        person_avg_score = self._calculate_top_average_score(person_scores)
        
        return 0.7 * person_best_score + 0.3 * person_avg_score
    
    def _calculate_top_average_score(self, person_scores: List[float]) -> float:
        person_scores.sort(reverse=True)
        top_scores = person_scores[:min(3, len(person_scores))]
        return sum(top_scores) / len(top_scores)