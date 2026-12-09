
import matplotlib.pyplot as plt
import numpy as np

# Model names
models = [
    "Original Random Forest",
    "Enhanced Random Forest",
    "Unseen Compound Model"
]

# Evaluation results
mae = [0.7084, 0.6956, 0.8272]
rmse = [1.0164, 1.0121, 1.0909]
r2 = [0.4890, 0.4933, 0.4114]

# Create three comparison graphs
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

metrics = [
    (mae, "MAE", "Lower is better"),
    (rmse, "RMSE", "Lower is better"),
    (r2, "R2 Score", "Higher is better")
]

for ax, (values, title, note) in zip(axes, metrics):
    bars = ax.bar(models, values)
    ax.set_title(title + "\n" + note)
    ax.set_ylabel("Score")
    ax.tick_params(axis="x", rotation=25)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.4f}",
            ha="center",
            va="bottom"
        )

plt.suptitle("Machine Learning Model Performance Comparison")
plt.tight_layout()

plt.savefig("results/model_performance_comparison.png")
plt.show()

print("Model comparison graph saved successfully!")

