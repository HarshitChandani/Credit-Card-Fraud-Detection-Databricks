from databricks.labs.dqx.profiler.profiler import DQProfiler
from databricks.labs.dqx.profiler.generator import DQGenerator
from databricks.labs.dqx.engine import DQEngine
from databricks.sdk import WorkspaceClient
from DqRulesTablesMappings import mappings
from pyspark.sql import Dataframe

class DqChecks:
    def __init__(self):
        self.__workspace_client = WorkspaceClient()
        self.__engine = DQEngine(self.__workspace_client)
        self.__spark  = spark
    
    def __loadTable(self,table: str) -> Dataframe:
        return self.__spark.read.table(f"hive_metastore.default.{table}")

    def __loadDqCheck(self,table:str) -> list:
        dq_check_yml_file_path = mappings[table]
        return self.__engine.load_checks_from_workspace_file(workspace_path=dq_check_yml_file_path)

    def checkTableExistForDq(self, tables: set):
        set_mappings = set(mappings.keys())
        hive_metastore = invalid_difference_tables_for_dq = tables - set_mappings
        valid_intersection_tables_for_dq = tables & set_mappings
        return valid_intersection_tables_for_dq, invalid_difference_tables_for_dq
    
    def validateDqCheck(self,checks: list) -> bool:
        return self.__engine.validate_checks(checks)

    def runDqChecks(self, tables: set):
        dq_test_metadata = []
        for table in tables:
            dq_checks = self.__loadDqCheck(table=table)
            validate_checks_status = self.validateDqCheck(dq_checks)
            if not validate_checks_status.has_errors: 
                dataframe = self.__loadTable(table=table)
                valid_df,quarantine_df = self.__engine.apply_checks_by_metadata_and_split(df=dataframe,checks=dq_checks)
                self.__engine.save_results_in_table(quarantine_df=quarantine_df,quarantine_table="hive_metastore.default.quarantine_table")