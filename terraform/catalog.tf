resource "databricks_catalog" "retail" {
  name    = var.catalog_name
  comment = "Retail Lakehouse POC catalog"

  properties = {
    project     = "retail-lakehouse"
    environment = "dev"
    managed_by  = "terraform"
  }

  lifecycle {
    prevent_destroy = true
    ignore_changes = [
      storage_root
    ]
  }
}