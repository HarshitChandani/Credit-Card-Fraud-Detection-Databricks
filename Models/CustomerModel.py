from pyspark.sql.types import StringType,StructField,StructType,DateType

fields = [
    StructField(name="SSN",                 dataType=StringType(),nullable=False),
    StructField(name="CreditCardNumber",    dataType=StringType(),nullable=False),
    StructField(name="CreditCardExpiryDate",dataType=StringType(),nullable=False),
    StructField(name="CreditCardProvider",  dataType=StringType(),nullable=False),
    StructField(name="CreditCardPin",       dataType=StringType(),nullable=False),
    StructField(name="FirstName",           dataType=StringType(),nullable=False),
    StructField(name="LastName",            dataType=StringType(),nullable=False),
    StructField(name="Gender",              dataType=StringType(),nullable=False),
    StructField(name="Date_Of_Birth",       dataType=DateType(),  nullable=False),
    StructField(name="City",                dataType=StringType(),nullable=False),
    StructField(name="State",               dataType=StringType(),nullable=False),
    StructField(name="ZipCode",             dataType=StringType(),nullable=False)
]

schema = StructType(fields)
