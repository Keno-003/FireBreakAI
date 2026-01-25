# Co-Creators

# spread_rate.py (Written by Zazinye, Onakeno, and Onami)
This code implements an end-to-end wildfire decision support tool that combines machine learning and large language models to assess fire behavior and recommend response actions. Using historical wildfire data, a Random Forest regression model is trained to predict fire spread rate based on key environmental and geographic factors, including latitude, longitude, temperature, relative humidity, wind speed, fuel type, and fire position on slope.

Users can input real-time sensor or observed wildfire conditions, which are preprocessed to match the trained model’s feature space. The system outputs a predicted fire spread rate along with model performance metrics. This prediction is then passed to a locally hosted LLM (Qwen via Ollama), which analyzes the conditions and generates clear, context-aware recommendations for firefighters and authorities, including risk assessment and suggested mitigation actions.

By integrating predictive modeling with AI-driven interpretation, this system supports faster, more informed decision-making during wildfire events.

# Technation.ino (Written by Damilola)
This code implements the embedded hardware control layer of the Firebreak AI prototype, responsible for real-time environmental sensing, visual feedback, and physical actuation at the edge. Using a DHT11 temperature and humidity sensor, the system continuously monitors ambient conditions while a servo motor performs constant sector scanning to simulate active wildfire surveillance.

The Arduino processes temperature data locally and compares it against a predefined fire-risk threshold. Under normal conditions, the system indicates safe operation using a green status LED while maintaining uninterrupted scanning behavior. When elevated temperatures are detected, the system transitions into an alert state: a red LED activates, and a blue LED begins blinking at a rate proportional to the detected temperature, providing an intuitive visual representation of increasing risk. Simultaneously, a high-pitched buzzer is triggered in sync with the blue LED to provide an audible alert.

The code is designed using non-blocking timing logic to ensure responsive sensor readings, smooth servo motion, and synchronized alert signals without performance delays. This embedded control system forms the “Body” of Firebreak AI, translating environmental data into immediate, interpretable physical feedback and enabling seamless integration with higher-level AI and decision-support components.
