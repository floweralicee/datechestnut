#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 scripts/stock.py
python3 scripts/washes.py
exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup --python-exit-code 1 -P shots/003/build.py
