import streamlit as st
import cv2
import time

# Import your Hybrid Eyes
from detection import FireDetector

# --- CONFIG ---
st.set_page_config(page_title="FireBreak AI: Vision System", layout="centered")

# --- LOAD AI ---
@st.cache_resource
def load_detector():
    return FireDetector()

detector = load_detector()

# --- UI HEADER ---
st.title("🔥 FireBreak AI: Autonomous Vision")
st.markdown("### Status: **ACTIVE MONITORING**")
st.markdown("---")

# --- MAIN VIDEO FEED ---
# We use a placeholder so we can update the image rapidly
frame_window = st.empty()
status_alert = st.empty()

# --- CAMERA LOOP ---
# Try 0 first. If you use an external cam, change to 1.
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    st.error("⚠️ Camera not found. Please check connection.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    
    # 1. RUN DETECTION (The Hybrid Code)
    is_fire, frame = detector.analyze_frame(frame)
    
    # 2. UPDATE STATUS BASED ON VISION ONLY
    if is_fire:
        # Emergency UI State
        status_alert.error("🚨 CRITICAL ALERT: VISUAL CONFIRMATION OF FIRE 🚨")
    else:
        # Normal UI State
        status_alert.success("✅ SYSTEM NORMAL: SCANNING AREA")
    
    # 3. DISPLAY FRAME
    # Convert from BGR (OpenCV) to RGB (Streamlit)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame_window.image(frame_rgb)
    
    # Tiny delay to prevent browser freeze
    time.sleep(0.02)

cap.release()