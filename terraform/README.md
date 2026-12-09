# Infrastructure components — integration in progress

Seven roots contain actual Terraform resources and mock-provider tests. They do not yet constitute the complete cloud platform.

00 owns state storage; 01 owns the platform key and optional exact-subject OIDC roles; 02 owns financial and query buckets, a Glue database and a limited Athena workgroup; 03 owns persistent analysis storage and retry queues; 04 owns an anomaly monitor and optional budget; 05 owns private frontend delivery; 06 owns a queue-age alarm and notification topic.

Dependencies: 00 → 01; 01 → 02,03,06; 03 → 06. Roots 04 and 05 can be configured independently. Cross-stack values are explicit inputs; no remote-state access is performed.

Pending: CUR exports and existing-resource ownership, Lambda processing/scheduling, API/Cognito runtime, cloud approval workflows and Bedrock. Do not upload the synthetic local dashboard to a cloud distribution. No cloud deployment is authorized.

An existing service anomaly monitor must be inventoried before applying root 04. Notifications need reviewed KMS service permissions and confirmed subscriptions. These environment integrations have not been validated.
