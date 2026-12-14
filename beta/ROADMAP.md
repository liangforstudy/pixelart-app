# Tiled engine rewrite — what's next

What's already built is in [done.md](done.md). This file is only what's left before the tiled engine can replace `Pixel_Art_App.html`.

## 1. Put the tiled engine under the main app (next up)
In progress as `pixel_beta.html` (next to `Pixel_Art_App.html`, which stays on V2_8_20 until the move is done).

The main app keeps every feature and its UI exactly as they are. Only what's underneath changes:
- Done in V2_9_0: one tiled layer type (256 px tiles, old photo-layer saves open as normal layers), tile undo with the 512 MB budget, part-transparent pixels kept on save and import, saving a masked layer no longer deletes the pixels it hides
- The main app's drawing, layers, undo, rendering, import and save go through the tiled engine
- The size guards and raster gate go away
- Beta-only parts get added to the main app as they are: 3D layer (incl. map colours), canvas rotation, memory probe, `.pxtiles` / big PNG export
- Beta-only UI (compact top bar, beta layers drawer, beta File sheet) is dropped in favour of the main app's UI

## 2. Moving over (decided)
- The beta is a separate rewritten file, so a plain `git rebase` won't merge it into `Pixel_Art_App.html`; the engine has to be ported into the main file, feature by feature
- The old app is discarded once ported — it can be rebuilt from its commits
- Run both test suites (`run_tests.py` for the main app's features, `run_beta_tests.py` for the engine); bump `BUILD_VERSION`

## 3. After the move (from the main roadmap)
- Layer groups / folders
- Bucket / Wand feather
- Nudge
- Undo per spline point
- 3D: decide whether to keep OrbitControls on iPhone or replace it

## Open questions
None. Decided: without WebGL2, the canvas limit is 4096 px a side on WebGL1 and 2000 px on Canvas2D.
