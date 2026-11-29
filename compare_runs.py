"""Experiment table and comparison chart for every run in the loan-default experiment."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
from pathlib import Path

runs = mlflow.search_runs(experiment_names=["loan-default"], order_by=["metrics.recall DESC"])
runs = runs[["run_id", "tags.mlflow.runName", "metrics.auc", "metrics.recall", "metrics.precision"]]
runs.columns = ["run_id", "run", "auc", "recall", "precision"]
print(runs.round(3).to_string(index=False))

Path("evidence").mkdir(exist_ok=True)
ax = runs.set_index("run")[["recall", "precision", "auc"]].plot.barh(figsize=(9, 4.5), width=0.8)
ax.set_xlim(0, 1)
ax.set_title("loan-default runs: recall, precision and AUC on the test set")
ax.invert_yaxis()
plt.tight_layout()
plt.savefig("evidence/compare_runs.png", dpi=120)
print("Saved evidence/compare_runs.png")
