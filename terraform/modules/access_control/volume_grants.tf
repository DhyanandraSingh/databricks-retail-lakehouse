locals {
  volume_grant_entries = flatten([
    for volume_name, principals in var.volume_grants : [
      for principal, privileges in principals : {
        volume_name = volume_name
        principal   = principal
        privileges  = privileges
      }
    ]
  ])

  volume_grant_map = {
    for grant in local.volume_grant_entries :
    jsonencode([grant.volume_name, grant.principal]) => grant
  }
}

resource "databricks_grant" "volume" {
  for_each = local.volume_grant_map

  volume     = var.volume_ids[each.value.volume_name]
  principal  = each.value.principal
  privileges = each.value.privileges
}