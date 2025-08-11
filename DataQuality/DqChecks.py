from databricks.labs.dqx.profiler.profiler import DQProfiler
from databricks.labs.dqx.profiler.generator import DQGenerator
from databricks.labs.dqx.engine import DQEngine
from databricks.sdk import WorkspaceClient
from DqRulesTablesMappings import mappings
from pyspark.sql import DataFrame
from datetime import datetime
from constants import DQ_QUARANTINE_RESULT_PATH,DQ_RULES_YML_PATH
import os
from pyspark.sql import SparkSession
from pyspark.dbutils import DBUtils
from databricks.labs.dqx.config import OutputConfig

class DqChecks:
    def __init__(self):

        self.__workspace_client = WorkspaceClient()
        self.__engine = DQEngine(self.__workspace_client)
        self.__spark  = SparkSession.getActiveSession()
        self.__dbutils = DBUtils(spark=self.__spark)
    
    def __loadTable(self,table: str) -> DataFrame:

        return self.__spark.read.table(f"hive_metastore.default.{table}")

    def __loadDqCheck(self,table:str) -> list:

        dq_check_yml_file = mappings[table]
        return self.__engine.load_checks_from_workspace_file(workspace_path=f"{DQ_RULES_YML_PATH}{dq_check_yml_file}")
    
    def __addDqMetadata(self):
        pass

    def __saveQuarantineDqResultsInJson(self,df: DataFrame,table: str):

        format = "json"
        root_name = os.path.basename(os.path.dirname(os.getcwd()))
        root_path = f"{DQ_QUARANTINE_RESULT_PATH}{root_name}"
        date_part = datetime.now().date()
        directory_path = f"{root_path}/{date_part}/{table}/"
        try:
            files = self.__dbutils.fs.ls(directory_path)
            count_file_in_directory = len(files)
        except Exception as e:
            if 'java.io.FileNotFoundException' in str(e):
                self.__dbutils.fs.mkdirs(directory_path)
                count_file_in_directory = 0
            else:
                raise e
        
        final_path = f"{directory_path}/{table}_run_{count_file_in_directory}.{format}"
        return df.write.format(format).save(final_path)

    def __saveValidDqResultsInDelta(self,df: DataFrame,table:str,mode: str):
        
        self.__engine.save_results_in_table(
            output_df=df,
            output_config=OutputConfig(
                location=table,
                mode=mode,
                options={"mergeSchema": "true"}
            )
        )
        
    def checkTableExistForDq(self, tables: set):

        set_mappings = set(mappings.keys())
        invalid_difference_tables_for_dq = tables - set_mappings
        valid_intersection_tables_for_dq = tables & set_mappings
        return valid_intersection_tables_for_dq, invalid_difference_tables_for_dq
    
    def validateDqCheck(self,checks: list) -> bool:

        return self.__engine.validate_checks(checks)

    def runDqChecks(self, tables: set):
          
        dq_test_metadata = []
        for table in tables:
            dq_checks = self.__loadDqCheck(table=table)
            if self.validateDqCheck(dq_checks):
                dataframe = self.__loadTable(table=table)
                valid_df,quarantine_df = self.__engine.apply_checks_by_metadata_and_split(df=dataframe,checks=dq_checks)
                self.__saveQuarantineDqResultsInJson(df=quarantine_df,table=table)
                self.__saveValidDqResultsInDelta(df=valid_df,table=f"bronze_{table}",mode="append")
