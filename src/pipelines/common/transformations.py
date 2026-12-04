from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def standardize_strings(
    df: DataFrame,
    trim_columns: list[str] | None = None,
    lowercase_columns: list[str] | None = None,
    uppercase_columns: list[str] | None = None,
) -> DataFrame:
    for column in trim_columns or []:
        df = df.withColumn(column, F.trim(F.col(column)))

    for column in lowercase_columns or []:
        df = df.withColumn(column, F.lower(F.col(column)))

    for column in uppercase_columns or []:
        df = df.withColumn(column, F.upper(F.col(column)))

    return df


def add_processing_timestamp(
    df: DataFrame,
    column_name: str = "_silver_processed_at",
) -> DataFrame:
    return df.withColumn(column_name, F.current_timestamp())
