variable "catalog_name" {
  description = "Unity Catalog name"
  type        = string
  default     = "retail_poc"
}

variable "databricks_profile" {
  description = "Databricks CLI authentication profile"
  type        = string
  default     = "retail-dev"
}

variable "databricks_auth_type" {
  description = "Databricks authentication method"
  type        = string
  default     = "databricks-cli"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"

  validation {
    condition = contains(
      ["dev", "qa", "prod"],
      var.environment
    )
    error_message = "Environment must be dev, qa or prod."
  }
}

variable "project_name" {
  description = "Project identifier"
  type        = string
  default     = "retail-lakehouse"
}
variable "schemas" {
  description = "Project schema definitions"
  type = map(object({
    comment = string
  }))
}

variable "volumes" {
  description = "Project managed volume definitions"
  type = map(object({
    schema_name = string
    comment     = string
  }))
  default = {}
}

variable "catalog_grants" {
  description = "Catalog-level access policies"
  type        = map(set(string))
  default     = {}
}

variable "schema_grants" {
  description = "Schema-level access policies"
  type        = map(map(set(string)))
  default     = {}
}

variable "volume_grants" {
  description = "Volume-level access policies"
  type        = map(map(set(string)))
  default     = {}
}
