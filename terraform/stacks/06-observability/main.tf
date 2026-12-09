variable "kms_key_arn" { type = string }
variable "queue_name" { type = string }
resource "aws_sns_topic" "operations" {
  name              = format("%s-operations", var.name)
  kms_master_key_id = var.kms_key_arn
}
resource "aws_cloudwatch_metric_alarm" "backlog" {
  alarm_name          = format("%s-analysis-backlog", var.name)
  namespace           = "AWS/SQS"
  metric_name         = "ApproximateAgeOfOldestMessage"
  dimensions          = { QueueName = var.queue_name }
  statistic           = "Maximum"
  period              = 60
  evaluation_periods  = 2
  threshold           = 300
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = [aws_sns_topic.operations.arn]
}
output "topic_arn" { value = aws_sns_topic.operations.arn }
