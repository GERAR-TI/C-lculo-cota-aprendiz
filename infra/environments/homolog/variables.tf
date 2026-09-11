variable "aws_region" {
  type    = string
  default = "sa-east-1"
}

variable "projeto" {
  type    = string
  default = "cota-aprendiz"
}

variable "ambiente" {
  type    = string
  default = "homolog"
}

variable "database_name" {
  type    = string
  default = "cota_aprendiz"
}

variable "aurora_min_acu" {
  description = "Homolog fica no piso mínimo o tempo todo — baixo custo é o requisito, não performance"
  type        = number
  default     = 0.5
}

variable "aurora_max_acu" {
  type    = number
  default = 1
}

variable "lambda_zip_path" {
  description = "Gerado por backend/scripts/empacotar_lambda.sh — não versionado"
  type        = string
  default     = "../../../backend/build/lambda.zip"
}

variable "cors_allowed_origins" {
  type    = list(string)
  default = ["http://localhost:4200"] # domínio de homolog do frontend entra na Fase 3
}
