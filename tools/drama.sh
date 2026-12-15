#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
scripts="$root/.agents/skills/make-suspense-drama/scripts"
[[ $# -ge 2 ]] || { echo 'Usage: bash tools/drama.sh NAME init|status|book|lock|check|render ...' >&2; exit 2; }
name="$1"; shift
case "$name" in ''|.*|*/*) echo 'Use a single project folder name' >&2; exit 2;; esac
project="$root/projects/$name"
if [[ "$1" == init ]]; then mkdir -p "$project"/{assets,episodes,shots,renders}; fi
cd "$project"
if [[ "$1" == render ]]; then
  shift
  exec node "$scripts/render.mjs" "$@"
fi
exec python3 "$scripts/continuity.py" "$@"
