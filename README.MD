# Video Processing Application

A simple multithreaded Python application for real-time video processing from a webcam with filter support.

## Architecture

The application uses three threads:

1. **CameraThread** - Captures frames from webcam
2. **ProcessingThread** - Applies selected filter to frames  
3. **DisplayThread** - Shows processed frames and handles keyboard input

## Requirements

- Python 3.x
- OpenCV (`opencv-python`)
- NumPy

## Usage

Run `main.py`
