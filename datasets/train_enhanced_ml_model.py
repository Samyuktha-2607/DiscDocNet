
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.dummy import DummyRegressor

# Load enhanced dataset
df = pd.read_csv("processed/enhanced_ml_ready_dataset.csv")

X = df.drop(columns=["binding_energy"])
y = df["binding_energy"]

# Random Forest
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=3,
    min_samples_leaf=2,
    random_state=42
)

# Leave-One-Out Cross Validation
loo = LeaveOneOut()

predictions = cross_val_predict(
    model, X, y, cv=loo
)

# Evaluation
mae = mean_absolute_error(y, predictions)
rmse = np.sqrt(mean_squared_error(y, predictions))
r2 = r2_score(y, predictions)

# Baseline comparison
baseline = DummyRegressor(strategy="mean")
baseline_predictions = cross_val_predict(
    baseline, X, y, cv=loo
)

baseline_mae = mean_absolute_error(y, baseline_predictions)

print("\nENHANCED RANDOM FOREST RESULTS")
print("--------------------------------")
print("Records:", len(df))
print("Features:", X.shape[1])
print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))
print("R2 Score:", round(r2, 4))
print("Baseline MAE:", round(baseline_mae, 4))

# Save predictions
results = pd.DataFrame({
    "Actual_Binding_Energy": y,
    "Predicted_Binding_Energy": predictions
})

results.to_csv(
    "results/enhanced_ml_predictions.csv",
    index=False
)

print("\nPredictions saved successfully!")
