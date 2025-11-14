"""
Face Registration Script

This script allows users to register new faces for the attendance system.
It captures multiple images of a person's face and stores them for training.
Uses OpenCV LBPH face recognizer (no dlib required).
"""

import cv2
import numpy as np
import pickle
from pathlib import Path


def create_directories():
    """Create necessary directories if they don't exist."""
    Path("data/registered_faces").mkdir(parents=True, exist_ok=True)
    Path("models").mkdir(parents=True, exist_ok=True)


def load_face_cascade():
    """Load the Haar cascade classifier for face detection."""
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)
    if face_cascade.empty():
        raise RuntimeError("Could not load face cascade classifier")
    return face_cascade


def capture_face_images(name, num_images=10):
    """
    Capture multiple images of a person's face.
    
    Args:
        name (str): Name of the person
        num_images (int): Number of images to capture (default: 10)
    
    Returns:
        bool: True if images were captured successfully
    """
    print(f"\nCapturing {num_images} images for {name}...")
    print("Press SPACE to capture an image, 'q' to quit early")
    
    # Create directory for this person
    person_dir = Path(f"data/registered_faces/{name}")
    person_dir.mkdir(parents=True, exist_ok=True)
    
    # Load face detector
    face_cascade = load_face_cascade()
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Error: Could not open camera")
    
    image_count = 0
    
    try:
        while image_count < num_images:
            ret, frame = cap.read()
            if not ret:
                print("Error: Could not read frame")
                break
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            # Display frame with face detection
            display_frame = frame.copy()
            cv2.putText(display_frame, f"Image {image_count + 1}/{num_images}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(display_frame, "Press SPACE to capture, 'q' to quit", 
                       (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Draw rectangle around detected face
            if len(faces) == 1:
                (x, y, w, h) = faces[0]
                cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(display_frame, "Face detected - Press SPACE", 
                           (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            elif len(faces) > 1:
                cv2.putText(display_frame, "Multiple faces! Only one person please", 
                           (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                cv2.putText(display_frame, "No face detected", 
                           (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow("Face Registration", display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("Registration cancelled by user")
                break
            elif key == ord(' '):
                if len(faces) == 0:
                    print("No face detected! Please try again.")
                elif len(faces) > 1:
                    print("Multiple faces detected! Please ensure only one person is in frame.")
                else:
                    # Extract and save face region (grayscale)
                    (x, y, w, h) = faces[0]
                    face_roi = gray[y:y+h, x:x+w]
                    
                    # Resize to standard size for training
                    face_roi = cv2.resize(face_roi, (200, 200))
                    
                    # Save image
                    image_path = person_dir / f"image_{image_count + 1}.jpg"
                    cv2.imwrite(str(image_path), face_roi)
                    
                    image_count += 1
                    print(f"Captured image {image_count}/{num_images}")
        
        if image_count > 0:
            print(f"\nSuccessfully captured {image_count} images for {name}")
            return True
        else:
            print("No images were captured.")
            return False
            
    finally:
        cap.release()
        cv2.destroyAllWindows()


def train_face_model():
    """
    Train the LBPH face recognizer with all registered faces.
    
    Returns:
        tuple: (recognizer, label_map) where label_map maps person_id to name
    """
    # Load face detector
    face_cascade = load_face_cascade()
    
    # Collect all face images and labels
    faces = []
    labels = []
    label_map = {}  # Maps person_id to name
    person_id = 0
    
    registered_faces_dir = Path("data/registered_faces")
    
    if not registered_faces_dir.exists():
        raise ValueError("No registered faces directory found")
    
    # Iterate through each person's directory
    for person_dir in registered_faces_dir.iterdir():
        if not person_dir.is_dir():
            continue
        
        name = person_dir.name
        label_map[person_id] = name
        
        # Load all images for this person
        for image_path in person_dir.glob("*.jpg"):
            img = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
            if img is not None:
                faces.append(img)
                labels.append(person_id)
        
        person_id += 1
    
    if len(faces) == 0:
        raise ValueError("No face images found for training")
    
    # Create and train the recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(labels))
    
    return recognizer, label_map


def save_model(recognizer, label_map):
    """Save the trained model and label mapping."""
    models_dir = Path("models")
    models_dir.mkdir(parents=True, exist_ok=True)
    
    # Save the recognizer
    recognizer_path = models_dir / "lbph_model.yml"
    recognizer.save(str(recognizer_path))
    
    # Save the label map
    label_map_path = models_dir / "label_map.pkl"
    with open(label_map_path, 'wb') as f:
        pickle.dump(label_map, f)
    
    print(f"Model saved to {recognizer_path}")
    print(f"Label map saved to {label_map_path}")


def main():
    """Main function to register a new face."""
    create_directories()
    
    print("=" * 50)
    print("Face Registration System (OpenCV LBPH)")
    print("=" * 50)
    
    name = input("\nEnter the person's name: ").strip()
    if not name:
        print("Error: Name cannot be empty")
        return
    
    # Check if person already exists
    person_dir = Path(f"data/registered_faces/{name}")
    if person_dir.exists() and any(person_dir.glob("*.jpg")):
        response = input(f"{name} already exists. Update? (y/n): ").strip().lower()
        if response != 'y':
            print("Registration cancelled.")
            return
    
    try:
        num_images = int(input("Number of images to capture (default 10): ").strip() or "10")
        if num_images < 1:
            num_images = 10
    except ValueError:
        num_images = 10
    
    try:
        success = capture_face_images(name, num_images)
        if success:
            # Retrain the model with all registered faces
            print("\nTraining face recognition model...")
            recognizer, label_map = train_face_model()
            save_model(recognizer, label_map)
            print(f"\n✓ Registration complete for {name}!")
            print(f"Total registered persons: {len(label_map)}")
        else:
            print("\n✗ Registration failed - no images captured")
    except Exception as e:
        print(f"\n✗ Error during registration: {e}")


if __name__ == "__main__":
    main()
