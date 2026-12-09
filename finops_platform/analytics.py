"""Evidence-driven local analysis. All outputs retain explicit limitations."""
from decimal import Decimal
from statistics import median
from .finance import decimal, nonnegative, money, FinancialError


def anomalies(history, observed, minimum=7, multiplier="1.5"):
    values = [nonnegative(v) for v in history]
    actual = nonnegative(observed)
    if len(values) < minimum:
        return {"status": "insufficient_history", "observations": len(values)}
    baseline = median(values)
    deviation = actual - baseline
    threshold = nonnegative(multiplier)
    if threshold <= 1:
        raise FinancialError("Anomaly multiplier must exceed one")
    return {"status": "anomaly" if actual > baseline * threshold else "within_threshold",
            "expected": money(baseline), "observed": money(actual), "deviation": money(deviation),
            "method": "median-baseline", "observations": len(values), "seasonality": "not modeled"}


def forecast(monthly, growth="0", months=12):
    baseline, growth = nonnegative(monthly), decimal(growth)
    if not -1 <= growth <= 10 or type(months) is not int or not 1 <= months <= 120:
        raise FinancialError("Invalid growth assumption or forecast horizon")
    values = [baseline * (1 + growth) ** i for i in range(months)]
    return {"classification": "explicit_scenario", "monthly_growth": str(growth),
            "months": [money(v) for v in values], "total": money(sum(values, Decimal(0))),
            "confidence_interval": None, "method": "compound monthly growth, no statistical prediction"}


def opportunities(resources, minimum_days=14):
    results = []
    for row in resources:
        metrics = row.get("metrics", {})
        evidence = metrics.get("observation_days", 0) >= minimum_days
        ownership = row.get("ownership", "unknown")
        status, reason = "investigate", "Insufficient supporting metrics"
        if ownership != "managed":
            reason = "Owner confirmation required"
        elif evidence and row["type"] == "aws_ebs_volume" and metrics.get("attached") is False:
            status, reason = "review", "Unattached storage; verify recovery and retention requirements"
        elif evidence and all(metrics.get(k) is not None for k in ("cpu_p95", "memory_p95", "network_headroom", "storage_headroom")):
            if (nonnegative(metrics["cpu_p95"]) < 25 and nonnegative(metrics["memory_p95"]) < 40
                    and metrics["network_headroom"] is True and metrics["storage_headroom"] is True
                    and row.get("compatibility_verified") is True):
                status, reason = "review", "Measured headroom supports a reviewed sizing scenario"
        current, proposed = row.get("monthly_cost"), row.get("proposed_monthly_cost")
        saving = money(nonnegative(current) - nonnegative(proposed)) if status == "review" and current is not None and proposed is not None else None
        results.append({"resource": row["address"], "status": status, "reason": reason,
                        "potential_monthly_savings": saving, "evidence": metrics,
                        "conflict_group": row["address"], "data_source": row.get("data_source", "unknown"),
                        "automatic_execution": False, "security_review": "required"})
    return results
