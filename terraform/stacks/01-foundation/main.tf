variable "oidc_provider_arn" {
  type    = string
  default = null
}
variable "oidc_subjects" {
  type    = map(string)
  default = {}
}
variable "role_policies" {
  type    = map(string)
  default = {}
}
resource "aws_kms_key" "platform" {
  enable_key_rotation     = true
  deletion_window_in_days = 30
  lifecycle { prevent_destroy = true }
}
resource "aws_iam_role" "delivery" {
  for_each           = var.oidc_subjects
  name               = format("%s-%s", var.name, each.key)
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Principal = { Federated = var.oidc_provider_arn }, Action = "sts:AssumeRoleWithWebIdentity", Condition = { StringEquals = { "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com", "token.actions.githubusercontent.com:sub" = each.value } } }] })
  lifecycle {
    precondition {
      condition     = var.oidc_provider_arn != null && !strcontains(each.value, "*") && contains(keys(var.role_policies), each.key)
      error_message = "Existing provider, exact subject and reviewed policy required."
    }
  }
}
resource "aws_iam_role_policy" "delivery" {
  for_each = var.oidc_subjects
  role     = aws_iam_role.delivery[each.key].id
  policy   = var.role_policies[each.key]
}
output "kms_key_arn" { value = aws_kms_key.platform.arn }
