# Tiled engine rewrite — what's next

What's already built is in [done.md](done.md). This file is only what's left before the tiled engine can replace `Pixel_Art_App.html`.

## 1. Stress test on iPhone (next up)
- Fast strokes, fast pinch-zoom, canvas flips and rotation on a real 11000 px canvas
- Save / reload of a big project: autosave time, IndexedDB size, PNG export time
- Watch memory with several layers + a 3D layer at once
- Fix whatever breaks before adding more features

## 2. Put the tiled engine under the main app (decided)
The main app keeps every feature and its UI exactly as they are. Only what's underneath changes:
- The main app's drawing, layers, undo, rendering, import and save go through the tiled engine
- Pixel layers vs photo layers are merged into one layer type, and the size guards and raster gate go away
- Beta-only parts get added to the main app as they are: 3D layer (incl. map colours), canvas rotation, memory probe, undo budget, `.pxtiles` / big PNG export
- Beta-only UI (compact top bar, beta layers drawer, beta File sheet) is dropped in favour of the main app's UI

## 3. Moving over (decided)
- The beta is a separate rewritten file, so a plain `git rebase` won't merge it into `Pixel_Art_App.html`; the engine has to be ported into the main file, feature by feature
- The old app is discarded once ported — it can be rebuilt from its commits
- Run both test suites (`run_tests.py` for the main app's features, `run_beta_tests.py` for the engine); bump `BUILD_VERSION`

## 4. After the move (from the main roadmap)
- Layer groups / folders
- Bucket / Wand feather
- Nudge
- Undo per spline point
- 3D: decide whether to keep OrbitControls on iPhone or replace it

## Open questions
- Minimum device: WebGL1 / Canvas2D fallbacks — how big a canvas should they allow?
