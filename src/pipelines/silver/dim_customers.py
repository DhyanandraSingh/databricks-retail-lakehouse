from pyspark import pipelines as dp
from pyspark.sql import functions as F
from pyspark.sql.window import Window

import sys

sys.path.insert(0, spark.conf.get("retail.pipeline_path"))

from common.customer_transformations import transform_customers

from common.transformations import (
    standardize_strings,
    add_processing_timestamp,
)

catalog = spark.conf.get("retail.catalog")
bronze_schema = spark.conf.get("retail.bronze_schema")
silver_schema = spark.conf.get("retail.silver_schema")

CUSTOMER_EXPECTATIONS = {
    "valid_customer_id": "customer_id IS NOT NULL AND customer_id <> ''",
    "valid_first_name": "first_name IS NOT NULL AND first_name <> ''",
    "valid_last_name": "last_name IS NOT NULL AND last_name <> ''",
    "valid_email": "email IS NOT NULL AND email RLIKE '^[^@ ]+@[^@ ]+[.][^@ ]+$'",
    "valid_registration_date": "registration_date IS NOT NULL",
    "valid_customer_status": "customer_status IN ('ACTIVE', 'INACTIVE')",
    "valid_updated_at": "updated_at IS NOT NULL",
}


@dp.materialized_view(
    name=f"{catalog}.{silver_schema}.dim_customers",
    comment="Cleansed current-state customer dimension",
    table_properties={
        "quality": "silver",
        "dimension_type": "SCD1",
    },
)
@dp.expect_all_or_drop(CUSTOMER_EXPECTATIONS)
def dim_customers():
    df = spark.read.table(
        f"{catalog}.{bronze_schema}.customers"
    )

    return transform_customers(df)