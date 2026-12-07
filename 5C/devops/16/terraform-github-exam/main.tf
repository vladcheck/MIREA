resource "github_repository" "lab" {
  name        = "devops-gitops-exam"
  description = "Managed by Terraform"
  visibility  = "public"
  auto_init   = true
  has_issues  = true
}

output "repository_url" {
  value = github_repository.lab.html_url
}
