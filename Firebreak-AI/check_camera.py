# -----------------------------------------------------------------------------
# FireBreak AI: Hardware Diagnostic - Camera Index Finder
# -----------------------------------------------------------------------------
# Description:
#   This utility script scans the local system's hardware bus to identify 
#   available video capture devices. It helps resolve 'VideoCapture' errors 
#   by determining which index (0, 1, 2, etc.) corresponds to the actual 
#   webcam vs. auxiliary sensors like IR or FaceID cameras.
#
# Diagnostic Logic:
#   - Attempts to open the first 5 hardware indices.
#   - If a device is found, it attempts to capture a single frame ('cap.read()').
#   - Success (✅): The device is a standard RGB camera ready for YOLOv8.
#   - Partial Success (⚠️): The device is recognized but returns no data 
#     (common for Windows Hello IR sensors).
#
# Usage:
#   Run this script before the main app. Note the Index number marked with ✅ 
#   and update the 'cv2.VideoCapture(index)' line in 'app.py' or 'detection.py'.
#
# Dependencies:
#   - opencv-python (cv2)
# -----------------------------------------------------------------------------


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