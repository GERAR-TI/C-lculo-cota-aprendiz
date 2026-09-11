variable "projeto" {
  type = string
}

variable "ambiente" {
  type = string
}

variable "zip_path" {
  description = "Caminho do zip empacotado do backend (ver backend/scripts/empacotar_lambda.sh)"
  type        = string
}

variable "source_code_hash" {
  type = string
}

variable "aurora_cluster_arn" {
  type = string
}

variable "aurora_secret_arn" {
  type = string
}

variable "database_name" {
  type = string
}

variable "sqs_queue_arn" {
  type = string
}

variable "sqs_queue_url" {
  type = string
}

variable "timeout" {
  type    = number
  default = 30
}

variable "memory_size" {
  type    = number
  default = 512
}
