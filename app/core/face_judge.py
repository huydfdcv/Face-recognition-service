import cv2
import numpy as np
import os
from typing import Optional
from config.config import QualityConfig
from config.constants import ModelConstants, QualityConstants
from .base_model import BaseModel

class EDiffIQA(BaseModel):
    def __init__(self, model_path: str, input_size: tuple = (112, 112)):
        self.model_path = model_path
        self.input_size = input_size
        self.model = None
        self._initialize()
    
    def _initialize(self):
        self._ensure_model_exists()
        self._create_model()
    
    def _ensure_model_exists(self):
        if not os.path.exists(self.model_path):
            self._download_model()
    
    def _create_model(self):
        try:
            self.model = cv2.dnn.readNetFromONNX(self.model_path)
            print("[SUCCESS] EDiffIQA model initialized")
        except Exception as e:
            print(f"[ERROR] EDiffIQA initialization failed: {e}")
            self.model = None
    
    def _download_model(self):
        print(f"Downloading EDiffIQA model...")
        try:
            self._download_with_headers(ModelConstants.EDIFFIQA_MODEL_URL, self.model_path)
            print(f"[SUCCESS] Downloaded EDiffIQA model")
        except Exception as e:
            raise Exception(f"Failed to download EDiffIQA model: {e}")
    
    def set_backend_and_target(self, backend_id: int, target_id: int):
        """Set DNN backend and target"""
        if self.model is not None:
            self.model.setPreferableBackend(backend_id)
            self.model.setPreferableTarget(target_id)
    
    def infer(self, image: np.ndarray) -> float:
        if self.model is None:
            return 0.0
        
        try:
            preprocessed = self._preprocess(image)
            quality_score = self._run_inference(preprocessed)
            return float(np.squeeze(quality_score).item())
        except Exception as e:
            print(f"EDiffIQA inference error: {e}")
            return 0.0
    
    def _run_inference(self, preprocessed: np.ndarray):
        self.model.setInput(preprocessed)
        return self.model.forward()
    
    def _preprocess(self, image: np.ndarray) -> np.ndarray:
        image = self._convert_to_rgb(image)
        image = self._resize_image(image)
        image = self._normalize_image(image)
        image = self._prepare_tensor(image)
        return image.astype(np.float32)
    
    def _convert_to_rgb(self, image: np.ndarray) -> np.ndarray:
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    def _resize_image(self, image: np.ndarray) -> np.ndarray:
        return cv2.resize(image, self.input_size)
    
    def _normalize_image(self, image: np.ndarray) -> np.ndarray:
        return ((image / QualityConstants.PIXEL_SCALE) - QualityConstants.NORMALIZATION_OFFSET) / QualityConstants.NORMALIZATION_SCALE
    
    def _prepare_tensor(self, image: np.ndarray) -> np.ndarray:
        return np.moveaxis(image[None, ...], -1, 1)
    
    def is_available(self) -> bool:
        return self.model is not None

class FaceJudge:
    def __init__(self, config: QualityConfig = None, ediffiqa_model_path: str = None):
        self.config = config or QualityConfig()
        self.ediffiqa = self._initialize_ediffiqa(ediffiqa_model_path)
    
    def _initialize_ediffiqa(self, model_path: str) -> Optional[EDiffIQA]:
        if not model_path:
            return None
        
        ediffiqa = EDiffIQA(model_path)
        if ediffiqa.is_available():
            ediffiqa.set_backend_and_target(cv2.dnn.DNN_BACKEND_OPENCV, cv2.dnn.DNN_TARGET_CPU)
            return ediffiqa
        return None

    def evaluate(self, image: np.ndarray, use_ediffiqa: bool = True) -> dict:
        gray = self._convert_to_grayscale(image)
        
        size_ok = self._check_size(image)
        blur_measure, blur_ok = self._check_blur(gray)
        brightness, brightness_ok = self._check_brightness(gray)
        ediffiqa_score, ediffiqa_ok = self._check_ediffiqa(image, use_ediffiqa)
        score = self._calculate_score(size_ok, blur_ok, brightness_ok, ediffiqa_ok)
        
        result = {
            "blur_measure": blur_measure,
            "blur_ok": blur_ok,
            "ediffiqa_score": ediffiqa_score,
            "ediffiqa_ok": ediffiqa_ok,
            "brightness": brightness,
            "brightness_ok": brightness_ok,
            "size_ok": size_ok,
            "score": score,
        }
        
        print(result)
        return result
    
    def _convert_to_grayscale(self, image: np.ndarray) -> np.ndarray:
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image
    
    def _check_size(self, image: np.ndarray) -> bool:
        h, w = image.shape[:2]
        return h >= self.config.face_min_size and w >= self.config.face_min_size
    
    def _check_blur(self, gray: np.ndarray) -> tuple[float, bool]:
        blur_measure = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        blur_ok = blur_measure >= self.config.min_blur_threshold
        return blur_measure, blur_ok
    
    def _check_brightness(self, gray: np.ndarray) -> tuple[float, bool]:
        brightness = float(np.mean(gray))
        brightness_ok = self.config.min_brightness <= brightness <= self.config.max_brightness
        return brightness, brightness_ok
    
    def _check_ediffiqa(self, image: np.ndarray, use_ediffiqa: bool) -> tuple[Optional[float], bool]:
        if not use_ediffiqa or not self.ediffiqa or not self.ediffiqa.is_available():
            return None, False
        
        rgb_image = self._prepare_image_for_ediffiqa(image)
        ediffiqa_score = self.ediffiqa.infer(rgb_image)
        ediffiqa_ok = ediffiqa_score >= self.config.ediffiqa_threshold
        return ediffiqa_score, ediffiqa_ok
    
    def _prepare_image_for_ediffiqa(self, image: np.ndarray) -> np.ndarray:
        if len(image.shape) == 2:
            return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        return image

    def _calculate_score(self, size_ok: bool, blur_ok: bool, brightness_ok: bool, ediffiqa_ok: bool) -> float:
        if ediffiqa_ok is not None:
            return self._calculate_ediffiqa_score(blur_ok, ediffiqa_ok)
        else:
            return self._calculate_traditional_score(size_ok, blur_ok, brightness_ok)
    
    def _calculate_ediffiqa_score(self, blur_ok: bool, ediffiqa_ok: bool) -> float:
        score = 0.0
        score += QualityConstants.BLUR_WEIGHT_EDIFFIQA if blur_ok else 0.0
        score += QualityConstants.EDIFFIQA_WEIGHT if ediffiqa_ok else 0.0
        return score
    
    def _calculate_traditional_score(self, size_ok: bool, blur_ok: bool, brightness_ok: bool) -> float:
        score = 0.0
        score += QualityConstants.SIZE_WEIGHT_TRADITIONAL if size_ok else 0.0
        score += QualityConstants.BLUR_WEIGHT_TRADITIONAL if blur_ok else 0.0
        score += QualityConstants.BRIGHTNESS_WEIGHT_TRADITIONAL if brightness_ok else 0.0
        return score

    def is_good_face(self, image: np.ndarray, use_ediffiqa: bool = True) -> bool:
        result = self.evaluate(image, use_ediffiqa)
        return result["score"] >= self.config.pass_score
    