# Co-Creators

# FireBreak AI: Integrated Wildfire Intelligence System
This repository contains the complete software and embedded hardware stack for FireBreak AI, a proactive wildfire management system. It bridges the gap between real-time environmental sensing and advanced machine learning to provide firefighters and authorities with actionable tactical intelligence.

---
# 🛠️ Tech Stack

**Software & AI Architecture**
Frontend Interface: Streamlit (Single-Page Application with Session State Management)

**Machine Learning (The Brain)**
Regression: Random Forest Regressor (100 Decision Trees) for fire spread velocity prediction.
Classification: Random Forest Classifier (200 Decision Trees) for risk assessment.
Vision: YOLOv8 (Dual-Brain architecture with best.pt for fire and yolov8n.pt for context).
Generative AI: Qwen 2.5 (1.5B/3B parameters) hosted locally via Ollama.

Language: Python 3.9+
Embedded Hardware (The Body)
Microcontroller: Arduino Uno/Nano
Sensors: DHT11 (Temperature & Humidity)
Actuators: SG90 Servo (Sector Scanning), Buzzer, RGB LED Array
Communication: Serial/USB interface (9600 Baud)

---

# 🚀 Setup Instructions

**1. Hardware Preparation**
Connect the DHT11 sensor to the Arduino.

Connect the Servo and LEDs/Buzzer according to the pins defined in Technation.ino.

Upload Technation.ino to your Arduino using the Arduino IDE.

**2. Software Installation**
Clone the repository:

Bash
git clone https://github.com/your-repo/FireBreakAI.git
cd FireBreakAI
Install Dependencies:

Bash
pip install streamlit opencv-python ultralytics scikit-learn pandas joblib colorama
Install Ollama:

Download and install from Ollama.com.

Pull the model: ollama pull qwen2.5:1.5b

3. Running the System
Train the Model (First time only):

Bash
python training_pipeline.py
This generates fire_model.pkl using real-world forest fire data.

Launch the Command Center:

Bash
streamlit run app.py
Access the Dashboard: Open your browser to http://localhost:8501

---
**Major Responsibilities & Components**

Onami, Core Architecture & GenAI Integration: Developed the integrated app.py command center, designed the "Smart Cache" system, and built the Tactical Advisor backend in mitigation.py.

Zazinye, Machine Learning & Spread Analytics: Co-authored the spread_rate.py logic and the Random Forest regression models used to predict fire velocity.

Onakeno, Predictive Modeling & User Experience: Co-developed the predictive analytics framework and refined the interactive reporting features for the Tactical Advisor.

Damilola, Embedded Systems & Robotics: Wrote the Technation.ino firmware, designed the non-blocking hardware logic, and integrated the sensor/actuator array.

---
# spread_rate.py (Written by Zazinye, Onakeno, and Onami)
This code implements an end-to-end wildfire decision support tool that combines machine learning and large language models to assess fire behavior and recommend response actions. Users can input real-time sensor or observed wildfire conditions. The system outputs a predicted fire spread rate along with model performance metrics. This prediction is then passed to a locally hosted LLM (Qwen via Ollama), which analyzes the conditions and generates clear, context-aware recommendations for firefighters and authorities, including risk assessment and suggested mitigation actions.


# Technation.ino (Written by Damilola)
This code implements the embedded hardware control layer of the Firebreak AI prototype, responsible for real-time environmental sensing, visual feedback, and physical actuation at the edge. Using a DHT11 temperature and humidity sensor, the system continuously monitors ambient conditions while a servo motor performs constant sector scanning to simulate active wildfire surveillance.

The Arduino processes temperature data locally and compares it against a predefined fire-risk threshold. When elevated temperatures are detected, the system transitions into an alert state: a red LED activates, and a blue LED begins blinking at a rate proportional to the detected temperature, providing an intuitive visual representation of increasing risk. Simultaneously, a high-pitched buzzer is triggered in sync with the blue LED to provide an audible alert.

# app.py — The Command Hub (Written by Onami)
The central integration point for the FireBreak AI ecosystem.
Integrated Telemetry: Synchronizes live weather data (Temperature, Humidity, Wind) with predictive risk assessments.
Smart Cache System: Persists expensive AI computations and tactical advice to ensure zero-latency retrieval during emergencies.
Autonomous Resource Management: Automatically scales system power by only activating heavy vision models when the Risk Index reaches critical thresholds.

# detection.py — Dual-Brain Vision ((Written by Onami)
The "Eyes" of the system, utilizing a multi-layered computer vision approach to verify fire threats.
Hybrid Verification: Runs a custom-trained YOLOv8 specialist for fire signatures alongside a generalist model to identify safety context like humans or vehicles.
Temporal Stability Filter: Requires a streak of three consecutive frames of visual confirmation before a "Critical Alert" is triggered to eliminate false positives.
Calibration Bench: Includes a real-time tuning utility to adjust sensitivity based on environmental lighting conditions.

# prediction.py — Predictive Risk Engine (Written by Onami)
Determines the statistical likelihood of an ignition event based on meteorological trends.
Ensemble Analytics: Utilizes a Random Forest Classifier composed of 200 individual decision trees to capture non-linear weather interactions.
Validated Accuracy: Trained on real-world historical data (UCI Algerian Forest Fires) to achieve a 98.4% predictive accuracy.
Status Mapping: Outputs raw probability scores that dictate the mission status: Low, High, or Extreme.

