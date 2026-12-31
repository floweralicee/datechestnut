#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${PASS:-}" = kitchen ] || [ "${PASS:-}" = kitchen2 ]; then
    exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup -Y shots/003/playblasts/take-02/003-stir.blend --python-exit-code 1 -P shots/003/kitchen_revision.py
fi
if [ "${PASS:-}" = reel ]; then
    exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup -Y --python-exit-code 1 -P shots/003/reel.py
fi
if [ "${PASS:-}" = showcase ] || [ "${PASS:-}" = story ]; then
    exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup -Y shots/003/playblasts/take-02/003-stir.blend --python-exit-code 1 -P shots/003/showcase.py
fi
if [ "${PASS:-}" = acting ]; then
    exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup -Y "${STILL:-shots/003/renders/still-05/003.blend}" --python-exit-code 1 -P shots/003/acting.py
fi
python3 scripts/stock.py
python3 scripts/washes.py
exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b -t 6 --factory-startup --python-exit-code 1 -P shots/003/build.py
