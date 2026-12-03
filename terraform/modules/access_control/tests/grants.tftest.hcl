mock_provider "databricks" {}

variables {
  catalog_name = "test_catalog"

  schema_ids = {
    gold = "test_catalog.gold"
  }

  volume_ids = {
    source_data = "test_catalog.landing.source_data"
  }
}

run "empty_grants" {
  command = plan

  assert {
    condition = (
      output.grant_counts.catalog == 0 &&
      output.grant_counts.schema == 0 &&
      output.grant_counts.volume == 0
    )

    error_message = "Empty configuration must not create grants."
  }
}

run "catalog_grants" {
  command = plan

  variables {
    catalog_grants = {
      "account users" = ["BROWSE"]
    }
  }

  assert {
    condition     = output.grant_counts.catalog == 1
    error_message = "Expected one catalog grant."
  }

  assert {
    condition = (
      databricks_grant.catalog["account users"].privileges
      == toset(["BROWSE"])
    )

    error_message = "Expected BROWSE privilege."
  }
}

run "schema_grants" {
  command = plan

  variables {
    schema_grants = {
      gold = {
        analysts  = ["USE_SCHEMA", "SELECT"]
        engineers = ["USE_SCHEMA", "SELECT", "MODIFY"]
      }
    }
  }

  assert {
    condition     = output.grant_counts.schema == 2
    error_message = "Expected two schema grants."
  }
}

run "volume_grants" {
  command = plan

  variables {
    volume_grants = {
      source_data = {
        engineers = ["READ_VOLUME", "WRITE_VOLUME"]
      }
    }
  }

  assert {
    condition     = output.grant_counts.volume == 1
    error_message = "Expected one volume grant."
  }
}

run "invalid_empty_privileges" {
  command = plan

  variables {
    catalog_grants = {
      analysts = []
    }
  }

  expect_failures = [
    var.catalog_grants
  ]
}