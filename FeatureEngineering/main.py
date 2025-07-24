from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from features import flag_high_transaction_value,flag_geographical_inconsistency

bank_transactions = spark.table("hive_metastore.default.bank_transactions")
df = flag_high_transaction_value(bank_transactions)
df.display()