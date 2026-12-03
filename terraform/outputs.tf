output "catalog_name" {
  description = "Provisioned Unity Catalog name"
  value       = databricks_catalog.retail.name
}