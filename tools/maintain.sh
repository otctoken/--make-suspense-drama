#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if ! python3 tools/doctor.py; then
  echo 'Cached dependencies unavailable or outdated. Running setup.'
  bash tools/setup.sh
fi
