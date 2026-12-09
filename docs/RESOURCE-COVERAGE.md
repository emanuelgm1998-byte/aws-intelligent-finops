# Resource coverage

The mapping engine accepts explicit usage quantities and compatible prices for the following resource types. This is a declared-dimension model, not automatic full-bill inference. ALB and NLB share aws_lb and require the correct price SKU. Tiering, optional features, credits and discounts require additional buyer modeling.

| Terraform type | Service | Required standard dimensions |
|---|---|---|
| aws_instance | EC2 | compute_hours, ebs_gb_month, transfer_gb |
| aws_ebs_volume | EBS | storage_gb_month, provisioned_iops_month, throughput_mbps_month |
| aws_db_instance | RDS | instance_hours, storage_gb_month, backup_gb_month, io_requests |
| aws_ecs_service | ECS Fargate | vcpu_hours, memory_gb_hours, ephemeral_storage_gb_hours |
| aws_lambda_function | Lambda | gb_seconds, requests, provisioned_concurrency_gb_seconds |
| aws_s3_bucket | S3 | storage_gb_month, read_requests, write_requests, transfer_gb |
| aws_dynamodb_table | DynamoDB | read_request_units, write_request_units, storage_gb_month |
| aws_apigatewayv2_api | API Gateway | requests, transfer_gb |
| aws_cloudfront_distribution | CloudFront | requests, transfer_gb |
| aws_nat_gateway | NAT Gateway | gateway_hours, processed_gb, transfer_gb |
| aws_lb | Elastic Load Balancing | load_balancer_hours, capacity_unit_hours, transfer_gb |
| aws_cloudwatch_log_group | CloudWatch | ingested_gb, retained_gb_month, queried_gb |
| aws_ecr_repository | ECR | storage_gb_month, transfer_gb, scan_requests |
| aws_sqs_queue | SQS | request_units |
| aws_sns_topic | SNS | publish_requests, delivery_requests |
| aws_route53_zone | Route 53 | zone_months, queries, health_check_months |
| aws_kms_key | KMS | key_months, requests |
