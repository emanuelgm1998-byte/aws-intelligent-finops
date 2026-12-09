variable "budget_emails" {
  type    = list(string)
  default = []
}
resource "aws_budgets_budget" "monthly" {
  count        = length(var.budget_emails) > 0 ? 1 : 0
  name         = format("%s-monthly", var.name)
  budget_type  = "COST"
  limit_amount = "100"
  limit_unit   = "USD"
  time_unit    = "MONTHLY"
  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = var.budget_emails
  }
}
resource "aws_ce_anomaly_monitor" "service" {
  name              = format("%s-services", var.name)
  monitor_type      = "DIMENSIONAL"
  monitor_dimension = "SERVICE"
}
output "monitor_arn" { value = aws_ce_anomaly_monitor.service.arn }
