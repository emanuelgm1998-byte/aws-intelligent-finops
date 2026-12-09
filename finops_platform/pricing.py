"""Explicit dimension estimation with provenance, expiry and unknown coverage."""
from datetime import date
from decimal import Decimal
from .finance import FinancialError, money, nonnegative


def estimate(dimensions, prices, as_of, max_age_days=90):
    instant = date.fromisoformat(as_of)
    index = {}
    for price in prices:
        key = tuple(price[k] for k in ("resource_type", "region", "dimension", "unit", "currency"))
        if key in index:
            raise FinancialError("Duplicate pricing dimension")
        for name in ("source", "data_source", "effective_date", "last_updated", "confidence"):
            if not price.get(name):
                raise FinancialError("Pricing provenance incomplete")
        nonnegative(price["rate"])
        index[key] = price
    rows, total, currency, provenance = [], Decimal(0), None, None
    for item in dimensions:
        if currency and currency != item["currency"]:
            raise FinancialError("Mixed estimate currencies")
        currency = item["currency"]
        key = tuple(item[k] for k in ("resource_type", "region", "dimension", "unit", "currency"))
        price, status, cost = index.get(key), "unknown_price", None
        if item.get("quantity") is None:
            status = "requires_usage_input"
        elif price:
            age = (instant - date.fromisoformat(price["last_updated"])).days
            if age < 0 or age > max_age_days or date.fromisoformat(price["effective_date"]) > instant:
                status = "stale_or_future_price"
            else:
                if provenance and provenance != price["data_source"]:
                    raise FinancialError("Cannot mix synthetic and verified pricing")
                provenance = price["data_source"]
                cost = nonnegative(item["quantity"]) * nonnegative(price["rate"])
                total += cost
                status = "estimated"
        rows.append({"address": item["address"], "dimension": item["dimension"], "status": status,
                     "monthly_cost": money(cost) if cost is not None else None,
                     "price_source": price["source"] if price else None})
    known = sum(row["status"] == "estimated" for row in rows)
    complete = bool(rows) and known == len(rows)
    return {"status": "estimated" if complete else "partially_estimated" if known else "unknown",
            "estimated_subtotal": money(total) if known else None,
            "monthly_total": money(total) if complete else None, "currency": currency,
            "data_source": provenance, "coverage": {"estimated_dimensions": known, "declared_dimensions": len(rows)},
            "coverage_scope": "Declared dimensions only; not proof of complete resource or bill coverage", "items": rows}


def cost_gate(result, maximum):
    if result["status"] != "estimated" or result["monthly_total"] is None:
        return {"passed": False, "reason": "incomplete_estimate"}
    return {"passed": nonnegative(result["monthly_total"]) <= nonnegative(maximum), "reason": "monthly_threshold"}
