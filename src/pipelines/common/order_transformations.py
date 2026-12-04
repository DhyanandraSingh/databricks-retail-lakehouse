from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from .quality import filter_valid_records
from .transformations import (
    add_processing_timestamp,
    standardize_strings,
)


def prepare_orders(
    df: DataFrame,
    expectations: dict[str, str],
) -> DataFrame:
    df = standardize_strings(
        df,
        trim_columns=[
            "order_id",
            "customer_id",
            "product_category",
            "currency",
            "payment_method",
            "order_status",
        ],
        uppercase_columns=[
            "currency",
            "payment_method",
            "order_status",
        ],
    )

    return filter_valid_records(df, expectations)


def deduplicate_orders(
    df: DataFrame,
    watermark: str,
) -> DataFrame:
    if not df.isStreaming:
        raise ValueError(
            "Streaming DataFrame required for watermark deduplication"
        )

    return (
        df.withWatermark("order_timestamp", watermark)
        .dropDuplicatesWithinWatermark(["order_id"])
    )


def enrich_orders(df: DataFrame) -> DataFrame:
    df = (
        df.withColumn(
            "gross_amount",
            (F.col("quantity") * F.col("unit_price"))
            .cast("decimal(14,2)"),
        )
        .withColumn(
            "order_date",
            F.to_date("order_timestamp"),
        )
    )

    return add_processing_timestamp(df)