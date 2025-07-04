from CC_DataGeneration import SyntheticDataGenerator
from Utilities.DeltaUtils import DeltaTableOperations
from Models import CustomerModel,TransactionModel
from CC_DatasetMappings import mappings

if __name__ == "__main__":
   
   try:
      generator = SyntheticDataGenerator()
      
      print("Data Generation in process...")
      
      dataset_dict = dict()
      data_ingested_tables = list()

      for key,value in mappings.items():
         if value["parent_table"] is None:
            dataset_dict[key] = generator.generateData(attributes = value["attributes"],datasetLength=value["length"])
         elif value["parent_table"] is not None:
            dataset_dict[key] = generator.generateParentDependentChildData(
               parentData = dataset_dict[value["parent_table"]],
               childAttributes=value["attributes"],
               parentPrimaryKey=value["parent_table_pk"],
               childForeignKey=value["parent_table_fk"],
               datasetLength=value["length"]
            )
         deltaTableInstance = DeltaTableOperations(spark=spark,table=key)
         deltaTableInstance.writeToTable(schema=value["model"],data=dataset_dict[key],mode="append")
         data_ingested_tables.append(key)
         dbutils.jobs.taskValues.set(key="data_ingested_tables",value=data_ingested_tables)
         

      print("Data Generated successfully...")

   except Exception as exception:
      print(exception)