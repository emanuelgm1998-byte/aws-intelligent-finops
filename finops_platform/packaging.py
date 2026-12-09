"""Reproducible source packaging with explicit source allowlist."""
import hashlib
import json
import zipfile
from .demo import ROOT


def package():
    allowed = {"finops_platform", "tests", "dashboard", "examples", "scripts", "docs", "assets", "architecture", "config", "profiles", "policies", "terraform", ".github"}
    excluded = {".venv", ".local", "node_modules", "dist", ".terraform", "__pycache__", ".pytest_cache", ".ruff_cache"}
    files = {}
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if not path.is_file() or any(part in excluded for part in relative.parts):
            continue
        if relative.parts[0] not in allowed and not (len(relative.parts) == 1 and (path.suffix in {".md", ".toml", ".lock"} or path.name in {".gitignore", ".gitattributes", "sbom.cdx.json"})):
            continue
        if path.suffix in {".pyc", ".db", ".tfstate", ".tfplan", ".tsbuildinfo"} or path.name.startswith(".env"):
            continue
        files[relative.as_posix()] = path.read_bytes()
    manifest = {name: hashlib.sha256(body).hexdigest() for name, body in files.items()}
    files["manifest.json"] = (json.dumps({"version": "0.1.0-dev", "architecture": "V2", "files": manifest}, sort_keys=True, indent=2) + "\n").encode()
    directory = ROOT / "dist"
    directory.mkdir(exist_ok=True)
    target = directory / "aws-intelligent-finops-0.1.0-dev.zip"
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, body in sorted(files.items()):
            entry = zipfile.ZipInfo("aws-intelligent-finops/" + name, date_time=(2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, body)
    checksum = hashlib.sha256(target.read_bytes()).hexdigest()
    (directory / "checksums.sha256").write_text(checksum + "  " + target.name + "\n", encoding="ascii")
    return {"archive": str(target), "sha256": checksum, "files": len(files)}
