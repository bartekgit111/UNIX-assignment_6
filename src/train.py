import json
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

train = pd.read_csv("data/processed/train.csv")
test = pd.read_csv("data/processed/test.csv")

X_train = train.drop(columns=["mpg"])
y_train = train["mpg"]
X_test = test.drop(columns=["mpg"])
y_test = test["mpg"]

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

pred = model.predict(X_test)
metrics = {
    "mae": round(mean_absolute_error(y_test, pred), 4),
    "rmse": round(float(np.sqrt(mean_squared_error(y_test, pred))), 4),
    "r2": round(r2_score(y_test, pred), 4),
}

joblib.dump(model, "models/model.pkl")
with open("metrics.json", "w") as f:
    json.dump(metrics, f, indent=4)

print(metrics)
