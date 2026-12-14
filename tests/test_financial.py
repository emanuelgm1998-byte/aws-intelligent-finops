from decimal import Decimal
import json
import pytest
from finops_platform.finance import FinancialError, decimal, roi, allocate, reconcile, commitment, select_savings
from finops_platform.pricing import estimate, cost_gate
from finops_platform.safety import authorize, read_local
from finops_platform.terraform import analyze_plan, analyze_hcl


@pytest.mark.parametrize("value", [True, 0.1, "NaN", "Infinity", None, "bad"])
def test_invalid_financial_values(value):
    with pytest.raises(FinancialError):
        decimal(value)


def test_roi_independent_expected_values():
    result = roi("1000", "700", "50", "1000", "500")
    assert result["net_monthly_savings"] == "250.00"
    assert result["payback_months"] == "6.00"
    assert result["first_year_roi_percent"] == "100.00"


@pytest.mark.parametrize("optimized", ["100", "110"])
def test_no_payback_for_nonpositive_savings(optimized):
    assert roi("100", optimized, implementation="20")["payback_months"] is None


def test_zero_upfront_no_division():
    assert roi("100", "50")["first_year_roi_percent"] is None


def test_allocation_reconciles_cents():
    allocated = allocate("0.01", {"a": "1", "b": "1", "c": "1"})
    assert sum(map(Decimal, allocated.values())) == Decimal("0.01")


def test_conflicting_savings_blocked():
    with pytest.raises(FinancialError):
        select_savings([{"conflict_group": "ec2-a", "net_monthly_savings": "10"}] * 2)


def test_overcommitment_can_cost_more():
    result = commitment("1", ".3", "2", "730")
    assert result["overcommitment"]
    assert result["potential_savings"] == "-730.00"


def test_reconciliation_duplicate_and_credit():
    row = dict(record_id="1", currency="USD", cost_basis="amortized", period="2026-12", data_source="synthetic", service="EC2", cost="10")
    credit = row | {"record_id": "2", "charge_type": "credit", "cost": "-2"}
    assert reconcile([row, row, credit])["total"] == "8.00"
    with pytest.raises(FinancialError):
        reconcile([row, row | {"cost": "11"}])
    with pytest.raises(FinancialError):
        reconcile([row, credit | {"currency": "EUR"}])


@pytest.mark.parametrize("operation", ["assess", "plan", "deploy", "apply", "destroy", "bedrock", "remote-state"])
def test_cloud_blocked(operation):
    with pytest.raises(PermissionError):
        authorize(operation)


def test_mode_toggle_cannot_bypass():
    with pytest.raises(PermissionError):
        authorize("analyze", "deployment")


def test_path_escape(tmp_path):
    outside = tmp_path / "outside.txt"
    outside.write_text("secret")
    root = tmp_path / "inside"
    root.mkdir()
    with pytest.raises(PermissionError):
        read_local("../outside.txt", root)


def test_pricing_coverage_and_expiry():
    dimension = dict(address="aws_instance.a", resource_type="aws_instance", region="us-east-1", dimension="compute", unit="hour", currency="USD", quantity="730")
    price = dimension | dict(rate="0.1", source="fixture", data_source="synthetic", effective_date="2026-12-01", last_updated="2026-12-01", confidence="synthetic")
    assert estimate([dimension], [price], "2026-12-09")["monthly_total"] == "73.00"
    for item in [dimension | {"quantity": None}, dimension | {"unit": "GB"}]:
        result = estimate([item], [price], "2026-12-09")
        assert result["monthly_total"] is None
        assert not cost_gate(result, "100")["passed"]
    assert estimate([dimension], [price], "2027-12-09")["monthly_total"] is None


def test_plan_masks_sensitive_and_unknown(tmp_path):
    plan = {"format_version": "1.2", "resource_changes": [{"address": "aws_db_instance.a", "type": "aws_db_instance", "change": {"actions": ["create"], "after": {"password": "never-export", "size": 2}, "after_sensitive": {"password": True}, "after_unknown": {"arn": True}}}]}
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    result = analyze_plan("plan.json", tmp_path)
    assert "never-export" not in json.dumps(result)
    assert result["resources"][0]["attributes"]["arn"]["state"] == "unknown"


def test_hcl_does_not_execute(tmp_path):
    (tmp_path / "main.tf").write_text('resource "aws_instance" "a" { instance_type = var.size }')
    result = analyze_hcl(tmp_path)
    assert not result["executed_terraform"]
    assert result["resources"][0]["attributes"]["instance_type"]["state"] == "dynamic"


def test_allocation_never_turns_small_charges_into_credits():
    weights = dict.fromkeys("dcba", "1")
    assert allocate("0.02", weights) == {"a": "0.01", "b": "0.01", "c": "0.00", "d": "0.00"}
    assert allocate("-0.02", weights) == {"a": "-0.01", "b": "-0.01", "c": "0.00", "d": "0.00"}


def test_allocation_uses_largest_remainder_and_preserves_zero_weight():
    assert allocate("0.05", {"a": 0, "b": "0.1", "c": "0.2"}) == {"a": "0.00", "b": "0.02", "c": "0.03"}
    with pytest.raises(FinancialError):
        allocate("1", {"a": "0"})


def test_allocation_reconciles_all_cent_values():
    for cents in range(101):
        amount = Decimal(cents).scaleb(-2)
        weights = {"b": "0.75", "a": "0.25", "c": "1.3", "d": "1.3"}
        result = allocate(amount, weights)
        assert sum(map(Decimal, result.values())) == amount
        assert all(Decimal(value) >= 0 for value in result.values())
        assert result == allocate(amount, dict(reversed(list(weights.items()))))
