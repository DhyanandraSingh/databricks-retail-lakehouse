from pyspark import pipelines as dp
from pyspark.sql import functions as F

catalog = spark.conf.get("retail.catalog")
silver_schema = spark.conf.get("retail.silver_schema")
gold_schema = spark.conf.get("retail.gold_schema")


@dp.materialized_view(
    name=f"{catalog}.{gold_schema}.daily_sales",
    comment="Daily delivered sales by category and customer location",
    table_properties={
        "quality": "gold",
        "aggregation_grain": "daily_category_location",
    },
)
def daily_sales():
    orders = (
        spark.read.table(
            f"{catalog}.{silver_schema}.fact_orders"
        )
        .filter(F.col("order_status") == "DELIVERED")
    )

    customers = spark.read.table(
        f"{catalog}.{silver_schema}.dim_customers"
    ).select("customer_id", "state", "city")

    return (
        orders.join(customers, "customer_id", "left")
        .fillna({"state": "Unknown", "city": "Unknown"})
        .groupBy(
            "order_date",
            "product_category",
            "state",
            "city",
        )
        .agg(
            F.count("*").alias("total_orders"),
            F.countDistinct("customer_id").alias("total_customers"),
            F.sum("quantity").alias("total_quantity"),
            F.sum("gross_amount").alias("gross_sales"),
            F.sum("discount_amount").alias("total_discount"),
            F.sum("order_amount").alias("net_sales"),
        )
        .withColumn(
            "average_order_value",
            (F.col("net_sales") / F.col("total_orders"))
            .cast("decimal(18,2)"),
        )
    )