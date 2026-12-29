# A Date and a Chestnut

Shot 003 is a still-frame look-development test in Blender 5.3.1. The integrated frame awaits direction. Motion is on hold.

## Rebuild

On macOS use Blender 5.3.1, Python 3 with Pillow and the system STHeiti Light font. Override the paths with BLENDER and CJK_FONT. The review sheet also uses macOS Helvetica. No external artwork or add-ons are needed to build the still.

```sh
export BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
./build.sh
PASS=clay ./build.sh
PASS=set ./build.sh
SIZE=100 SAMPLES=20 ./build.sh
ANGLES=1 "$BLENDER" -b --factory-startup -Y shots/003/build/003.blend --python-exit-code 1 -P scripts/validate_assets.py
python3 scripts/compare_renders.py
```

The default review is 960 × 540. SIZE is a percentage of 1920 × 1080. Clay and kitchen renders go to `shots/003/renders`. The comparison requires private `refs/shot.jpg`, `refs/key.png` and `renders/blockout.png`. The original build is recoverable at d64a02c.

Open `shots/003/build/003.blend` and use F12 for the lit still. Solid mode only shows material swatches. Select the named MOVE and POSE empties in the Outliner. Use Save As under `shots/003/work` before hand edits. The build directory is replaced on rebuild. Review copies of the still and packed scene live in `shots/003/renders/still-02`. The previous look is archived under `still-01`. See `renders/revision.jpg` locally for the comparison. The revised materials use painted UV color blocks, a small amount of light response and individual brush marks parented to the mesh.

See [shot notes](shots/003/NOTES.md), [pipeline](docs/production-pipeline.md), [art and continuity](docs/art-direction.md), [technical research](docs/research.md) and [decisions](docs/approved-decisions.md). Git holds technical source and notes only.
