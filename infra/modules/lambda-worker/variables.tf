variable "projeto" {
  type = string
}

variable "ambiente" {
  type = string
}

variable "zip_path" {
  type = string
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

variable "timeout" {
  description = "Deve ser menor que o visibility_timeout da fila (ver módulo sqs)"
  type        = number
  default     = 30
}

variable "memory_size" {
  type    = number
  default = 256
}

variable "batch_size" {
  type    = number
  default = 5
}
