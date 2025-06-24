from faker import Faker
from faker.providers import bank,company,credit_card,date_time,internet,phone_number,geo,address
from pandas import DataFrame
from DataGeneration.CC_DataAttributes import attributes
from typing import Any

class SyntheticDataGenerator:
   
   def __init__(self):

      self.faker = Faker()
      self.faker.add_provider(bank)
      self.faker.add_provider(company)
      self.faker.add_provider(credit_card)
      self.faker.add_provider(date_time)
      self.faker.add_provider(internet)
      self.faker.add_provider(phone_number)
      self.faker.add_provider(geo)
      self.faker.add_provider(address)

   def getFakerAttribute(self,key: str):
      
      try:
         if (key is None) or (key not in attributes.keys()):
            raise KeyError(f'Invalid Key: {key}')
      
         return attributes[key]

      except Exception as e:
         print(e)

   def generateData(
         self,
         attributes: dict, 
         datasetLength: int
   ) -> dict[str,Any]:
      
      data = []
      for _ in range(datasetLength):
         record = {}
         for key,func in attributes.items():
            record[key] = func(self.faker)
         data.append(record)      
      return data

   def generateParentDependentChildData(
         self,
         parentData: dict,
         childAttributes: dict,
         parentPrimaryKey: str,
         childForeignKey: str,
         datasetLength: int
   ) -> dict[str,Any]:
         
         data = []
         pandas_parentDataset = DataFrame(parentData)
         parentDatasetPrimaryKeys = pandas_parentDataset[parentPrimaryKey].tolist()

         for _ in range(datasetLength):
            record = {}
            record[childForeignKey] = self.faker.random_element(elements=parentDatasetPrimaryKeys)
   
            for key,func in childAttributes.items():
               record[key] = func(self.faker)
            data.append(record)

         return data