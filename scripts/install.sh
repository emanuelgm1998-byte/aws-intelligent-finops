#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -f .venv/bin/python ]; then python3 -m venv .venv; fi
.venv/bin/python -m pip install -r requirements.lock
npm ci --ignore-scripts --prefix dashboard/frontend
npm run build --prefix dashboard/frontend
.venv/bin/python -m finops_platform demo
printf '%s\n' 'Ready: .venv/bin/python -m finops_platform dashboard'
