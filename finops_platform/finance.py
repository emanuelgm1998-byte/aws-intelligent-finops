"""Deterministic, currency-aware financial primitives. No network dependencies."""
from collections import defaultdict
from fractions import Fraction
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


class FinancialError(ValueError):
    pass


def decimal(value):
    if isinstance(value, (float, bool)) or value is None:
        raise FinancialError("Supply financial values as decimal strings or integers")
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise FinancialError("Invalid monetary value") from exc
    if not result.is_finite():
        raise FinancialError("Financial values must be finite")
    return result


def nonnegative(value):
    number = decimal(value)
    if number < 0:
        raise FinancialError("Negative quantity or price")
    return number


def money(value):
    return str(decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def reconcile(records):
    if not records:
        return {"total": "0.00", "records": 0, "scope": None, "by_service": {}}
    seen, totals, scope = {}, defaultdict(Decimal), None
    for row in records:
        key = row["record_id"]
        dimensions = tuple(row[name] for name in ("currency", "cost_basis", "period", "data_source"))
        if scope is not None and scope != dimensions:
            raise FinancialError("Cannot combine currencies, bases, periods or data provenance")
        scope = dimensions
        if key in seen:
            if seen[key] != row:
                raise FinancialError("Conflicting duplicate financial record")
            continue
        amount = decimal(row["cost"])
        kind = row.get("charge_type", "usage")
        if kind not in {"usage", "credit", "refund", "tax", "discount", "commitment"}:
            raise FinancialError("Unknown charge type")
        if amount < 0 and kind not in {"credit", "refund", "discount"}:
            raise FinancialError("Negative cost requires an adjustment classification")
        if kind in {"credit", "refund", "discount"} and amount > 0:
            raise FinancialError("Adjustments must be nonpositive")
        nonnegative(row.get("usage_quantity", "0"))
        seen[key] = row
        totals[row["service"]] += amount
    return {"total": money(sum(totals.values(), Decimal(0))), "records": len(seen),
            "scope": dict(zip(("currency", "cost_basis", "period", "data_source"), scope)),
            "by_service": {key: str(value) for key, value in sorted(totals.items())}}


def roi(baseline, optimized, recurring="0", implementation="0", acquisition="0"):
    baseline, optimized, recurring, implementation, acquisition = map(nonnegative,
        (baseline, optimized, recurring, implementation, acquisition))
    gross = baseline - optimized
    net = gross - recurring
    upfront = implementation + acquisition
    annual = net * 12
    return {"classification": "potential", "gross_monthly_savings": money(gross),
            "net_monthly_savings": money(net), "annualized_net_savings": money(annual),
            "upfront_cost": money(upfront), "first_year_net_benefit": money(annual - upfront),
            "payback_months": money(upfront / net) if net > 0 else None,
            "first_year_roi_percent": money((annual - upfront) / upfront * 100) if upfront > 0 else None}


def allocate(total, weights):
    total = decimal(total).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    parsed = {key: Fraction(nonnegative(value)) for key, value in weights.items()}
    denominator = sum(parsed.values())
    if not denominator:
        raise FinancialError("Allocation needs positive total weight")

    # Allocate whole cents first, then award remaining cents by fractional rank.
    # Work on magnitudes so reversing a charge reverses each allocation exactly.
    cents = abs(int(total * 100))
    keys = sorted(parsed)
    quotas = {key: divmod(cents * parsed[key] / denominator, 1) for key in keys}
    residual = cents - sum(whole for whole, _ in quotas.values())
    ranked = sorted(keys, key=lambda key: quotas[key][1], reverse=True)
    extra = set(ranked[:residual])
    sign = -1 if total < 0 else 1
    return {key: money(Decimal(sign * (quotas[key][0] + int(key in extra))).scaleb(-2)) for key in keys}


def commitment(eligible_hourly, discount_fraction, committed_hourly, hours):
    usage, discount, commitment, hours = map(nonnegative, (eligible_hourly, discount_fraction, committed_hourly, hours))
    if discount >= 1:
        raise FinancialError("Discount must be less than one")
    covered_ondemand = commitment / (1 - discount)
    optimized = (commitment + max(Decimal(0), usage - covered_ondemand)) * hours
    baseline = usage * hours
    return {"baseline": money(baseline), "scenario_cost": money(optimized),
            "potential_savings": money(baseline - optimized),
            "overcommitment": covered_ondemand > usage,
            "assumption": "Constant eligible hourly demand; no tiering or upfront payment"}


def select_savings(recommendations):
    groups, selected = set(), []
    for row in recommendations:
        group = row["conflict_group"]
        if group in groups:
            raise FinancialError("Conflicting recommendations require separate scenarios")
        groups.add(group)
        selected.append(decimal(row["net_monthly_savings"]))
    return money(sum(selected, Decimal(0)))
