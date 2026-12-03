module "unity_catalog" {
  source = "./modules/unity_catalog"

  catalog_name    = var.catalog_name
  catalog_comment = "Retail Lakehouse POC catalog"

  properties = {
    project     = var.project_name
    environment = var.environment
    managed_by  = "terraform"
  }

  schemas = var.schemas
  volumes = var.volumes
}

module "access_control" {
  source = "./modules/access_control"

  catalog_name = module.unity_catalog.catalog_name
  schema_ids   = module.unity_catalog.schema_ids
  volume_ids   = module.unity_catalog.volume_ids

  catalog_grants = var.catalog_grants
  schema_grants  = var.schema_grants
  volume_grants  = var.volume_grants
}
