from src.pipelines.common.transformations import (
    add_processing_timestamp,
    standardize_strings,
)


def test_spark_session(spark):
    assert spark.range(10).count() == 10


def test_trim_strings(spark):
    df = spark.createDataFrame([("  Rahul  ",)], ["name"])

    result = standardize_strings(df, trim_columns=["name"])

    assert result.first().name == "Rahul"


def test_lowercase_strings(spark):
    df = spark.createDataFrame([("USER@EXAMPLE.COM",)], ["email"])

    result = standardize_strings(df, lowercase_columns=["email"])

    assert result.first().email == "user@example.com"


def test_uppercase_strings(spark):
    df = spark.createDataFrame([("active",)], ["status"])

    result = standardize_strings(df, uppercase_columns=["status"])

    assert result.first().status == "ACTIVE"


def test_null_values(spark):
    df = spark.createDataFrame([(None,)], "name STRING")

    result = standardize_strings(df, trim_columns=["name"])

    assert result.first().name is None


def test_processing_timestamp(spark):
    df = spark.range(1)

    result = add_processing_timestamp(df)

    assert "_silver_processed_at" in result.columns
    assert result.first()._silver_processed_at is not None


def test_no_transformations(spark):
    df = spark.range(5)

    result = standardize_strings(df)

    assert result.collect() == df.collect()
