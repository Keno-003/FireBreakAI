import numpy as np
import pandas as pd

np.random.seed(42)
N = 3000

#fake data, will be replaced with system that collects actual data sets
data = pd.DataFrame({
    "soil_moisture": np.random.uniform(0, 1, N),
    "temperature": np.random.uniform(10, 45, N),
    "humidity": np.random.uniform(10, 90, N),
    "wind_speed": np.random.uniform(0, 20, N),
    "ndvi": np.random.uniform(0.2, 0.9, N),
    "irrigation_on": np.random.choice([0, 1], N)
})

# Fire risk logic (THIS is the "domain knowledge")
risk_score = (
    (1 - data["soil_moisture"]) * 0.35 +
    (data["temperature"] / 45) * 0.25 +
    (1 - data["humidity"] / 100) * 0.2 +
    (data["wind_speed"] / 20) * 0.15 +
    (1 - data["ndvi"]) * 0.05
)

risk_score -= data["irrigation_on"] * 0.2

data["fire_risk"] = (risk_score > 0.6).astype(int)
data["fire_risk"] = data["fire_risk"].map({1: "High", 0: "low"})
print(data.head())

#prediction happens here
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

X = data.drop("fire_risk", axis=1)
y = data["fire_risk"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=8,
    random_state=42
)

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print(classification_report(y_test, y_pred))
