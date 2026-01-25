
# -----------------------------------------------------------------------------
# FireBreak AI: Vision Sensitivity Tuning Bench
# -----------------------------------------------------------------------------
# Description:
#   This utility provides a real-time calibration environment for the 
#   fine-tuned YOLOv8 fire detection model. It allows developers to 
#   interactively adjust the confidence threshold (Sensitivity) to find 
#   the optimal balance between detection speed and false-positive rejection.
#
# Calibration Logic:
#   - OpenCV Trackbars: Maps a physical UI slider (0-100) to the model's 
#     Confidence Threshold (0.0 - 1.0).
#   - Forced Tensor Resizing: Implements 'imgsz=640' to ensure the input 
#     dimensions match the training architecture, maintaining aspect ratio 
#     integrity for fire-shape recognition.
#
# Usage:
#   1. Run the script and observe the 'Tuning Bench' window.
#   2. Adjust the slider until noise (false detections) disappears while 
#      valid fire signatures remain highlighted in ORANGE.
#   3. Note the 'Conf Threshold' percentage and update 'self.fire_conf' 
#      in 'detection.py'.
#
# Dependencies:
#   - ultralytics (YOLOv8 Inference)
#   - opencv-python (cv2)
# -----------------------------------------------------------------------------


import cv2
from ultralytics import YOLO
import sys

# --- SETTINGS ---
MODEL_PATH = 'best.pt' 
INPUT_SIZE = 640  # Force square input (Standard for YOLOv8)

def nothing(x):
    pass

# Load the model
print(f"--- LOADING {MODEL_PATH} ---")
try:
    model = YOLO(MODEL_PATH)
    print(f"--- CLASSES: {model.names} ---")
except Exception as e:
    print(f"Error: {e}")
    sys.exit()

# Start Camera
cap = cv2.VideoCapture(0)

# Create a Window with a Slider
cv2.namedWindow("Tuning Bench")
cv2.createTrackbar("Sensitivity", "Tuning Bench", 25, 100, nothing) # Start at 25%

print("--- TUNING MODE STARTED ---")
print("1. ADJUST the slider to filter out noise.")
print("2. PRESS 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret: break

    # 1. READ SLIDER VALUE
    # This gets the value (0-100) and converts to float (0.0 - 1.0)
    conf_val = cv2.getTrackbarPos("Sensitivity", "Tuning Bench") / 100.0
    
    # 2. RUN MODEL (With Forced Square Resize)
    # imgsz=640 helps the model see shapes correctly
    results = model(frame, verbose=False, conf=conf_val, imgsz=INPUT_SIZE)
    
    for r in results:
        boxes = r.boxes
        for box in boxes:
            # Get data
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])
            label = model.names[int(box.cls[0])]
            
            # DRAW BOX
            # We color it ORANGE to show it's the custom model
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 165, 255), 3)
            
            label_text = f"{label} {int(conf*100)}%"
            cv2.putText(frame, label_text, (x1, y1 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)

    # Show the current sensitivity on screen
    cv2.putText(frame, f"Conf Threshold: {int(conf_val*100)}%", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Tuning Bench", frame)
    if cv2.waitKey(1) == ord('q'): break

cap.release()
cv2.destroyAllWindows()