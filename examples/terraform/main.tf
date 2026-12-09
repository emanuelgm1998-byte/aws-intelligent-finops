# Synthetic workload. Never deploy this fixture.
resource "aws_instance" "web" {
  instance_type = "m5.xlarge"
  ami = "ami-synthetic"
  tags = { Environment = "synthetic" }
}
