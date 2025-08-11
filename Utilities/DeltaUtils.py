from pyspark.sql import SparkSession,DataFrame
from pyspark.sql.utils import AnalysisException
from delta import DeltaTable

class DeltaTableOperations:
    
    def __init__(self, spark: SparkSession,table: str):
        self.table = table
        self.spark = spark

    def isTableExists(self) -> bool:
        try:
            self.spark.table(self.table)
            return True
        except AnalysisException:
            return False

    def writeToTable(
    self, schema, data: list[dict[str, str]] | DataFrame, mode: str = "append"
) -> bool:
        try:
            # Always set df
            if isinstance(data, DataFrame):
                df = data
            else:
                df = self.spark.createDataFrame(data=data, schema=schema)

            if not self.isTableExists():
                df.write.format("delta").mode("overwrite").saveAsTable(self.table)
            else:
                df.write.format("delta").mode(mode).saveAsTable(self.table)

            return True
        except Exception as exception:
            raise exception

    def readFromTable(self) -> DataFrame:  
        
        try:
            df = self.spark.table(self.table)
            return df
        except Exception as exception:
            raise exception