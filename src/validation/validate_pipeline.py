# Databricks notebook source

dbutils.widgets.text("catalog_name", "retail_poc")
catalog = dbutils.widgets.get("catalog_name")

# COMMAND ----------

bronze = spark.sql(f"""
    SELECT COUNT(*) AS total_orders
    FROM {catalog}.bronze.orders
""").first()

silver = spark.sql(f"""
    SELECT COUNT(*) AS total_orders
    FROM {catalog}.silver.fact_orders
""").first()

silver_sales = spark.sql(f"""
    SELECT
        COUNT(*) AS total_orders,
        COALESCE(SUM(order_amount), 0) AS net_sales
    FROM {catalog}.silver.fact_orders
    WHERE order_status = 'DELIVERED'
""").first()

gold = spark.sql(f"""
    SELECT
        COALESCE(SUM(total_orders), 0) AS total_orders,
        COALESCE(SUM(net_sales), 0) AS net_sales
    FROM {catalog}.gold.daily_sales
""").first()

# COMMAND ----------

errors = []

if silver.total_orders > bronze.total_orders:
    errors.append("Silver order count exceeds Bronze")

if silver_sales.total_orders != gold.total_orders:
    errors.append("Silver-Gold order count mismatch")

if silver_sales.net_sales != gold.net_sales:
    errors.append("Silver-Gold sales amount mismatch")

if errors:
    raise ValueError("; ".join(errors))

# COMMAND ----------

metrics = {
    "bronze_orders": bronze.total_orders,
    "silver_orders": silver.total_orders,
    "delivered_orders": gold.total_orders,
    "net_sales": str(gold.net_sales),
    "validation_status": "SUCCESS"
}

dbutils.jobs.taskValues.set(
    key="validation_metrics",
    value=metrics
)

print(metrics)