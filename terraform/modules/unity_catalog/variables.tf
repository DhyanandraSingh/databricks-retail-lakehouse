variable "catalog_name" {
  description = "Unity Catalog name"
  type        = string
}

variable "catalog_comment" {
  description = "Catalog description"
  type        = string
}

variable "properties" {
  description = "Catalog metadata"
  type        = map(string)
  default     = {}
}

variable "schemas" {
  description = "Unity Catalog schema definitions"
  type = map(object({
    comment = string
  }))
  default = {}
}

variable "volumes" {
  description = "Managed volume definitions"
  type = map(object({
    schema_name = string
    comment     = string
  }))
  default = {}
}
