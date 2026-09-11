terraform {
  required_version = ">= 1.8"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # bucket/key/region informados via -backend-config (ver .github/workflows/tofu.yml
  # — a ser adaptado para aplicar este diretório separadamente do infra/ raiz)
  backend "s3" {
    use_lockfile = true
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      projeto    = var.projeto
      ambiente   = var.ambiente
      gerenciado = "opentofu"
    }
  }
}

data "aws_availability_zones" "disponiveis" {
  state = "available"
}

locals {
  azs = slice(data.aws_availability_zones.disponiveis.names, 0, 2)
}

module "aurora" {
  source = "../../modules/aurora"

  projeto    = var.projeto
  ambiente   = var.ambiente
  nome_banco = var.database_name
  min_acu    = var.aurora_min_acu
  max_acu    = var.aurora_max_acu
  azs        = local.azs
}

module "cognito" {
  source = "../../modules/cognito"

  projeto  = var.projeto
  ambiente = var.ambiente
}

module "sqs" {
  source = "../../modules/sqs"

  projeto  = var.projeto
  ambiente = var.ambiente
}

module "lambda_backend" {
  source = "../../modules/lambda-backend"

  projeto            = var.projeto
  ambiente           = var.ambiente
  zip_path           = var.lambda_zip_path
  source_code_hash   = filebase64sha256(var.lambda_zip_path)
  aurora_cluster_arn = module.aurora.cluster_arn
  aurora_secret_arn  = module.aurora.secret_arn
  database_name      = module.aurora.database_name
  sqs_queue_arn      = module.sqs.queue_arn
  sqs_queue_url      = module.sqs.queue_url
}

module "lambda_worker" {
  source = "../../modules/lambda-worker"

  projeto            = var.projeto
  ambiente           = var.ambiente
  zip_path           = var.lambda_zip_path
  source_code_hash   = filebase64sha256(var.lambda_zip_path)
  aurora_cluster_arn = module.aurora.cluster_arn
  aurora_secret_arn  = module.aurora.secret_arn
  database_name      = module.aurora.database_name
  sqs_queue_arn      = module.sqs.queue_arn
}

module "api_gateway" {
  source = "../../modules/api-gateway"

  projeto                     = var.projeto
  ambiente                    = var.ambiente
  lambda_invoke_arn           = module.lambda_backend.invoke_arn
  lambda_function_name        = module.lambda_backend.function_name
  cognito_user_pool_client_id = module.cognito.user_pool_client_id
  cognito_issuer_url          = module.cognito.issuer_url
  cors_allowed_origins        = var.cors_allowed_origins
}
