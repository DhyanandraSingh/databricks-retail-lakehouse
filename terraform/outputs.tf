output "catalog_name" {
  description = "Provisioned Unity Catalog name"
  value       = module.unity_catalog.catalog_name
}
output "schema_ids" {
  description = "Provisioned schema identifiers"
  value       = module.unity_catalog.schema_ids
}

output "volume_paths" {
  description = "Provisioned volume paths"
  value       = module.unity_catalog.volume_paths
}

output "access_control_grant_counts" {
  description = "Managed Unity Catalog grant counts"
  value       = module.access_control.grant_counts
}
