# Video Feature Extraction Tool

A Python tool for analyzing local video files and extracting visual and temporal features including shot cuts, motion analysis, text detection, and object recognition.

## Features

This tool implements four key video analysis features:

1. **Shot Cut Detection** - Identifies hard cuts in the video by analyzing frame-to-frame differences
2. **Motion Analysis** - Quantifies average motion using Optical Flow (Farneback method)
3. **Text Detection (OCR)** - Detects text presence and extracts common keywords using Tesseract
4. **Object vs Person Dominance** - Calculates ratio of people versus objects using YOLOv3

## Requirements

- Python 3.7+
- OpenCV
- NumPy
- pytesseract
- Tesseract OCR (system installation required)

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
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

### YOLO Setup (Optional but Recommended)

For object detection to work, download the YOLOv3 files:

```bash
wget https://pjreddie.com/media/files/yolov3.weights
wget https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg
wget https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names
```

Place these files in the same directory as the script. If YOLO files are not found, the tool will skip object detection and continue with other features.

## Usage

Run the analyzer on a video file:

```bash
python video_analyzer.py path/to/your/video.mp4
```

The tool will process the video and generate a JSON file with the analysis results.

### Example Output

```json
{
  "video_path": "sample_video.mp4",
  "duration": 30.5,
  "total_frames": 915,
  "fps": 30.0,
  "shot_cuts": 12,
  "average_motion": 2.3456,
  "text_present_ratio": 0.15,
  "detected_keywords": ["hello", "world", "news"],
  "person_vs_object_ratio": 0.65,
  "people_detected": 45,
  "objects_detected": 24
}
```

## How It Works

### Shot Cut Detection
The tool samples frames at regular intervals and compares consecutive frames using absolute difference. When the mean difference exceeds a threshold, it's counted as a shot cut.

### Motion Analysis
Using OpenCV's Farneback optical flow algorithm, the tool calculates motion vectors between consecutive frames and averages the magnitude to produce a motion score.

### Text Detection
Frames are sampled and processed through Tesseract OCR. The tool calculates the ratio of frames containing text and extracts the most common keywords found.

### Object Detection
YOLOv3 is used to detect and classify objects in sampled frames. The tool specifically tracks people versus other objects to calculate dominance ratios.

## Performance Notes

- Processing time depends on video length and resolution
- The tool uses frame sampling to improve performance (configurable via sample_rate parameter)
- For long videos, analysis may take several minutes
- YOLO detection is the most computationally intensive feature

## Customization

You can adjust the sampling rate by modifying the `sample_rate` parameter when creating a VideoAnalyzer instance:

```python
analyzer = VideoAnalyzer(video_path, sample_rate=60)  # Sample every 60 frames
```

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
