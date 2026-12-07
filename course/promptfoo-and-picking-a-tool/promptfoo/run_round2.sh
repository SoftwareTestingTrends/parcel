#!/usr/bin/env bash
# The medium exercise: round 2's prompt on the golden cases, code checks only (no Claude calls).
set -euo pipefail
cd "$(dirname "$0")"
export PATH=~/.nvm/versions/node/v24.11.0/bin:$PATH
export PROMPTFOO_DISABLE_TELEMETRY=1 PARCEL_BACKEND=ollama
export PROMPTFOO_PYTHON="$(cd ../../.. && pwd)/.venv/bin/python"
npx -y promptfoo@0.125.1 eval -c round2config.yaml --repeat 3 -j 1 --no-cache --no-write \
  -o ../solutions/medium.json
