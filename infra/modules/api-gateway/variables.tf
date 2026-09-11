variable "projeto" {
  type = string
}

variable "ambiente" {
  type = string
}

variable "lambda_invoke_arn" {
  type = string
}

variable "lambda_function_name" {
  type = string
}

variable "cognito_user_pool_client_id" {
  type = string
}

variable "cognito_issuer_url" {
  type = string
}

variable "cors_allowed_origins" {
  description = "Origens do frontend autorizadas a chamar a API (CORS)"
  type        = list(string)
}
