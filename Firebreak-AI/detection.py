import cv2
from ultralytics import YOLO
import math

class FireDetector:
    def __init__(self, model_path='yolov8n.pt'):
        """
        Initialize the AI Model.
        """
        print("Loading YOLOv8 Model... (This might take a moment)")
        self.model = YOLO(model_path)
        
        # DEFINING TARGETS
        # If using the standard 'yolov8n.pt' model, it cannot detect 'fire' by default.
        # We use 'cell phone', 'person', or 'bottle' as PROXIES for testing.
        # If you download a custom fire model, change this list to ['fire', 'smoke']
        self.targets = ['cell phone', 'person', 'bottle', 'fire', 'smoke'] 
        
        # Color of the alert box (B, G, R) -> Red
        self.box_color = (0, 0, 255) 

    def analyze_frame(self, frame):
        """
        Input: Single video frame (image) from webcam.
        Output: (is_fire_detected (bool), annotated_frame (image))
        """
        # Run the AI on the current frame
        # verbose=False keeps your terminal clean
        results = self.model(frame, verbose=False)
        
        fire_detected = False
        
        # Loop through detections
        for r in results:
            boxes = r.boxes
            for box in boxes:
                # 1. Get Confidence Score (0.0 to 1.0)
                conf = float(box.conf[0])
                
                # 2. Get Class Name (e.g., 'person')
                cls_id = int(box.cls[0])
                label = self.model.names[cls_id]
                
                # 3. FILTERING LOGIC
                # Only alert if confidence > 50% AND object is in our target list
                if conf > 0.5 and label in self.targets:
                    fire_detected = True
                    
                    # 4. DRAWING VISUALS
                    # Get box coordinates (x1, y1, x2, y2)
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
                    # Draw Rectangle
                    cv2.rectangle(frame, (x1, y1), (x2, y2), self.box_color, 3)
                    
                    # Add Text Label
                    text = f"ALERT: {label} {int(conf*100)}%"
                    
                    # Text Background (for readability)
                    (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
                    cv2.rectangle(frame, (x1, y1 - 30), (x1 + w, y1), self.box_color, -1)
                    
                    # Text
                    cv2.putText(frame, text, (x1, y1 - 8), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        return fire_detected, frame

# --- STANDALONE TESTING BLOCK ---
# This code ONLY runs if you run 'python detection.py' directly.
# It allows you to test the AI without running the full dashboard.
if __name__ == "__main__":
    print("--- STARTING DETECTION MODULE TEST ---")
    print("Press 'q' or 'ESC' to quit.")
    
    # Initialize detector
    detector = FireDetector()
    
    # Open Webcam (0 is usually default)
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("ERROR: Could not open webcam.")
        exit()

    while True:
        success, frame = cap.read()
        if not success:
            print("Failed to read frame.")
            break
            
        # CALL THE MODULE
        is_fire, frame_with_boxes = detector.analyze_frame(frame)
        
        # Visual feedback in terminal
        if is_fire:
            print("!!! DETECTED !!!")
            
        # Show the window
        cv2.imshow("Detection Test (Press Q to Quit)", frame_with_boxes)
        
        # Exit logic
        key = cv2.waitKey(1)
        if key == ord('q') or key == 27: # 27 is ESC
            break
            
    cap.release()
    cv2.destroyAllWindows()
    print("Test finished.")