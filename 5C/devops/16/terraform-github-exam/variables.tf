variable "github_owner" {
  description = "GitHub owner (personal account login)"
  type        = string
}

variable "github_token" {
  description = "GitHub PAT; передаётся через переменную окружения GITHUB_TOKEN (см. README), в terraform.tfvars не записывается"
  type        = string
  sensitive   = true
  default     = null
}
