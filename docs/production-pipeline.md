# Shot 003 production pipeline

The reference machine is an M4 Pro with 48 GB unified memory, 20 GPU cores and Metal. The initial volume had about 71 GiB free. Verified Blender 5.3.1 (embedded Python 3.13.13), host Python 3.14.3, Pillow 12.1.1, FFmpeg 8.1 and Git 2.39.5. The interactive device list includes CPU and Metal. The restricted background session exposes CPU only. CPU compositing avoids a failed Metal initialization. A desktop thumbnail cache warning did not affect the Blender file or the checked PNG.

## Source map

| File | Purpose |
| --- | --- |
| build.sh and shots/003/build.py | Start from factory settings, convert camera units, create mesh tools, choose render pass |
| scripts/stock.py | Draw deterministic scalar masks for paint, wall print and mug lettering in build/maps |
| scripts/washes.py and gouache.py | Author color blocks and hatching per material, then bind them as packed UV textures on the model |
| bristles.py | Anchor short edge marks to specific mesh owners using the rest-pose silhouette |
| pigment.py | Shared normal and color group plus material-family settings |
| kitchen.py and paper.py | Construct stove, counter, vessels, lattice, individually printed and curled sheets |
| mother.py | Subdivision cages, sweep sections, garment, facial marks and pose hierarchy |
| arms.py and fit.py | Solve the elbow positions, build closed hands, fit pads, shape the shawl and add jacket fastenings |
| rig.py | Construct the 36-bone arm and hand rig and assign weights after the rest-pose paint bind |
| scripts/study_pose.py | Inspect the profile, front, overhead, paddle grip, reverse grip and shawl in neutral light |
| accents.py | Fit strokes against evaluated surfaces and parent by hit owner |
| air.py | Build steam, depth treatment, halation and color falloff |
| scripts/inspect_scene.py | Inventory scenes, lighting, layers, groups and selected connections |
| scripts/validate_assets.py | Verify packing, pot, grip, deforming paint coordinates and compositor, optionally render alternate views |
| scripts/export_paints.py | Export appendable base materials and paint groups independently of the shot |
| scripts/compare_renders.py | Create private contact sheets and grayscale checks |
| staging.py | Position set pieces in world space after the UV and brush bind |
| scripts/board_check.py | Compare an earlier and current pose with private storyboard contours |

## Working with the shot

1. Preserve the last useful scene and image together. Run commands in README.md from the repository root. The camera looks along positive Y and slightly down. P(x, v, y) holds a point at a chosen position in the 960 by 540 field as its depth changes. The world scale is 0.00265 metres per unit. It is a staging convention.
2. Rebuild the default view first. Use the clay pass to isolate masses and the set pass to catch lines hidden by the mother. All shader masks are packed on save. The clean checkout can rebuild from source on the documented Mac without private references.
3. Review at thumbnail and delivery size. Limited sample count introduces variance at thin translucent edges. For Still 01, 32 samples at 1080p took about 52 seconds with six CPU threads. Confirm cost again before any future sequence.
4. Reopen in a fresh process for validation. Use the FK bones for fitting. The right hand and paddle share a bind pivot and both use Hand.R. The cuff follows the forearm. Test the wrist seam and painted marks again after posing. The far shoulder, face details and drape follow this composition. Camera changes require another fit check. Fine paint currently follows rigid parents. Steam uses shaped translucent strips and has no animation.
5. Stage named scripts and notes, check the index, then compare the pushed SHA with local HEAD. Never stage assets, references, caches, working scenes or footage.

## Repeating the paint treatment

Use the two groups in the local Predawn-05 library. The shared scumble controls grain direction, pigment load and tilt. The edge group adds a cool, broken accent where the form turns toward the window. Keep it low on skin. Its light vector is world-space and tuned to 003. Retune for each lighting direction. Work at the scale used in this set or adjust grain frequency.

1. The base swatches use object coordinates by default. For a deforming surface, add the point attributes PaintRest (vector of local mesh positions) and PaintBound (float of 1) in the bind pose. See bind_grain in build.py. The UV layer Gouache carries form-specific color. Bind before the armature. The shot’s hand accents take their weights from the nearest grip vertices.
2. Set the Figure value AOV on the principal character materials. In air.py the depth mix softens the set. The Figure pass selects a smaller filter with uniformity 16 to hold the lid of the eye and the fingers. Render both 50% and 100% to judge the strokes. The size scales with output resolution.
3. Adjust the overlapping steam surfaces in collection 03c. Their density tapers at the edges and noise breaks up the curls. Preserve the lighter area above the porridge and the negative space between the plume and profile. The sheaves of light and steam were built for the shot camera. Inspect after reframing.
4. After appending the library to a new file, save and reopen. The eight base materials and two groups should load with marks.png and fibres.png packed. The shot’s wash textures belong with the character and set. The library excludes them.

## Local tool check

The optional MCP trial used a separate Blender process with factory preferences, a project-only add-on and the Python client from the installed package. Local evidence is in `.local/probe.log` and `.local/viewport.png`. The add-on returned 138 objects from the old file. The session was closed after inspection. The command-line build is independent of MCP, Bun and the 337 MB reference file.

## Still 02 paint workflow

Edit each color patch in scripts/washes.py in its named local region. Texture UVs are created in gouache.py from undeformed vertices in the authored rest pose. The masks are attached to individual surfaces and require no live camera projection. Align the hand painted planes with a changed rest pose before building strokes. The grip and surrounding sleeve have separate maps. The ink plate on the mug uses a second, cylindrical UV set.

Change edge color, width, spacing and angle in bristles.py. The ray casts happen once during construction. The resulting ribbons use a color attribute for opacity and pigment. Soft edges and camera-facing strips are composition-specific. Inspect 100% crops and the grayscale thumbnail for highlights that suggest shiny plastic. Keep each version in a separate ignored review folder.

## Still 03 anatomy checks

Run study_pose.py on the packed scene. It writes six diagnostic images under pose beside the Blender file. The script hides the kitchen and reassigns materials in memory. Use a fresh process to validate. The neutral hands and cloth reveal intersections that painted colors can conceal. The check in validate_assets.py measures mesh clearance and exercises the controls on a temporary pose in memory. It creates no keyframes.

The starting joint coordinates live in arms.py. The elbow guide selects a bend direction while the shoulder and wrist determine reach. The right hand is built in paddle coordinates. The left closes around the leading pleat. Fit the hand to the evaluated prop before binding. In the rig, the first three bones per side form the arm and wrist chain. Each digit has three more. Weights are provisional for the closed pose. Visible folds near the grip have a Pinch • tension shape key on the shawl. Cloth contact is fitted at rest and will need adjustment if the wrist moves.

## Still 04 storyboard comparison

Judge the staging on a neutral render. The master reference is panel 003. Read the next panel for the hairline and expression. Color concepts supply palette only. The head is modeled in its bowed rest pose, so the head pivot is neutral. The wrist bend report uses vectors measured in the same armature space for both bones. The upper arms are 141 units long and the forearms 112. Normalize the elbow reach in model space, then adjust the cloth to follow it.

Run scripts/board_check.py locally after a beauty build. Its turquoise lines show the board's dark contours in the native aspect ratio over each render. Compare crown, fringe, nose, chin, elbow, shaft, rim and lid. No contours are imported to Blender or used for shading. The script reads the private board and previous still and writes only to the ignored renders folder.

## Lessons from the still

The eye can disappear when an extended hair tip lands on it. Check the swept fringe and brow together. Contour rings supporting a nose can leave shelves across a cheek. Smooth the lateral vertices and keep the profile fixed. Fit board seams to the actual lid surface. A vessel at the wrong depth can read as sitting in the congee. Check the counter line and contact shadow in isolation.
