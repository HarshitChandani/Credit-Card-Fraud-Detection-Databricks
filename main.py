from DataGeneration.CC_DataGeneration import SyntheticDataGenerator
from Utilities.DeltaUtils import DeltaTableOperations
from Models import CustomerModel,TransactionModel

if __name__ == "__main__":
   
   try:

      generator = SyntheticDataGenerator()
      
      customer_attribute = {
         "SSN": generator.getFakerAttribute(key="Id"),
         "CreditCardNumber": generator.getFakerAttribute(key="CreditCard_Number"),
         "CreditCardExpiryDate": generator.getFakerAttribute(key="CreditCard_Expiry"),
         "CreditCardProvider": generator.getFakerAttribute(key="CreditCard_Provider"),
         "CreditCardPin": generator.getFakerAttribute(key="CreditCard_Pin"),
         "FirstName": generator.getFakerAttribute(key="Person_Firstname"),
         "LastName": generator.getFakerAttribute(key="Person_Lastname"),
         "Gender": generator.getFakerAttribute(key="Person_gender"),
         "Date_Of_Birth": generator.getFakerAttribute(key="Person_dob"),
         "City": generator.getFakerAttribute(key="Address_City"),
         "State": generator.getFakerAttribute(key="Address_State"),
         "ZipCode": generator.getFakerAttribute(key="Address_ZipCode")
      }
         
      transaction_attributes = {
         "TransactionId": generator.getFakerAttribute(key="Id"),
         "TransactionDateTime": generator.getFakerAttribute(key="DateTime_datetime"),
         "TransactionLongitude": generator.getFakerAttribute(key="Geo_Longitude"),
         "TransactionLatitude": generator.getFakerAttribute(key="Geo_Latitude"),
         "TransactionAmount": generator.getFakerAttribute(key="Amount"),
         "MerchantLatitude": generator.getFakerAttribute(key="Geo_Latitude"),
         "MerchantLongitude": generator.getFakerAttribute(key="Geo_Longitude")
      }

      customerParentDict = generator.generateData(attributes=customer_attribute,datasetLength=100)
      transactionChildDict = generator.generateParentDependentChildData(
         parentData=customerParentDict,
         childAttributes=transaction_attributes,
         parentPrimaryKey="CreditCardNumber",
         childForeignKey="CreditCardNumber",
         datasetLength=200
      )

      customerDeltaInstance = DeltaTableOperations(spark=spark,table="bank_customers")
      transactionDeltaInsance = DeltaTableOperations(spark=spark,table="bank_transactions")
      if (customerDeltaInstance.writeToTable(schema=CustomerModel.schema,data=customerParentDict,mode="append")):
         transactionDeltaInsance.writeToTable(schema=TransactionModel.schema,data=transactionChildDict,mode="append")

   except Exception as exception:
      print(exception)