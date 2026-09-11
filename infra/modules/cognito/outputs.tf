output "user_pool_id" {
  value = aws_cognito_user_pool.principal.id
}

output "user_pool_arn" {
  value = aws_cognito_user_pool.principal.arn
}

output "user_pool_client_id" {
  value = aws_cognito_user_pool_client.frontend.id
}

output "issuer_url" {
  value = "https://cognito-idp.${data.aws_region.atual.name}.amazonaws.com/${aws_cognito_user_pool.principal.id}"
}

data "aws_region" "atual" {}
