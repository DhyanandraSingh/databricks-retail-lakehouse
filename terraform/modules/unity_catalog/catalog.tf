resource "databricks_catalog" "retail" {
  name       = var.catalog_name
  comment    = var.catalog_comment
  properties = var.properties

  lifecycle {
    prevent_destroy = true
    ignore_changes  = [storage_root]
  }
}