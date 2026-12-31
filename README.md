# A Date and a Chestnut

Shot 003 is a two-second acting study in Blender 5.3.1 built from Still 05. The kitchen revision builds on the packed Take 02 and keeps its profile camera.

## Kitchen revision 02

Open `shots/003/work/kitchen-02/DateChestnut-003-Kitchen-v2.blend`. F12 renders the painted view. The solid viewport is set up for posing. The camera-side wall, ceiling, lights, steam and fine brush marks are hidden in the viewport for inspection. Use the Outliner to show them. Collection 14 contains the removable wall and roof. The orthographic shot camera clips past that wall. When moving the camera into the room, lower its near clipping distance first.

The six empties starting with `Set •` move the dishes, mug, jar, flask and lid with their details. The stove socket is a hidden cutter. The grip and stir remain editable on Mother • FK. The legs are a planted stance for this shot. The handheld props and painted highlights still favor the profile view.

Create a new copy under work before making manual edits. Rebuilding replaces the generated kitchen version. The build requires the local `playblasts/take-02/003-stir.blend` from the acting section below. No external references are needed to open the saved kitchen file.

```sh
export BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
PASS=kitchen2 ./build.sh
DIR=shots/003/work/kitchen-02
FILE="$DIR/DateChestnut-003-Kitchen-v2.blend"
"$BLENDER" -b -Y "$FILE" --python-exit-code 1 -P scripts/validate_assets.py
for frame in 1 48; do
    POSE_FRAME="$frame" "$BLENDER" -b -Y "$FILE" --python-exit-code 1 -P scripts/study_pose.py
done
"$BLENDER" -b -Y "$FILE" -o "$PWD/$DIR/Shot003-" -f 1 --python-expr 'import bpy as b; s=b.context.scene; s.cycles.samples=4; s.render.resolution_percentage=35' -o "$PWD/$DIR/preview/" -a
ffmpeg -framerate 24 -start_number 1 -i "$DIR/preview/%04d.png" -frames:v 48 -an -c:v libx264 -crf 15 -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "$DIR/DateChestnut-003-Kitchen-v2.mp4"
python3 scripts/compare_renders.py --kitchen2
```

The comparison uses the private shot.jpg and the first Kitchen 01 PNG. The previous room remains available via `PASS=kitchen ./build.sh`. Revision 02 refits the left arm and sleeve and uses a tapered inner window in collection 15 to match the board from the fixed camera. The preview command runs at 672 × 378. Saved camera stills default to 960 × 540.

## Rebuild

On macOS use Blender 5.3.1, Python 3 with Pillow and the system STHeiti Light font. Override the paths with BLENDER and CJK_FONT. The review sheet also uses macOS Helvetica. No external artwork or add-ons are needed to build the still.

```sh
export BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
./build.sh
PASS=clay ./build.sh
PASS=set ./build.sh
SIZE=100 SAMPLES=20 ./build.sh
ANGLES=1 "$BLENDER" -b --factory-startup -Y shots/003/build/003.blend --python-exit-code 1 -P scripts/validate_assets.py
"$BLENDER" -b --factory-startup -Y shots/003/build/003.blend --python-exit-code 1 -P scripts/study_pose.py
"$BLENDER" -b --factory-startup -Y shots/003/build/003.blend --python-exit-code 1 -P scripts/export_paints.py
python3 scripts/compare_renders.py
python3 scripts/board_check.py
```

The default review is 960 × 540. SIZE is a percentage of 1920 × 1080. Clay and kitchen renders go to `shots/003/renders`. The comparison requires private `refs/shot.jpg`, `refs/key.png` and `renders/still-04/003.png` or `renders/blockout.png`. The hand comparison also uses neutral views in `renders/still-04/pose`. The overlay uses the storyboard and the local fourth still. The builder itself consumes no film images. The original build is recoverable at d64a02c.

Open `shots/003/build/003.blend` and use F12 for the lit still. Solid mode only shows material swatches. For the arms select `Mother • FK` in collection 06b, toggle viewport overlays with Shift Alt Z and enter Pose Mode with Ctrl Tab. Rotate `Hand.R` for the paddle or `Forearm.L` for the near cuff. The grip empties set the bind alignment. Use the bones for pose changes. Use Save As under `shots/003/work` before hand edits. The build directory is replaced on rebuild. Review copies of the still and packed scene live in `shots/003/renders/still-05`. Earlier looks are archived under `still-01` through `still-04`. See `renders/staging.jpg`, `renders/hands.jpg` and `renders/revision.jpg` locally for the comparison. The private painting.jpg sheet compares the second color study and the Blender result if the study is available.

## Two-second motion test

Open the private `shots/003/playblasts/take-02/DateChestnut-003-Take02.mp4` to review the action. The companion `003-stir.blend` contains the editable keys. Save any manual changes under `shots/003/work` before rebuilding. The commands below replace generated take-02 files. Take 01 is archived locally and its source is available at e69fe75.

```sh
PASS=acting ./build.sh
TAKE=shots/003/playblasts/take-02/003-stir.blend
"$BLENDER" -b -Y "$TAKE" --python-exit-code 1 -P scripts/validate_assets.py
POSE_FRAME=48 "$BLENDER" -b -Y "$TAKE" --python-exit-code 1 -P scripts/study_pose.py
"$BLENDER" -b -Y "$TAKE" -f 1,19,23,37,41,45,48
# Inspect these poses before generating the remaining preview frames.
"$BLENDER" -b -Y "$TAKE" -f 2..18,20..22,24..36,38..40,42..44,46..47
python3 scripts/playblast.py
```

To regenerate the ending comparison, save the output of the current validate_assets.py on both packed takes to two local log files. Run `python3 scripts/playblast.py .local/take01.log .local/take02.log` with the corresponding paths. This adds the two final poses and measured paddle travel to ending.jpg. Leave the controls after the cut intact so the paddle is still moving at frame 48.

The acting build starts from the local packed Still 05. On a clean checkout first run the still build, then use `STILL=shots/003/build/003.blend PASS=acting ./build.sh`. FFmpeg and FFprobe are needed for the review movie. The private storyboard is optional for the grayscale sheet.

## Two-second process showcase

The local `shots/003/playblasts/showcase/DateChestnut-003-Breakdown.mp4` shows clay, the control mesh and the painted action at 24 fps. Build Take 02 and render all its numbered PNGs first. Keep the showcase and take-02 directories beside each other. The breakdown scene loads the painted frames as a relative image sequence.

```sh
PASS=showcase ./build.sh
DEMO=shots/003/playblasts/showcase/003-breakdown.blend
"$BLENDER" -b -Y "$DEMO" --python-exit-code 1 -P scripts/validate_assets.py
"$BLENDER" -b -Y "$DEMO" -f 1..32
python3 scripts/playblast.py --showcase
```

Edit the two keyed Value nodes in the compositor to change wipe timing. The mask uses corner UV distances to the original quad boundaries, before smoothing. The display reduces edge contrast on dense surfaces and omits small details and non-quad caps. The packager checks frame 32 against Take 02 and copies 33–48 directly from the painted preview. If the paint transition ends later, update this handoff too.

### Storyboard to paint

The five-stage version opens on panel 003 and the second predawn concept painting. The moving model enters at frame 17 of Take 02. The compositor packs the two private stills from `shots/003/refs/shot.jpg` and `shots/003/renders/color-study-02/DateChestnut-003-Predawn.png`. Keep the sibling `take-02/frames` directory for the animated paint sequence.

```sh
PASS=story ./build.sh
STORY=shots/003/playblasts/story/003-story.blend
"$BLENDER" -b -Y "$STORY" --python-exit-code 1 -P scripts/validate_assets.py
"$BLENDER" -b -Y "$STORY" -f 1,9,17..38
python3 scripts/playblast.py --story
```

The packager holds frames 1 and 9 for eight frames each, then uses the moving render and switches to the original painted frames after 38. If you edit the cut points in Blender, render the full sequence and update the packaging and validation timings. Review `playblasts/story/DateChestnut-003-Storyboard-to-Paint.mp4` and `stages.jpg` locally.

## Five-second storyboard reel

The current edit is `shots/003/playblasts/reel/DateChestnut-003-Storyboard-to-Paint-5s.mp4`. Open `003-reel.blend` in the Video Sequencer to adjust the holds. It links to frames 1 and 9 of the story version and all 48 frames of the original showcase. Keep both sibling frame folders in place. Build those two versions first if needed.

```sh
PASS=reel ./build.sh
REEL=shots/003/playblasts/reel/003-reel.blend
"$BLENDER" -b -Y "$REEL" --python-exit-code 1 -P shots/003/reel.py -a -- --verify
python3 scripts/playblast.py --reel
```

The check compares all 120 decoded frames with their sources, including the full duration of both stills. Check frames 36–37 and 72–73 in `reel/beats.jpg` when reviewing the cuts.

## Reusing the paint

The export command creates `assets/materials/Predawn-05.blend`. Append its materials or node groups into Blender. The eight base materials use local coordinates on rigid props. For deformation, capture PaintRest and PaintBound before skinning as shown in build.py. The separate light group accepts the painted color, the broken normal and an edge strength. The shot file includes UV washes tailored to this pose. For another character or prop paint a new wash to suit the form. See [production notes](docs/production-pipeline.md) for the lighting and compositing controls.

See [shot notes](shots/003/NOTES.md), [pipeline](docs/production-pipeline.md), [art and continuity](docs/art-direction.md), [technical research](docs/research.md) and [decisions](docs/approved-decisions.md). Git holds technical source and notes only.
