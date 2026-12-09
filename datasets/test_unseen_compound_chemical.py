
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.dummy import DummyRegressor

# Load enhanced dataset
df = pd.read_csv("processed/ml_dataset_enhanced.csv")

# Six chemical descriptors
chemical_features = [
    "compound_molecular_weight",
    "logp",
    "hbd",
    "hba",
    "tpsa",
    "rotatable_bonds"
]

# Include target identity so the model knows which protein is being tested
target_features = pd.get_dummies(
    df["target_gene"], prefix="target", dtype=int
)

X = pd.concat(
    [df[chemical_features], target_features],
    axis=1
)

y = df["binding_energy"]
groups = df["compound_name"]

# Leave one complete compound out at a time
cv = LeaveOneGroupOut()

model = RandomForestRegressor(
    n_estimators=100,
    max_depth=3,
    min_samples_leaf=2,
    random_state=42
)

predictions = cross_val_predict(
    model, X, y, cv=cv, groups=groups
)

# Evaluate model
mae = mean_absolute_error(y, predictions)
rmse = np.sqrt(mean_squared_error(y, predictions))
r2 = r2_score(y, predictions)

# Baseline comparison
baseline = DummyRegressor(strategy="mean")

baseline_predictions = cross_val_predict(
    baseline, X, y, cv=cv, groups=groups
)

baseline_mae = mean_absolute_error(y, baseline_predictions)

print("UNSEEN COMPOUND CHEMICAL MODEL")
print("--------------------------------")
print("Records:", len(df))
print("Unique compounds:", groups.nunique())
print("Features:", X.shape[1])
print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))
print("R2 Score:", round(r2, 4))
print("Baseline MAE:", round(baseline_mae, 4))

# Save predictions
results = pd.DataFrame({
    "Compound": groups,
    "Target": df["target_gene"],
    "Actual_Binding_Energy": y,
    "Predicted_Binding_Energy": predictions
})

results.to_csv(
    "results/unseen_compound_predictions.csv",
    index=False
)

print("\nPredictions saved successfully!")
