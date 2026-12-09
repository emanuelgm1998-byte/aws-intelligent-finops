mock_provider "aws" {}
variables {
  account_id = "000000000000"
}
run "mock_plan" { command = plan }
