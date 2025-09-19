import cv2
import numpy as np
from typing import List
import os
from config.constants import ModelConstants
from models.face_model import DetectedFace, BoundingBox
from config.config import DetectionConfig
from .base_model import BaseModel

class FaceDetector(BaseModel):
    
    def __init__(self, config: DetectionConfig, model_path: str):
        self.config = config
        self.model_path = model_path
        self.detector = None
        self.cached_input_size = None
        self._initialize()
    
    def _initialize(self):
        self._ensure_model_exists()
        self._create_detector()
    
    def _ensure_model_exists(self):
        if not os.path.exists(self.model_path):
            self._download_model()
    
    def _create_detector(self):
        try:
            self.detector = cv2.FaceDetectorYN.create(
                model=self.model_path,
                config="",
                input_size=(320, 320),
                score_threshold=self.config.score_threshold,
                nms_threshold=self.config.nms_threshold,
                top_k=self.config.top_k
            )
            print("[SUCCESS] YuNet detector initialized")
        except Exception as e:
            print(f"[ERROR] YuNet initialization failed: {e}")
            self.detector = None
    
    def _download_model(self):
        print(f"Downloading YuNet model...")
        try:
            self._download_with_headers(ModelConstants.YUNET_MODEL_URL, self.model_path)
            print(f"[SUCCESS] Downloaded YuNet model")
        except Exception as e:
            raise Exception(f"Failed to download YuNet model: {e}")
    
    def detect_faces(self, frame: np.ndarray) -> List[DetectedFace]:
        if not self.is_available():
            return []
        try:
            self._update_input_size(frame)
            faces = self._detect_raw_faces(frame)
            return self._process_detected_faces(faces, frame)
            
        except Exception as e:
            print(f"YuNet detection error: {e}")
            return []
    
    def _update_input_size(self, frame: np.ndarray):
        height, width = frame.shape[:2]
        current_size = (width, height)
        
        if self.cached_input_size != current_size:
            self.detector.setInputSize(current_size)
            self.cached_input_size = current_size
    
    def _detect_raw_faces(self, frame: np.ndarray):
        _, faces = self.detector.detect(frame)
        return faces
    
    def _process_detected_faces(self, faces, frame: np.ndarray) -> List[DetectedFace]:
        if faces is None or len(faces) == 0:
            return []
        
        detected_faces = []
        frame_height, frame_width = frame.shape[:2]
        
        for face_data in faces:
            detected_face = self._create_detected_face(face_data, frame_width, frame_height)
            detected_faces.append(detected_face)
        
        return detected_faces
    
    def _create_detected_face(self, face_data, frame_width: int, frame_height: int) -> DetectedFace:
        bbox = self._extract_bbox(face_data, frame_width, frame_height)
        confidence = self._extract_confidence(face_data)
        landmarks = self._extract_landmarks(face_data)
        
        return DetectedFace(
            bbox=bbox,
            confidence=confidence,
            landmarks=landmarks,
            raw_data=face_data
        )
    
    def _extract_bbox(self, face_data, frame_width: int, frame_height: int) -> BoundingBox:
        x, y, w, h = face_data[:4].astype(int)
        x, y, w, h = self._apply_expansion(x, y, w, h, frame_width, frame_height)
        return BoundingBox(x=x, y=y, width=w, height=h)
    
    def _extract_confidence(self, face_data) -> float:
        return float(face_data[15]) if len(face_data) > 15 else 1.0
    
    def _extract_landmarks(self, face_data):
        return face_data[4:14].reshape(-1, 2) if len(face_data) >= 14 else None
    
    def _apply_expansion(self, x: int, y: int, w: int, h: int, frame_width: int, frame_height: int) -> tuple:
        expand = getattr(self.config, "expand_factor", 0.0) or 0.0
        if expand <= 0:
            return self._clamp_to_frame(x, y, w, h, frame_width, frame_height)
        
        expanded_coords = self._calculate_expanded_coords(x, y, w, h, expand)
        return self._clamp_to_frame(*expanded_coords, frame_width, frame_height)
    
    def _calculate_expanded_coords(self, x: int, y: int, w: int, h: int, expand: float) -> tuple:
        exp_w = int(w * expand)
        exp_h = int(h * expand)
        x = x - exp_w // 2
        y = y - exp_h * 0.6
        w = w + exp_w
        h = h + exp_h
        return x, y, w, h
    
    def _clamp_to_frame(self, x: int, y: int, w: int, h: int, frame_width: int, frame_height: int) -> tuple:
        x = max(0, min(int(x), frame_width))
        y = max(0, min(int(y), frame_height))
        w = max(1, min(int(w), frame_width - x))
        h = max(1, min(int(h), frame_height - y))
        return x, y, w, h
    
    def is_available(self) -> bool:
        return self.detector is not None
