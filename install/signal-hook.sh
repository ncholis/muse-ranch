#!/usr/bin/env bash
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"

# Replace OWNER, REPO, and CHANNEL for this account.
# The public signal repo contains markers only, never task content.
OWNER="<github-owner>"
REPO="muse-ranch-signal"
CHANNEL="__CHANNEL__"
STATE_FILE="$HOME/hooks/state/muse-ranch-signal.last_value"
mkdir -p "$(dirname "$STATE_FILE")"

LAST_VALUE=""
if [[ -f "$STATE_FILE" ]]; then
  LAST_VALUE="$(cat "$STATE_FILE")"
fi

URL="https://raw.githubusercontent.com/${OWNER}/${REPO}/main/signal/${CHANNEL}.txt?x=$(date +%s)"
if ! VALUE="$(curl --fail --silent --show-error --max-time 10 "$URL")"; then
  log "signal fetch failed" '{}'
  silent "signal fetch inconclusive" '{}'
  exit 0
fi
VALUE="$(printf '%s' "$VALUE" | tr -d '[:space:]')"

if [[ -z "$VALUE" || "$VALUE" == "$LAST_VALUE" ]]; then
  silent "no new signal" '{}'
  exit 0
fi

if [[ "${HATCH_HOOK_DRY_RUN:-0}" != "1" ]]; then
  printf '%s' "$VALUE" > "$STATE_FILE"
fi

wake "muse coordinator signal bell" "$(jq -nc --arg marker "$VALUE" '{marker: $marker}')"
