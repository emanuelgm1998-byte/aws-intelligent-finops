resource "aws_kms_key" "state" {
  enable_key_rotation     = true
  deletion_window_in_days = 30
  lifecycle { prevent_destroy = true }
}
module "state" {
  source      = "../../modules/private-storage"
  name        = format("%s-state-%s-%s", var.name, var.account_id, var.region)
  kms_key_arn = aws_kms_key.state.arn
}
output "backend" { value = { bucket = module.state.name, region = var.region, encrypt = true, use_lockfile = true } }
