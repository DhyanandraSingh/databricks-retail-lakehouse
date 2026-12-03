resource "databricks_schema" "retail" {
  for_each = var.schemas

  catalog_name = databricks_catalog.retail.name
  name         = each.key
  comment      = each.value.comment

  properties = merge(
    var.properties,
    {
      layer = each.key
    }
  )
}
