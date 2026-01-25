import cv2

print("--- SEARCHING FOR CAMERAS ---")
for index in range(5):
    cap = cv2.VideoCapture(index)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f"✅ Camera found at Index {index}!")
            print(f"   Resolution: {frame.shape[1]}x{frame.shape[0]}")
        else:
            print(f"⚠️  Camera found at Index {index}, but it returns no image (likely IR/FaceID).")
        cap.release()
    else:
        print(f"❌ No camera at Index {index}")

print("-----------------------------")
print("Use the index with the ✅ in your detection.py file.")