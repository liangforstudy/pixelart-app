# Tiled engine rewrite — what's next

What's already built is in [done.md](done.md). This file is only what's left before the tiled engine can replace `Pixel_Art_App.html`.

## 1. Put the tiled engine under the main app (in progress)
In progress as `pixel_beta.html` (next to `Pixel_Art_App.html`, which stays on V2_8_20 until the move is done).

The main app keeps every feature and its UI exactly as they are. Only what's underneath changes.

Done in V2_9_0: one tiled layer type (256 px tiles, old photo-layer saves open as normal layers), tile undo with the 512 MB budget, part-transparent pixels kept on save and import, saving a masked layer no longer deletes the pixels it hides.

### Renderer (decided Dec 18)
`pixel_beta.html` is the base. The beta's renderer replaces the main app's per-layer full-size DOM canvases outright: one stage canvas drawing visible tiles with mip levels, stand-in tiles while zooming, nothing drawn while idle.
- Renderer order: WebGL2, then WebGL1, then Canvas2D
- No canvas size limit on any of them (WebGL1 and Canvas2D may just be slower on big canvases)
- The main app's camera (zoom steps, pinch, pan, rotation) drives the stage, so the feel stays the same
- Overlays (grid, selection, mirror, cursor, shape preview) stay as they are, on top of the stage
- Rotation snap stays at the main app's 3°; the beta's R key (reset rotation) is added

### Phases (each one pushed and testable on iPhone)
1. **Stage, paint layers only:** the beta's renderer under the existing UI, following the main app's camera — *done in V2_9_1*: WebGL2 / WebGL1 / Canvas2D stage (pick one with `?renderer=webgl1`, `canvas2d` or `dom`), mip levels, nothing drawn while idle. Used when every visible layer is a Normal-blend pixel layer and no group has a blend mode; anything else still shows through the old DOM layer canvases until phase 2. The old canvases are still kept up to date (hidden) because thumbnails, masks and export read them
2. **Compositing:** all 16 blend modes, group opacity/blend, masks and clips, reference and vector layers in their place in the stack — *done in V2_9_2*: the stage draws the canvas's own layer order (including group blend wrappers), all 16 blend modes on screen-size buffers, masks and clips per tile, vector and reference layers from their canvases. Only a vector layer with a mask/clip still falls back to the DOM layers. Rotated reference edges aren't anti-aliased on the stage (same as the beta's rotation)
3. **Old canvases out:** remove the per-layer full-size canvases, the raster gate and the size guards — *done in V2_9_3*: pixel, mask and clip layer canvases shrink to 1×1 while the stage draws (full size again only if it falls back); thumbnails come from the tiles' smaller copies; export, flatten, eyedropper and masks read the tiles; the raster gate (Debug slider, force-enable button, greyed tools) is gone. The 2000 px cap is phase 4
4. **Big-canvas paths:** save, export (strip PNG from the beta), bucket fill, thumbnails; raise the size cap towards 11000
   - *4a, done in V2_9_4*: one `MAX_CANVAS_SIDE` limit (New Canvas, resize sheet and screen, image import, opening saves), raised from 2000 to 4096 — the largest canvas iOS Safari will make, so every path that still builds a full-size canvas keeps working
   - *4b step 1, done in V2_9_5*: export, thumbnails and the eyedropper draw any region at any scale straight from the tiles (`flattenTreeRegion`, same Canvas2D blending as before); above 4096×4096 PNG export is written in 256-row strips (CompressionStream, stored-deflate fallback) and saves store only painted 256 px tiles; flip works tile by tile. A static test counts whole-picture canvases/arrays (`FULL_SIZE_BUDGET`, only goes down)
   - *4b step 2, next*: bucket fill and selections (wand, lasso, overlays) tile-aware. Plan:
     - Fill runs the existing algorithm (incl. close gaps, 8-way) on a window around the tap instead of the whole picture: start ~1024², sample only that window (`getU32`, or `flattenTreeRegion` for ALL LAYERS), and double the window whenever the fill comes within close-gaps radius + 2 px of a window edge that isn't the canvas edge. Same result as a whole-picture fill, much less memory for normal fills
     - Results become `{ mask, count, x0, y0, w, h }` (window-local); update `applyBucketMask`, `showBucketPreview` (preview canvas sized to the window, placed with CSS), swipe fill, the threshold gesture and `computeBucketMaskMirrored`
     - Global fill (fill every matching pixel) works tile by tile, never building a whole-picture array
     - `wandSelection` becomes per-tile masks (like the beta's `sel.tiles`), with the overlays drawn by the stage instead of whole-picture canvases
   - *4b step 3*: vector layers and the transform screen; spritesheet export in strips; then raise `MAX_CANVAS_SIDE` to 11000
5. **Beta-only features:** 3D layer (incl. map colours), memory probe, `.pxtiles`
6. **Finish:** both test suites pass, bump `BUILD_VERSION`, `pixel_beta.html` becomes `Pixel_Art_App.html`, `beta/` retired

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
None.
