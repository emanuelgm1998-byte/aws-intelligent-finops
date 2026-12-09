"""Explicit-usage resource mapping. Unknown resources never disappear from reports."""
import json
from .demo import ROOT
from .pricing import estimate


def estimate_inventory(inventory, usage, prices, as_of, region="us-east-1", currency="USD"):
    coverage = json.loads((ROOT / "config/resource-coverage.json").read_text())
    dimensions, unsupported = [], []
    seen = set()
    for row in inventory["resources"]:
        address = row["address"]
        scope = row.get("scope", ".")
        key = scope + ":" + address
        if key in seen:
            raise ValueError("Duplicate resource address within a module scope")
        seen.add(key)
        mapping = coverage.get(row["type"])
        if not mapping:
            unsupported.append({"address": address, "reason": "unsupported_resource_type"})
            continue
        assumptions = usage.get(key, usage.get(address, {}))
        for dimension in mapping["dimensions"]:
            quantity = assumptions.get(dimension)
            dimensions.append({"address": key, "resource_type": row["type"], "region": region,
                               "dimension": dimension, "unit": dimension, "currency": currency,
                               "quantity": quantity})
    result = estimate(dimensions, prices, as_of)
    result["unsupported_resources"] = unsupported
    result["resource_coverage"] = {"total": len(inventory["resources"]), "mapped": len(inventory["resources"]) - len(unsupported)}
    if unsupported:
        result["monthly_total"] = None
        result["status"] = "partially_estimated" if result["estimated_subtotal"] is not None else "unknown"
    result["scope_note"] = "Declared standard dimensions only. Select SKU-specific prices; validate omitted optional features, tax, commitments, tiers and discounts separately."
    return result
