# Databricks notebook source

dbutils.widgets.text("catalog_name", "retail_poc")
dbutils.widgets.text("dataset_name", "")

catalog = dbutils.widgets.get("catalog_name")
dataset = dbutils.widgets.get("dataset_name")

table_name = f"{catalog}.{dataset}"

record_count = spark.table(table_name).count()

print(f"Dataset: {table_name}")
print(f"Record count: {record_count}")