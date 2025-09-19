from typing import Dict, List
import numpy as np
from models.face_model import KnownPerson, FaceFeatures
from service.user_management_service import UserManagementService

class EnhancedFaceDatabase:
    def __init__(self, user_service: UserManagementService, recognition_threshold: float):
        self.user_service = user_service
        self.recognition_threshold = recognition_threshold
        self.known_face_features: Dict[str, List[np.ndarray]] = {}
        self.load_from_service()

    def _normalize_feature_array(self, feature_data):
        feature_array = np.array(feature_data, dtype=np.float32)
        if feature_array.ndim > 1:
            feature_array = feature_array.flatten()
        return feature_array

    @property
    def known_people(self) -> List[KnownPerson]:
        people = []
        users = self.user_service.list_users()
        
        for user in users:
            if user.id in self.known_face_features:
                features_list = []
                for feature_array in self.known_face_features[user.id]:
                    normalized_array = self._normalize_feature_array(feature_array)
                    
                    face_features = FaceFeatures(
                        features=normalized_array,
                        confidence=1.0
                    )
                    features_list.append(face_features)
                
                known_person = KnownPerson(
                    name=user.id,
                    features=features_list,
                    image_paths=[]
                )
                people.append(known_person)
        
        return people

    def load_from_service(self):
        raw_faces_data = self.user_service.get_all_faces()
        
        self.known_face_features = {}
        for user_id, features_list in raw_faces_data.items():
            self.known_face_features[user_id] = []
            for feature_data in features_list:
                normalized_array = self._normalize_feature_array(feature_data)
                self.known_face_features[user_id].append(normalized_array)
        
        print(f"[INFO] Total persons with face data: {len(self.known_face_features)}")

