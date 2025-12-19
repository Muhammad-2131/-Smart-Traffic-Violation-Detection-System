# Smart Traffic Violation Detection System

An AI-powered real-world traffic violation detection system using YOLO and OpenCV that automatically detects:
- **No Helmet** violations (motorcycle riders)
- **No Seatbelt** violations (car, bus, truck drivers)
- **Lane Crossing** violations

## 🎯 Features

- **Real-time Detection**: Processes live camera feed or video files
- **YOLO Object Detection**: Uses state-of-the-art YOLOv8 for accurate object detection
- **Multiple Violation Types**: Detects helmets, seatbelts, and lane crossings
- **Evidence Capture**: Automatically saves images and videos of violations
- **Database Storage**: SQLite database for violation records
- **Alert System**: Real-time alerts with cooldown mechanism
- **Configurable**: Easy-to-modify configuration file

## 📋 System Pipeline

```
Camera Feed
   ↓
Frame Extraction (OpenCV)
   ↓
Object Detection (YOLO)
   ↓
Violation Logic (Rules)
   ↓
Evidence Capture
   ↓
Alert / Database Entry
```

## 🛠️ Technologies Used

- **OpenCV**: Camera feed handling and image processing
- **YOLO (Ultralytics)**: Object detection (vehicles, persons)
- **SQLAlchemy**: Database ORM for violation storage
- **NumPy**: Numerical operations
- **Python 3.8+**: Core programming language

## 📦 Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **YOLO Model**: The system will automatically download YOLOv8n model on first run if not present.

## 🚀 Usage

### Basic Usage

Run the main application:
```bash
python main.py
```

### Configuration

Edit `config.py` to customize:
- Camera source (webcam index or video file path)
- Detection confidence thresholds
- Evidence storage locations
- Alert settings
- Database configuration

### Using Video File

In `config.py`, set:
```python
CAMERA_SOURCE = "path/to/your/video.mp4"
```

### Using Webcam

In `config.py`, set:
```python
CAMERA_SOURCE = 0  # 0 for default webcam, 1 for second camera, etc.
```

## 📁 Project Structure

```
smart-traffic-violation/
├── main.py                 # Main application orchestrator
├── config.py              # Configuration settings
├── camera_handler.py      # Camera feed management
├── yolo_detector.py       # YOLO object detection
├── violation_detector.py  # Violation detection logic
├── evidence_capture.py    # Evidence saving (images/videos)
├── alert_system.py        # Alert notifications
├── database.py            # Database operations
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── evidence/             # Generated evidence folder
│   ├── images/          # Violation images
│   └── videos/          # Violation videos
└── traffic_violations.db # SQLite database
```

## 🎮 Controls

- **Press 'q'**: Quit the application
- **Close window**: Quit the application

## 📊 Database

Violations are stored in SQLite database with:
- Violation type
- Timestamp
- Confidence score
- Vehicle type
- Evidence paths (image/video)
- Additional metadata

### View Database Statistics

Use the database manager to query violations:
```python
from database import DatabaseManager

db = DatabaseManager()
stats = db.get_statistics()
print(stats)
```

## 🔧 Customization

### Adding New Violation Types

1. Add detection logic in `violation_detector.py`
2. Update database schema if needed
3. Add alert handling in `alert_system.py`

### Improving Detection Accuracy

1. **For Helmet Detection**: Train/fine-tune a custom YOLO model specifically for helmets
2. **For Seatbelt Detection**: Use a dedicated seatbelt detection model
3. **For Lane Detection**: Implement more sophisticated lane detection algorithms (e.g., using deep learning)

### Real-World Deployment

For production use:
- Use high-quality cameras with proper positioning
- Implement license plate recognition
- Add GPS coordinates for location tracking
- Integrate with traffic management systems
- Add user authentication and access control
- Implement cloud storage for evidence
- Add web dashboard for monitoring

## ⚠️ Limitations

Current implementation uses simplified heuristics:
- **Helmet Detection**: Currently uses person-on-motorcycle detection. For production, use a dedicated helmet detection model.
- **Seatbelt Detection**: Currently uses person-in-vehicle detection. For production, use a dedicated seatbelt detection model.
- **Lane Detection**: Uses basic Hough Transform. For production, use more advanced lane detection methods.

## 🎯 Real-World Impact

This system can be used by:
- **Smart Cities**: Automated traffic monitoring
- **Traffic Police**: Evidence collection and fine automation
- **Highway Authorities**: Lane violation monitoring
- **Safety Organizations**: Accident prevention and analysis

## 📝 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Feel free to improve the system by:
- Adding more violation types
- Improving detection accuracy
- Adding new features
- Optimizing performance

## 📧 Support

For issues or questions, please refer to the code comments or create an issue in the repository.

---

**Note**: This is a demonstration system. For production deployment, additional features like license plate recognition, GPS tracking, and integration with traffic management systems should be added.

