from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window

from .transformations import (
    add_processing_timestamp,
    standardize_strings,
)


def transform_customers(df: DataFrame) -> DataFrame:
    df = standardize_strings(
        df,
        trim_columns=[
            "customer_id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "city",
            "state",
            "country",
            "customer_status",
        ],
        lowercase_columns=["email"],
        uppercase_columns=["customer_status"],
    )

    window = Window.partitionBy("customer_id").orderBy(
        F.col("updated_at").desc_nulls_last(),
        F.col("_source_modified_at").desc_nulls_last(),
        F.col("_ingested_at").desc_nulls_last(),
    )

    df = (
        df.withColumn("_row_number", F.row_number().over(window))
        .filter(F.col("_row_number") == 1)
        .drop("_row_number")
    )

    return add_processing_timestamp(df)
