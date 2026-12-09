
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Load datasets
ml_data = pd.read_csv("processed/ml_dataset.csv")
ready_data = pd.read_csv("processed/ml_ready_dataset.csv")

# Check row alignment
if len(ml_data) != len(ready_data):
    raise ValueError("The two datasets have different row counts.")

# Input features and target
X = ready_data.drop(columns=["binding_energy"])
y = ready_data["binding_energy"]

# Group samples by compound
groups = ml_data["compound_name"]

# Leave one complete compound out each time
logo = LeaveOneGroupOut()

actual = []
predicted = []

for train_idx, test_idx in logo.split(X, y, groups):

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]
    y_test = y.iloc[test_idx]

    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=3,
        min_samples_leaf=2,
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    actual.extend(y_test.tolist())
    predicted.extend(predictions.tolist())

# Evaluation
mae = mean_absolute_error(actual, predicted)
rmse = np.sqrt(mean_squared_error(actual, predicted))
r2 = r2_score(actual, predicted)

print("\nUNSEEN COMPOUND EVALUATION")
print("--------------------------")
print("Compounds tested:", groups.nunique())
print("Total predictions:", len(actual))
print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))
print("R2 Score:", round(r2, 4))

print("\nActual vs Predicted:")
print(pd.DataFrame({
    "Actual": actual,
    "Predicted": predicted
}).round(3).to_string(index=False))
