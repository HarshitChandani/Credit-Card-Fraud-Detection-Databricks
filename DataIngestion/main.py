import dlt

dlt.create_streaming_table(
    name    ='credit_card.bronze_cc_transactions',
    comment ='New transactions data incrementally ingested from a landing zone.'
)

dlt.create_streaming_table(
    name    ='credit_card.bronze_cc_customers',
    comment ='New customers data incrementally ingested from a landing zone.'
)

@dlt.append_flow(
    target='credit_card.bronze_cc_customers',
    name='credit_card_bronze_customer_ingested_flow',
    comment='ingested flow of landing zone data'
)
def bronze_cc_customers_ingest_flow():
    return (
        spark.readStream.table('default.bronze_bank_customers')
    )