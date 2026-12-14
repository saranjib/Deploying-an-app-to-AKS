variable "location" {
  description = "Azure region"
  type        = string
  default     = "Central India"
}
variable "resource_group_name" {
  type    = string
  default = "rg-online-exam-aks"
}
variable "cluster_name" {
  type    = string
  default = "aks-online-exam"
}
variable "dns_prefix" {
  type    = string
  default = "online-exam"
}
variable "node_count" {
  description = "Initial number of AKS nodes"
  type        = number
  default     = 2
}
variable "vm_size" {
  type    = string
  default = "Standard_B2s"
}

