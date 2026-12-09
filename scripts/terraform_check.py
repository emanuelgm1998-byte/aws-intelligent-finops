"""Credential-isolated validation of project-owned roots using mock providers only."""
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "TF_VAR_", "TF_CLI_ARGS"))}
cache = ROOT / ".local/provider-cache"
cache.mkdir(parents=True, exist_ok=True)
env.update(AWS_EC2_METADATA_DISABLED="true", AWS_CONFIG_FILE=str(ROOT / ".local/no-config"),
           AWS_SHARED_CREDENTIALS_FILE=str(ROOT / ".local/no-credentials"),
           TF_IN_AUTOMATION="1", TF_PLUGIN_CACHE_DIR=str(cache))
results = {}
subprocess.run(["terraform", "fmt", "-check", "-recursive", "terraform"], cwd=ROOT, env=env, check=True)
for directory in sorted((ROOT / "terraform/stacks").iterdir()):
    if directory.is_dir():
        if any(cache.rglob("terraform-provider-aws*")):
            env.pop("TF_PLUGIN_CACHE_DIR", None)
        for command in [["init", "-backend=false", "-input=false", *([f"-plugin-dir={cache}"] if any(cache.rglob("terraform-provider-aws*")) else [])], ["validate", "-no-color"], ["test", "-no-color"]]:
            subprocess.run(["terraform", *command], cwd=directory, env=env, check=True, timeout=300)
        results[directory.name] = "mock_validated"
(ROOT / ".local/terraform-validation.json").write_text(json.dumps(results, indent=2))
