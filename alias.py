"""Point an alias of loan-default at a version, e.g.  python alias.py champion 2   (used for rollback)."""
import sys
from mlflow import MlflowClient

alias, version = sys.argv[1], sys.argv[2]
client = MlflowClient()
before = client.get_model_version_by_alias("loan-default", alias).version
client.set_registered_model_alias("loan-default", alias, version)
print(f"loan-default@{alias}: version {before} -> version {version}")
