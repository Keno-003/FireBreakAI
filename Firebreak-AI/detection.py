# -----------------------------------------------------------------------------
# FireDetector: Dual-Brain Computer Vision System
# -----------------------------------------------------------------------------
# Description:
#   This module implements the "Vision" component of the FireBreak AI system.
#   It utilizes a unique "Dual-Brain" architecture to maximize reliability:
#
#   1. Brain 1 (The Specialist): A custom-trained YOLOv8 model ('best.pt')
#      specifically fine-tuned to detect fire/smoke signatures with high sensitivity.
#
#   2. Brain 2 (The Generalist): A standard YOLOv8 model ('yolov8n.pt') that
#      identifies common context objects (people, phones, laptops). This provides
#      environmental context and helps distinguish safe scenarios from threats.
#
# False Positive Mitigation:
#   - Temporal Stability Filter: Requires 'streak_req' (3) consecutive frames of
#     positive detection before confirming a fire event. This filters out
#     glitches, camera noise, or momentary flashes.
#
# Configuration:
#   - Fire Confidence Threshold: 20% (Optimized for early detection)
#   - Stability Streak: 3 Frames
#
# Dependencies:
#   - ultralytics (YOLO), opencv-python (cv2)
# -----------------------------------------------------------------------------


# --- FIRE DETECTION SYSTEM ---
import cv2
from ultralytics import YOLO
import sys

class FireDetector:
    def __init__(self):
        print("--- INITIALIZING DUAL-BRAIN SYSTEM ---")
        
        # BRAIN 1: The Specialist (Your tuned fire model)
        try:
            print("1. Loading Fire Specialist (best.pt)...")
            self.fire_brain = YOLO('best.pt')
            self.fire_conf = 0.20  # Your tuned 20%
            self.fire_size = 640   # Your tuned size
        except Exception as e:
            print(f"Error loading best.pt: {e}")
            sys.exit()

        # BRAIN 2: The Generalist (Standard YOLO)
        try:
            print("2. Loading General Intelligence (yolov8n.pt)...")
            self.gen_brain = YOLO('yolov8n.pt')
            self.gen_targets = ['person', 'bottle', 'cell phone', 'cup', 'laptop']
        except Exception as e:
            print(f"Error loading yolov8n.pt: {e}")
            sys.exit()

        # Stability Filter for Fire
        self.fire_streak = 0
        self.streak_req = 3
        print("--- DUAL SYSTEM ONLINE ---")

    def analyze_frame(self, frame):
        # ---------------------------------------------------------
        # PASS 1: GENERAL OBJECTS (Green Boxes)
        # ---------------------------------------------------------
        # We run this first so Fire boxes draw ON TOP of Green boxes
        gen_results = self.gen_brain(frame, verbose=False, conf=0.45)
        
        for r in gen_results:
            boxes = r.boxes
            for box in boxes:
                label = self.gen_brain.names[int(box.cls[0])]
                
                # Only draw specific safe objects
                if label in self.gen_targets:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
                    # GREEN BOX
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    # Label
                    cv2.putText(frame, label.upper(), (x1, y1 - 10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # ---------------------------------------------------------
        # PASS 2: FIRE DETECTION (Red Boxes)
        # ---------------------------------------------------------
        # Using your specific tuning (conf=0.20, imgsz=640)
        fire_results = self.fire_brain(frame, verbose=False, conf=self.fire_conf, imgsz=self.fire_size)
        
        fire_detected_now = False
        fire_box = None
        
        for r in fire_results:
            if len(r.boxes) > 0:
                fire_detected_now = True
                # Get the highest confidence detection
                fire_box = r.boxes[0]
                break

        # Stability Filter
        is_confirmed_fire = False
        
        if fire_detected_now:
            self.fire_streak += 1
        else:
            self.fire_streak = 0
            
        # Trigger Alarm if streak met
        if self.fire_streak >= self.streak_req:
            is_confirmed_fire = True
            
            if fire_box is not None:
                x1, y1, x2, y2 = map(int, fire_box.xyxy[0])
                conf = float(fire_box.conf[0])
                
                # RED BOX (Thicker)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                
                # ALERT LABEL
                text = f"!!! FIRE DETECTED ({int(conf*100)}%) !!!"
                
                # Red background for text for visibility
                (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
                cv2.rectangle(frame, (x1, y1 - 30), (x1 + w, y1), (0, 0, 255), -1)
                
                cv2.putText(frame, text, (x1, y1 - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        return is_confirmed_fire, frame

# --- TESTER ---
if __name__ == "__main__":
    detector = FireDetector()
    cap = cv2.VideoCapture(0)
    
    print("--- DUAL VISION ARMED ---")
    
    while True:
        ret, frame = cap.read()
        if not ret: break
        
        is_fire, frame = detector.analyze_frame(frame)
        
        cv2.imshow("Dual-Brain Vision", frame)
        if cv2.waitKey(1) == ord('q'): break
        
    cap.release()
    cv2.destroyAllWindows()