#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

# Install system dependencies for OpenCV and Tesseract
apt-get update -qq
apt-get install -y tesseract-ocr libtesseract-dev

# Download YOLO files if not present
if [ ! -f "yolov3.weights" ]; then
    echo "Downloading YOLO weights..."
    wget -q https://pjreddie.com/media/files/yolov3.weights
fi

if [ ! -f "yolov3.cfg" ]; then
    echo "Downloading YOLO config..."
    wget -q https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3.cfg
fi

if [ ! -f "coco.names" ]; then
    echo "Downloading COCO names..."
    wget -q https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names
fi
