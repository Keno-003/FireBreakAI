# -------------------------------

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

def run_qwen(prompt):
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

    # Safely decode stdout/stderr
    stdout = (result.stdout or "").encode('utf-8', errors='replace').decode('utf-8')
    stderr = (result.stderr or "").encode('utf-8', errors='replace').decode('utf-8')

    if stderr:
        print("Ollama STDERR:", stderr)
    
    return stdout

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

# Step 12: Clean output
print("\n=== Firebreak AI Recommendation ===")
print(f"Predicted Fire Spread Rate: {predicted_rate:.2f} hectares/hour")
print(f"Model MAE: {mae:.2f}, R²: {r2:.2f}")
print("\nLLM Recommendation:\n", llm_response)
