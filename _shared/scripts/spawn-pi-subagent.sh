#!/bin/zsh
# Spawn a Pi sub-agent and wait for its output.
# Usage: spawn-pi-subagent.sh "<prompt>" "<tools>" [timeout_min] [cwd]
set -e
PROMPT="$1"
TOOLS="${2:-read,write,edit,bash,grep,find,ls}"
MAX_MIN="${3:-10}"
CWD="${4:-$(pwd)}"
PI_BIN="${PI_BIN:-/Users/lixb/.local/bin/pi-bin}"
MODEL="${PI_MODEL:-glm-5.2}"
PROVIDER="${PI_PROVIDER:-zai}"

cd "$CWD"
TIMEOUT_BIN="$(command -v timeout 2>/dev/null || command -v gtimeout 2>/dev/null || echo '')"
if [[ -n "$TIMEOUT_BIN" ]]; then
  "$TIMEOUT_BIN" "${MAX_MIN}m" "$PI_BIN" -a --no-session \
    --provider "$PROVIDER" --model "$MODEL" --thinking high \
    --tools "$TOOLS" \
    -p "$PROMPT" 2>&1 || echo "SUBAGENT_TIMEOUT_OR_ERROR (exit=$?)"
else
  "$PI_BIN" -a --no-session \
    --provider "$PROVIDER" --model "$MODEL" --thinking high \
    --tools "$TOOLS" \
    -p "$PROMPT" 2>&1 || echo "SUBAGENT_ERROR (exit=$?)"
fi
