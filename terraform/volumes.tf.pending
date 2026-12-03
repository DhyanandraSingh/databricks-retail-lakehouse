resource "databricks_volume" "source_data" {
  name         = "source_data"
  catalog_name = databricks_catalog.retail.name
  schema_name  = databricks_schema.retail["landing"].name
  volume_type  = "MANAGED"
  comment      = "Landing volume for retail source files"
}