# -----------------------------------------------------------------------------
# FirePredictor: Wildfire Risk Assessment Engine
# -----------------------------------------------------------------------------
# Description:
#   This module implements the Machine Learning "Brain" of the FireBreak system.
#   It loads a pre-trained Random Forest Classifier to assess real-time wildfire
#   risk based on meteorological telemetry.
#
# Algorithm Architecture:
#   - Model: Random Forest Classifier (Ensemble of 200 Decision Trees).
#   - Logic: Captures non-linear interactions between weather variables (e.g., 
#     recognizing that high wind is only dangerous when humidity is low).
#   - Input Vector: [Temperature (°C), Humidity (%), Wind Speed (km/h)]
#
# Risk Classification Logic:
#   The model outputs a raw probability score (0.0 - 1.0) which is mapped to
#   actionable alert levels:
#     - LOW (Safe):      Probability < 40%
#     - HIGH (Warning):  Probability 40% - 75%
#     - EXTREME (Alert): Probability > 75% (Triggers Autonomous Drone Launch)
#
# Dependencies:
#   - joblib (Model serialization/loading)
#   - scikit-learn (Inference engine)
#   - numpy (Data array management)
# -----------------------------------------------------------------------------


import joblib
import numpy as np
import os

# The brain trained
MODEL_PATH = 'fire_model.pkl'

class FirePredictor:
    def __init__(self):
        self.model_active = False
        if os.path.exists(MODEL_PATH):
            try:
                self.model = joblib.load(MODEL_PATH)
                self.model_active = True
                print(f"--- WEATHER BRAIN LOADED: {MODEL_PATH} ---")
            except Exception as e:
                print(f"Error loading model: {e}")
        else:
            print("⚠️ WARNING: fire_model.pkl missing.")

    def predict_risk(self, temp, humidity, wind):
        """
        Input: Temp (C), Humidity (%), Wind (km/h)
        Returns: Label, Color, Confidence Score
        """
        if not self.model_active:
            return "SYSTEM OFFLINE", "off", 0.0

        # 1. Prepare Input (Must match training order: Temp, RH, Ws)
        # We use a 2D array [[T, H, W]] because scikit-learn expects a batch
        input_data = [[temp, humidity, wind]]
        
        # 2. Get Probability (The Confidence)
        # returns [[prob_safe, prob_fire]]
        probs = self.model.predict_proba(input_data)[0]
        fire_prob = probs[1] # The chance of fire (0.0 to 1.0)
        
        # 3. Determine Risk Level
        if fire_prob > 0.75:
            return "EXTREME", "inverse", fire_prob # Red
        elif fire_prob > 0.40:
            return "HIGH", "off", fire_prob # Orange
        else:
            return "LOW", "normal", fire_prob # Green