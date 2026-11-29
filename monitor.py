"""Simulate 14 days of production traffic and log drift metrics to MLflow."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
from pathlib import Path

from data import FEATURES, make_data
from psi import psi

reference = make_data(n=5000, seed=42)                     # what the model was trained on
model = mlflow.pyfunc.load_model("models:/loan-default@champion")
mlflow.set_experiment("loan-default-monitoring")
history = {"monthly_income_usd": [], "amount_usd": [], "late_payments": [], "mean_risk": [], "actual": []}

with mlflow.start_run(run_name="daily-drift-check"):
    for day in range(1, 15):
        # Incomes slowly fall and loan sizes rise over two weeks
        today = make_data(n=400, seed=100 + day, income_mean=400 - 8 * day, amount_high=5001)
        for feature in ["monthly_income_usd", "amount_usd", "late_payments"]:
            value = psi(reference[feature], today[feature])
            mlflow.log_metric(f"psi_{feature}", value, step=day)
            history[feature].append(value)
        mean_risk = float(model.predict(today[FEATURES])[:, 1].mean())
        mlflow.log_metric("mean_predicted_default", mean_risk, step=day)
        mlflow.log_metric("actual_default_rate", float(today.defaulted.mean()), step=day)
        history["mean_risk"].append(mean_risk)
        history["actual"].append(float(today.defaulted.mean()))
        print(f"day {day:>2}: income PSI={history['monthly_income_usd'][-1]:.3f}  "
              f"amount PSI={history['amount_usd'][-1]:.3f}  mean risk={mean_risk:.3f}")

    # One chart for the report: PSI per feature with the warning (0.1) and action (0.2) lines
    days = range(1, 15)
    fig, ax = plt.subplots(figsize=(8, 4))
    for feature in ["monthly_income_usd", "amount_usd", "late_payments"]:
        ax.plot(days, history[feature], marker="o", label=f"PSI {feature}")
    ax.axhline(0.1, color="orange", linestyle="--", label="warn 0.1")
    ax.axhline(0.2, color="red", linestyle="--", label="act 0.2")
    ax.set_xlabel("day"); ax.set_ylabel("PSI vs training data"); ax.set_title("14-day drift check (champion)")
    ax.legend(); fig.tight_layout()
    mlflow.log_figure(fig, "psi_chart.png")
    Path("evidence").mkdir(exist_ok=True)
    fig.savefig("evidence/drift_psi.png", dpi=120)
