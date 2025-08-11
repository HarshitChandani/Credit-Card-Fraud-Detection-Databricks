from pyspark.sql.types import StringType,StructField,StructType,DecimalType,LongType,TimestampType,FloatType

fields = [
    StructField(name="TransactionId",       dataType=StringType(), nullable=False),
    StructField(name="CreditCardNumber",    dataType=StringType(), nullable=False),
    StructField(name="TransactionDateTime", dataType=TimestampType(),nullable=False),
    StructField(name="TransactionLongitude",dataType=DecimalType(10,6),nullable=False),
    StructField(name="TransactionLatitude", dataType=DecimalType(10,6),nullable=False),
    StructField(name="TransactionAmount",   dataType=FloatType(),   nullable=False),
    StructField(name="MerchantLatitude",    dataType=DecimalType(10,6),nullable=False),
    StructField(name="MerchantLongitude",   dataType=DecimalType(10,6),nullable=False)
]

schema = StructType(fields)