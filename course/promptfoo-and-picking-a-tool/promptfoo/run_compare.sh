#!/usr/bin/env bash
# The comparison run behind "The same suite in promptfoo": 11 golden cases x 2 prompts x 3 trials,
# Gemma 4 through Ollama, one test at a time. The llm-rubric check makes 66 Claude calls.
set -euo pipefail
cd "$(dirname "$0")"
export PATH=~/.nvm/versions/node/v24.11.0/bin:$PATH
export PROMPTFOO_DISABLE_TELEMETRY=1 PARCEL_BACKEND=ollama
export PROMPTFOO_PYTHON="$(cd ../../.. && pwd)/.venv/bin/python"
npx -y promptfoo@0.125.1 eval -c compareconfig.yaml --repeat 3 -j 1 --no-cache \
  -o results-compare.json -o results-compare.html
