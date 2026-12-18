from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def add_ingestion_metadata(
    df: DataFrame,
    include_ingestion_timestamp: bool = True,
) -> DataFrame:
    df = df.select(
        "*",
        F.col("_metadata.file_path").alias("_source_file"),
        F.col("_metadata.file_name").alias("_source_file_name"),
        F.col("_metadata.file_size").alias("_source_file_size"),
        F.col("_metadata.file_modification_time").alias(
            "_source_modified_at"
        ),
    )

    if include_ingestion_timestamp:
        df = df.withColumn(
            "_ingested_at", F.current_timestamp()
        )

    return df