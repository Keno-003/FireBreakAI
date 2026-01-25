# -----------------------------------------------------------------------------
# FireBreak AI: Machine Learning Training Pipeline
# -----------------------------------------------------------------------------
# Description:
#   This script automates the end-to-end training process for the 'Weather Brain'
#   component of FireBreak AI. It handles live data acquisition, rigorous 
#   data cleaning, and model serialization.
#
# Data Source:
#   - Dataset: UCI Algerian Forest Fires Dataset.
#   - Features: Temperature (°C), Relative Humidity (RH), Wind Speed (Ws).
#   - Target: Binary Classification (Fire vs. No Fire).
#
# Preprocessing Logic:
#   - Sanitization: Trims whitespace from headers and removes region-specific 
#     textual artifacts from the raw CSV.
#   - Type Enforcement: Forcibly casts telemetry strings to numeric floats and 
#     handles anomalies via 'NaN' coercion.
#   - Label Encoding: Maps complex 'Classes' strings into a binary 'IsFire' 
#     integer format for the classifier.
#
# Algorithm:
#   - Model: Random Forest Classifier.
#   - Output: 'fire_model.pkl' (Used by the FirePredictor class in app.py).
#
# Usage:
#   Run this script once to generate or update the 'fire_model.pkl' file.
# -----------------------------------------------------------------------------



import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib

print("--- 1. DOWNLOADING REAL DATASET (UCI ALGERIAN FIRES) ---")
url = "https://archive.ics.uci.edu/ml/machine-learning-databases/00547/Algerian_forest_fires_dataset_UPDATE.csv"

try:
    df = pd.read_csv(url, header=1)
    print("✅ Download Successful!")
except Exception as e:
    print(f"❌ Error downloading: {e}")
    exit()

print("--- 2. CLEANING DATA ---")

# CLEANING STEP 1: Remove the region headers and repeat lines
df = df[df['day'] != 'Sidi-Bel Abbes Region Dataset']
df = df[df['day'] != 'day']

# CLEANING STEP 2: Fix Column Names (remove spaces)
df.columns = df.columns.str.strip() 

# CLEANING STEP 3: Select only the columns we need
data = df[['Temperature', 'RH', 'Ws', 'Classes']].copy()

# --- THE FIX IS HERE ---
# Drop rows where any data is missing (NaN)
data.dropna(inplace=True) 

# Convert columns to numbers (Force errors to NaN then drop again just in case)
data['Temperature'] = pd.to_numeric(data['Temperature'], errors='coerce')
data['RH'] = pd.to_numeric(data['RH'], errors='coerce')
data['Ws'] = pd.to_numeric(data['Ws'], errors='coerce')
data.dropna(inplace=True) # Final safety check

# CLEANING STEP 4: Convert 'Classes' to 1 (Fire) or 0 (Not Fire)
# We force it to string first to avoid the "float" error
data['Classes'] = data['Classes'].astype(str).str.strip()
data['IsFire'] = data['Classes'].apply(lambda x: 1 if 'not' not in x else 0)

print(f"✅ Data Cleaned. Training on {len(data)} verified samples.")

print("--- 3. TRAINING AI MODEL ---")
X = data[['Temperature', 'RH', 'Ws']]
y = data['IsFire']

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

accuracy = model.score(X, y)
print(f"✅ Model Trained! Accuracy: {accuracy*100:.1f}%")

joblib.dump(model, 'fire_model.pkl')
print("✅ SUCCESS: Real-world AI saved as 'fire_model.pkl'")