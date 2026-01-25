# -----------------------------------------------------------------------------
# FireBreak AI: Integrated Wildfire Command Center
# -----------------------------------------------------------------------------
# Description:
#   This application serves as the central control dashboard for the FireBreak AI system.
#   It unifies three core AI modules into a single interface:
#     1. Vision System (FireDetector): Real-time fire detection via Computer Vision.
#     2. Risk Engine (FirePredictor): Random Forest model for risk probability.
#     3. Tactical Advisor (GenAI): LLM-based mitigation strategy generator.
#
# Architecture:
#   - Framework: Streamlit (Single-Page Application with Sidebar State Management).
#   - Optimization: Uses 'Smart Caching' (st.session_state) to persist expensive
#     LLM computations and prevent re-running AI models on page refreshes.
#   - Hardware Logic: Manages camera resource locking/releasing to prevent 
#     lag when switching between the Vision System and the Tactical Advisor.
#
# Usage:
#   Run via terminal: streamlit run app.py
#
# Dependencies:
#   - streamlit, opencv-python, pandas, scikit-learn
#   - Local Modules: detection.py, prediction.py, mitigation.py
# -----------------------------------------------------------------------------



# --- SYSTEM IMPORTS ---

import streamlit as st
import cv2
import time
import sys
import os

# --- IMPORTS ---
from detection import FireDetector
from prediction import FirePredictor
from mitigation import get_tactical_advice

# --- PAGE CONFIG ---
st.set_page_config(page_title="FireBreak AI", layout="wide")

# ====================================================
#  GLOBAL MEMORY & SMART CACHE
# ====================================================

# 1. Telemetry State
if 'telemetry' not in st.session_state:
    st.session_state.telemetry = {'temp': 35, 'wind': 45, 'humid': 10}

# 2. Smart Cache (Stores result AND the inputs used to generate it)
if 'tactical_cache' not in st.session_state:
    st.session_state.tactical_cache = {
        "inputs": None,   # Will store (fuel, slope, temp, wind, humid)
        "advice": None,
        "spread": None
    }

# --- LOAD AI SYSTEMS ---
@st.cache_resource
def load_systems():
    vision = FireDetector()
    weather = FirePredictor()
    return vision, weather

detector, predictor = load_systems()

# --- CAMERA FUNCTIONS (Lag Prevention) ---
if 'cap' not in st.session_state: st.session_state.cap = None

def get_camera():
    if st.session_state.cap and st.session_state.cap.isOpened(): return st.session_state.cap
    # Try index 1 first (common for Windows laptops)
    st.session_state.cap = cv2.VideoCapture(1)
    if not st.session_state.cap.isOpened():
        st.session_state.cap = cv2.VideoCapture(0)
    return st.session_state.cap

def release_camera():
    if st.session_state.cap:
        st.session_state.cap.release()
        st.session_state.cap = None

# ====================================================
# 🧭 SIDEBAR NAVIGATION
# ====================================================
st.sidebar.title("🔥 FireBreak AI")
page = st.sidebar.radio("System Module", ["Command Hub", "Tactical Advisor"])
st.sidebar.markdown("---")
st.sidebar.caption("System Status: Online (Simulated)")

# ====================================================
# PAGE 1: COMMAND HUB
# ====================================================
if page == "Command Hub":
    st.title("Integrated Command Center")
    st.markdown("---")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.header("📡 Regional Telemetry")
        st.info("Live sensor data.")
        
        # SLIDERS (Directly update global state)
        temp = st.slider("Temperature (°C)", 0, 50, st.session_state.telemetry['temp'])
        humid = st.slider("Humidity (%)", 0, 100, st.session_state.telemetry['humid'])
        wind = st.slider("Wind Speed (km/h)", 0, 100, st.session_state.telemetry['wind'])
        
        # Save to state immediately
        st.session_state.telemetry = {'temp': temp, 'wind': wind, 'humid': humid}

        # Prediction Logic
        risk_label, risk_color, confidence = predictor.predict_risk(temp, humid, wind)
        st.divider()
        st.metric("Wildfire Risk Index", risk_label, f"Confidence: {int(confidence*100)}%", delta_color=risk_color)
        
        if risk_label == "EXTREME":
            st.error("🚨 CONDITIONS CRITICAL")
        elif risk_label == "HIGH":
            st.warning("⚠️ ELEVATED RISK")
        else:
            st.success("✅ CONDITIONS STABLE")

    with col2:
        st.header("👁️ Autonomous Drone Feed")
        should_run = (risk_label == "EXTREME")
        run_system = st.checkbox("Activate Vision System", value=should_run)
        
        frame_window = st.empty()
        status_bar = st.empty()

        if run_system:
            cap = get_camera()
            if not cap.isOpened():
                st.error("Camera error. Check device connection.")
            else:
                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret: break
                    
                    is_fire, annotated_frame = detector.analyze_frame(frame)
                    
                    status_msg = "🔥 CRITICAL ALERT: VISUAL CONFIRMATION 🔥" if is_fire else f"Scanning... Risk: {risk_label}"

                    frame_rgb = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
                    frame_window.image(frame_rgb, channels="RGB")
                    status_bar.markdown(f"### {status_msg}")
                    
                    if not run_system: break
                    time.sleep(0.01)
        else:
            release_camera()
            st.info("System Standby. Drones grounded.")

# ====================================================
# PAGE 2: TACTICAL ADVISOR (Smart Caching)
# ====================================================
elif page == "Tactical Advisor":
    release_camera() # Save CPU
    st.title("🤖 Generative AI Tactical Advisor")
    st.divider()

    defaults = st.session_state.telemetry

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📍 Sector Configuration")
        # Added keys to persist selection
        fuel = st.selectbox("Fuel Type", ["Forest", "Grass", "Brush"], key="fuel")
        slope = st.selectbox("Terrain Slope", ["Flat", "Hill", "Mountain"], key="slope")
        
        st.divider()
        st.caption("Telemetry Imported from Command Hub:")
        st.text(f"Temp: {defaults['temp']}°C | Wind: {defaults['wind']} km/h | Humid: {defaults['humid']}%")

    with col2:
        st.subheader("📝 Mission Report")
        
        # 1. DEFINE CURRENT STATE (What user is asking for right now)
        current_request_state = (fuel, slope, defaults['temp'], defaults['wind'], defaults['humid'])
        
        # 2. CHECK CACHE
        cached_data = st.session_state.tactical_cache
        is_cached = (cached_data["inputs"] == current_request_state)

        # 3. DISPLAY LOGIC
        if is_cached:
            # --- FAST PATH: Show Cached Result Instantly ---
            st.success("✅ Data Retrieved from Cache (Instant)")
            
            spread_rate = cached_data["spread"]
            advice = cached_data["advice"]
            
            st.success(f"🔥 Predicted Fire Velocity: **{spread_rate:.2f} hectares/hr**")
            st.markdown("### Tactical Orders:")
            st.info(advice)
            
            if spread_rate > 5:
                st.error("⚠️ HIGH SPREAD DETECTED: AERIAL SUPPORT RECOMMENDED")
                
            # Option to force regenerate
            if st.button("Regenerate Analysis"):
                st.session_state.tactical_cache["inputs"] = None # Clear cache to force run
                st.rerun()

        else:
            # --- SLOW PATH: Show Button to Run AI ---
            if st.button("Generate Strategy (Run LLM)", type="primary"):
                with st.spinner("Analyzing Terrain & Querying Qwen 2.5..."):
                    spread_rate, advice = get_tactical_advice(
                        53.5, -113.5, 
                        defaults['temp'], defaults['humid'], defaults['wind'], 
                        fuel, slope
                    )
                    
                    # SAVE TO CACHE
                    st.session_state.tactical_cache = {
                        "inputs": current_request_state,
                        "spread": spread_rate,
                        "advice": advice
                    }
                    st.rerun() # Refresh to show the result immediately