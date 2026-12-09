
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyRegressor

# Load prepared features
df = pd.read_csv("processed/ml_ready_dataset.csv")

# Separate inputs and output
X = df.drop(columns=["binding_energy"])
y = df["binding_energy"]

# Define Random Forest model
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=3,
    min_samples_leaf=2,
    random_state=42
)

# Leave-One-Out Cross Validation
loo = LeaveOneOut()

predictions = cross_val_predict(
    model,
    X,
    y,
    cv=loo
)

# Evaluate model
mae = mean_absolute_error(y, predictions)
rmse = np.sqrt(mean_squared_error(y, predictions))
r2 = r2_score(y, predictions)

print("\n========== RANDOM FOREST RESULTS ==========")
print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))
print("R2 Score:", round(r2, 4))

# Compare with a simple baseline
baseline = DummyRegressor(strategy="mean")
baseline_predictions = cross_val_predict(
    baseline,
    X,
    y,
    cv=loo
)

baseline_mae = mean_absolute_error(y, baseline_predictions)

print("\n========== BASELINE COMPARISON ==========")
print("Baseline MAE:", round(baseline_mae, 4))
print("Random Forest MAE:", round(mae, 4))

# Save actual and predicted values
results = pd.DataFrame({
    "Actual_Binding_Energy": y,
    "Predicted_Binding_Energy": predictions
})

results.to_csv("results/ml_predictions.csv", index=False)

print("\nPredictions saved to results/ml_predictions.csv")
