
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor

# Load prepared ML dataset
df = pd.read_csv("processed/ml_ready_dataset.csv")

# Identify the binding energy column
target_col = "binding_energy"

if target_col not in df.columns:
    print("Available columns:", df.columns.tolist())
    raise ValueError("Please check the binding energy column name.")

# Separate input features and target
X = df.drop(columns=[target_col])
y = df[target_col]

# Train Random Forest model
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=3,
    min_samples_leaf=2,
    random_state=42
)

model.fit(X, y)

# Calculate feature importance
importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

# Display top 15 features
print("\nTop 15 Important Features:")
print(importance.head(15).to_string(index=False))

# Save feature importance
importance.to_csv(
    "results/feature_importance.csv",
    index=False
)

# Plot top 15 features
top_features = importance.head(15).sort_values(
    by="Importance"
)

plt.figure(figsize=(9, 6))
plt.barh(
    top_features["Feature"],
    top_features["Importance"]
)

plt.xlabel("Importance Score")
plt.ylabel("Features")
plt.title("Random Forest Feature Importance")
plt.tight_layout()

plt.savefig("results/feature_importance.png")
plt.show()

print("\nFeature importance analysis completed!")
