# -----------------------------------------------------------------------------
# Mitigation Logic: Hybrid Predictive & Generative Intelligence
# -----------------------------------------------------------------------------
# Description:
#   This module executes the dual-stage analysis required for tactical wildfire
#   mitigation. It calculates physical fire behavior and synthesizes it into
#   strategic field orders.
#
# Stage 1: Physical Analytics (Random Forest Regressor)
#   - Purpose: Predicts the 'Fire Spread Rate' in hectares per hour.
#   - Model: Random Forest Regressor trained on historical 'wildfires.xlsx' data.
#   - Features: Latitude, Longitude, Temperature, Humidity, Wind, Fuel, and Slope.
#
# Stage 2: Strategic Synthesis (Local LLM)
#   - Purpose: Converts technical metrics into authoritative tactical advice.
#   - Logic: Constructs a prompt containing predicted spread rates and site
#     conditions, then executes a local instance of Qwen 2.5 via Ollama.
#
# Key Implementation Detail:
#   - Uses a hardcoded absolute path to 'ollama.exe' to ensure cross-process
#     reliability within the Streamlit environment and resolve WinError 2.
#
# Dependencies:
#   - pandas (Data manipulation)
#   - scikit-learn (Random Forest inference)
#   - subprocess (Local LLM execution)
# -----------------------------------------------------------------------------


import pandas as pd
import subprocess
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import os

# --- 1. LOAD & TRAIN (Cached Helper) ---
def load_regressor():
    # Load your existing data (or dummy data)
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(BASE_DIR, "wildfires.xlsx")
    
    if not os.path.exists(file_path):
        return None, 0.0 # Fail gracefully

    df = pd.read_excel(file_path)
    
    # Preprocessing
    relevant_features = ['LATITUDE', 'LONGITUDE', 'TEMPERATURE', 'RELATIVE_HUMIDITY', 'WIND_SPEED', 'FUEL_TYPE', 'FIRE_POSITION_ON_SLOPE']
    # Ensure columns exist
    df = df.dropna(subset=relevant_features + ['FIRE_SPREAD_RATE'])
    df = df[relevant_features + ['FIRE_SPREAD_RATE']]
    df = pd.get_dummies(df, columns=['FUEL_TYPE', 'FIRE_POSITION_ON_SLOPE'], drop_first=True)

    X = df.drop(columns=['FIRE_SPREAD_RATE'])
    y = df['FIRE_SPREAD_RATE']
    
    # Train model (using all data for the demo)
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    # Save the column structure so we can match user input later
    return model, X.columns

# --- 2. THE ADVISOR FUNCTION ---
def get_tactical_advice(lat, lon, temp, humid, wind, fuel, slope):
    # A. Get the Model
    model, model_cols = load_regressor()
    
    spread_rate = 0.0
    
    if model is None:
        return 0.0, "Error: wildfires.xlsx not found."

    # B. Prepare Input Data
    input_data = pd.DataFrame([{
        'LATITUDE': lat, 'LONGITUDE': lon, 'TEMPERATURE': temp,
        'RELATIVE_HUMIDITY': humid, 'WIND_SPEED': wind,
        'FUEL_TYPE': fuel, 'FIRE_POSITION_ON_SLOPE': slope
    }])
    
    # One-hot encode to match training data
    input_data = pd.get_dummies(input_data, columns=['FUEL_TYPE', 'FIRE_POSITION_ON_SLOPE'], drop_first=True)
    
    # Align columns (fill missing with 0)
    for col in model_cols:
        if col not in input_data.columns:
            input_data[col] = 0
    input_data = input_data[model_cols]

    # C. Predict Spread Rate
    try:
        spread_rate = model.predict(input_data)[0]
    except:
        spread_rate = 0.0

    # D. Ask Qwen (The LLM)
    prompt = f"""
    ACT AS A WILDFIRE TACTICAL ADVISOR.
    Scenario:
    - Fuel: {fuel}
    - Slope: {slope}
    - Wind: {wind} km/h
    - Humidity: {humid}%
    - Predicted Spread Rate: {spread_rate:.2f} hectares/hour.

    Provide 3 distinct Bullet Points for "Immediate Tactical Actions".
    Keep it brief, military style, and authoritative. Do not repeat the scenario.
    """
    
    # --- THE CRITICAL FIX IS HERE ---
    ollama_path = r"C:\Users\onami\AppData\Local\Programs\Ollama\ollama.exe"

    try:
        # Check if file exists first (Debugging help)
        if not os.path.exists(ollama_path):
             return spread_rate, f"Error: Ollama executable not found at {ollama_path}"

        # Run Ollama using the full hardcoded path
        result = subprocess.run(
            [ollama_path, "run", "qwen2.5:1.5b"],  # Use 3b or 1.5b
            input=prompt,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        
        # Check for non-zero exit codes (meaning Ollama crashed)
        if result.returncode != 0:
            advice = f"Ollama Error: {result.stderr}"
        else:
            advice = result.stdout

    except FileNotFoundError:
        advice = "System Error: The system cannot find the file specified (Ollama)."
    except Exception as e:
        advice = f"AI Module Offline: {str(e)}"

    return spread_rate, advice










