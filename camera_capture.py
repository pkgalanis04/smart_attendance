"""
Camera Capture and Face Recognition Script

This script loads registered faces, opens the camera, recognizes faces
in real-time, and logs attendance to an Excel file.
Uses OpenCV LBPH face recognizer (no dlib required).
"""

import cv2
import numpy as np
import pickle
from pathlib import Path
from datetime import datetime
import excel_utils


def load_face_cascade():
    """Load the Haar cascade classifier for face detection."""
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)
    if face_cascade.empty():
        raise RuntimeError("Could not load face cascade classifier")
    return face_cascade


def load_face_model():
    """
    Load the trained LBPH face recognizer and label map.
    
    Returns:
        tuple: (recognizer, label_map) where label_map maps person_id to name
    """
    recognizer_path = Path("models/lbph_model.yml")
    label_map_path = Path("models/label_map.pkl")
    
    if not recognizer_path.exists():
        raise FileNotFoundError(
            "No face model found. Please run register_faces.py first."
        )
    
    if not label_map_path.exists():
        raise FileNotFoundError(
            "No label map found. Please run register_faces.py first."
        )
    
    try:
        # Load recognizer
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(str(recognizer_path))
        
        # Load label map
        with open(label_map_path, 'rb') as f:
            label_map = pickle.load(f)
        
        if not label_map:
            raise ValueError("Label map is empty")
        
        print(f"Loaded model with {len(label_map)} registered person(s)")
        return recognizer, label_map
    except Exception as e:
        raise IOError(f"Error loading face model: {e}")


def recognize_face(frame, recognizer, label_map, face_cascade, confidence_threshold=80):
    """
    Recognize faces in a frame.
    
    Args:
        frame: OpenCV frame (BGR format)
        recognizer: Trained LBPH face recognizer
        label_map: Dictionary mapping person_id to name
        face_cascade: Face detection cascade classifier
        confidence_threshold: Confidence threshold (lower = more strict)
    
    Returns:
        list: List of (name, location) tuples for recognized faces
    """
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Detect faces
    faces = face_cascade.detectMultiScale(
        gray, 
        scaleFactor=1.1, 
        minNeighbors=5, 
        minSize=(30, 30)
    )
    
    recognized_faces = []
    
    for (x, y, w, h) in faces:
        # Extract face region
        face_roi = gray[y:y+h, x:x+w]
        face_roi = cv2.resize(face_roi, (200, 200))
        
        # Predict face
        person_id, confidence = recognizer.predict(face_roi)
        
        # Lower confidence value means better match in LBPH
        if confidence < confidence_threshold and person_id in label_map:
            name = label_map[person_id]
            recognized_faces.append((name, (y, x+w, y+h, x)))
        else:
            recognized_faces.append(("Unknown", (y, x+w, y+h, x)))
    
    return recognized_faces


def draw_face_boxes(frame, recognized_faces):
    """
    Draw bounding boxes and labels on recognized faces.
    
    Args:
        frame: OpenCV frame
        recognized_faces: List of (name, location) tuples
    """
    for name, (top, right, bottom, left) in recognized_faces:
        # Draw rectangle
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Draw label
        label = name if name != "Unknown" else "Unknown"
        cv2.rectangle(
            frame, 
            (left, bottom - 35), 
            (right, bottom), 
            color, 
            cv2.FILLED
        )
        cv2.putText(
            frame, 
            label, 
            (left + 6, bottom - 6), 
            cv2.FONT_HERSHEY_DUPLEX, 
            0.6, 
            (255, 255, 255), 
            1
        )


def log_attendance(name):
    """
    Log attendance for a recognized person.
    
    Args:
        name (str): Name of the recognized person
    
    Returns:
        bool: True if logged successfully, False if duplicate
    """
    # Check for duplicates
    if excel_utils.check_duplicate_entry(name, time_window_minutes=5):
        print(f"Duplicate entry prevented for {name} (within 5 minutes)")
        return False
    
    # Add entry
    try:
        excel_utils.add_attendance_entry(name)
        print(f"✓ Attendance logged for {name} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        return True
    except Exception as e:
        print(f"Error logging attendance: {e}")
        return False


def main():
    """Main function to run face recognition and attendance logging."""
    print("=" * 50)
    print("Smart Attendance System - Camera Capture (OpenCV LBPH)")
    print("=" * 50)
    
    try:
        # Load face model
        recognizer, label_map = load_face_model()
        face_cascade = load_face_cascade()
        
        # Ensure attendance file exists
        excel_utils.ensure_attendance_file()
        
        # Initialize camera
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Error: Could not open camera")
        
        print("\nCamera started. Press 'q' to quit.")
        print("Faces will be automatically recognized and logged.")
        
        last_logged = {}  # Track last logged time per person
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Recognize faces
                recognized_faces = recognize_face(frame, recognizer, label_map, face_cascade)
                
                # Draw boxes
                draw_face_boxes(frame, recognized_faces)
                
                # Log attendance for recognized faces
                current_time = datetime.now()
                for name, _ in recognized_faces:
                    if name != "Unknown":
                        # Only log if enough time has passed since last log for this person
                        if name not in last_logged:
                            if log_attendance(name):
                                last_logged[name] = current_time
                        else:
                            time_diff = (current_time - last_logged[name]).total_seconds() / 60
                            if time_diff >= 5:  # 5 minutes
                                if log_attendance(name):
                                    last_logged[name] = current_time
                
                # Display frame
                cv2.imshow("Smart Attendance System", frame)
                
                # Exit on 'q' key
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            print("\nCamera closed. Goodbye!")
    
    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}")
        print("Please run register_faces.py first to register faces.")
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()
