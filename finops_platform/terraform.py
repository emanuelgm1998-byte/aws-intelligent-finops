"""Static input inspection. Never initializes or executes Terraform."""
from pathlib import Path
from .safety import read_local, load_json, AccessDenied


def classify(value):
    if isinstance(value, str) and ("${" in value or "%{" in value):
        return {"state": "dynamic", "value": None}
    if isinstance(value, dict):
        return {key: ({"state": "sensitive", "value": None} if any(token in key.lower() for token in ("password", "secret", "token", "private_key", "access_key")) else classify(item)) for key, item in value.items()}
    if isinstance(value, list):
        return [classify(item) for item in value]
    return {"state": "known", "value": value}


def mask(value, sensitive=False, unknown=False):
    if sensitive is True:
        return {"state": "sensitive", "value": None}
    if unknown is True:
        return {"state": "unknown", "value": None}
    if isinstance(value, dict):
        keys = set(value) | (set(unknown) if isinstance(unknown, dict) else set()) | (set(sensitive) if isinstance(sensitive, dict) else set())
        return {key: mask(value.get(key), sensitive.get(key, False) if isinstance(sensitive, dict) else False,
                          unknown.get(key, False) if isinstance(unknown, dict) else False) for key in sorted(keys)}
    if isinstance(value, list):
        return [mask(item, sensitive[i] if isinstance(sensitive, list) and i < len(sensitive) else False,
                     unknown[i] if isinstance(unknown, list) and i < len(unknown) else False) for i, item in enumerate(value)]
    return {"state": "known", "value": value}


def analyze_plan(path, root, allow_state=False):
    data = load_json(path, root)
    if str(data.get("format_version", "")).split(".")[0] != "1":
        raise ValueError("Unsupported Terraform JSON format version")
    resources = []
    if "resource_changes" in data:
        for row in data["resource_changes"]:
            change = row["change"]
            resources.append({"address": row["address"], "type": row["type"],
                              "actions": change["actions"], "attributes": mask(change.get("after") or {},
                              change.get("after_sensitive", {}), change.get("after_unknown", {})),
                              "ownership": "unknown", "ownership_evidence": "plan is not proof of live ownership"})
    elif "values" in data:
        if not allow_state:
            raise AccessDenied("Sanitized state ingestion requires explicit opt-in")
        def visit(module):
            for row in module.get("resources", []):
                resources.append({"address": row["address"], "type": row["type"],
                                  "attributes": mask(row.get("values", {}), row.get("sensitive_values", {})),
                                  "ownership": "unknown"})
            for child in module.get("child_modules", []):
                visit(child)
        visit(data["values"].get("root_module", {}))
    else:
        raise ValueError("Expected resource changes or an explicitly supplied sanitized state")
    return {"source": "provided_json", "resources": resources, "executed_terraform": False}


def analyze_hcl(directory):
    import hcl2
    root = Path(directory).resolve(strict=True)
    resources, modules, files = [], [], []
    for path in sorted(root.rglob("*.tf")):
        if any(part in {".terraform", ".git", ".venv"} for part in path.relative_to(root).parts):
            continue
        if len(files) >= 250:
            raise ValueError("Terraform input exceeds 250-file limit")
        source = read_local(path, root)
        parsed = hcl2.loads(source, serialization_options=hcl2.utils.SerializationOptions(strip_string_quotes=True))
        files.append(path.relative_to(root).as_posix())
        for block in parsed.get("resource", []):
            for kind, instances in block.items():
                for name, attributes in instances.items():
                    resources.append({"address": f"{kind}.{name}", "type": kind,
                                      "file": files[-1], "attributes": classify(attributes),
                                      "ownership": "unknown", "scope": str(path.parent.relative_to(root))})
        for block in parsed.get("module", []):
            modules.extend({"name": name, "configuration": classify(values), "downloaded": False} for name, values in block.items())
    return {"source": "static_hcl", "files": files, "resources": resources, "modules": modules,
            "executed_terraform": False, "limitations": ["Expressions are not evaluated", "Module instances are not expanded", "Static literals may contain unmarked sensitive information; treat output as confidential"]}
