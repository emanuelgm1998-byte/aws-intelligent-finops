"""Strict local profiles and non-destructive configuration creation."""
import json
from pathlib import Path
import jsonschema
import yaml
from .demo import ROOT


def load(path):
    config = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    jsonschema.validate(config, json.loads((ROOT / "config/schema.json").read_text()))
    return config


def configure(profile, output):
    if profile not in {"starter", "professional", "enterprise"}:
        raise ValueError("Unknown profile")
    with Path(output).open("x", encoding="utf-8") as stream:
        stream.write((ROOT / "profiles" / (profile + ".yaml")).read_text())
    return load(output)
