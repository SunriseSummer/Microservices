#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash build.sh
export LD_LIBRARY_PATH="$STDX:${LD_LIBRARY_PATH:-}"
python3 verify.py
python3 outbox.py
