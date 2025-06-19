from faker import Faker
from faker.providers import bank,company,credit_card,date_time,internet,phone_number,geo,address
from datetime import datetime
import pandas as pd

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

   def generateData(
         self,
         attributes: dict, 
         datasetLength: int
   ):
      data = []
      for _ in range(datasetLength):
         record = {}
         for key,func in attributes.items():
            record[key] = func(self.faker)
         data.append(record)
      
      return pd.DataFrame(data)

   def generateParentDependentChildData(
         self,
         parentDataset,
         childAttributes: dict,
         parentPrimaryKey: str,
         childForeignKey: str,
         datasetLength: int
   ):
      try:
         data = []
         if not isinstance(parentDataset,pd.DataFrame):
            raise TypeError(f"type of function argument 'parentDataset' is not a dataframe. ")

         parentDatasetPrimaryKeys = parentDataset[parentPrimaryKey].tolist()
         for _ in range(datasetLength):
            record = {}
            record[childForeignKey] = self.faker.random_element(elements=parentDatasetPrimaryKeys)
            for key,func in childAttributes.items():
               record[key] = func(self.faker)
         data.append(record)

         return pd.DataFrame(data)

      except TypeError as type_error:
         print(type_error)
      
if __name__ == "__main__":
  
   generator = SyntheticDataGenerator()
   
   attributes = {

      "Id": lambda f: f.uuid4(),
      # Credit card
      "CC_Expiry": lambda f: f.credit_card_expire(),
      "CC_Number": lambda f: f.credit_card_number(),
      "CC_Provider": lambda f: f.credit_card_provider(),
      "CC_Pin": lambda f: f.credit_card_security_code(),

      # Bank
      "Bank_AccountNumber": lambda f: f.bban(),
      "Bank_County": lambda f: f.bank_country(),
      "Bank_Code": lambda f: f.swift(length=4),

      # Phone
      "Phone_Number": lambda f: f.phone_number(),

      # Internet
      "Internet_IPAddress": lambda f: f.ipv4(),

      # Geo
      "Geo_Longitude": lambda f: f.longitude(),
      "Geo_Latitude": lambda f: f.latitude(),

      # Person
      "Person_Firstname": lambda f: f.first_name(),
      "Person_Lastname": lambda f: f.last_name(),
      "Person_gender": lambda f: f.passport_gender(),
      "Person_dob": lambda f: f.date_of_birth(minimum_age=15, maximum_age=90),

      # Address
      "Address_City": lambda f: f.city(),
      "Address_State": lambda f: f.state(),
      "Address_Country": lambda f: f.country(),
      "Address_StateAbbr": lambda f: f.state_abbr(),
      "Address_ZipCode": lambda f: f.zipcode(),

      # DateTime
      "DateTime_datetime": lambda f: f.date_time_between(
         start_date=datetime(2020, 1, 1),
         end_date=datetime(2025, 1, 1)
      ),

      "Amount": lambda f: f.pyfloat(left_digits=6,right_digits=2,positive=True)
   }

   customer_attribute = {
      "SSN": attributes["Id"],
      "CreditCardNumber": attributes["CC_Number"],
      "CreditCardExpiryDate": attributes["CC_Expiry"],
      "CreditCardProvider": attributes["CC_Provider"],
      "CreditCardPin": attributes["CC_Pin"],
      "FirstName": attributes["Person_Firstname"],
      "LastName": attributes["Person_Lastname"],
      "Gender": attributes["Person_gender"],
      "Date_Of_Birth": attributes["Person_dob"],
      "City": attributes["Address_City"],
      "State": attributes["Address_State"],
      "ZipCode": attributes["Address_ZipCode"]
   }
   

   customerDf = generator.generate_data(
      attributes=customer_attribute,
      datasetLength=100)

   transaction_attributes = {
      "TransactionId": attributes["Id"],
      "TransactionDateTime": attributes["DateTime_datetime"],
      "TransactionLongitude": attributes["Geo_Longitude"],
      "TransactionLatitude": attributes["Geo_Latitude"],
      "TransactionAmount": attributes["Amount"],
      "MerchantLatitude": attributes["Geo_Latitude"],
      "MerchantLongitude": attributes["Geo_Longitude"]
   }


   transactionDf = generator.generateParentDependentChildData(
      parentDataset = customerDf,
      childAttributes = transaction_attributes,
      parentPrimaryKey = "CreditCardNumber",
      childForeignKey = "CreditCardNumber",
      datasetLength = 200
   )



