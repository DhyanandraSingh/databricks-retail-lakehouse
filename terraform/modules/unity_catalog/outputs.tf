output "catalog_name" {
  description = "Provisioned Unity Catalog name"
  value       = databricks_catalog.retail.name
}
output "schema_ids" {
  description = "Fully qualified schema identifiers"
  value = {
    for key, schema in databricks_schema.retail :
    key => schema.id
  }
}

output "volume_ids" {
  description = "Fully qualified volume identifiers"
  value = {
    for key, volume in databricks_volume.managed :
    key => volume.id
  }
}

output "volume_paths" {
  description = "Managed volume access paths"
  value = {
    for key, volume in databricks_volume.managed :
    key => "/Volumes/${volume.catalog_name}/${volume.schema_name}/${volume.name}"
  }
}
