from datetime import datetime

import pytest

from src.pipelines.common.customer_transformations import (
    transform_customers,
)


@pytest.fixture
def customers_df(spark):
    schema = """
        customer_id STRING,
        first_name STRING,
        last_name STRING,
        email STRING,
        phone STRING,
        city STRING,
        state STRING,
        country STRING,
        customer_status STRING,
        updated_at TIMESTAMP,
        _source_modified_at TIMESTAMP,
        _ingested_at TIMESTAMP
    """

    old = datetime(2026, 12, 1)
    new = datetime(2026, 12, 2)

    records = [
        (
            "CUST001",
            " Rahul ",
            " Sharma ",
            "RAHUL@EXAMPLE.COM",
            "9876543210",
            " Indore ",
            " MP ",
            " India ",
            "active",
            old,
            old,
            old,
        ),
        (
            "CUST001",
            " Rahul ",
            " Sharma ",
            "RAHUL.NEW@EXAMPLE.COM",
            "9876543210",
            " Indore ",
            " MP ",
            " India ",
            "active",
            new,
            new,
            new,
        ),
        (
            "CUST002",
            " Amit ",
            " Verma ",
            "AMIT@EXAMPLE.COM",
            None,
            " Dewas ",
            " MP ",
            " India ",
            "inactive",
            old,
            old,
            old,
        ),
    ]

    return spark.createDataFrame(records, schema)


def test_customer_deduplication(customers_df):
    result = transform_customers(customers_df)

    assert result.count() == 2


def test_latest_customer_record(customers_df):
    result = transform_customers(customers_df)

    customer = result.filter("customer_id = 'CUST001'").first()

    assert customer.email == "rahul.new@example.com"


def test_customer_name_standardization(customers_df):
    result = transform_customers(customers_df)

    customer = result.filter("customer_id = 'CUST001'").first()

    assert customer.first_name == "Rahul"
    assert customer.last_name == "Sharma"


def test_customer_status_standardization(customers_df):
    result = transform_customers(customers_df)

    statuses = {row.customer_status for row in result.collect()}

    assert statuses == {"ACTIVE", "INACTIVE"}


def test_customer_nullable_phone(customers_df):
    result = transform_customers(customers_df)

    customer = result.filter("customer_id = 'CUST002'").first()

    assert customer.phone is None


def test_customer_metadata_preservation(customers_df):
    result = transform_customers(customers_df)

    assert set(customers_df.columns).issubset(result.columns)


def test_customer_processing_timestamp(customers_df):
    result = transform_customers(customers_df)

    assert result.filter("_silver_processed_at IS NULL").count() == 0


def test_empty_customer_dataset(customers_df):
    result = transform_customers(customers_df.limit(0))

    assert result.count() == 0
