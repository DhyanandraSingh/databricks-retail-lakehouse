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
