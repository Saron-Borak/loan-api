"""Register the two best candidates under loan-default and give them the champion and challenger roles.

Business rule: a missed defaulter costs far more than a wrongly refused loan, so the champion is the run
with the highest recall among runs whose AUC is within 0.01 of the best run (ties: higher precision).
The challenger is the best run of the other model type, so the two roles test genuinely different models.
"""
import mlflow
from mlflow import MlflowClient

NAME = "loan-default"
client = MlflowClient()
runs = mlflow.search_runs(experiment_names=["loan-default"],
                          order_by=["metrics.recall DESC", "metrics.precision DESC"])
eligible = runs[runs["metrics.auc"] >= runs["metrics.auc"].max() - 0.01]
champion_run = eligible.iloc[0]
challenger_run = eligible[eligible["params.model"] != champion_run["params.model"]].iloc[0]

for role, run in [("champion", champion_run), ("challenger", challenger_run)]:
    mv = mlflow.register_model(f"runs:/{run.run_id}/model", NAME)
    m = {k: run[f"metrics.{k}"] for k in ("recall", "precision", "auc")}
    client.update_model_version(NAME, mv.version, description=(
        f"{role.capitalize()}: run {run['tags.mlflow.runName']} ({run.run_id}). "
        f"Test set: recall {m['recall']:.3f}, precision {m['precision']:.3f}, AUC {m['auc']:.3f}."))
    client.set_registered_model_alias(NAME, role, mv.version)

client.update_registered_model(NAME, description=(
    "Loan default model for the microfinance loan API. The API loads models:/loan-default@champion; "
    "@challenger is the next candidate under test."))
aliases = client.get_registered_model(NAME).aliases            # {"champion": "1", "challenger": "2"}
for mv in sorted(client.search_model_versions(f"name='{NAME}'"), key=lambda v: int(v.version)):
    roles = ",".join(a for a, v in aliases.items() if v == mv.version) or "-"
    print(f"version {mv.version}  @{roles:<10}  {mv.description}")
