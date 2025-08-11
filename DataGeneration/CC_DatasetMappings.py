from CC_DataGeneration import SyntheticDataGenerator
from Models import CustomerModel,TransactionModel

generator = SyntheticDataGenerator()
mappings = {
    "bank_customers": {
        "length": 500,
        "attributes": {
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
        },
        "parent_table": None,
        "parent_table_pk": None,
        "parent_table_fk": None,
        "model": CustomerModel.schema
    },
    "bank_transactions": {
        "length": 700,
        "attributes": {
            "TransactionId": generator.getFakerAttribute(key="Id"),
            "TransactionDateTime": generator.getFakerAttribute(key="DateTime_datetime"),
            "TransactionLongitude": generator.getFakerAttribute(key="Geo_Longitude"),
            "TransactionLatitude": generator.getFakerAttribute(key="Geo_Latitude"),
            "TransactionAmount": generator.getFakerAttribute(key="Amount"),
            "MerchantLatitude": generator.getFakerAttribute(key="Geo_Latitude"),
            "MerchantLongitude": generator.getFakerAttribute(key="Geo_Longitude")
        },
        "parent_table": "bank_customers",
        "parent_table_pk": "CreditCardNumber",
        "parent_table_fk": "CreditCardNumber",
        "model": TransactionModel.schema
    }
}
      