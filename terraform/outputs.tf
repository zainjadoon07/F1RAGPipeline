output "ecr_repository_url" {
  value       = aws_ecr_repository.api_repo.repository_url
  description = "The URL of the ECR repository"
}

output "s3_bucket_name" {
  value       = aws_s3_bucket.index_bucket.id
  description = "The name of the S3 bucket for FAISS indices"
}

output "api_endpoint" {
  value       = "http://${aws_lb.main.dns_name}/search?q=what is the budget cap"
  description = "The public endpoint to test the search API"
}
