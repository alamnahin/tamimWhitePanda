# Video Feature Extraction Tool

A full-stack web application for analyzing video files and extracting visual and temporal features including shot cuts, motion analysis, text detection, and object recognition.

## Features

This tool implements four key video analysis features:

1. **Shot Cut Detection** - Identifies hard cuts in the video by analyzing frame-to-frame differences
2. **Motion Analysis** - Quantifies average motion using Optical Flow (Farneback method)
3. **Text Detection (OCR)** - Detects text presence and extracts common keywords using Tesseract
4. **Object vs Person Dominance** - Calculates ratio of people versus objects using YOLOv3

## Tech Stack

**Backend:**
- Python 3.11
- Flask (REST API)
- OpenCV, NumPy, pytesseract
- YOLOv3 for object detection

**Frontend:**
- HTML5, CSS3, JavaScript
- Drag & drop file upload
- Real-time progress tracking

## Local Development

### Prerequisites

- Python 3.7+
- Tesseract OCR

### Installing Dependencies

First, install the required Python packages:

```bash
pip install -r requirements.txt
```

For Tesseract OCR, you'll need to install it separately:

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
pip install -r requirements.txt
```

For Tesseract OCR, you'll need to install it separately:

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

### YOLO Setup

For object detection to work, download the YOLOv3 files:

```bash
wget https://pjreddie.com/media/files/yolov3.weights
wget https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg
wget https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names
```

### Run the Web Application

Start the Flask server:

```bash
python app.py
```

Open your browser and navigate to `http://localhost:8000`

### Command Line Usage

You can also use the standalone analyzer:

```bash
python video_analyzer.py path/to/your/video.mp4
```

## Deploying to Render (Free)

### Step 1: Create a GitHub Repository

1. Initialize git in your project folder:
```bash
git init
git add .
git commit -m "Initial commit"
```

2. Create a new repository on GitHub

3. Push your code:
```bash
git remote add origin https://github.com/yourusername/video-analyzer.git
git push -u origin main
```

### Step 2: Deploy on Render

1. Go to https://render.com and sign up/login
2. Click "New +" and select "Web Service"
3. Connect your GitHub repository
4. Render will auto-detect the settings from render.yaml
5. Click "Create Web Service"

The build script will automatically:
- Install all Python dependencies
- Install Tesseract OCR
- Download YOLO model files
- Start the web server

Your app will be live at: `https://your-app-name.onrender.com`

### Important Notes for Render

- Free tier may spin down after inactivity (cold starts take ~30s)
- File uploads have size limits on free tier
- Video processing is CPU-intensive and may timeout on very large files

## API Endpoints

### POST /api/analyze
Upload and analyze a video file

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: video file (max 500MB)

**Response:**
```json
{
  "video_path": "sample.mp4",
  "duration": 30.5,
  "total_frames": 915,
  "fps": 30.0,
  "shot_cuts": 12,
  "average_motion": 2.3456,
  "text_present_ratio": 0.15,
  "detected_keywords": ["hello", "world"],
  "person_vs_object_ratio": 0.65,
  "people_detected": 45,
  "objects_detected": 24
}
```

### GET /api/health
Health check endpoint

## How It Works

### Shot Cut Detection
Samples frames at regular intervals and compares consecutive frames using absolute difference. When the mean difference exceeds a threshold, it's counted as a shot cut.

### Motion Analysis
Uses OpenCV's Farneback optical flow algorithm to calculate motion vectors between consecutive frames and averages the magnitude.

### Text Detection
Frames are processed through Tesseract OCR. Calculates the ratio of frames containing text and extracts common keywords.

### Object Detection
YOLOv3 detects and classifies objects in sampled frames, tracking people versus other objects to calculate dominance ratios.

## Performance Notes

- Processing time depends on video length and resolution
- Frame sampling improves performance (configurable via sample_rate)
- YOLO detection is the most computationally intensive feature
- Typical processing: ~1-2 minutes for a 30-second video

## Troubleshooting

**"Could not open video file" error:**
- Verify the video file path is correct
- Ensure the video codec is supported by OpenCV
**Tesseract not found:**
- Make sure Tesseract is installed on your system
- On some systems, you may need to set the path: `pytesseract.pytesseract.tesseract_cmd = r'/path/to/tesseract'`

**YOLO files missing:**
- Download the files as described in the setup section
- The tool will continue without object detection if files are missing

## Output Files

The tool generates a JSON file named `<video_name>_analysis.json` containing all extracted features.
