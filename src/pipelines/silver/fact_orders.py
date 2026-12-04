from pyspark import pipelines as dp
from pyspark.sql import functions as F

import sys

sys.path.insert(0, spark.conf.get("retail.pipeline_path"))

from common.quality import filter_valid_records

from common.transformations import (
    standardize_strings,
    add_processing_timestamp,
)

from common.order_transformations import (
    prepare_orders,
    deduplicate_orders,
    enrich_orders,
)

catalog = spark.conf.get("retail.catalog")
bronze_schema = spark.conf.get("retail.bronze_schema")
silver_schema = spark.conf.get("retail.silver_schema")
order_watermark = spark.conf.get("retail.order_watermark")

ORDER_EXPECTATIONS = {
    "valid_order_id":
        "order_id IS NOT NULL AND order_id <> ''",
    "valid_customer_id":
        "customer_id IS NOT NULL AND customer_id <> ''",
    "valid_order_timestamp":
        "order_timestamp IS NOT NULL",
    "valid_quantity":
        "quantity > 0",
    "valid_unit_price":
        "unit_price > 0",
    "valid_discount":
        "discount_amount >= 0 AND "
        "discount_amount <= quantity * unit_price",
    "valid_order_amount":
        "order_amount >= 0 AND order_amount = "
        "quantity * unit_price - discount_amount",
    "valid_currency":
        "currency = 'INR'",
    "valid_payment_method":
        "payment_method IN ('UPI', 'CARD', 'CASH', 'NET_BANKING')",
    "valid_order_status":
        "order_status IN ('PLACED', 'SHIPPED', 'DELIVERED', "
        "'CANCELLED', 'RETURNED')",
    "valid_product_category":
        "product_category IS NOT NULL AND product_category <> ''",
    "no_rescued_data":
        "_rescued_data IS NULL",
}


@dp.table(
    name=f"{catalog}.{silver_schema}.fact_orders",
    comment="Validated and deduplicated retail order facts",
    table_properties={
        "quality": "silver",
        "processing_type": "incremental",
    },
)
@dp.expect_all_or_drop(ORDER_EXPECTATIONS)
def fact_orders():
    df = spark.readStream.table(
        f"{catalog}.{bronze_schema}.orders"
    )

    df = prepare_orders(df, ORDER_EXPECTATIONS)
    df = deduplicate_orders(df, order_watermark)

    return enrich_orders(df)