
# FireBreak AI: End-to-End Wildfire Analytics & Tactical Reporting
# -----------------------------------------------------------------------------
# Description:
#   This integrated script provides a full-stack analytical workflow for 
#   wildfire management. It ingests historical telemetry, trains a predictive 
#   model, and generates localized tactical strategies.
#
# Technical Pipeline:
#   1. Data Ingestion: Loads historical data from 'wildfires.xlsx'.
#   2. Preprocessing: Executes One-Hot Encoding for categorical terrain and 
#      fuel data to enable mathematical regression.
#   3. Analytics: Trains a Random Forest Regressor (100 Decision Trees) to 
#      predict fire spread velocity (ha/hr).
#   4. Generative AI: Pipelines predictive outputs into a local LLM 
#      (Qwen 2.5:1.5b) via Ollama to produce human-readable field orders.
#
# Key Features:
#   - Real-time Inference: Accepts interactive sensor data for instant prediction.
#   - ANSI-Colorized Reporting: Utilizes Colorama for mission-critical visual
#     hierarchy in tactical environments.
#   - Stutter-Filtering: Includes post-processing logic to clean repetitive 
#     LLM outputs for clearer communication.
#
# Usage:
#   Ensure 'wildfires.xlsx' is in the same directory and Ollama is running locally.
# -----------------------------------------------------------------------------



# Step 0: Imports
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import subprocess
import os

# -------------------------------
# Step 1: Load historical wildfire data
# Replace this path with your Excel file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(BASE_DIR, "wildfires.xlsx")

df = pd.read_excel(file_path)

# Optional: drop rows with missing critical features
df = df.dropna(subset=['LATITUDE','LONGITUDE','TEMPERATURE','RELATIVE_HUMIDITY','WIND_SPEED','FUEL_TYPE','FIRE_POSITION_ON_SLOPE','FIRE_SPREAD_RATE'])

# Step 2: Preprocess categorical features
# Step 1: Keep only relevant numeric/categorical features
relevant_features = [
    'LATITUDE', 'LONGITUDE', 'TEMPERATURE', 'RELATIVE_HUMIDITY', 'WIND_SPEED',
    'FUEL_TYPE', 'FIRE_POSITION_ON_SLOPE'
]

# Drop rows with missing data in these columns
df = df.dropna(subset=relevant_features + ['FIRE_SPREAD_RATE'])

# Keep only relevant columns + target
df = df[relevant_features + ['FIRE_SPREAD_RATE']]

# One-hot encode categorical features
df = pd.get_dummies(df, columns=['FUEL_TYPE', 'FIRE_POSITION_ON_SLOPE'], drop_first=True)

# Split features and target
X = df.drop(columns=['FIRE_SPREAD_RATE'])
y = df['FIRE_SPREAD_RATE']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"Model trained. Test set MAE: {mae:.2f}, R² Score: {r2:.2f}")


# -------------------------------
# Step 6: Function to call Qwen 3B locally via Ollama
import subprocess

# def run_qwen(prompt):
#     """
#     Calls Qwen locally via Ollama and returns the response.
#     Handles UTF-8 decoding and None safely.
#     """
#     result = subprocess.run(
#         [r"C:\Users\onami\AppData\Local\Programs\Ollama\ollama.exe", "run", "qwen2.5:3b"],
#         input=prompt,
#         text=True,
#         capture_output=True
#     )

def run_qwen(prompt):
<<<<<<< HEAD
=======
    """
    Calls Qwen locally via Ollama and returns the response.
    Handles UTF-8 decoding and None safely.
    """
    result = subprocess.run(
        [r"C:\Users\erivo\AppData\Local\Programs\Ollama\ollama.exe", "run", "qwen2.5:3b"], #change path to ollama location on device
        input=prompt,
        text=True,
        capture_output=True
    )
>>>>>>> 251c8e413ff97704b31ec3c38f262e19987e9302

    # 1. DEFINE THE PATH (Crucial Fix)
    ollama_path = r"C:\Users\onami\AppData\Local\Programs\Ollama\ollama.exe"

    try:
        result = subprocess.run(
            [ollama_path, "run", "qwen2.5:1.5b"], # Updated to 1.5b as per your code
            input=prompt,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        return result.stdout
        
    except FileNotFoundError:
        return "Error: Ollama not found. Check the path variable."
    except Exception as e:
        return f"Error running LLM: {str(e)}"

# -------------------------------
# Step 7: Interactive user input (simulate sensor data)
print("\n=== Enter new wildfire sensor data ===")
latitude = float(input("Latitude: "))
longitude = float(input("Longitude: "))
temperature = float(input("Temperature (°C): "))
humidity = float(input("Relative Humidity (%): "))
wind_speed = float(input("Wind Speed (km/h): "))
fuel_type = input("Fuel Type (Grass, Brush, Forest, etc.): ")
fire_position_on_slope = input("Fire Position on Slope (Flat, Hill, Mountain): ")

# -------------------------------
# Step 8: Create a DataFrame for user input
new_data = pd.DataFrame([{
    'LATITUDE': latitude,
    'LONGITUDE': longitude,
    'TEMPERATURE': temperature,
    'RELATIVE_HUMIDITY': humidity,
    'WIND_SPEED': wind_speed,
    'FUEL_TYPE': fuel_type,
    'FIRE_POSITION_ON_SLOPE': fire_position_on_slope
}])

# Apply same preprocessing (get_dummies)
for col in X.columns:
    if col not in new_data.columns:
        new_data[col] = 0
new_data = new_data[X.columns]  # align columns order

# -------------------------------
# Step 9: Predict fire spread rate
predicted_rate = model.predict(new_data)[0]

# -------------------------------
# Step 10: Prepare prompt for Qwen
prompt = f"""
A new wildfire has been detected.
Location: Latitude {latitude}, Longitude {longitude}
Observed conditions:
Temperature: {temperature}°C
Relative Humidity: {humidity}%
Wind Speed: {wind_speed} km/h
Fuel Type: {fuel_type}
Fire Position on Slope: {fire_position_on_slope}
Predicted fire spread rate: {predicted_rate:.2f} hectares per hour
Model Error (MAE): {mae:.2f}, R² Score: {r2:.2f}

Provide clear recommendations for authorities and firefighters,
including suggested actions and risk assessment based on these conditions and location.
"""

# Step 11: Get LLM recommendation
llm_response = run_qwen(prompt)

# # Step 12: Clean output
# print("\n=== Firebreak AI Recommendation ===")
# print(f"Predicted Fire Spread Rate: {predicted_rate:.2f} hectares/hour")
# print(f"Model MAE: {mae:.2f}, R²: {r2:.2f}")
# print("\nLLM Recommendation:\n", llm_response)

# -------------------------------
# Step 12: BEAUTIFIED OUTPUT (Replace the old print section with this)
from colorama import init, Fore, Style

# Initialize colorama for Windows
init(autoreset=True)

def print_header(text):
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'='*60}")
    print(f"{' ' * ((60 - len(text)) // 2)}{text}")
    print(f"{'='*60}{Style.RESET_ALL}")

def print_metric(label, value, unit="", danger=False):
    color = Fore.RED if danger else Fore.GREEN
    print(f"{Style.BRIGHT}{label:<25} {color}{value} {unit}{Style.RESET_ALL}")

# --- CLEAN UP LLM REPETITION (Simple Fix) ---
# Sometimes small models stutter. We cut off text if it repeats "Risk Assessment" too much.
if "Risk Assessment:" in llm_response:
    # Find the second occurrence and cut it off
    first_occurrence = llm_response.find("Risk Assessment:")
    second_occurrence = llm_response.find("Risk Assessment:", first_occurrence + 1)
    if second_occurrence != -1:
        llm_response = llm_response[:second_occurrence]

# --- PRINT THE REPORT ---
print_header("FIREBREAK AI TACTICAL REPORT")

print(f"\n{Fore.YELLOW}{Style.BRIGHT}[ MISSION TELEMETRY ]{Style.RESET_ALL}")
print_metric("Location Target:", f"{latitude}, {longitude}")
print_metric("Fuel Type:", fuel_type.upper())
print_metric("Terrain Slope:", fire_position_on_slope.upper())

print(f"\n{Fore.YELLOW}{Style.BRIGHT}[ PREDICTIVE ANALYTICS ]{Style.RESET_ALL}")
print_metric("Fire Spread Velocity:", f"{predicted_rate:.2f}", "ha/hr", danger=predicted_rate > 5)
print_metric("Model Confidence:", f"{r2:.2f}", "(R² Score)")

print(f"\n{Fore.YELLOW}{Style.BRIGHT}[ GENERATIVE MITIGATION STRATEGY ]{Style.RESET_ALL}")
print(f"{Fore.WHITE}{llm_response.strip()}")
print(f"\n{Fore.CYAN}{'='*60}\n")