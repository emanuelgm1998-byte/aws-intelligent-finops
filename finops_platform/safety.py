"""Development distribution authorization and bounded local file access."""
import json
from pathlib import Path


class AccessDenied(PermissionError):
    pass


def authorize(operation, mode="development"):
    allowed = {"analyze", "estimate", "compare", "inventory", "roi", "report", "demo", "test", "configure", "validate"}
    if mode != "development" or operation not in allowed:
        raise AccessDenied("This development distribution permits local analysis only; cloud execution is blocked")


def read_local(path, root, max_bytes=8_000_000):
    root = Path(root).resolve(strict=True)
    candidate = Path(path)
    candidate = candidate if candidate.is_absolute() else root / candidate
    resolved = candidate.resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise AccessDenied("Input must be a regular file inside the authorized directory")
    if resolved.stat().st_size > max_bytes:
        raise ValueError("Input exceeds import limit")
    with resolved.open("rb") as stream:
        data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError("Input exceeds import limit")
    return data.decode("utf-8-sig")


def load_json(path, root):
    def constant(_):
        raise ValueError("Nonfinite JSON number")
    return json.loads(read_local(path, root), parse_float=str, parse_constant=constant)
