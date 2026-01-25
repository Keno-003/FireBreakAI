# -----------------------------------------------------------------------------
# FireBreak AI: Tactical Intelligence Module (GenAI Interface)
# -----------------------------------------------------------------------------
# Description:
#   This module provides the interface for the Generative AI Tactical Advisor.
#   It bridges the gap between raw predictive data and human-readable field 
#   commands by processing environmental telemetry through a Large Language 
#   Model (LLM).
#
# Data Flow:
#   1. Input Acquisition: Retrieves real-time telemetry (Temp/Wind/Humidity) 
#      from the global 'st.session_state' populated by the Command Hub.
#   2. Sector Configuration: User selects localized factors (Fuel/Slope).
#   3. Analytics Pipeline: Calls 'get_tactical_advice()' which executes:
#       a. A Random Forest Regressor to determine fire spread velocity.
#       b. A Local LLM (Qwen 2.5 via Ollama) to generate tactical orders.
#
# Key Features:
#   - State Persistence: Imports data across Streamlit pages to ensure 
#     consistency between detection and mitigation phases.
#   - Dynamic Risk Alerts: Triggers immediate 'High Spread' warnings based 
#     on calculated hectares per hour.
#
# Dependencies:
#   - streamlit (Frontend UI)
#   - mitigation.py (Logic backend for Regressor and LLM)
# -----------------------------------------------------------------------------


import streamlit as st
import sys
import os

# --- PATH FIX ---
# This allows us to import 'mitigation.py' from the parent folder
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from mitigation import get_tactical_advice

st.set_page_config(page_title="Tactical Intelligence", layout="wide")

st.title("🤖 Generative AI Tactical Advisor")
st.markdown("Use this module to generate **mitigation strategies** based on predictive spread rates.")
st.divider()

# --- RETRIEVE STATE FROM MAIN APP ---
if 'telemetry' not in st.session_state:
    # Default values if user goes straight to this page
    st.session_state.telemetry = {'temp': 35, 'wind': 45, 'humid': 10}

defaults = st.session_state.telemetry

col1, col2 = st.columns(2)

with col1:
    st.subheader("📍 Sector Configuration")
    fuel = st.selectbox("Fuel Type", ["Forest", "Grass", "Brush"])
    slope = st.selectbox("Terrain Slope", ["Flat", "Hill", "Mountain"])
    
    st.divider()
    st.caption("Telemetry Imported from Command Hub:")
    st.text(f"Temp: {defaults['temp']}°C | Wind: {defaults['wind']} km/h | Humid: {defaults['humid']}%")

with col2:
    st.subheader("📝 Mission Report")
    
    if st.button("Generate Strategy (Run LLM)", type="primary"):
        with st.spinner("Calculating Spread Rate & Querying Qwen 2.5..."):
            
            # Run the heavy logic here
            spread_rate, advice = get_tactical_advice(
                53.5, -113.5, 
                defaults['temp'], defaults['humid'], defaults['wind'], 
                fuel, slope
            )
            
            # Display Outputs
            st.success(f"🔥 Predicted Fire Velocity: **{spread_rate:.2f} hectares/hr**")
            
            st.markdown("### Tactical Orders:")
            st.info(advice)

            if spread_rate > 5:
                st.error("⚠️ HIGH SPREAD DETECTED: AERIAL SUPPORT RECOMMENDED")