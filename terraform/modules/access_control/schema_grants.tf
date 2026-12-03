locals {
  schema_grant_entries = flatten([
    for schema_name, principals in var.schema_grants : [
      for principal, privileges in principals : {
        schema_name = schema_name
        principal   = principal
        privileges  = privileges
      }
    ]
  ])

  schema_grant_map = {
    for grant in local.schema_grant_entries :
    jsonencode([grant.schema_name, grant.principal]) => grant
  }
}

resource "databricks_grant" "schema" {
  for_each = local.schema_grant_map

  schema     = var.schema_ids[each.value.schema_name]
  principal  = each.value.principal
  privileges = each.value.privileges
}