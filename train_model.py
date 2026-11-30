import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

print("Generating synthetic training data...")
# 1. Generate 1000 rows of fake historical data
np.random.seed(42)
n_samples = 1000

# Features matching your HTML form
temperature = np.random.uniform(15, 40, n_samples)
humidity = np.random.uniform(30, 90, n_samples)
wind_speed = np.random.uniform(0, 15, n_samples)
usage_1h = np.random.uniform(1, 5, n_samples)
usage_24h = np.random.uniform(1, 5, n_samples)
usage_168h = np.random.uniform(1, 5, n_samples)

# Create a formula for the target (Prediction)
# Example: Base usage + temp effect + humidity effect + noise
target = (0.5 * usage_1h) + (0.2 * usage_24h) + (0.1 * usage_168h) + \
         (0.05 * temperature) + (0.01 * humidity) + np.random.normal(0, 0.2, n_samples)

# Create a DataFrame
df = pd.DataFrame({
    'temp': temperature,
    'humidity': humidity,
    'wind_speed': wind_speed,
    'usage_1h': usage_1h,
    'usage_24h': usage_24h,
    'usage_168h': usage_168h,
    'target': target
})

# 2. Separate Features (X) and Target (y)
X = df[['temp', 'humidity', 'wind_speed', 'usage_1h', 'usage_24h', 'usage_168h']]
y = df['target']

# 3. Train the Random Forest Model
print("Training Random Forest Regressor...")
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# 4. Save the model
os.makedirs('models_saved', exist_ok=True)
model_path = 'models_saved/energy_model.pkl'
joblib.dump(model, model_path)

print(f"✅ Model successfully trained and saved to {model_path}")