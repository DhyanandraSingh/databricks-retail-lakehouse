import sys



sys.path.insert(0, spark.conf.get("retail.pipeline_path"))

from common.metadata import add_ingestion_metadata

from pyspark import pipelines as dp

catalog = spark.conf.get("retail.catalog")
bronze_schema = spark.conf.get("retail.bronze_schema")
source_volume = spark.conf.get("retail.source_volume")

customer_schema = """
    customer_id STRING,
    first_name STRING,
    last_name STRING,
    email STRING,
    phone STRING,
    city STRING,
    state STRING,
    country STRING,
    registration_date DATE,
    customer_status STRING,
    updated_at TIMESTAMP
"""


@dp.materialized_view(
    name=f"{catalog}.{bronze_schema}.customers",
    comment="Raw customer master data from source snapshot",
    table_properties={
        "quality": "bronze",
        "source": "customer_snapshot",
    },
)
@dp.expect_all({
    "valid_customer_id": "customer_id IS NOT NULL",
    "valid_first_name": "first_name IS NOT NULL",
    "valid_email": "email IS NOT NULL",
    "valid_registration_date": "registration_date IS NOT NULL",
    "valid_customer_status": "customer_status IN ('ACTIVE', 'INACTIVE')"
})
def customers():
    df = (
        spark.read
        .format("csv")
        .option("header", "true")
        .option("mode", "FAILFAST")
        .schema(customer_schema)
        .load(f"{source_volume}/customers/customers.csv")
    )

    return add_ingestion_metadata(
        df,
        include_ingestion_timestamp=False,
    )