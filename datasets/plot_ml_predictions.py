
import pandas as pd
import matplotlib.pyplot as plt

# Load prediction results
df = pd.read_csv("results/ml_predictions.csv")

# Actual vs predicted plot
plt.figure(figsize=(7, 6))

plt.scatter(
    df["Actual_Binding_Energy"],
    df["Predicted_Binding_Energy"]
)

# Perfect prediction reference line
minimum = min(
    df["Actual_Binding_Energy"].min(),
    df["Predicted_Binding_Energy"].min()
)

maximum = max(
    df["Actual_Binding_Energy"].max(),
    df["Predicted_Binding_Energy"].max()
)

plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    linestyle="--"
)

plt.xlabel("Actual Binding Energy")
plt.ylabel("Predicted Binding Energy")
plt.title("Actual vs Predicted Binding Energy")
plt.grid(True)
plt.tight_layout()

plt.savefig("results/actual_vs_predicted.png")
plt.show()

print("Prediction comparison graph saved!")
