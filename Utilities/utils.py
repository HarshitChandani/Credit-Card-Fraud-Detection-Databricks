import numpy as np
from pyspark.sql.functions import col,acos,sin,cos,radians,round,lit,udf,sum
from pyspark.sql.types import DoubleType
from pyspark.sql import DataFrame,Column
from functools import reduce

@udf(useArrow=True,returnType=DoubleType())
def haversine_distance(latitude1,longitude1,latitude2,longitude2):
   R = 6371  # Earth radius in km

   latitude1 = float(latitude1)
   longitude1 = float(longitude1)
   latitude2 = float(latitude2)
   longitude2 = float(longitude2)
   
   lat1, lon1, lat2, lon2 = map(np.radians, [latitude1, longitude1, latitude2, longitude2])
   dlat = lat2 - lat1
   dlon = lon2 - lon1
   a = np.sin(dlat/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
   return 2 * R * np.arcsin(np.sqrt(a))

def spark_haversine_distance(dataframe: DataFrame,latitude1Column: Column, longitude1Column: Column, latitude2Column: Column, longitude2Column: Column)-> DataFrame:
   df = dataframe.withColumn("Distances", \
         round(
            (acos((sin(radians(latitude1Column)) * sin(radians(latitude2Column))) + \
            ((cos(radians(latitude1Column)) * cos(radians(latitude2Column))) * \
            (cos(radians(longitude1Column) - radians(longitude2Column))))) * lit(6371.0)), 4)
         )
   return df

def parse_datafame_to_dynamic_sql_expression(feature_map: dict) -> str:
    """
    Generates a dynamic SQL-like join expression using PySpark temporary views and Common Table Expressions (CTEs).

    Parameters:
    -----------
    feature_map : dict
        A dictionary where each key is the alias of a root table and the value is another dictionary
        containing:
            - 'root_dataframe': The primary PySpark DataFrame to join from.
            - 'root_key': The join key on the root DataFrame.
            - 'feature_dfs': A dictionary with alias:DataFrame pairs of additional DataFrames to join.

    Returns:
    --------
    str
        A SQL string with CTE-style joins.
    """

    sql_expressions = []

    for key, value in feature_map.items():
        parent_table_alias = key
        root_df = value['root_dataframe']
        join_key = value['root_key']
        feature_dfs = value['feature_dfs']

        # Register root table
        root_df.createOrReplaceTempView(parent_table_alias)
        
        # Register all feature tables
        for alias, table in feature_dfs.items():
            table.createOrReplaceTempView(alias)

        # Start building SQL
        query = f"WITH {parent_table_alias}_cte AS (\n    SELECT * FROM {parent_table_alias}\n)\n"

        for alias in feature_dfs.keys():
            query += f", {alias}_cte AS (\n    SELECT * FROM {alias}\n)\n"

        query += f"SELECT * FROM {parent_table_alias}_cte\n"

        for alias in feature_dfs.keys():
            query += f"LEFT JOIN {alias}_cte ON {parent_table_alias}_cte.{join_key} = {alias}_cte.{join_key}\n"

        sql_expressions.append(query.strip())

    return "\n\n".join(sql_expressions)

def calculate_risk_score_by_weights(dataframe: DataFrame,feature_weights: dict) -> DataFrame:
    df_cols      = dataframe.columns
    all_features = list(feature_weights.keys())
    features_in_dataframe = list(set(df_cols) & set(all_features))
    
    risk_score_col = reduce(
        lambda a,b: a+b,
        [col(c) * lit(feature_weights.get(c)) for c in features_in_dataframe]
    )
    
    features_df = dataframe.withColumn("RiskScore",risk_score_col)
    return features_df