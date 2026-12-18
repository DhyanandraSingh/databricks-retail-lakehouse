# Databricks notebook source
#raise RuntimeError("Simulated failure for repair run demonstration")

dbutils.widgets.text("job_run_id", "")
dbutils.widgets.text("job_name", "")
dbutils.widgets.text("environment", "")

metrics = dbutils.jobs.taskValues.get(
    taskKey="validate_data",
    key="validation_metrics"
)

print("===== RETAIL LAKEHOUSE EXECUTION SUMMARY =====")

print(f"Job: {dbutils.widgets.get('job_name')}")
print(f"Run ID: {dbutils.widgets.get('job_run_id')}")
print(f"Environment: {dbutils.widgets.get('environment')}")

for key, value in metrics.items():
    print(f"{key}: {value}")