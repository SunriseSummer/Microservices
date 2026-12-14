#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work ../film
# Keep the recorded voice and cue files. Regenerate them explicitly with voice.py if desired.
rm -f work/part[0-9][0-9].mp4
python3 score.py
python3 render.py build 1 32
python3 finish.py
python3 extras.py
