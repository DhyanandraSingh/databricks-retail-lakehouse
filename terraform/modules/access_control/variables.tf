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