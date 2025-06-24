from datetime import datetime

attributes = {
   "Id": lambda f: f.uuid4(),
   "Person_Firstname": lambda f: f.first_name(),
   "Person_Lastname": lambda f: f.last_name(),
   "Person_gender": lambda f: f.passport_gender(),
   "Person_dob": lambda f: f.date_of_birth(minimum_age=15, maximum_age=90),
   "Address_City": lambda f: f.city(),
   "Address_State": lambda f: f.state(),
   "Address_Country": lambda f: f.country(),
   "Address_StateAbbr": lambda f: f.state_abbr(),
   "Address_ZipCode": lambda f: f.zipcode(),
   "Phone_Number": lambda f: f.phone_number(),
   "CreditCard_Expiry": lambda f: f.credit_card_expire(),
   "CreditCard_Number": lambda f: f.credit_card_number(),
   "CreditCard_Provider": lambda f: f.credit_card_provider(),
   "CreditCard_Pin": lambda f: f.credit_card_security_code(),
   "Bank_AccountNumber": lambda f: f.bban(),
   "Bank_County": lambda f: f.bank_country(),
   "Bank_Code": lambda f: f.swift(length=4),
   "Internet_IPAddress": lambda f: f.ipv4(),
   "Geo_Longitude": lambda f: f.longitude(),
   "Geo_Latitude": lambda f: f.latitude(),
   "Amount": lambda f: f.pyfloat(left_digits=6,right_digits=2,positive=True),
   "DateTime_datetime": lambda f: f.date_time_between(
      start_date=datetime(2020, 1, 1),
      end_date=datetime(2025, 1, 1)
   )
}