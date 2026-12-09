![AWS Intelligent FinOps and Terraform Optimizer](assets/banner.png)

# AWS Intelligent FinOps & Terraform Optimizer

**Analyze. Optimize. Automate. Save.**

Architecture V2 · Series 06/07 · Development build 0.1.0 · Target 1.0.0 · [Español](README.es.md)

A local-first foundation for turning infrastructure configuration and financial evidence into reviewable optimization proposals. Inspect Terraform, estimate declared cost dimensions, compare scenarios and export a proposed HCL change without connecting to AWS.

The local demonstration is implemented. The complete commercial specification and cloud runtime remain under engineering. [Implementation status](IMPLEMENTATION-STATUS.md) · [Validation](VALIDATION.md)

## Business use

Cloud engineers and consultants can inspect the financial assumptions behind a proposed infrastructure change. Source files remain intact, unknown costs remain visible and proposals include supporting evidence, a unified diff and file checksums. The local core works independently of other portfolio repositories, AWS accounts and paid AI APIs.

## Architecture

![Implemented workflow with white architecture background](architecture/diagrams/local-flow.png)

The local pipeline inspects supplied files, evaluates explicit pricing and usage assumptions, calculates financial scenarios and exports isolated HCL proposals. The dashboard presents results from the Python backend. Cloud infrastructure components are maintained separately from the local application. [Infrastructure scope](terraform/README.md) · [Decisions](ARCHITECTURE-DECISIONS.md) · [Financial methodology](FINANCIAL-METHODOLOGY.md)

## Capabilities

- **Terraform inspection.** Static resource/module inspection and supplied Plan JSON analysis, with unknown and sensitive value handling. No providers or modules are executed.
- **Cost dimensions.** Regional price/usage matching, currency separation, stale-price detection and incomplete-estimate states. The mapping matrix covers 17 Terraform resource types across 18 service categories, with ALB/NLB sharing aws_lb.
- **Financial scenarios.** Decimal calculations, reconciliation, shared allocation, constant-demand commitments, median anomalies, growth scenarios and ROI.
- **Evidence-based recommendations.** Missing metrics produce investigation status. CPU alone cannot establish a sizing recommendation.
- **HCL proposals.** Allowlisted literal edits, structural comparison, unchanged source, isolated artifacts and simulated independent review.
- **Local delivery.** CLI, profiles, React dashboard, report exports, installation scripts and reproducible source packaging.

Prices in the demonstration are synthetic. Declared-dimension coverage is not complete bill coverage. [Resource matrix](docs/RESOURCE-COVERAGE.md)

## Platform dashboard — local preview

![Independent local dashboard with synthetic data](assets/dashboard.png)

This is the project's own interface, **not the AWS Management Console**. The independent project is not affiliated with or endorsed by AWS.

Seven connected views cover overview, Terraform analysis, opportunities, forecasts/anomalies, proposals, ROI and reports. Figures come from the Python engine. The current UI is a read-only preview; CLI and Python services accept other local inputs.

## Profiles and integration

| Profile | Configuration available today | Intended evolution |
| --- | --- | --- |
| Starter | Shared local engine and development defaults | Individual infrastructure reviews |
| Professional | Shared local engine and development defaults | Team optimization and cost governance |
| Enterprise | Shared local engine and development defaults | Organization allocation and reviewed cloud integration |

The profile selector is implemented; differentiated commercial feature tiers remain pending. All profiles preserve the same safety restrictions. The platform can inspect supplied Terraform independently of the other repositories. Automatic portfolio connectors and cloud discovery are not implemented.

[Configuration schema](config/schema.json) · [Profile files](profiles/) · [Resource coverage](docs/RESOURCE-COVERAGE.md)

## Quick start

Requires Python 3.10+, Node.js and npm. From the repository root:

**PowerShell**

~~~powershell
.\scripts\install.ps1
.\.venv\Scripts\python.exe -m finops_platform dashboard
~~~

**Bash**

~~~bash
bash scripts/install.sh
.venv/bin/python -m finops_platform dashboard
~~~

Open http://127.0.0.1:8790 and stop with Ctrl+C. Windows is the validation platform; native Linux execution remains untested. The demo produces JSON/HTML reports and a proposal in .local/demo.

## Configuration and analysis

Run these commands using the installed virtual environment's Python:

~~~bash
python -m finops_platform configure --profile professional --output platform.local.yaml
python -m finops_platform validate --config platform.local.yaml
python -m finops_platform analyze . --root examples/terraform
python -m finops_platform roi --baseline 1000 --optimized 700 --recurring 50 --implementation 1000 --acquisition 500
python -m finops_platform demo
python -m pytest -q
python -m finops_platform package
~~~

Starter, Professional and Enterprise currently select metadata within the shared local core. They do not represent completed commercial feature tiers. Cloud operations and paid APIs remain blocked. Existing configuration is not overwritten.

## Repository map

| Path | Purpose |
|---|---|
| [finops_platform](finops_platform/) | Financial services, analysis, proposals, CLI and local server |
| [dashboard/frontend](dashboard/frontend/) | React, TypeScript, Vite and responsive styles |
| [terraform](terraform/) | Seven component roots, reusable storage and mock tests |
| [config](config/) / [profiles](profiles/) | Strict configuration and resource mapping |
| [examples](examples/) / [tests](tests/) | Synthetic Terraform and behavioral tests |
| [scripts](scripts/) | Installation and credential-isolated Terraform checks |
| [docs](docs/) | Coverage and operating boundaries |

## Security and assurance

Local review identities are simulated; they do not establish organizational separation of duties. Sensitive-key filtering cannot identify every secret in arbitrary HCL. Treat inputs and generated proposals as confidential.

Cloud API/identity/processing, complete catalogs, advanced optimization, policy/scanner integrations and remaining acceptance scenarios are pending. No live AWS validation or production certification is claimed. [Security](SECURITY.md) · [Delivery status](IMPLEMENTATION-STATUS.md)

## Commercial distribution

**44 Python tests passed**, along with Ruff, TypeScript/Vite compilation and browser navigation at desktop and mobile sizes. The seven Terraform roots passed validation and mock-provider plans. A clean Windows installation and a repeated installation succeeded; equivalent source packages produced matching SHA-256 hashes. These checks cover the implemented development scope. [Evidence](VALIDATION.md) · [Engineering report](FINAL-ENGINEERING-REPORT.md)

The source ZIP includes a per-file SHA-256 manifest and outer checksum. It excludes virtual environments, local data, credentials, state and caches. Rebuild the frontend after extraction.

This development artifact is not the target commercial 1.0.0 release. Commercial licensing remains an owner decision; third-party dependencies retain their own licenses.

[Download source package](https://github.com/emanuelgm1998-byte/aws-intelligent-finops/releases/tag/v0.1.0-development) · [Commercial scope](PRODUCT.md) · [Dependency inventory](docs/DEPENDENCIES.md)

For licensing or implementation discussions, [contact Emanuel Gonzalez Michea](https://www.linkedin.com/in/emanuel-gonzalez-michea/). Commercial pricing, support and licensing terms require a separate agreement.

## Author and credentials

**Emanuel Gonzalez Michea** · [GitHub](https://github.com/emanuelgm1998-byte) · [LinkedIn](https://www.linkedin.com/in/emanuel-gonzalez-michea/)

Select a badge to verify the credential on Credly.

<a href="https://www.credly.com/badges/c7b45e88-75bf-41cf-9637-da95e00c4543"><img src="assets/aws-developer.png" width="126" height="126" alt="AWS Certified Developer – Associate"></a>
<a href="https://www.credly.com/badges/896d0fff-96f8-4eb8-8428-bc3d9430b7ce"><img src="assets/security-plus.png" width="126" height="126" alt="CompTIA Security+ ce Certification"></a>
