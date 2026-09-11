# VPC dedicada e mínima: só existe porque o RDS exige uma, mesmo com Data
# API habilitada (a Lambda de API nunca entra nesta VPC — ela fala com o
# Aurora via RDS Data API, não por conexão TCP direta). Sem NAT Gateway e
# sem Internet Gateway: nada aqui precisa de acesso à internet, e é
# justamente esse desenho que evita o maior custo fixo de uma Lambda "presa"
# numa VPC tradicional (ver .claude/docs/estrutura-pastas.md).
resource "aws_vpc" "aurora" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = { Name = "${var.projeto}-${var.ambiente}-aurora" }
}

resource "aws_subnet" "privada" {
  count             = 2
  vpc_id            = aws_vpc.aurora.id
  cidr_block        = "10.20.${count.index + 1}.0/24"
  availability_zone = var.azs[count.index]

  tags = { Name = "${var.projeto}-${var.ambiente}-aurora-${var.azs[count.index]}" }
}

resource "aws_db_subnet_group" "aurora" {
  name       = "${var.projeto}-${var.ambiente}-aurora"
  subnet_ids = aws_subnet.privada[*].id
}

# Sem regras de ingress: ninguém acessa o cluster via rede da VPC — só via
# RDS Data API (chamada de API assinada por IAM, fora do plano de rede).
resource "aws_security_group" "aurora" {
  name_prefix = "${var.projeto}-${var.ambiente}-aurora-"
  vpc_id      = aws_vpc.aurora.id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_rds_cluster" "principal" {
  cluster_identifier = "${var.projeto}-${var.ambiente}"
  engine             = "aurora-postgresql"
  engine_mode        = "provisioned" # "provisioned" + serverlessv2_scaling_configuration = Aurora Serverless v2
  # Verificar em `aws rds describe-db-engine-versions --engine aurora-postgresql`
  # se a versão abaixo segue suportando RDS Data API na região de destino.
  engine_version = "15.4"

  database_name               = var.nome_banco
  master_username             = "postgres"
  manage_master_user_password = true # senha gerenciada pelo Secrets Manager — a Data API já exige um secret associado
  db_subnet_group_name        = aws_db_subnet_group.aurora.name
  vpc_security_group_ids      = [aws_security_group.aurora.id]
  enable_http_endpoint        = true # RDS Data API
  storage_encrypted           = true
  skip_final_snapshot         = var.ambiente != "prod"
  deletion_protection         = var.ambiente == "prod"
  apply_immediately           = var.ambiente != "prod"

  serverlessv2_scaling_configuration {
    min_capacity = var.min_acu
    max_capacity = var.max_acu
  }
}

resource "aws_rds_cluster_instance" "instancia" {
  cluster_identifier = aws_rds_cluster.principal.id
  instance_class     = "db.serverless"
  engine             = aws_rds_cluster.principal.engine
  engine_version     = aws_rds_cluster.principal.engine_version
}
