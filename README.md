# Face Detection Desktop Application

A Python desktop application that captures video from a webcam, performs real-time face detection, and displays results with an intuitive UI.

## Features

- **Real-time Face Detection**: Uses OpenCV Haar Cascade classifier for fast and accurate face detection
- **Interactive Controls**:
  - **Start**: Begin webcam capture and face detection
  - **Pause**: Pause frame processing while keeping camera active
  - **Stop**: Stop capture and release camera
- **Live Video Display**: Shows webcam feed with bounding boxes around detected faces
- **Face Cards Panel**:
  - Displays cropped face images with timestamps
  - Captures one face every 2 seconds
  - Shows last 10 detected faces
- **Real-time Status**: Shows current status and face count

## Requirements

- Python 3.7+
- Webcam

## Installation

1. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start (Easiest)

**Linux/Mac:**
```bash
./run.sh
```

**Windows:**
```bash
run.bat
```

These scripts will automatically create a virtual environment and install dependencies if needed.

### Manual Run

Run the application directly:
```bash
python app.py
```

Or if using virtual environment:
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
python app.py
```

### Controls

1. Click **Start** to begin webcam capture
2. Click **Pause** to pause face detection (camera remains active)
3. Click **Stop** to stop capture and release camera

### Features

- Face detection runs in real-time on video frames
- Green bounding boxes appear around detected faces
- Detected faces are captured every 2 seconds and displayed in the right panel
- Maximum of 10 face cards are shown (oldest removed automatically)

## Technical Details

### Architecture

- `app.py`: Main application with Tkinter UI
- `face_detector.py`: Face detection logic using OpenCV

### Face Detection

Uses OpenCV's Haar Cascade classifier (`haarcascade_frontalface_default.xml`) for face detection:
- Fast and efficient for real-time processing
- Works well in various lighting conditions
- Detects frontal faces reliably

### Threading

Video processing runs in a separate thread to keep the UI responsive while processing frames.

## Troubleshooting

**Webcam not detected:**
- Ensure your webcam is connected and not in use by another application
- Check webcam permissions in your system settings

**Poor detection:**
- Ensure good lighting conditions
- Face the camera directly
- Adjust distance from camera

## License

MIT License
