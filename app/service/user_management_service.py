"""
User Management Service
Manages user data and face features persistence
"""
import os
import pickle
from typing import Dict, List, Optional, Any
import numpy as np
from models.user import User

class UserManagementService:
    
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.users_file = os.path.join(data_dir, "users.pkl")
        self.faces_file = os.path.join(data_dir, "faces_data.pkl")
        
        self.users: Dict[str, User] = self._load_pickle(self.users_file, {})
        self.faces_data: Dict[str, List[Any]] = self._load_pickle(self.faces_file, {})
        
        print(f"[INFO] UserManagementService initialized. Loaded {len(self.users)} users and {len(self.faces_data)} face records.")

    def _load_pickle(self, file_path: str, default_value: Any) -> Any:
        try:
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    return pickle.load(f)
            else:
                print(f"[INFO] File {file_path} not found. Starting with empty data.")
                return default_value
        except Exception as e:
            print(f"[ERROR] Failed to load {file_path}: {e}")
            return default_value

    def _save_pickle(self, data: Any, file_path: str):
        try:
            with open(file_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            print(f"[ERROR] Failed to save {file_path}: {e}")
    
    def _user_exists(self, user_id: str) -> bool:
        return user_id in self.users
    
    def _has_face_data_for_user(self, user_id: str) -> bool:
        return user_id in self.faces_data
    
    def _normalize_face_features(self, face_features: np.ndarray) -> np.ndarray:
        face_features = np.array(face_features, dtype=np.float32)
        if face_features.ndim > 1:
            face_features = face_features.flatten()
        return face_features
    
    def _validate_all_faces(self, face_list: List[Any]) -> List[np.ndarray]:
        validated_faces = []
        for face_data in face_list:
            validated_faces.append(self._normalize_face_features(face_data))
        return validated_faces
    
    def _remove_user_from_storage(self, user_id: str):
        del self.users[user_id]
        self._save_pickle(self.users, self.users_file)
    
    def _remove_face_data_from_storage(self, user_id: str):
        if self._has_face_data_for_user(user_id):
            del self.faces_data[user_id]
            self._save_pickle(self.faces_data, self.faces_file)
    
    def _initialize_user_face_data(self, user_id: str):
        if not self._has_face_data_for_user(user_id):
            self.faces_data[user_id] = []
    
    def _remove_faces_by_sorted_indices(self, faces: List[Any], indices: List[int]) -> int:
        sorted_indices = sorted(set(indices), reverse=True)
        removed_count = 0
        
        for idx in sorted_indices:
            if 0 <= idx < len(faces):
                faces.pop(idx)
                removed_count += 1
        
        return removed_count
    
    def _create_csv_row(self, user: User) -> Dict[str, Any]:
        return {
            'id': user.id,
            'name': user.name,
            'department': user.department or '',
            'role': user.role or '',
            'face_samples_count': self.get_face_count(user.id)
        }
    
    def _write_csv_data(self, file_path: str) -> bool:
        try:
            import csv
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'name', 'department', 'role', 'face_samples_count']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for user in self.users.values():
                    writer.writerow(self._create_csv_row(user))
            return True
        except Exception as e:
            print(f"[ERROR] Failed to export users to CSV: {e}")
            return False

    def get_user(self, user_id: str) -> Optional[User]:
        return self.users.get(user_id)

    def add_user(self, user: User):
        if self._user_exists(user.id):
            print(f"[WARNING] User with ID {user.id} already exists. Overwriting.")
        self.users[user.id] = user
        self._save_pickle(self.users, self.users_file)
        print(f"[SUCCESS] User '{user.name}' with ID '{user.id}' added.")

    def update_user(self, user: User) -> bool:
        if not self._user_exists(user.id):
            print(f"[WARNING] User with ID {user.id} not found.")
            return False
        
        self.users[user.id] = user
        self._save_pickle(self.users, self.users_file)
        print(f"[SUCCESS] User '{user.name}' with ID '{user.id}' updated.")
        return True

    def delete_user(self, user_id: str) -> bool:
        if not self._user_exists(user_id):
            print(f"[WARNING] User with ID {user_id} not found.")
            return False
        
        self._remove_user_from_storage(user_id)
        self._remove_face_data_from_storage(user_id)
        
        print(f"[SUCCESS] User with ID '{user_id}' and all associated face data deleted.")
        return True

    def list_users(self) -> List[User]:
        return list(self.users.values())

    def add_face(self, user_id: str, face_features: np.ndarray):
        if not self._user_exists(user_id):
            print(f"[ERROR] User with ID {user_id} not found.")
            return False
        
        self._initialize_user_face_data(user_id)
        
        normalized_features = self._normalize_face_features(face_features)
        self.faces_data[user_id].append(normalized_features)
        self._save_pickle(self.faces_data, self.faces_file)
        print(f"[SUCCESS] Face features added for user '{user_id}'. Total: {len(self.faces_data[user_id])}")
        return True

    def get_faces(self, user_id: str) -> List[np.ndarray]:
        face_list = self.faces_data.get(user_id, [])
        return self._validate_all_faces(face_list)

    def get_all_faces(self) -> Dict[str, List[np.ndarray]]:
        validated_data = {}
        for user_id, face_list in self.faces_data.items():
            validated_data[user_id] = self._validate_all_faces(face_list)
        return validated_data

    def get_face_count(self, user_id: str) -> int:
        return len(self.faces_data.get(user_id, []))

    def remove_all_faces(self, user_id: str) -> int:
        if not self._has_face_data_for_user(user_id):
            return 0
        
        count = len(self.faces_data[user_id])
        del self.faces_data[user_id]
        self._save_pickle(self.faces_data, self.faces_file)
        print(f"[SUCCESS] Removed all {count} face samples for user '{user_id}'.")
        return count

    def remove_faces_by_indices(self, user_id: str, indices: List[int]) -> int:
        if not self._has_face_data_for_user(user_id):
            return 0
        
        faces = self.faces_data[user_id]
        if not faces:
            return 0
        
        removed_count = self._remove_faces_by_sorted_indices(faces, indices)
        
        if removed_count > 0:
            self._save_pickle(self.faces_data, self.faces_file)
            print(f"[SUCCESS] Removed {removed_count} face samples for user '{user_id}'.")
        
        return removed_count

    def has_face_data(self, user_id: str) -> bool:
        return self._has_face_data_for_user(user_id) and len(self.faces_data[user_id]) > 0

    def get_users_with_faces(self) -> List[str]:
        return [user_id for user_id in self.faces_data.keys() if len(self.faces_data[user_id]) > 0]

    def clear_all_data(self):
        self.users.clear()
        self.faces_data.clear()
        self._save_pickle(self.users, self.users_file)
        self._save_pickle(self.faces_data, self.faces_file)
        print("[WARNING] All user and face data cleared.")

    def export_users_csv(self, file_path: str) -> bool:
        if self._write_csv_data(file_path):
            print(f"[SUCCESS] Users exported to {file_path}")
            return True
        return False
