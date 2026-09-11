data "aws_iam_policy_document" "assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "lambda" {
  name               = "${var.projeto}-${var.ambiente}-worker"
  assume_role_policy = data.aws_iam_policy_document.assume.json
}

resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/${var.projeto}-${var.ambiente}-worker"
  retention_in_days = 14
}

data "aws_iam_policy_document" "permissoes" {
  statement {
    sid       = "Logs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.lambda.arn}:*"]
  }

  statement {
    sid = "RdsDataApi"
    actions = [
      "rds-data:ExecuteStatement",
      "rds-data:BatchExecuteStatement",
      "rds-data:BeginTransaction",
      "rds-data:CommitTransaction",
      "rds-data:RollbackTransaction",
    ]
    resources = [var.aurora_cluster_arn]
  }

  statement {
    sid       = "SegredoDoAurora"
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [var.aurora_secret_arn]
  }

  statement {
    sid = "ConsumirFila"
    actions = [
      "sqs:ReceiveMessage",
      "sqs:DeleteMessage",
      "sqs:GetQueueAttributes",
    ]
    resources = [var.sqs_queue_arn]
  }
}

resource "aws_iam_role_policy" "lambda" {
  name   = "permissoes"
  role   = aws_iam_role.lambda.id
  policy = data.aws_iam_policy_document.permissoes.json
}

resource "aws_lambda_function" "worker" {
  function_name = "${var.projeto}-${var.ambiente}-worker"
  description   = "Consumidor da fila de eventos assíncronos (e-mail, auditoria)"

  filename         = var.zip_path
  source_code_hash = var.source_code_hash

  runtime       = "python3.12"
  handler       = "worker.handler.handler"
  timeout       = var.timeout
  memory_size   = var.memory_size
  architectures = ["arm64"]

  role = aws_iam_role.lambda.arn

  environment {
    variables = {
      COTA_AMBIENTE           = var.ambiente
      COTA_AURORA_CLUSTER_ARN = var.aurora_cluster_arn
      COTA_AURORA_SECRET_ARN  = var.aurora_secret_arn
      COTA_DATABASE_NAME      = var.database_name
    }
  }
}

resource "aws_lambda_event_source_mapping" "sqs" {
  event_source_arn = var.sqs_queue_arn
  function_name    = aws_lambda_function.worker.arn
  batch_size       = var.batch_size

  # A Lambda retorna `batchItemFailures` (ver worker/handler.py) — só as
  # mensagens que falharam voltam para a fila, não o lote inteiro.
  function_response_types = ["ReportBatchItemFailures"]
}
