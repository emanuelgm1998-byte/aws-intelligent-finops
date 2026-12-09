"""Conservative literal HCL edits, isolated proposal artifacts and bound reviews."""
import difflib
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import hcl2
from .safety import read_local

ALLOWED = {"aws_instance": {"instance_type"}, "aws_ebs_volume": {"type", "iops", "throughput"},
           "aws_db_instance": {"instance_class"}, "aws_ecs_task_definition": {"cpu", "memory"},
           "aws_lambda_function": {"memory_size"}, "aws_cloudwatch_log_group": {"retention_in_days"}}


def digest(data):
    return hashlib.sha256(data if isinstance(data, bytes) else json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def propose(source, root, address, field, value, destination, evidence):
    kind, name = address.split(".")
    if field not in ALLOWED.get(kind, set()):
        raise PermissionError("Unsupported edit requires manual review")
    if evidence.get("ownership") != "managed" or not evidence.get("references"):
        raise PermissionError("Managed ownership and supporting evidence are required")
    if field == "retention_in_days" and (type(value) is not int or value < evidence.get("minimum_retention_days", 365)):
        raise PermissionError("Retention requirement would be violated")
    text = read_local(source, root)
    parsed = hcl2.loads(text, serialization_options=hcl2.utils.SerializationOptions(strip_string_quotes=True))
    tree = hcl2.parses_to_tree(text)
    targets = []
    for block in tree.find_data("block"):
        head = block.children[:3]
        if len(head) != 3:
            continue
        spans = [text[c.meta.start_pos:c.meta.end_pos] for c in head if hasattr(c, "meta")]
        if spans != ["resource", json.dumps(kind), json.dumps(name)]:
            continue
        bodies = [c for c in block.children if getattr(c, "data", None) == "body"]
        for body in bodies:
            for attr in body.children:
                if getattr(attr, "data", None) == "attribute":
                    ident = attr.children[0]
                    if text[ident.meta.start_pos:ident.meta.end_pos] == field:
                        targets.append(attr.children[-1])
    if len(targets) != 1:
        raise ValueError("Expected one unambiguous literal attribute; manual change required")
    expr = targets[0]
    old = text[expr.meta.start_pos:expr.meta.end_pos]
    try:
        old_value = json.loads(old)
    except ValueError as exc:
        raise ValueError("Dynamic expressions cannot be rewritten") from exc
    if type(old_value) not in (str, int) or type(value) is not type(old_value):
        raise ValueError("Edit must preserve a supported literal type")
    proposed = text[:expr.meta.start_pos] + json.dumps(value) + text[expr.meta.end_pos:]
    updated = hcl2.loads(proposed, serialization_options=hcl2.utils.SerializationOptions(strip_string_quotes=True))
    expected = json.loads(json.dumps(parsed))
    found = 0
    for block in expected.get("resource", []):
        if kind in block and name in block[kind]:
            block[kind][name][field] = value
            found += 1
    if found != 1 or updated != expected:
        raise ValueError("AST comparison rejected an unexpected structural change")
    destination = Path(destination).resolve()
    source_root = Path(root).resolve()
    if destination.is_relative_to(source_root):
        raise PermissionError("Proposal output must be outside the input source directory")
    destination.mkdir(parents=True, exist_ok=False)
    metadata = {"schema_version": "1.0", "address": address, "field": field, "before": old_value, "after": value,
                "source_hash": digest(text.encode()), "evidence": evidence, "replacement_risk": "unknown_without_authorized_plan",
                "status": "pending", "deployment_authorized": False}
    metadata["proposal_hash"] = digest(metadata)
    files = {"current.tf": text, "proposed.tf": proposed,
             "changes.patch": "".join(difflib.unified_diff(text.splitlines(True), proposed.splitlines(True), "current.tf", "proposed.tf")),
             "proposal.json": json.dumps(metadata, indent=2),
             "cost-impact.json": json.dumps(evidence.get("cost_impact", {"status": "unknown"}), indent=2),
             "security-review.json": json.dumps({"status": "requires_independent_review", "allowlisted_edit": True}),
             "implementation-guide.md": "# Review proposal\n\nReview evidence, replacement risk and operating requirements. This artifact does not authorize apply. Preserve original source for separately reviewed rollback.\n"}
    for filename, content in files.items():
        (destination / filename).write_text(content, encoding="utf-8", newline="")
    (destination / "checksums.sha256").write_text("".join(digest((destination / name).read_bytes()) + "  " + name + "\n" for name in sorted(files)))
    return metadata


def approve(directory, reviewer, requester, expected_hash, minutes=15):
    if not reviewer or reviewer == requester or not 1 <= minutes <= 60:
        raise PermissionError("Independent reviewer and bounded expiry required")
    directory = Path(directory)
    proposal = json.loads((directory / "proposal.json").read_text())
    actual = proposal.pop("proposal_hash")
    if actual != expected_hash or digest(proposal) != actual:
        raise PermissionError("Proposal content changed")
    for line in (directory / "checksums.sha256").read_text().splitlines():
        checksum, name = line.split("  ", 1)
        target = (directory / name).resolve()
        if not target.is_relative_to(directory.resolve()) or digest(target.read_bytes()) != checksum:
            raise PermissionError("Artifact integrity failed")
    result = {"reviewer": reviewer, "requester": requester, "proposal_hash": actual,
              "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=minutes)).isoformat(),
              "scope": "local simulated review", "deployment_authorized": False}
    with (directory / "approval.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
    return result
