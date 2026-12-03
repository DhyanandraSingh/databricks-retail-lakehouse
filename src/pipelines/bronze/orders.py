import sys



sys.path.insert(0, spark.conf.get("retail.pipeline_path"))

from common.metadata import add_ingestion_metadata

from pyspark import pipelines as dp

catalog = spark.conf.get("retail.catalog")
bronze_schema = spark.conf.get("retail.bronze_schema")
source_volume = spark.conf.get("retail.source_volume")

order_schema = """
    order_id STRING,
    customer_id STRING,
    order_timestamp TIMESTAMP,
    product_category STRING,
    quantity INT,
    unit_price DECIMAL(12,2),
    discount_amount DECIMAL(12,2),
    order_amount DECIMAL(12,2),
    currency STRING,
    payment_method STRING,
    order_status STRING
"""


@dp.table(
    name=f"{catalog}.{bronze_schema}.orders",
    comment="Incrementally ingested raw retail orders",
    table_properties={
        "quality": "bronze",
        "source": "order_events",
    },
)
@dp.expect_all({
    "valid_order_id": "order_id IS NOT NULL",
    "valid_customer_id": "customer_id IS NOT NULL",
    "valid_order_timestamp": "order_timestamp IS NOT NULL",
    "valid_quantity": "quantity > 0",
    "valid_unit_price": "unit_price > 0",
    "valid_order_amount": "order_amount >= 0",
    "valid_currency": "currency = 'INR'",
    "no_rescued_data": "_rescued_data IS NULL"
})
def orders():
    df = (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaEvolutionMode", "rescue")
        .option("rescuedDataColumn", "_rescued_data")
        .schema(order_schema)
        .load(f"{source_volume}/orders/")
    )

    return add_ingestion_metadata(df)
