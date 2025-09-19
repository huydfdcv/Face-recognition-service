import os

def delete_file(file_path: str) -> None:
    try:
        os.remove(file_path)
    except Exception:
        pass

def get_unknown_faces_dir():
    from ..components import get_unknown_face_service
    service = get_unknown_face_service()
    if hasattr(service, 'base_dir') and service.base_dir:
        return service.base_dir
    return os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'unknown_faces')

def join_paths_unknown_faces(filename: str) -> str:
    return os.path.join(get_unknown_faces_dir(), filename)

def file_exists(file_path: str) -> bool:
    return os.path.exists(file_path) and os.path.isfile(file_path)

def validate_unknown_face_files(image_paths: list) -> tuple:
    unknown_faces_dir = get_unknown_faces_dir()
    missing_files = []
    valid_paths = []
    
    for image_path in image_paths:
        if not isinstance(image_path, str):
            missing_files.append(f"Invalid path type: {image_path}")
            continue
            
        filename = os.path.basename(image_path)
        full_path = os.path.join(unknown_faces_dir, filename)
        
        if file_exists(full_path):
            valid_paths.append(filename)
        else:
            missing_files.append(filename)
    
    return valid_paths, missing_files

def delete_unknown_face_files(filenames: list) -> tuple:
    unknown_faces_dir = get_unknown_faces_dir()
    deleted_count = 0
    failed_deletions = []
    
    for filename in filenames:
        full_path = os.path.join(unknown_faces_dir, filename)
        
        try:
            if file_exists(full_path):
                delete_file(full_path)
                deleted_count += 1
            else:
                failed_deletions.append(f"File not found: {filename}")
        except Exception as e:
            failed_deletions.append(f"Failed to delete {filename}: {str(e)}")
    
    return deleted_count, failed_deletions
    
# print(join_paths_unknown_faces("example.jpg"))