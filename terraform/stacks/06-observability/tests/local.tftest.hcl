mock_provider "aws" {}
variables {
  account_id  = "000000000000"
  kms_key_arn = "arn:aws:kms:us-east-1:000000000000:key/00000000-0000-0000-0000-000000000000"
  queue_name  = "synthetic-analysis"
}
run "mock_plan" { command = plan }
