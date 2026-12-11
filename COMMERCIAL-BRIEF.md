# Intelligent FinOps — evaluation brief

[Español](COMMERCIAL-BRIEF.es.md) · [Technical scope](README.md) · [Financial methodology](FINANCIAL-METHODOLOGY.md)

## The decision this supports

Is an infrastructure change economically justified by the available evidence? The local engine helps cloud engineers and finance stakeholders inspect the same assumptions, compare scenarios and review a proposed Terraform edit.

This development build includes local Terraform inspection, declared-dimension cost estimates, Decimal-based financial scenarios, isolated HCL proposals and a read-only dashboard preview. Complete pricing catalogs, cloud discovery and production approval integrations remain outside the delivered local workflow.

## A bounded first pilot

Run the synthetic demonstration, then select a supported local input and one proposed change. Keep the baseline, workload assumptions, price date, Region and currency explicit. Export the financial report and isolated HCL diff for joint engineering and finance review.

| Review item | Deliverable to inspect | Acceptance question |
| --- | --- | --- |
| Cost coverage | Supported dimension subtotal and visible unknowns | Which costs are included, omitted or dependent on assumptions? |
| Scenario economics | Baseline, recurring costs, implementation inputs and ROI | Do supported dimensions reconcile, and is the comparison based on consistent demand and currency? |
| Infrastructure proposal | Exported HCL, structural comparison, diff and hashes | Is the proposed edit within the supported scope, with original source preserved? |
| Decision handover | Report and recorded assumptions | Can another reviewer reproduce the scenario and identify the evidence still needed? |

Demonstration prices are synthetic. Projected savings and payback are scenario outputs, not observed billing outcomes or guarantees.

## Information for a customer evaluation

Provide sanitized Terraform or supplied Plan JSON, dated regional prices, usage assumptions, implementation costs and the business baseline. Sensitive fields may appear in source files or plans; review them before sharing. No AWS credentials are required for the local evaluation.

A scoped engagement should define the supported resource types, cost dimensions, evidence gaps and permitted proposal types. Production work additionally requires authenticated approval, source-drift controls, change acceptance and a post-change measurement window. The current local reviewer identity is simulated.

## Commercial scope

An evaluation can produce an assumption register, a supported-scope scenario report and a reviewed proposal for one change. Additional collectors, catalogs, dashboards or deployment automation require explicit implementation scope. See the [resource coverage matrix](docs/RESOURCE-COVERAGE.md) before selecting a workload.

Licensing, implementation, operating costs and support terms require agreement. Public source availability does not grant commercial rights. No managed optimization service, savings commitment or SLA is included by this repository.

## Start with one cost decision

[Discuss the scope with Emanuel Gonzalez Michea](https://www.linkedin.com/in/emanuel-gonzalez-michea/) and identify the infrastructure change, available cost evidence and decision owner. Keep secrets and customer infrastructure records out of public channels.

[Compare portfolio solutions](https://github.com/emanuelgm1998-byte/emanuelgm1998-byte/blob/main/SOLUTIONS.md)
