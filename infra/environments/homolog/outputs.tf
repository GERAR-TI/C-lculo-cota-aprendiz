output "api_endpoint" {
  value = module.api_gateway.api_endpoint
}

output "cognito_user_pool_id" {
  value = module.cognito.user_pool_id
}

output "cognito_user_pool_client_id" {
  value = module.cognito.user_pool_client_id
}

output "aurora_cluster_arn" {
  value = module.aurora.cluster_arn
}

output "aurora_secret_arn" {
  value = module.aurora.secret_arn
}

output "database_name" {
  value = module.aurora.database_name
}
