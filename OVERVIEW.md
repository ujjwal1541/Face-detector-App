# Face Detection Application - Technical Overview

## Application Structure

```
project/
├── app.py              # Main application with Tkinter UI
├── face_detector.py    # Face detection logic using OpenCV
├── requirements.txt    # Python dependencies
├── run.sh             # Linux/Mac run script
├── run.bat            # Windows run script
└── README.md          # User documentation
```

## Architecture

### Main Components

1. **FaceDetectionApp (app.py)**
   - Tkinter-based GUI application
   - Video capture and display
   - Control buttons (Start/Pause/Stop)
   - Face cards panel with scrolling
   - Status indicators

2. **FaceDetector (face_detector.py)**
   - OpenCV Haar Cascade face detection
   - Face bounding box drawing
   - Face extraction for cards

### UI Layout

```
┌─────────────────────────────────────────────────────────────┐
│                   Face Detection Application                │
├─────────────────────────────────────┬──────────────────────┤
│  [Start]  [Pause]  [Stop]          │  Captured Faces      │
├─────────────────────────────────────┤                      │
│                                     │  ┌────────────────┐  │
│                                     │  │  Face Image    │  │
│                                     │  │  HH:MM:SS      │  │
│         Live Video Feed             │  └────────────────┘  │
│     (with face bounding boxes)      │                      │
│                                     │  ┌────────────────┐  │
│                                     │  │  Face Image    │  │
│                                     │  │  HH:MM:SS      │  │
│                                     │  └────────────────┘  │
├─────────────────────────────────────┤                      │
│  Status: Running                    │       ...            │
│  Faces Detected: 2                  │  (scrollable)        │
└─────────────────────────────────────┴──────────────────────┘
```

## Features Implementation

### ✅ Core Requirements

- **Desktop UI**: Tkinter with modern dark theme
- **Start Button**: Initializes webcam and starts detection
- **Pause Button**: Pauses processing, keeps camera active
- **Stop Button**: Releases camera and stops capture
- **Live Video**: 800px width display with face bounding boxes
- **Face Detection**: OpenCV Haar Cascade (real-time)
- **Bounding Boxes**: Green rectangles with "Face" labels

### ✅ Good to Have Features

- **Face Cards Panel**: Scrollable right sidebar
- **Cropped Faces**: 150x150px face images
- **Timestamps**: HH:MM:SS format
- **2-Second Interval**: Captures one face every 2 seconds
- **10 Face Limit**: Automatically removes oldest when exceeded

### Additional Features

- **Threading**: Separate thread for video processing
- **Status Bar**: Real-time status and face count
- **Error Handling**: Graceful webcam failure handling
- **Responsive UI**: Non-blocking interface
- **Professional Styling**: Dark theme with color-coded buttons

## Technical Details

### Face Detection

- **Algorithm**: Haar Cascade Classifier
- **Model**: `haarcascade_frontalface_default.xml` (pre-trained)
- **Parameters**:
  - Scale Factor: 1.1
  - Min Neighbors: 5
  - Min Size: 30x30 pixels

### Performance

- **Frame Rate**: ~30 FPS (0.03s delay between frames)
- **Processing**: Real-time on modern hardware
- **Memory**: Lightweight, stores max 10 face images

### Threading Model

- **Main Thread**: UI updates and event handling
- **Video Thread**: Frame capture and face detection
- **Thread Safety**: Uses daemon thread for automatic cleanup

## Usage Flow

1. **Start**: User clicks Start → Webcam opens → Detection begins
2. **Detection**: Each frame is processed for faces → Boxes drawn
3. **Capture**: Every 2 seconds, first detected face is saved to panel
4. **Pause**: Processing pauses, video freezes, camera stays active
5. **Resume**: Processing continues from current state
6. **Stop**: Camera released, UI reset, ready to start again

## Dependencies

- **opencv-python**: Video capture and face detection
- **pillow**: Image processing and display
- **numpy**: Array operations
- **tkinter**: Built-in GUI framework (no install needed)

## Browser/Platform Support

- **Linux**: ✅ Full support
- **macOS**: ✅ Full support
- **Windows**: ✅ Full support
- **Python**: 3.7+ required

## Security & Privacy

- No data is sent to external servers
- No face images are saved to disk
- All processing happens locally
- Camera access released when app closes
