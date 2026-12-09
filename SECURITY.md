# Security boundaries

Development permits local files and synthetic inputs only. Cloud assessment, real Terraform plan/apply/destroy, remote state and paid model calls are blocked. No AWS profiles are read.

Static parsing does not execute modules, providers, provisioners or data sources. Files must resolve inside the authorized input root. Imports are bounded. Name-based redaction cannot identify every unmarked secret. Sanitize source inputs before use.

Proposal edits are allowlisted literals and checked through a parsed structural comparison. No proposal executes infrastructure changes. Reviewer names are local test identities; authenticated organizational review and complete persistent expiry enforcement remain pending.

Reports escape HTML. Proposal source artifacts can retain confidential input. Do not publish customer input files. The dashboard listens on loopback and checks Host/Origin; it is not a multi-user service.

Cloud roots are incomplete components, not deployment instructions. See terraform/README.md. Vulnerability reporting should contact the owner privately without including secrets in public issues.
