from feature_catalog import FEATURE_REGISTRY
from pyspark.errors import PySparkKeyError
from pyspark.sql import DataFrame,Column
from pyspark.sql.functions import broadcast

def feature_run(
    root_df: DataFrame,
    root_df_key: Column | str,
    required_features: list[str]
):
    df = root_df
    for feature in required_features:
        feature_func = FEATURE_REGISTRY.get(feature)

        if feature_func is None:
            raise ValueError(f"Feature function for {feature} not found in feature registry.")

        new_feature_col_name = feature
        df = feature_func(
            dataframe     = df,
            groupByColumn = root_df_key,
            newColumnName = new_feature_col_name
        )
    return df