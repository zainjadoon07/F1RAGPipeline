variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS Region to deploy resources"
}

variable "project_name" {
  type        = string
  default     = "f1-rag-system"
  description = "Name of the project used for tagging and naming resources"
}
