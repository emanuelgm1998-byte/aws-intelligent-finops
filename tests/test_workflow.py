import json
import pytest
from finops_platform.analytics import anomalies, forecast, opportunities
from finops_platform.proposals import propose, approve
from finops_platform.demo import run

SOURCE = '# keep this comment\nresource "aws_instance" "web" {\n instance_type = "m5.xlarge"\n ami = "ami-synthetic"\n}\n'


@pytest.fixture
def source(tmp_path):
    folder = tmp_path / "input"
    folder.mkdir()
    (folder / "main.tf").write_text(SOURCE)
    return folder


def test_safe_literal_proposal_preserves_source(source, tmp_path):
    destination = tmp_path / "proposal"
    p = propose("main.tf", source, "aws_instance.web", "instance_type", "m5.large", destination,
                {"ownership": "managed", "references": ["synthetic-30day-observation"]})
    assert (source / "main.tf").read_text() == SOURCE
    assert (destination / "proposed.tf").read_text() == SOURCE.replace('"m5.xlarge"', '"m5.large"')
    assert not p["deployment_authorized"]
    assert len(list(destination.iterdir())) == 8
    assert not approve(destination, "reviewer", "requester", p["proposal_hash"])["deployment_authorized"]


@pytest.mark.parametrize("ownership", ["existing", "external", "unknown", "optional"])
def test_ownership_blocks(source, tmp_path, ownership):
    with pytest.raises(PermissionError):
        propose("main.tf", source, "aws_instance.web", "instance_type", "m5.large", tmp_path / "proposal",
                {"ownership": ownership, "references": ["test"]})


def test_proposal_change_rejects_approval(source, tmp_path):
    folder = tmp_path / "proposal"
    p = propose("main.tf", source, "aws_instance.web", "instance_type", "m5.large", folder,
                {"ownership": "managed", "references": ["test"]})
    (folder / "proposed.tf").write_text("modified")
    with pytest.raises(PermissionError):
        approve(folder, "reviewer", "requester", p["proposal_hash"])


def test_independent_reviewer(source, tmp_path):
    folder = tmp_path / "proposal"
    p = propose("main.tf", source, "aws_instance.web", "instance_type", "m5.large", folder,
                {"ownership": "managed", "references": ["test"]})
    with pytest.raises(PermissionError):
        approve(folder, "same", "same", p["proposal_hash"])


def test_dynamic_expression_not_rewritten(source, tmp_path):
    (source / "main.tf").write_text(SOURCE.replace('"m5.xlarge"', "var.size"))
    with pytest.raises(ValueError):
        propose("main.tf", source, "aws_instance.web", "instance_type", "m5.large", tmp_path / "proposal",
                {"ownership": "managed", "references": ["test"]})


def test_destructive_field_not_allowlisted(source, tmp_path):
    with pytest.raises(PermissionError):
        propose("main.tf", source, "aws_instance.web", "ami", "replacement", tmp_path / "proposal",
                {"ownership": "managed", "references": ["test"]})


def test_no_proposal_inside_source(source):
    with pytest.raises(PermissionError):
        propose("main.tf", source, "aws_instance.web", "instance_type", "m5.large", source / "proposal",
                {"ownership": "managed", "references": ["test"]})


def test_insufficient_metrics_do_not_claim_savings():
    resource = {"address": "a", "type": "aws_instance", "ownership": "managed", "monthly_cost": "100", "proposed_monthly_cost": "50",
                "metrics": {"cpu_p95": "1", "observation_days": 30}}
    result = opportunities([resource])[0]
    assert result["status"] == "investigate"
    assert result["potential_monthly_savings"] is None


def test_statistics_and_scenarios():
    assert anomalies(["10"], "100")["status"] == "insufficient_history"
    assert anomalies(["10"] * 7, "20")["status"] == "anomaly"
    assert forecast("100", "0.1", 3)["months"] == ["100.00", "110.00", "121.00"]


def test_end_to_end_demo(tmp_path):
    result = run(tmp_path / "demo")
    assert result["estimate"]["monthly_total"] == "146.00"
    assert result["roi"]["net_monthly_savings"] == "68.00"
    assert result["proposal"]["after"] == "m5.large"
    assert json.loads((tmp_path / "demo/report.json").read_text())["data_source"] == "synthetic"
    assert run(tmp_path / "demo")["proposal"]["proposal_hash"] == result["proposal"]["proposal_hash"]
