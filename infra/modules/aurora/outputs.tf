output "cluster_arn" {
  value = aws_rds_cluster.principal.arn
}

output "secret_arn" {
  description = "ARN do secret do Secrets Manager gerenciado pelo RDS — exigido pela Data API"
  value       = aws_rds_cluster.principal.master_user_secret[0].secret_arn
}

output "database_name" {
  value = aws_rds_cluster.principal.database_name
}

output "cluster_identifier" {
  value = aws_rds_cluster.principal.cluster_identifier
}
