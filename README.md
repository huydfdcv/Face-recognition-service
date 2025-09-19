# Face Recognition API Server

A modern, modular face recognition system built with Python, OpenCV, and Flask. This API provides comprehensive endpoints for employee registration, face recognition, employee management, and bulk operations using state-of-the-art deep learning models.

## Features

- **Face Detection**: YuNet model for accurate face detection
- **Face Recognition**: SFace model for robust face recognition
- **Employee Management**: Complete CRUD operations for employees
- **Face Data Management**: Add, remove, and manage face samples for employees
- **Bulk Operations**: Import/export employees via CSV files
- **Multiple Input Formats**: Support for multipart file uploads
- **Modular Architecture**: Clean, maintainable code structure with separate route blueprints
- **REST API**: Easy-to-use HTTP endpoints with comprehensive error handling
- **Real-time Processing**: Fast face recognition with optimized models
- **Image Serving**: Serve employee images and thumbnails

## Installation

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd face_recognition
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Verify Installation
```bash
python -c "from app.api import start_api_server; print('✓ Installation successful!')"
```

## Quick Start

### Starting the API Server
```bash
python main.py
```

The server will prompt you for:
- **Host IP** (default: 0.0.0.0)
- **Port** (default: 5000)

Example:
```
=== Face Recognition API Server ===
Enter host IP (default: 0.0.0.0): 
Enter port (default: 5000): 

[INFO] Starting API server on http://0.0.0.0:5000
[INFO] Available endpoints:
  📋 Employee Management:
    - GET    /api/employees - List all employees
    - GET    /api/employees/<id> - Get specific employee
    - PUT    /api/employees/<id> - Update employee
    - PATCH  /api/employees/<id> - Partial update employee
    - DELETE /api/employees/<id> - Delete employee
  👤 Employee Registration:
    - POST   /api/register - Register employee (multipart)
  🎭 Face Data Management:
    - GET    /api/face-data/<id> - Get face data info
    - POST   /api/face-data/<id>/add - Add face samples (multipart)
    - DELETE /api/face-data/<id>/remove - Remove specific face samples
    - DELETE /api/face-data/<id>/clear - Clear all face data
  🔍 Face Recognition:
    - POST   /api/recognize - Recognize face (multipart)
  📦 Bulk Operations:
    - POST   /api/employees/bulk/import - Import employees (CSV)
    - GET    /api/employees/bulk/export - Export employees (JSON)
    - GET    /api/employees/bulk/export/download - Download CSV
  🖼️ Image Serving:
    - GET    /api/images/employee/<id> - Get employee image
    - GET    /api/images/thumbnail/<id> - Get employee thumbnail
  ❤️ Health Check:
    - GET    /api/health - API health status

[INFO] Total: 20 endpoints available
[INFO] Press Ctrl+C to stop the server
```

### Employee Management

#### List All Employees
```http
GET /api/employees
```
**Response:**
```json
{
  "status": "success",
  "count": 2,
  "employees": [
    {
      "id": "001",
      "name": "John Doe",
      "department": "Engineering"
    }
  ]
}
```

#### Get Specific Employee
```http
GET /api/employees/{employee_id}
```

#### Update Employee Information
```http
PUT /api/employees/{employee_id}
Content-Type: application/json

{
  "name": "John Smith",
  "department": "Engineering Lead"
}
```

#### Partial Update Employee
```http
PATCH /api/employees/{employee_id}
Content-Type: application/json

{
  "department": "New Department"
}
```

#### Delete Employee
```http
DELETE /api/employees/{employee_id}
```

### Employee Registration

#### Register with File Upload
```http
POST /api/register
Content-Type: multipart/form-data

employeeId: "001"
name: "John Doe"
department: "Engineering"
faceImages: [file1.jpg, file2.jpg, ...]
```

### Face Data Management

#### Get Face Data Information
```http
GET /api/face-data/{employee_id}
```
**Response:**
```json
{
  "status": "success",
  "employeeId": "001",
  "employeeName": "John Doe",
  "faceDataCount": 3,
  "message": "Employee John Doe has 3 face samples"
}
```

#### Add Additional Face Samples (File Upload)
```http
POST /api/face-data/{employee_id}/add
Content-Type: multipart/form-data

faceImages: [file1.jpg, file2.jpg, ...]
```

#### Remove Specific Face Samples
```http
DELETE /api/face-data/{employee_id}/remove
Content-Type: application/json

{
  "sampleIndices": [0, 2]  // Remove 1st and 3rd samples
}
```

#### Remove All Face Samples
```http
DELETE /api/face-data/{employee_id}/remove
Content-Type: application/json

{
  "removeAll": true
}
```

#### Clear All Face Data (Alias)
```http
DELETE /api/face-data/{employee_id}/clear
```

### Face Recognition

#### Recognize with File Upload
```http
POST /api/recognize
Content-Type: multipart/form-data

image: face_image.jpg
```

**Response:**
```json
{
  "status": "success",
  "recognized": true,
  "employee": {
    "id": "001",
    "name": "John Doe",
    "department": "Engineering"
  },
  "confidence": 0.95
}
```

### Bulk Operations

#### Import Employees from CSV
```http
POST /api/employees/bulk/import
Content-Type: multipart/form-data

file: employees.csv
```

**CSV Format:**
```csv
employee_id,name,department
001,John Doe,Engineering
002,Jane Smith,Marketing
003,Bob Johnson,Sales
```

**Response:**
```json
{
  "status": "success",
  "message": "Import completed. 3 employees imported, 0 skipped",
  "imported": 3,
  "skipped": 0,
  "errors": []
}
```

#### Export Employees to CSV (JSON Response)
```http
GET /api/employees/bulk/export
```

**Response:**
```json
{
  "status": "success",
  "message": "Exported 3 employees",
  "csv_content": "employee_id,name,department\n001,John Doe,Engineering\n...",
  "employee_count": 3
}
```

#### Download Employees CSV File
```http
GET /api/employees/bulk/export/download
```
*Downloads a CSV file directly*

### Image Serving

#### Get Employee Image
```http
GET /api/images/employee/{employee_id}
```

#### Get Employee Thumbnail
```http
GET /api/images/thumbnail/{employee_id}
```

### Health Check

#### API Health Status
```http
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "Face Recognition API is running",
  "timestamp": "2023-12-07T10:30:00Z"
}
```

## Configuration

The system uses automatic configuration with sensible defaults. Key configuration files:

- **`app/config/config.py`**: System configuration
- **`app/config/constants.py`**: Application constants

Models are stored in `app/models/` directory.

## Testing

### Comprehensive API Testing
Run the full test suite to validate all endpoints:

```bash
# Install test dependencies (if using PIL for image generation)
pip install Pillow

# Run comprehensive tests
python test_api_comprehensive.py

# Run with verbose output
python test_api_comprehensive.py --verbose

# Test against different host/port
python test_api_comprehensive.py --host localhost --port 8080
```

The test script validates:
- ✅ Employee CRUD operations
- ✅ Employee registration (multipart)
- ✅ Face data management (add, remove, list)
- ✅ Face recognition endpoints
- ✅ Bulk import/export operations
- ✅ Error handling and edge cases
- ✅ Performance metrics

### Basic API Tests
```bash
# Test health endpoint
curl http://localhost:5000/api/health

# List employees
curl http://localhost:5000/api/employees

# Get specific employee
curl http://localhost:5000/api/employees/001
```

### Manual Testing Examples

#### Python Testing
```python
import requests

# Health check
response = requests.get('http://localhost:5000/api/health')
print(response.json())

# Register employee with file
files = {'faceImages': open('face_image.jpg', 'rb')}
data = {
    'employeeId': '001',
    'name': 'John Doe',
    'department': 'Engineering'
}
response = requests.post('http://localhost:5000/api/register', files=files, data=data)
print(response.json())

# Recognize face
files = {'image': open('test_face.jpg', 'rb')}
response = requests.post('http://localhost:5000/api/recognize', files=files)
print(response.json())
```

#### cURL Examples
```bash
# Register employee with curl
curl -X POST http://localhost:5000/api/register \
  -F "employeeId=001" \
  -F "name=John Doe" \
  -F "department=Engineering" \
  -F "faceImages=@face1.jpg" \
  -F "faceImages=@face2.jpg"

# Update employee
curl -X PUT http://localhost:5000/api/employees/001 \
  -H "Content-Type: application/json" \
  -d '{"name": "John Smith", "department": "Senior Engineering"}'

# Add face samples
curl -X POST http://localhost:5000/api/face-data/001/add \
  -F "faceImages=@new_face.jpg"

# Export employees
curl -o employees.csv http://localhost:5000/api/employees/bulk/export/download

# Import employees
curl -X POST http://localhost:5000/api/employees/bulk/import \
  -F "file=@employees.csv"
```

## Deployment

### Development
```bash
python main.py
```

### Production
For production deployment, consider using:

#### With Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app.api.app:create_app()
```

#### With Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "main.py"]
```

## Performance

- **Face Detection**: ~50ms per image
- **Face Recognition**: ~30ms per face
- **Concurrent Requests**: Supports multiple simultaneous requests
- **Memory Usage**: ~500MB base + ~50MB per concurrent request

## Security Considerations

- **Input Validation**: All inputs are validated and sanitized
- **File Upload**: Restricted file types and size limits
- **Error Handling**: No sensitive information in error messages
- **Temporary Files**: Automatically cleaned up after processing

### Adding New Endpoints

The modular structure makes it easy to add new functionality:

1. Create a new route file in `app/api/routes/`
2. Define your Blueprint with endpoints
3. Export the blueprint in `routes/__init__.py`
4. Register it in `app.py`

See `API_STRUCTURE.md` for detailed examples.

## Troubleshooting

### Common Issues

**Import Errors**
```bash
# Ensure you're in the project directory
cd face_recognition
python main.py
```

**Port Already in Use**
```bash
# Use a different port
python main.py
# Enter different port when prompted
```

**Model Download Issues**
- Check internet connection
- Ensure write permissions in `app/models/` directory

## 📈 Roadmap

- [ ] WebSocket support for real-time recognition
- [ ] Kubernetes deployment configs

---

## Credits
opencv model zoo for providing face recognition and recognizing models

## Third-Party Models

This project uses the following pre-trained models:

- **YuNet**: Face detection model (MIT License)
- **SFace**: Face recognition model (Apache 2.0 License)
- **eDifFIQA(T)**: Face image quality assessment (Attribution 4.0 International)

All 3 models are from the [OpenCV Zoo](https://github.com/opencv/opencv_zoo) project.

See `LICENSES.txt` for full license details.