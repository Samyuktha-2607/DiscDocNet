
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("results/enhanced_ml_predictions.csv")

actual = df["Actual_Binding_Energy"]
predicted = df["Predicted_Binding_Energy"]

plt.figure(figsize=(8, 6))

plt.scatter(actual, predicted)

plt.plot(
    [actual.min(), actual.max()],
    [actual.min(), actual.max()],
    linestyle="--"
)

plt.xlabel("Actual Binding Energy")
plt.ylabel("Predicted Binding Energy")
plt.title("Enhanced Random Forest: Actual vs Predicted")

plt.grid(True)
plt.tight_layout()

plt.savefig("results/enhanced_actual_vs_predicted.png")
plt.show()

print("Enhanced prediction graph saved successfully!")

