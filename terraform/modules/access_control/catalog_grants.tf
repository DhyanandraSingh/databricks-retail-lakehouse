resource "databricks_grant" "catalog" {
  for_each = var.catalog_grants

  catalog    = var.catalog_name
  principal  = each.key
  privileges = each.value
}