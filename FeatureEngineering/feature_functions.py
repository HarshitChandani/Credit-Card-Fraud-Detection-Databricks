from pyspark.sql import DataFrame,Column,Window
from Utilities.utils import haversine_distance,spark_haversine_distance
from pyspark.sql import functions as F
from pyspark.sql import WindowSpec
from pyspark.sql.types import DoubleType
import numpy as np
from pyspark.errors import PySparkKeyError

def flag_high_transaction_value_by_credit_card(
   dataframe: DataFrame,
   groupByColumn: str,
   newColumnName: str
) -> DataFrame:
   '''
      Bell curve & 2 standard deviations
      The transactions fall in the center within 95% of the mean. 
      The 95% of the mean ( normal point ) can be flagged automatically. 
      It helps in rule based systems ( Before even use ML. )
   '''
   df_quantiles = dataframe \
      .groupBy(groupByColumn) \
      .agg(F.expr("percentile_approx(TransactionAmount, array(0.25, 0.75), 100)").alias("quantiles"))

   df_quantiles = df_quantiles \
      .withColumn("Q1", F.col("quantiles")[0]) \
      .withColumn("Q3", F.col("quantiles")[1]) \
      .withColumn("IQR", F.col("Q3") - F.col("Q1"))

   df = dataframe \
      .join(df_quantiles, on=groupByColumn,how="left") \
      .withColumn(newColumnName,F.when(F.col("TransactionAmount") > (F.col("Q3") + 1.5 * F.col("IQR")), 1).otherwise(0)) \
      .drop("Q1","Q3","IQR","quantiles")

   return df

def flag_geographical_inconsistency_by_credit_card(
   dataframe: DataFrame,
   groupByColumn: str,
   newColumnName: str
) -> DataFrame:
   '''
      This feature checks if the current transaction happened far away from the last known location of the same customer. 

      Example:
         Transaction A: 10:00 AM in delhi
         Transaction B: 10:45 AM in mumbai

         Time difference is 45 minutes, but the distance is 1400 km.
         Possibility of fraud is high as it is not possible to travel that distance in that time window.
   '''
   windowSpec = Window.partitionBy(groupByColumn).orderBy("TransactionDateTime")
   df_updated = (
      dataframe.filter(
         (F.col("TransactionLatitude").isNotNull()) |
         (F.col("TransactionLongitude").isNotNull())
      ).withColumns({
         "PrevTransactionLatitude":   F.lag(F.col("TransactionLatitude"),1).over(windowSpec),
         "PrevTransactionLongitude":  F.lag(F.col("TransactionLongitude"),1).over(windowSpec),
         "PrevTransactionDateTime":   F.lag(F.col("TransactionDateTime"),1).over(windowSpec),
         "TransactionTimeDifference": F.timestamp_diff(
            unit="hour",
            start=F.col("PrevTransactionDateTime"),
            end=F.col("TransactionDateTime"))
      })
   )
   df_cal_distance = spark_haversine_distance(df_updated,F.col("TransactionLatitude"),F.col("TransactionLongitude"),F.col("PrevTransactionLatitude"),F.col("PrevTransactionLongitude"))
   df = df_cal_distance \
      .withColumn("RequiredSpeed",F.col("Distances") / F.col("TransactionTimeDifference")) \
      .withColumn(newColumnName,F.when((F.col("RequiredSpeed") > 100) & (F.col("TransactionTimeDifference") > 0), 1).otherwise(0)) \
      .drop("PrevTransactionLatitude","PrevTransactionLongitude","PrevTransactionDateTime","TransactionTimeDifference","Distances","RequiredSpeed") 

   return df
