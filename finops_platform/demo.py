"""One-command local demonstration using explicitly synthetic prices and metrics."""
import json
from pathlib import Path
from .finance import roi, allocate
from .analytics import anomalies, forecast, opportunities
from .terraform import analyze_hcl
from .pricing import estimate
from .proposals import propose
ROOT = Path(__file__).resolve().parents[1]


def run(destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    dimension = dict(address="aws_instance.web", resource_type="aws_instance", region="us-east-1", dimension="compute", unit="hour", currency="USD", quantity="730")
    price = dimension | dict(rate="0.20", source="synthetic-fixture-v1", data_source="synthetic", effective_date="2026-12-01", last_updated="2026-12-09", confidence="synthetic")
    resource = dict(address="aws_instance.web", type="aws_instance", ownership="managed", data_source="synthetic", monthly_cost="146", proposed_monthly_cost="73", compatibility_verified=True,
                    metrics={"observation_days": 30, "cpu_p95": "15", "memory_p95": "28", "network_headroom": True, "storage_headroom": True})
    payload = {"data_source": "synthetic", "currency": "USD", "as_of": "2026-12-09", "inventory": analyze_hcl(ROOT / "examples/terraform"),
               "estimate": estimate([dimension], [price], "2026-12-09"), "opportunities": opportunities([resource]),
               "roi": roi("146", "73", "5", "250", "100"), "allocation": allocate("146", {"engineering": "3", "shared": "1"}),
               "anomaly": anomalies(["120", "122", "119", "121", "120", "123", "121"], "220"),
               "forecast": forecast("146", "0.02"), "budget": {"monthly_limit": "150", "estimated_cost": "146", "status": "within_limit"},
               "advisor": "Synthetic scenario: review measured headroom before accepting the sizing proposal. Potential savings are not realized savings."}
    folder = destination / "proposal-001"
    if not folder.exists():
        payload["proposal"] = propose("main.tf", ROOT / "examples/terraform", "aws_instance.web", "instance_type", "m5.large", folder,
                                      {"ownership": "managed", "references": ["synthetic-metrics-v1"], "cost_impact": payload["roi"]})
    else:
        payload["proposal"] = json.loads((folder / "proposal.json").read_text())
    (destination / "report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    import html
    (destination / "report.html").write_text("<!doctype html><meta charset=utf-8><title>FinOps synthetic report</title><h1>FinOps analysis</h1><p>Synthetic demonstration — not actual AWS spending</p><pre>" + html.escape(json.dumps(payload, indent=2)) + "</pre>", encoding="utf-8")
    return payload
