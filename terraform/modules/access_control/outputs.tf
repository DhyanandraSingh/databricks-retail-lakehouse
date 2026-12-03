output "grant_counts" {
  description = "Number of managed grant resources by securable type"

  value = {
    catalog = length(databricks_grant.catalog)
    schema  = length(databricks_grant.schema)
    volume  = length(databricks_grant.volume)
  }
}

output "grant_ids" {
  description = "Terraform-managed grant identifiers"

  value = {
    catalog = {
      for key, grant in databricks_grant.catalog :
      key => grant.id
    }

    schema = {
      for key, grant in databricks_grant.schema :
      key => grant.id
    }

    volume = {
      for key, grant in databricks_grant.volume :
      key => grant.id
    }
  }
}