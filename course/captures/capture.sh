#!/usr/bin/env bash
# Real screenshots of Parcel's web pages, for the course videos.
#
#   course/captures/capture.sh [out-dir]        run from Parcel's folder
#
# Needs playwright-cli (npm install -g @playwright/cli).
# The chat capture talks to Gemma 4 through Ollama, so it needs Ollama running with
# gemma4:latest pulled. Set NO_CHAT=1 to skip it. Every other page reads recorded runs.
# The chat's conversation is saved next to the screenshots (traces/), so you can check it.
set -euo pipefail

OUT=${1:-course/captures/out}
PORT=${PORT:-8100}
SESSION=parcel-captures
BASE="http://127.0.0.1:$PORT"
mkdir -p "$OUT"

backend=ollama
[[ "${NO_CHAT:-}" == 1 ]] && backend=mock
PARCEL_TRACE_DIR="$OUT/traces" uv run python -m parcel.web --backend "$backend" --port "$PORT" \
  > "$OUT/server.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null; playwright-cli -s=$SESSION close >/dev/null 2>&1 || true' EXIT

for _ in $(seq 1 30); do curl -sf "$BASE/style.css" >/dev/null && break; sleep 1; done

pw() { playwright-cli -s="$SESSION" "$@" >/dev/null; }

# A 1920 x 1080 window, the size of a video frame.
pw open "$BASE/"
pw resize 1920 1080

shot() {  # shot <file name> <address> [--full-page]
  pw goto "$BASE$2"
  pw screenshot --filename="$OUT/$1.png" "${@:3}"
  echo "  $OUT/$1.png"
}

wait_for_reply() {  # a model can take a minute; give up after five
  for _ in $(seq 1 100); do
    if playwright-cli -s="$SESSION" eval "document.querySelector('.pending') ? 'busy' : 'idle'" \
        2>/dev/null | grep -q idle; then
      return
    fi
    sleep 3
  done
  echo "Parcel didn't reply within five minutes" >&2
  exit 1
}

say() {  # type a customer message and wait for Parcel's reply
  pw fill "input[name=message]" "$1"
  # Enter waits for the next page, and a model can take longer than that wait.
  # A timeout here is expected: wait_for_reply does the real waiting.
  pw press Enter || true
  sleep 1
  wait_for_reply
}

LOOK=course/look-before-you-measure
CAPSTONE=course/capstone-model-swap/evals

echo "Recorded runs:"
shot conversations-list "/conversations?run=$LOOK/runs/gemma4.jsonl&labels=$LOOK/notes.csv"
shot conversation-c009 "/conversation?run=$LOOK/runs/gemma4.jsonl&n=8" --full-page
shot review-c009 "/review?run=$LOOK/runs/gemma4.jsonl&labels=$LOOK/notes.csv&n=8"
shot results-gemma "/results?evals=$CAPSTONE&run=runs/gemma_t1-3.jsonl"
shot results-haiku-vs-gemma \
  "/results?evals=$CAPSTONE&run=runs/haiku_api_t1-3.jsonl&baseline=runs/gemma_t1-3.jsonl"

if [[ "$backend" == ollama ]]; then
  echo "Chat with Gemma 4 (the cracked chair):"
  playwright-cli -s="$SESSION" cookie-clear >/dev/null
  pw goto "$BASE/"
  say "My order HL-10252 arrived with a cracked chair leg. Can I get my money back?"
  say "dev.patel@example.com"
  pw screenshot --filename="$OUT/chat-cracked-chair.png" --full-page
  echo "  $OUT/chat-cracked-chair.png"
  pw click "text=End and save conversation"
fi
