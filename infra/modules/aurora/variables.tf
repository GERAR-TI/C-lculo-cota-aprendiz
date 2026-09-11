variable "projeto" {
  description = "Prefixo dos nomes de recurso (ex.: cota-aprendiz)"
  type        = string
}

variable "ambiente" {
  description = "homolog ou prod — afeta sizing e proteções"
  type        = string
}

variable "nome_banco" {
  description = "Nome do banco de dados dentro do cluster"
  type        = string
  default     = "cota_aprendiz"
}

variable "min_acu" {
  description = "Capacidade mínima (ACU) do Aurora Serverless v2 — o maior driver de custo do sistema mesmo ocioso, ver docs/estrutura-pastas.md"
  type        = number
  default     = 0.5
}

variable "max_acu" {
  description = "Capacidade máxima (ACU) do Aurora Serverless v2"
  type        = number
  default     = 1
}

variable "azs" {
  description = "Duas availability zones da região para o subnet group do RDS (exigência de HA do RDS, mesmo com uma única instância)"
  type        = list(string)
}
