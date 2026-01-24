# app.py
import streamlit as st
import cv2
import serial
import time

# --- IMPORT MODULES ---
from prediction import calculate_fire_risk
from detection import FireDetector

# --- CONFIGURATION ---
st.set_page_config(page_title="FireBreak AI", layout="wide")

# --- 1. SETUP HARDWARE (Arduino) ---
if 'arduino' not in st.session_state:
    try:
        # REPLACE 'COM3' with your actual port!
        st.session_state.arduino = serial.Serial('COM3', 9600, timeout=0.1)
        time.sleep(2) 
        st.toast("Hardware System Online", icon="✅")
    except:
        st.session_state.arduino = None
        st.toast("Hardware Disconnected (Simulation Mode)", icon="⚠️")

# --- 2. SETUP AI MODEL ---
# We use @st.cache_resource so we don't reload YOLO every frame (Lag killer)
@st.cache_resource
def get_detector():
    return FireDetector()

detector = get_detector()

# --- 3. UI LAYOUT ---
st.title("🔥 FireBreak AI: Autonomous Response System")
col1, col2 = st.columns([1, 2])

# LEFT COLUMN: Prediction & Inputs
with col1:
    st.subheader("📡 Environmental Telemetry")
    
    # Sliders for Simulation
    temp = st.slider("Temperature (°C)", 0, 50, 25)
    humid = st.slider("Humidity (%)", 0, 100, 45)
    wind = st.slider("Wind Speed (km/h)", 0, 100, 15)
    
    # Call prediction.py
    score, level, color = calculate_fire_risk(temp, humid, wind)
    
    st.divider()
    st.metric("Wildfire Risk Level", level, f"Index: {score:.2f}", delta_color=color)
    
    # Set Baseline Command based on Risk
    if level == "EXTREME":
        base_cmd = 'H' # High Alert Scan
        st.info("System State: ⚠️ HYPER-VIGILANCE MODE")
    else:
        base_cmd = 'N' # Normal Scan
        st.success("System State: ✅ MONITORING")

# RIGHT COLUMN: Live Detection
with col2:
    st.subheader("👁️ Edge Vision Verification")
    
    # Webcam Loop
    run = st.checkbox("Activate Visual System", value=True)
    frame_window = st.empty()
    status_bar = st.empty()
    
    if run:
        cap = cv2.VideoCapture(0)
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break
            
            # Call detection.py
            is_fire, annotated_frame = detector.analyze_frame(frame)
            
            # --- DECISION LOGIC ---
            final_cmd = base_cmd # Default to the risk level (Normal or High)
            
            if is_fire:
                final_cmd = 'F' # OVERRIDE: Fire Detected!
                status_text = "🔥 CRITICAL: VISUAL CONFIRMATION 🔥"
                status_color = ":red-background"
            else:
                status_text = f"Status: Scanning ({level} Priority)"
                status_color = ":green-background"
            
            # --- SEND TO ARDUINO ---
            if st.session_state.arduino:
                try:
                    st.session_state.arduino.write(final_cmd.encode())
                except:
                    pass # Ignore serial errors to keep app running
            
            # --- UPDATE DISPLAY ---
            # Convert BGR (OpenCV) to RGB (Streamlit)
            frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
            frame_window.image(frame_rgb)
            status_bar.markdown(f"### {status_text}")
            
            time.sleep(0.03) # Tiny pause to let UI breathe
            
        cap.release()