from DqChecks import DqChecks
import sys
import json

if __name__ == "__main__":
    try:

        cmd_arguments = sys.argv
        task_name = sys.argv[1]
        
        if sys.argv[2] is None or len(sys.argv[2]) == 0:
            dbutils.notebook.exit("DQ checks skipped as no tables is available for the checks. ")
        
        ingested_tables = json.loads(sys.argv[2])
        dq = DqChecks()
        available_tables,unavailables_tables = dq.checkTableExistForDq(tables=set(ingested_tables))

        dq.runDqChecks(tables=available_tables)
        
        
        print(f"These tables are not available for data quality checks {unavailables_tables}")

    except Exception as e:
        raise e
    