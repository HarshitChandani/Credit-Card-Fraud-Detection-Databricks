from pyspark.sql import DataFrame
from Utilities.utils import haversine_distance
from pyspark.sql import functions as F

def flag_high_transaction_value(dataframe: DataFrame) -> DataFrame:
   '''
      Bell curve & 2 standard deviations
      The transactions fall in the center within 95% of the mean. 
      The 95% of the mean ( normal point ) can be flagged automatically. 
      It helps in rule based systems ( Before even use ML. )
   '''
   quantiles = dataframe.groupBy("CreditCardNumber").agg(F.expr("percentile_approx(TransactionAmount, array(0.25, 0.75), 100)").alias("quantiles")
    )
   quantiles = quantiles.withColumn("Q1", F.col("quantiles")[0]) \
                        .withColumn("Q3", F.col("quantiles")[1]) \
                        .withColumn("IQR", F.col("Q3") - F.col("Q1")) \
                        .drop("quantiles")
    
   df = dataframe.join(quantiles, on="CreditCardNumber", how="left")
   df = df.withColumn(
        "high_transaction_flag",
        F.when(F.col("TransactionAmount") > (F.col("Q3") + 1.5 * F.col("IQR")), 1).otherwise(0)
    )
   return df

def flag_geographical_inconsistency(dataframe: DataFrame) -> DataFrame:
   '''
      This feature checks if the current transaction happened far away from the last known location of the same customer, in an unrealistic time window. 
      Example:
         Transaction A: 10:00 AM in delhi
         Transaction B: 10:45 AM in mumbai

         Time difference is 45 minutes, but the distance is 1400 km.
         Possibility of fraud is high.
   '''
   dataframe = dataframe.sort_values(by=['cc_num', 'trans_date_trans_time'])
   dataframe["trans_date_trans_time"] = pd.to_datetime(dataframe["trans_date_trans_time"])
   dataframe['prev_lat'] = dataframe.groupby('cc_num')['lat'].shift(1)
   dataframe['prev_long'] = dataframe.groupby('cc_num')['long'].shift(1)
   dataframe['prev_time'] = dataframe.groupby('cc_num')['trans_date_trans_time'].shift(1)
   dataframe['time_diff_hrs'] = (dataframe['trans_date_trans_time'] - dataframe['prev_time']).dt.total_seconds() / 3600
   dataframe["distance_km"] = haversine_distance(dataframe['lat'], dataframe['long'], dataframe['prev_lat'], dataframe['prev_long'])
   # Assume average human travel speed max = 900 km/h (by flight)
   dataframe['required_speed'] = dataframe['distance_km'] / dataframe['time_diff_hrs']
   # Flag: speed required > 900 km/h (or NaN safe check)
   dataframe['geo_inconsistency_flag'] = ((dataframe['required_speed'] > 900) & (dataframe['time_diff_hrs'] > 0)).astype(int)
   return dataframe