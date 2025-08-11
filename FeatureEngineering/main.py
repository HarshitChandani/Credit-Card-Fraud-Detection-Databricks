from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from Utilities.DeltaUtils import DeltaTableOperations
from constants import HIVESTORE_ROOT,HIVESTORE_SCHEMA
from feature_runner import feature_run
from Utilities.utils import calculate_risk_score_by_weights
from feature_catalog import FEATURE_WEIGHTS

if __name__ == "__main__":
    
    transaction_delta_instance_df = DeltaTableOperations(
        spark=spark,
        table=f"{HIVESTORE_ROOT}.{HIVESTORE_SCHEMA}.bronze_bank_transactions"
    )
    transaction_df = transaction_delta_instance_df.readFromTable()

    configs = [
        {
            "root_name": "BankTransactions",
            "root_dataframe": transaction_df,
            "root_key": "CreditCardNumber",
            "features": ["HighTransactionFlag","GeographicalInconsistencyFlag"]
        }        
    ]

    for config in configs:
        df = feature_run(
            root_df = config["root_dataframe"],
            root_df_key = config["root_key"],
            required_features = config["features"]
        )
        result_df = calculate_risk_score_by_weights(
            dataframe=df, 
            feature_weights=FEATURE_WEIGHTS
        )
        deltaInstance = DeltaTableOperations(
            spark= spark,
            table=f"{HIVESTORE_ROOT}.{HIVESTORE_SCHEMA}.feature_{config['root_name']}"
        )
        deltaInstance.writeToTable(schema=None,data=result_df)