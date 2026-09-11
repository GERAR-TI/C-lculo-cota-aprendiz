resource "aws_sqs_queue" "dlq" {
  name                      = "${var.projeto}-${var.ambiente}-eventos-assincronos-dlq"
  message_retention_seconds = 1209600 # 14 dias — tempo para investigar antes de perder a mensagem
}

resource "aws_sqs_queue" "principal" {
  name                       = "${var.projeto}-${var.ambiente}-eventos-assincronos"
  visibility_timeout_seconds = 60 # >= timeout da Lambda worker (ver módulo lambda-worker)

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dlq.arn
    maxReceiveCount      = 5
  })
}
