#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${PASS:-}" = acting ]; then
    exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup -Y "${STILL:-shots/003/renders/still-05/003.blend}" --python-exit-code 1 -P shots/003/acting.py
fi
python3 scripts/stock.py
python3 scripts/washes.py
exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup --python-exit-code 1 -P shots/003/build.py
