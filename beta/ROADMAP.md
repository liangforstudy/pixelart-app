# Tiled engine rewrite — what's next

What's already built is in [done.md](done.md). This file is only what's left before the tiled engine can replace `Pixel_Art_App.html`.

## 1. Put the tiled engine under the main app (in progress)
Built as `pixel_beta.html`, next to `Pixel_Art_App.html`, which stays the old app for now. Phases 1 to 5 are done (V2_9_9). V2_10_0 puts Create Canvas, Resize Canvas, Transform and the Select tool's resize / rotate on one shared box engine.

Decided Dec 24: the rewrite keeps the name `pixel_beta.html` and lives on the `pixel-beta` branch. It isn't merged to `main` until that's asked for.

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
   - *4b step 2, done in V2_9_6*: bucket fill runs on a window around the tap (1024² to start, doubling while the fill comes within close-gaps + 2 px of an inner window edge), sampling only that window in 256-row chunks; results are window-local `{ mask, count, x0, y0, w, h }` (mirror fills and global fills are lists of parts; global fill goes tile by tile). The fill preview canvas is the window's size (capped at 2048 px, scaled up with CSS). `wandSelection` is a `SelMask` of 256 px tile masks shared copy-on-write between undo snapshots; wand, lasso, rect select, fill selection and delete use it. The selection tint and marching ants are drawn on one screen-sized canvas over the viewport from the visible tiles (smaller tile copies when zoomed out). The shape preview is sized to the shape
   - *4b step 3, done in V2_9_7*: vector layers keep their raster in 256 px tiles (rasterised in 2048 px chunks, only the tiles their splines touch) and draw on the stage like paint layers, masks and clips included, so a vector layer with a mask no longer falls back to the DOM layers. The transform screen reads the piece straight from the tiles, previews only the visible region (exact under ~4M px, a quick draw beyond) and writes the result back tile by tile. Spritesheet export goes in strips above 4096×4096. The resize screen counts cropped pixels from tile masks with a preview capped at 4096; image import fills layers in strips; the averaged reference eyedropper draws only the sampled square. `MAX_CANVAS_SIDE` is now 11000. Still whole-picture (budget 21): the DOM-fallback paths (`compositeMaskOrClip`, `renderRawPixelLayer`, full layer canvases when the stage is off), small-canvas save/export paths, Portrait-only helpers and Mapart-matched references
5. **Beta-only features:** 3D layer (incl. map colours), memory probe, `.pxtiles` — *done in V2_9_8*: a 3D layer is a reference layer (`Model3DLayer`) showing a live three.js render of a GLB/glTF model, so it moves, scales, rotates, saves and stays out of exports like any reference. three.js 0.187.0 loads from jsDelivr (import map) only when a 3D layer is used; offline the layer keeps its last saved picture and model and the rest of the app works. Layers drawer › 🧊 3D model (picker with no type filter, the file is checked after picking); Debug › Add 3D demo layer. Settings: Orbit 3D (full-screen pad with three.js OrbitControls, drag the light orbs, bar with Reset view / + Light / Done), Reset camera, Bake to pixel layer (canvas resolution, exact map colours, snapped to the Mapart palette in that profile, one undo), Look Sharp / Pixel, animation clip / Play / Loop / Time, Minecraft map colours Off / Flat (61) / Staircase (183) with per-layer matching or the Customise default (live colour table, built in slices), sky light and per-light type / colour / strength. Renders in its own small WebGL context and copies into the layer canvas the stage draws; only when something changed or a clip is playing. Undo snapshots share the scene; Duplicate makes an independent copy. Saves carry the GLB (base64), the view state and the last picture. Debug › Memory Probe (grow 32 MB at a time, optional hold for app switching, crash reported on the next load). File › Open beta project (.pxtiles), also recognised by Load Project: paint layers, reference layers and 3D layers come across (blend Add becomes Screen)
   - *Done in V2_9_9*: paint.net `.pdn` import, reference folders and Copy as, ported from V2_8_21.
6. **Finish:** both test suites pass (*done Dec 24 on V2_9_9*: `pixel_beta.html` 796, `Pixel_Art_App.html` 631, stage 1 beta 221, 0 failed). On hold until the rewrite replaces the old app: check on a real iPhone, bump `BUILD_VERSION`, `pixel_beta.html` becomes `Pixel_Art_App.html`, `beta/` retired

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
- Vector layers (decided Dec 19): keep the pixel-snapped look, drawn into 256 px tiles from the stored splines. Possible later: draw gradient fills from their formula on the GPU instead of storing full tiles (a gradient layer fills every tile, ~480 MB at 11000×11000)

## Open questions
None.
