from databricks.labs.dqx.profiler.profiler import DQProfiler
from databricks.labs.dqx.profiler.generator import DQGenerator
from databricks.labs.dqx.engine import DQEngine
from databricks.sdk import WorkspaceClient

bank_customer_df = spark.read.table("hive_metastore.default.bank_customers")

ws = WorkspaceClient()
dq_engine = DQEngine(ws)

bank_customers_profile = dq_engine.load_checks_from_workspace_file(workspace_path="/Workspace/Users/harshit.chandani@celebaltech.com/CC-FraudDetection/DataQuality/Rules/bank_customers.yml")
print(dq_engine.validate_checks(bank_customers_profile).has_errors)

# valid_df,quarantine_df = dq_engine.apply_checks_by_metadata_and_split(bank_customer_df,bank_customers_profile)
# valid_df.display()
# quarantine_df.display()