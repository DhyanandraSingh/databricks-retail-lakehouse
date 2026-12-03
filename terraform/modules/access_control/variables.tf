variable "catalog_name" {
  description = "Unity Catalog name"
  type        = string
}

variable "catalog_grants" {
  description = "Catalog privileges grouped by principal"
  type        = map(set(string))
  default     = {}

  validation {
    condition = alltrue([
      for privileges in values(var.catalog_grants) :
      length(privileges) > 0
    ])

    error_message = "Each principal must have at least one privilege."
  }
}

variable "schema_ids" {
  description = "Schema names mapped to fully qualified identifiers"
  type        = map(string)
  default     = {}
}

variable "volume_ids" {
  description = "Volume names mapped to fully qualified identifiers"
  type        = map(string)
  default     = {}
}

variable "schema_grants" {
  description = "Schema privileges grouped by schema and principal"
  type        = map(map(set(string)))
  default     = {}

  validation {
    condition = alltrue(flatten([
      for principals in values(var.schema_grants) : [
        for privileges in values(principals) :
        length(privileges) > 0
      ]
    ]))

    error_message = "Each schema principal must have at least one privilege."
  }
}

variable "volume_grants" {
  description = "Volume privileges grouped by volume and principal"
  type        = map(map(set(string)))
  default     = {}

  validation {
    condition = alltrue(flatten([
      for principals in values(var.volume_grants) : [
        for privileges in values(principals) :
        length(privileges) > 0
      ]
    ]))

    error_message = "Each volume principal must have at least one privilege."
  }
}