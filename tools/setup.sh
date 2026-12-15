#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
test -f .agents/skills/make-suspense-drama/SKILL.md || { echo "Missing .agents folder. Upload the complete repository including hidden files." >&2; exit 1; }
node -e 'if(+process.versions.node.split(".")[0]<20)process.exit(1)' || { echo "Choose Node.js 22 or 24 in Codex Universal." >&2; exit 1; }
command -v npm >/dev/null || { echo "npm required" >&2; exit 1; }
packages=()
command -v curl >/dev/null || packages+=(curl)
command -v bzip2 >/dev/null || packages+=(bzip2)
if ! command -v python3 >/dev/null || ! python3 -c 'import venv,ensurepip' 2>/dev/null; then packages+=(python3 python3-venv); fi
if ! command -v ffprobe >/dev/null || ! ffmpeg -hide_banner -encoders 2>/dev/null | grep -w libx264 >/dev/null || ! ffmpeg -hide_banner -encoders 2>/dev/null | grep -w aac >/dev/null; then packages+=(ffmpeg); fi
if ! fc-list :lang=zh family 2>/dev/null | grep -F 'Noto Sans CJK SC' >/dev/null; then packages+=(fontconfig fonts-noto-cjk); fi
if (( ${#packages[@]} )); then
  elevate=()
  if (( EUID != 0 )); then elevate=(sudo -n); fi
  "${elevate[@]}" apt-get -o Acquire::Retries=3 update
  "${elevate[@]}" env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends "${packages[@]}"
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else "Select Python 3.12 in Codex")'
npm ci --include=optional --no-audit --no-fund
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check --timeout 60 --retries 3 -r requirements.txt
.venv/bin/python -m pip check
bash .agents/skills/make-suspense-drama/scripts/zipvoice_models.sh
python3 tools/doctor.py
