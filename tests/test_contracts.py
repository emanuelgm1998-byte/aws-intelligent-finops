import pytest
from finops_platform.mapping import estimate_inventory
from finops_platform.configuration import configure, load
from finops_platform.reports import render
from finops_platform.ingestion import ingest, persist
import json


def test_unsupported_resource_cannot_pass_as_complete():
    result = estimate_inventory({"resources": [{"address": "aws_unknown.a", "type": "aws_unknown"}]}, {}, [], "2026-12-09")
    assert result["monthly_total"] is None
    assert result["status"] == "unknown"


def test_known_resource_missing_usage_stays_unknown():
    result = estimate_inventory({"resources": [{"address": "aws_instance.a", "type": "aws_instance"}]}, {}, [], "2026-12-09")
    assert result["coverage"]["declared_dimensions"] == 3
    assert result["monthly_total"] is None


def test_configuration_no_overwrite_or_cloud_toggle(tmp_path):
    target = tmp_path / "config.yaml"
    configure("professional", target)
    with pytest.raises(FileExistsError):
        configure("professional", target)
    config = load(target)
    config["allow_aws_api"] = True
    target.write_text(json.dumps(config))
    with pytest.raises(Exception):
        load(target)


def test_reports_escape_untrusted_content():
    assert "<script>" not in render({"x": "<script>alert(1)</script>"}, "html")
    assert "'=cmd" in render({"=cmd": "value"}, "csv")


def test_ingestion_and_persistence(tmp_path):
    path = tmp_path / "billing.json"
    records = [{"record_id": "a", "currency": "USD", "cost_basis": "synthetic", "period": "2026-12", "data_source": "synthetic", "service": "EC2", "cost": "10.25"}]
    path.write_text(json.dumps(records))
    _, report = ingest(path, tmp_path)
    assert report["total"] == "10.25"
    assert persist(tmp_path / "audit.db", report) == 1
