import os
import cv2
import time
from typing import Dict, Any
from threading import Thread
from datetime import datetime
from pytz import timezone


class UnknownFaceService:
    def __init__(self, config=None):
        self.tz = timezone('Asia/Ho_Chi_Minh')
        self.config = config
        self.face_judge = None
        self._last_upload_time = 0.0
        if self.config:
            self.base_dir = os.path.join(self.config.data_dir, 'unknown_faces')
            os.makedirs(self.base_dir, exist_ok=True)

    def _get_face_judge(self):
        if self.face_judge is None and self.config:
            from core.face_judge import FaceJudge
            self.face_judge = FaceJudge(self.config.quality, self.config.ediffiqa_model_path)
        return self.face_judge

    def _is_face_too_small(self, bbox, image):
        frame_area = image.shape[0] * image.shape[1]
        face_area = bbox.width * bbox.height
        face_percentage = (face_area / frame_area) * 100
        return face_percentage < self.config.quality.min_face_percentage

    def _crop_face(self, image, bbox):
        return image[bbox.y:bbox.y + bbox.height, bbox.x:bbox.x + bbox.width]

    def _is_quality_acceptable(self, cropped_face):
        return self._get_face_judge().is_good_face(cropped_face)

    def _enhance_face_quality(self, cropped_face, bbox):
        if bbox.width < self.config.quality.min_upload_size or bbox.height < self.config.quality.min_upload_size:
            target_size = max(self.config.quality.min_upload_size, max(bbox.width, bbox.height))
            cropped_face = cv2.resize(cropped_face, (target_size, target_size), interpolation=cv2.INTER_CUBIC)
        return cropped_face

    def _encode_face_image(self, cropped_face):
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, self.config.quality.jpeg_quality]
        _, buffer = cv2.imencode('.jpg', cropped_face, encode_params)
        return buffer.tobytes()

    def _save_face_image(self, image_bytes, filename):
        path = os.path.join(self.base_dir, filename)
        with open(path, 'wb') as f:
            f.write(image_bytes)
        return path

    def _process_single_face(self, image, face_result, face_index, base_timestamp):
        bbox = face_result.detected_face.bbox
        if self._is_face_too_small(bbox, image):
            return
        cropped_face = self._crop_face(image, bbox)
        if not self._is_quality_acceptable(cropped_face):
            return
        cropped_face = self._enhance_face_quality(cropped_face, bbox)
        image_bytes = self._encode_face_image(cropped_face)
        timestamp = f"{base_timestamp}_{face_index + 1}"
        filename = f"unrecognized_{timestamp}.jpg"
        self._save_face_image(image_bytes, filename)

    def upload_multiple_unrecognized_faces_async(self, image, unrecognized_faces):
        self._update_last_upload_time()

        def upload_faces():
            base_timestamp = datetime.now(tz=self.tz).strftime('%Y%m%d_%H%M%S')
            for i, face_result in enumerate(unrecognized_faces):
                try:
                    self._process_single_face(image, face_result, i, base_timestamp)
                except Exception as e:
                    print(f"[WARNING] Failed to process face {i + 1}: {e}")
                if i < len(unrecognized_faces) - 1:
                    time.sleep(self.config.quality.inter_upload_delay_sec)

        Thread(target=upload_faces, daemon=True).start()

    def fetch_images_from_unrecognized_faces_paginated(self, limit: int = 20, offset: int = 0) -> Dict[str, Any]:
        try:
            files = []
            for name in os.listdir(self.base_dir):
                if name.lower().endswith(('.jpg', '.jpeg', '.png')):
                    full = os.path.join(self.base_dir, name)
                    try:
                        stat = os.stat(full)
                        ctime = stat.st_mtime
                    except Exception:
                        ctime = 0
                    files.append((name, full, ctime))

            files.sort(key=lambda x: x[2], reverse=True)
            total_count = len(files)
            paged = files[offset:offset + limit]

            images = []
            for name, full, ctime in paged:
                created_at = datetime.fromtimestamp(ctime, tz=self.tz).isoformat()
                images.append({
                    'filename': name,
                    'path': full,
                    'created_at': created_at
                })

            return {
                'success': True,
                'images': images,
                'total_count': total_count
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'images': [],
                'total_count': 0
            }

    def has_recent_upload(self, seconds: int) -> bool:
        now = time.time()
        return (now - self._last_upload_time) < seconds

    def _update_last_upload_time(self):
        self._last_upload_time = time.time()

    def cleanup_old_images(self, max_images: int = 2000):
        try:
            if not os.path.exists(self.base_dir):
                return
            
            files = []
            for name in os.listdir(self.base_dir):
                if name.lower().endswith(('.jpg', '.jpeg', '.png')):
                    full_path = os.path.join(self.base_dir, name)
                    try:
                        stat = os.stat(full_path)
                        mtime = stat.st_mtime
                        files.append((full_path, mtime))
                    except Exception:
                        continue
            
            if len(files) <= max_images:
                return
            
            files.sort(key=lambda x: x[1])
            files_to_remove = files[:len(files) - max_images]
            
            for file_path, _ in files_to_remove:
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"[WARNING] Failed to remove old image {file_path}: {e}")
                    
        except Exception as e:
            print(f"[WARNING] Failed to cleanup old images: {e}")

_unknown_face_service = None

def get_unknown_face_service() -> UnknownFaceService:
    global _unknown_face_service
    if _unknown_face_service is None:
        _unknown_face_service = UnknownFaceService()
    return _unknown_face_service
