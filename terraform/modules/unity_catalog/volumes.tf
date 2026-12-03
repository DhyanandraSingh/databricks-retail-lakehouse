resource "databricks_volume" "managed" {
  for_each = var.volumes

  name         = each.key
  catalog_name = databricks_catalog.retail.name
  schema_name  = databricks_schema.retail[each.value.schema_name].name
  volume_type  = "MANAGED"
  comment      = each.value.comment
}
