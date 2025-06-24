from pyspark.sql import SparkSession,DataFrame
from pyspark.sql.utils import AnalysisException

class DeltaTableOperations:
    
    def __init__(self, spark: SparkSession,table: str):
       
        self.table = table
    
    def writeToTable(self,spark:SparkSession,schema,data: list[dict[str,str]],mode: str = "append")-> bool:
        
        try:
            df = spark.createDataFrame(data=data,schema=schema)
            df.write.format("delta").mode(mode).saveAsTable(self.table)
            return True
        except Exception as exception:
            print(exception)
            return False

    def readFromTable(self,spark:SparkSession) -> DataFrame:
        
        try:
            df = spark.table(self.table)
            return df
        except Exception as exception:
            print(exception)