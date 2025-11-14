# Smart Attendance System

A Python-based face recognition attendance system that uses your laptop camera to recognize faces and log attendance to an Excel file.

## Features

- **Face Registration**: Register new faces with multiple image captures
- **Real-time Recognition**: Recognize registered faces using laptop camera
- **Excel Logging**: Automatically log attendance with name, date, and time
- **Duplicate Prevention**: Prevents duplicate entries within 5 minutes
- **Analytics**: Generate comprehensive attendance reports with statistics and visualizations

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

2. Create necessary directories (they will be auto-created, but you can create them manually):
```
smart_attendance/
├── data/
│   └── registered_faces/
└── models/
```

## Usage

### 1. Register Faces

First, register people's faces:
```bash
python register_faces.py
```

Follow the prompts to:
- Enter a person's name
- Capture multiple images (press SPACE to capture, 'q' to quit)
- Images and encodings will be saved automatically

### 2. Run Attendance System

Start the camera-based attendance system:
```bash
python camera_capture.py
```

- The camera will open and recognize registered faces
- Attendance is automatically logged to `data/attendance.xlsx`
- Press 'q' to quit

### 3. Generate Analytics

Generate attendance reports and statistics:
```bash
python analytics.py
```

This creates:
- `data/analytics_report.xlsx` with multiple sheets:
  - Summary Statistics (per person)
  - Daily Attendance
  - Raw Attendance Data
- Visualization plots saved as PNG files

## Project Structure

```
smart_attendance/
├── register_faces.py      # Face registration script
├── camera_capture.py       # Main attendance capture script
├── excel_utils.py          # Excel file utilities
├── analytics.py            # Analytics and reporting
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── data/
│   ├── registered_faces/   # Stored face images
│   ├── attendance.xlsx     # Attendance log (auto-created)
│   └── analytics_report.xlsx  # Analytics report (auto-created)
└── models/
    ├── lbph_model.yml       # Trained LBPH face recognizer (auto-created)
    └── label_map.pkl        # Person ID to name mapping (auto-created)
```

## Requirements

- Python 3.7+
- Webcam/camera access
- See `requirements.txt` for package dependencies

## Notes

- The system prevents duplicate entries within 5 minutes for the same person
- Face recognition uses **OpenCV LBPH (Local Binary Patterns Histograms)** face recognizer
- No dlib or CMake required - works out of the box on Windows!
- All Excel operations use `pandas` and `openpyxl`
- Analytics include attendance rates, check-in times, and daily statistics
- Model files are saved as `models/lbph_model.yml` and `models/label_map.pkl`

