# Co-Creators

# spread_rate.py (Written by Zazinye, Onakeno, and Onami)
This code implements an end-to-end wildfire decision support tool that combines machine learning and large language models to assess fire behavior and recommend response actions. Using historical wildfire data, a Random Forest regression model is trained to predict fire spread rate based on key environmental and geographic factors, including latitude, longitude, temperature, relative humidity, wind speed, fuel type, and fire position on slope.

Users can input real-time sensor or observed wildfire conditions, which are preprocessed to match the trained model’s feature space. The system outputs a predicted fire spread rate along with model performance metrics. This prediction is then passed to a locally hosted LLM (Qwen via Ollama), which analyzes the conditions and generates clear, context-aware recommendations for firefighters and authorities, including risk assessment and suggested mitigation actions.

By integrating predictive modeling with AI-driven interpretation, this system supports faster, more informed decision-making during wildfire events.
