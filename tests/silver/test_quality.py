from src.pipelines.common.quality import filter_valid_records


def test_valid_records(spark):
    df = spark.createDataFrame(
        [("ORD001", 2), ("ORD002", 5)],
        ["order_id", "quantity"],
    )

    result = filter_valid_records(
        df, {"valid_quantity": "quantity > 0"}
    )

    assert result.count() == 2


def test_invalid_records(spark):
    df = spark.createDataFrame(
        [("ORD001", 2), ("ORD002", -1)],
        ["order_id", "quantity"],
    )

    result = filter_valid_records(
        df, {"valid_quantity": "quantity > 0"}
    )

    assert result.count() == 1
    assert result.first().order_id == "ORD001"


def test_multiple_expectations(spark):
    df = spark.createDataFrame(
        [
            ("ORD001", 2),
            ("ORD002", -1),
            (None, 3),
        ],
        ["order_id", "quantity"],
    )

    expectations = {
        "valid_order_id": "order_id IS NOT NULL",
        "valid_quantity": "quantity > 0",
    }

    result = filter_valid_records(df, expectations)

    assert result.count() == 1
    assert result.first().order_id == "ORD001"


def test_null_quantity(spark):
    df = spark.createDataFrame(
        [("ORD001", None), ("ORD002", 2)],
        "order_id STRING, quantity INT",
    )

    result = filter_valid_records(
        df, {"valid_quantity": "quantity > 0"}
    )

    assert result.count() == 1
    assert result.first().order_id == "ORD002"


def test_empty_expectations(spark):
    df = spark.range(5)

    result = filter_valid_records(df, {})

    assert result.collect() == df.collect()