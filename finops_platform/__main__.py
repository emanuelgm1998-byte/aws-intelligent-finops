import argparse
import json
import sys
from jsonschema.exceptions import ValidationError as SchemaError
from pathlib import Path
from . import __version__
from .finance import roi, reconcile
from .pricing import estimate, cost_gate
from .safety import authorize, load_json
from .terraform import analyze_hcl, analyze_plan


def main():
    parser = argparse.ArgumentParser(description="FinOps local engineering CLI â€” no AWS execution")
    parser.add_argument("--mode", default="development")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("version")
    for local_command in ("demo", "dashboard", "package", "status"):
        commands.add_parser(local_command)
    for name in ("assess", "plan", "deploy"):
        commands.add_parser(name)
    analyze = commands.add_parser("analyze")
    analyze.add_argument("path")
    analyze.add_argument("--root", default=".")
    analyze.add_argument("--allow-sanitized-state", action="store_true")
    finance = commands.add_parser("roi")
    for name in ("baseline", "optimized", "recurring", "implementation", "acquisition"):
        finance.add_argument("--" + name, required=name in {"baseline", "optimized"}, default="0")
    report = commands.add_parser("report")
    report.add_argument("input")
    report.add_argument("--root", default=".")
    estimator = commands.add_parser("estimate")
    estimator.add_argument("input")
    estimator.add_argument("--root", default=".")
    estimator.add_argument("--as-of", required=True)
    estimator.add_argument("--maximum")
    configuration = commands.add_parser("configure")
    configuration.add_argument("--profile", choices=["starter", "professional", "enterprise"], default="professional")
    configuration.add_argument("--output", default="platform.local.yaml")
    validation = commands.add_parser("validate")
    validation.add_argument("--config", default="config/platform.example.yaml")
    for name in ("anomalies", "forecast", "commitments", "waste", "rightsize", "inventory"):
        command = commands.add_parser(name)
        command.add_argument("input")
        command.add_argument("--root", default=".")
    args = parser.parse_args()
    try:
        if args.command == "version":
            print(__version__)
            return 0
        if args.command in {"demo", "dashboard", "package", "status"}:
            authorize("demo", args.mode)
            from .demo import ROOT, run
            if args.command == "demo":
                run(ROOT / ".local/demo")
                print(json.dumps({"report": str(ROOT / ".local/demo/report.html"), "next": "python -m finops_platform dashboard", "data_source": "synthetic"}))
            elif args.command == "dashboard":
                from .server import serve
                serve()
            elif args.command == "package":
                from .packaging import package
                print(json.dumps(package()))
            else:
                print((ROOT / "IMPLEMENTATION-STATUS.md").read_text(encoding="utf-8"))
            return 0
        if args.command in {"configure", "validate", "anomalies", "forecast", "commitments", "waste", "rightsize", "inventory"}:
            authorize("analyze", args.mode)
            if args.command == "configure":
                from .configuration import configure
                result = configure(args.profile, args.output)
            elif args.command == "validate":
                from .configuration import load
                result = load(args.config)
            else:
                data = load_json(args.input, args.root)
                from .analytics import anomalies, forecast, opportunities
                from .finance import commitment
                if args.command == "anomalies":
                    result = anomalies(**data)
                elif args.command == "forecast":
                    result = forecast(**data)
                elif args.command == "commitments":
                    result = commitment(**data)
                elif args.command in {"waste", "rightsize"}:
                    result = opportunities(data)
                else:
                    result = analyze_plan(args.input, args.root)
            print(json.dumps(result, indent=2))
            return 0
        authorize(args.command, args.mode)
        if args.command == "analyze":
            path = Path(args.path)
            root = Path(args.root).resolve(strict=True)
            resolved = (path if path.is_absolute() else root / path).resolve(strict=True)
            if not resolved.is_relative_to(root):
                raise PermissionError("Analysis path is outside the authorized root")
            result = analyze_hcl(resolved) if resolved.is_dir() else analyze_plan(resolved, root, args.allow_sanitized_state)
        elif args.command == "roi":
            result = roi(args.baseline, args.optimized, args.recurring, args.implementation, args.acquisition)
        elif args.command == "report":
            result = reconcile(load_json(args.input, args.root))
        else:
            data = load_json(args.input, args.root)
            result = estimate(data["dimensions"], data["prices"], args.as_of)
            if args.maximum:
                result["gate"] = cost_gate(result, args.maximum)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 1 if result.get("gate", {}).get("passed") is False else 0
    except (ValueError, PermissionError, OSError, KeyError, TypeError, SchemaError) as exc:
        print(json.dumps({"error": type(exc).__name__, "message": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
