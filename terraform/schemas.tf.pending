locals {
  schemas = {
    landing = "Raw source files"
    bronze  = "Raw ingested datasets"
    silver  = "Cleansed and validated datasets"
    gold    = "Business-ready aggregated datasets"
  }
}

resource "databricks_schema" "retail" {
  for_each = local.schemas

  catalog_name = databricks_catalog.retail.name
  name         = each.key
  comment      = each.value

  properties = {
    project     = var.project_name
    environment = var.environment
    managed_by  = "terraform"
    layer       = each.key
  }
}