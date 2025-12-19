# Quick Start Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure Camera Source
Edit `config.py`:
- For webcam: `CAMERA_SOURCE = 0`
- For video file: `CAMERA_SOURCE = "path/to/video.mp4"`

### Step 3: Run the System
```bash
python main.py
```

## 📋 What Happens Next?

1. **System Initializes**: Camera and YOLO model load
2. **Detection Starts**: Real-time violation detection begins
3. **Violations Detected**: 
   - Evidence saved automatically
   - Alerts displayed in console
   - Records stored in database
4. **Press 'q'**: To quit the application

## 📊 View Statistics

After running, check violation statistics:
```bash
python view_statistics.py
```

## 🎯 Testing with Video File

1. Place a video file in the project directory
2. Update `config.py`: `CAMERA_SOURCE = "your_video.mp4"`
3. Run: `python main.py`

## ⚙️ Key Configuration Options

In `config.py`, you can adjust:
- `CONFIDENCE_THRESHOLD`: Detection sensitivity (0.0-1.0)
- `PROCESS_EVERY_N_FRAMES`: Processing frequency (1 = every frame)
- `SAVE_VIDEO_ON_VIOLATION`: Enable/disable video recording
- `ALERT_ENABLED`: Enable/disable alerts

## 📁 Output Locations

- **Images**: `evidence/images/`
- **Videos**: `evidence/videos/`
- **Database**: `traffic_violations.db`

## 🔍 Troubleshooting

**Camera not working?**
- Check camera permissions
- Try different camera index (0, 1, 2...)
- Verify camera is not used by another application

**YOLO model not downloading?**
- Check internet connection
- Model downloads automatically on first run

**No detections?**
- Lower `CONFIDENCE_THRESHOLD` in config.py
- Ensure good lighting conditions
- Check camera angle and positioning

## 💡 Tips for Best Results

1. **Good Lighting**: Ensure adequate lighting for better detection
2. **Camera Position**: Mount camera at appropriate height and angle
3. **Frame Rate**: Adjust `PROCESS_EVERY_N_FRAMES` based on system performance
4. **Confidence**: Tune `CONFIDENCE_THRESHOLD` based on your environment

---

Ready to detect violations! 🚦

