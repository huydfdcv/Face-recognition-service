import numpy as np
from typing import List
from core import FaceDetector, FaceRecognizer
from core.enhanced_face_database import EnhancedFaceDatabase
from models.face_model import DetectedFace, RecognitionResult, FrameResults
from config.config import RecognitionConfig

class RecognitionService:
    def __init__(self, detector: FaceDetector, recognizer: FaceRecognizer, 
                 database: EnhancedFaceDatabase, config: RecognitionConfig):
        self.detector = detector
        self.recognizer = recognizer
        self.database = database
        self.config = config
    
    def process_frame(self, frame: np.ndarray) -> FrameResults:
        detected_faces = self._detect_faces(frame)
        recognition_results = self._process_detected_faces(frame, detected_faces)
        
        return FrameResults(recognition_results=recognition_results)
    
    def _detect_faces(self, frame: np.ndarray) -> List[DetectedFace]:
        return self.detector.detect_faces(frame)
    
    def _process_detected_faces(self, frame: np.ndarray, detected_faces: List[DetectedFace]) -> List[RecognitionResult]:
        if not detected_faces:
            return []
            
        if self.config.process_in_proximity_order:
            return self._process_faces_by_proximity(frame, detected_faces)
        else:
            return self._process_all_faces(frame, detected_faces)
    
    def _process_faces_by_proximity(self, frame: np.ndarray, detected_faces: List[DetectedFace]) -> List[RecognitionResult]:
        sorted_faces = self._sort_faces_by_size(detected_faces)
        faces_to_process = self._limit_faces_to_process(sorted_faces)
        all_results = self._recognize_faces(frame, faces_to_process)
        recognized_result = self._find_first_recognized(all_results)
        
        return self._build_proximity_results(all_results, recognized_result)
    
    def _sort_faces_by_size(self, detected_faces: List[DetectedFace]) -> List[DetectedFace]:
        return sorted(detected_faces, key=lambda f: f.bbox.area, reverse=True)
    
    def _limit_faces_to_process(self, faces: List[DetectedFace]) -> List[DetectedFace]:
        return faces[:self.config.max_faces_to_process]
    
    def _recognize_faces(self, frame: np.ndarray, faces: List[DetectedFace]) -> List[RecognitionResult]:
        return [self._recognize_single_face(frame, face) for face in faces]
    
    def _find_first_recognized(self, results: List[RecognitionResult]) -> RecognitionResult:
        for result in results:
            if not result.is_unknown:
                return result
        return results[0] if results else None
    
    def _build_proximity_results(self, all_results: List[RecognitionResult], recognized_result: RecognitionResult) -> List[RecognitionResult]:
        if not recognized_result:
            return []
            
        final_results = [recognized_result]
        
        for result in all_results:
            if result != recognized_result:
                ignored_result = self._create_ignored_result(result.detected_face)
                final_results.append(ignored_result)
        
        return final_results
    
    def _create_ignored_result(self, detected_face: DetectedFace) -> RecognitionResult:
        return self._create_unknown_result(detected_face, "Ignored")
    
    def _process_all_faces(self, frame: np.ndarray, detected_faces: List[DetectedFace]) -> List[RecognitionResult]:
        faces_to_process = self._limit_faces_to_process(detected_faces)
        return self._recognize_faces(frame, faces_to_process)
    
    def _recognize_single_face(self, frame: np.ndarray, detected_face: DetectedFace) -> RecognitionResult:
        try:
            face_features = self._extract_face_features(frame, detected_face)
            if face_features is None:
                return self._create_unknown_result(detected_face)
            
            person_name, confidence = self._recognize_person_from_features(face_features)
            is_unknown = self._is_person_unknown(person_name)
            
            return self._create_recognition_result(detected_face, person_name, confidence, is_unknown)
            
        except Exception as e:
            print(f"Recognition error: {e}")
            return self._create_unknown_result(detected_face)
    
    def _extract_face_features(self, frame: np.ndarray, detected_face: DetectedFace):
        return self.recognizer.extract_features(frame, detected_face)
    
    def _recognize_person_from_features(self, face_features):
        return self.recognizer.recognize_person(face_features, self.database.known_people)
    
    def _is_person_unknown(self, person_name: str) -> bool:
        return person_name == "Unknown"
    
    def _create_recognition_result(self, detected_face: DetectedFace, person_name: str, confidence: float, is_unknown: bool) -> RecognitionResult:
        return RecognitionResult(
            detected_face=detected_face,
            person_name=person_name,
            confidence=confidence,
            is_unknown=is_unknown
        )

    def _create_unknown_result(self, detected_face: DetectedFace, person_name: str = "Unknown") -> RecognitionResult:
        return RecognitionResult(
            detected_face=detected_face,
            person_name=person_name,
            confidence=0.0,
            is_unknown=True
        )
