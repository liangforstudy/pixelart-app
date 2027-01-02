# Pixel Art App --- Code Documentation & Handoff

**Documented against:** `Pixel_Art_App_V1_47.html` (BUILD_VERSION `V1_47`).

`Pixel_art_app_core_code_philosophy.md` is authoritative over this document. Its central rule applies to everything here: no engine or algorithm is authoritative because it already exists; changing or adding one needs research (incl. a web search), pros/cons, agreement, and a lighter/faster check. This file records what exists, why, and what bit us.

## 0. Doc set and reading order

1. `Pixel_Art_App___Fix_List.md`, `Pixel_Art_App___Roadmap_Feature_Ideas.md`, `Pixel_Art_App___Renamed_Identifiers_and_Migration.md` -- read together, first.
2. This document.
3. Reference only (look up, don't read front to back): `Pixel_Art_App___DOM_Structure_and_Hooks.md`, `Pixel_Art_App___Functions_Documentation_Part1.md`/`Part2.md`, `Pixel_Art_App___Class_Methods_Documentation.md`.
4. Optional: `Pixel_Art_App___Build_History.md`, `Pixel_art_app_bugs_squashed_V1.md` (narratives).

Docs describe the code; the HTML is ground truth. LLM-written docs (these included) are not authoritative where they disagree with source. Checking these files costs fewer tokens than searching past chats, so keep them accurate. Cap: all docs together under 130 KB, no padding.

## 0.1 Working rules

- Plan in sessions before restructuring or roadmap work: in scope, deferred, systems touched. Get it confirmed before code.
- Full scope is expected; don't offer reduced-scope versions.
- After changing the HTML, ask whether to overwrite or bump the version before delivering. The file name never changes: it is always `Pixel_Art_App.html`, and each version is a commit on `main` (see the README, which wins over this doc). Bump `BUILD_VERSION` inside the file and name the commit after it (`V2.0: ...` for `V2_0`). Underscores for minor fixes (`V2_0_1`).
- Run the suite of the app you changed before every commit: `tests/run_main_tests.py` for `Pixel_Art_App.html`, `tests/run_pixel_beta_tests.py` for `pixel_beta.html` (see `tests/README.md`). Add a test for each new feature.
- Ask before removing ambiguous code. Dead-function scan: list top-level names, count occurrences, inspect count <= 1 by hand.
- Fix List: only explicitly requested items; don't propose additions.
- Verify every change: `node --check` on the script, function inventory diff, duplicate-id check, every `getElementById` target resolves. Behaviour: Playwright against the real file (below). `_perftest` builds for perf experiments outside the numbered lineage.
- Testing targets: iOS Safari (primary), w3schools run preview, desktop Edge/Chrome for DevTools.

## 1. Current state

**Purpose:** single-file HTML/CSS/JS pixel-art and sprite editor, iOS-Safari-first, MediBang Paint alternative. Three areas: pixel/vector canvas editor, Portrait 40x40 tile mode, PMD sprite-animation editor. A separate large-image editing app (ImageData pipeline, workers, tiled processing, colour-to-alpha, blur) is scoped (v0.1 doc) but not built.

**Recent builds**
- **V1_44** -- `bulkPixelWrite()`: loops of plot() redraw once instead of once per pixel. Fixed a full-canvas wand-delete freeze on ImageLayer (637k full-layer renders; now ~0.3s for 1.07M px). Wrapped: wand delete, rect delete, cut/stamp, resize stamp, shapes, brush stamps, stroke interpolation, bucket (both modes).
- **V1_44_1** -- ImageLayer got `applyVisualState`, `blendMode`, clone of blendMode (Add Pixel Layer crashed on >999px canvases). Raster gate: buttons greyed via `.size-gated` (still tappable) and a toast explains why; `showAppToast()` added.
- **V1_44_2** -- canvas checkerboard is 8 canvas px per square (floor 4 screen px below 0.5x zoom), matching Paint.NET/MediBang.
- **V1_44_3** -- canvas rotation persisted. `canvasRotation` was write-only (the release parked the angle there and zeroed `cameraRotation`, so every twist snapped back). `cameraRotation` is now the only rotation state; live snap within 3 degrees of 90s; `resetCameraTransform` became `resetCameraPanZoom` (zoom no longer straightens the canvas).
- **V1_45** -- `reanchorCameraPanAfterZoomSnap()`: pinch release no longer shifts the canvas (4.4 grid cells before, 0 after, any rotation). CLEAR and the per-row broom work on ImageLayer (`clearLayerContent()` prefers `layer.clear()`); `ImageLayer.setPixelData` rewritten against imageData.
- **V1_46** -- built-in on-screen keyboard and numeric keypad removed (iOS 16px focus-zoom fixed by 16px fields). Native inputs everywhere; the one remaining keydown listener is app shortcuts.
- **V1_47** -- IndexedDB gallery (section 3.4); one save format for file and gallery; Fix List 1, 2, 7 fixed; autosave on page hide.
- **V2_2** -- Mapart profile (section 3.11): whole-map canvases (128 px maps, up to 7x7), locked Minecraft map palette, staircase toggle, import snapping.
- **V2_3** -- Grid lines moved to the View panel; Mapart adds 16 px chunk and 128 px map lines (section 3.11); grid on/off saved per project. Solid background fill (roadmap 9, section 3.13).
- **V2_4** -- Hold Space to pan (every profile, any tool, from anywhere in the viewport; `spacePanHeld`, ignored in text fields). Fixed Pan-tool mouse drags (window mousemove now forwards `g.manualPan`).
  Reference layers: canvas holds the image once at its own size (`drawSource`, cap `REFERENCE_MAX_DIM` 4096) and CSS scales it; per-layer `sampling` auto/pixel/smooth (auto = pixelated while each image px >= 1 device px), saved; 1:1 ACTUAL SIZE (`setActualSize`, whole-cell position). Still guide-only for exports, but gallery card thumbnails and the eyedropper include visible references (`flattenTreeToCanvas` `includeRefs`; eyedropper ignores the background). `sampleAt` gives exact colours.
  Thumbnails: `drawImageFitted` (halving downscale with high-quality smoothing, nearest when enlarging, aspect kept); layer thumbs rendered at shown size x DPR (72 strip / 28 or 64 full, re-rendered on mode switch); gallery card 400px.
- **V2_5** -- Mapart colour methods and eyedropper sample size:
  Mapart colour methods (Customise > MAPART COLOUR MATCHING, app-wide, `pixelArtMapartPrefs`): the 7 mapartcraft choices; every mapart snap uses `mapartMetric` + squared distance (CIEDE2000 modes use `colourDeltaE2000`). Written from published maths (IEC sRGB, Lindbloom D50 matrix, CIE Lab, Sharma 2005, CAM16 in Material's HCT variant); tests pin reference values. mapartcraft's CIE76/CIEDE2000 skip gamma decode, so off-palette picks can differ from it. Debug drawer: MAPART SNAP TOASTS.
  Thumbnail privacy (gallery long-press): 🕶️ Thumbnail Opacity sheet (`openThumbPrivacySheet`): per layer/group `thumbOpacity` (saved only when < 100%; new layers 100%) used only by `generateThumbnailDataURL` via `flattenTreeToCanvas(..., thumb)`; reminder toast once per project per page load (`thumbPrivacyToastShown`). 🙈 Hide Thumbnail: `thumbHidden` in meta and save data; the card is just the name strip (no thumbnail area, `.thumb-hidden-card`), the image is still generated and stored.
  Eyedropper sample size (Tools drawer while the eyedropper is on, `pixelArtEyedropSample`): Point or N x N average (alpha-weighted, mostly-transparent = transparent); the cursor shows the square.
- **V2_6** -- Transform screen (section 3.14): Default mode for one layer or its selected pixels.
  Wheel zoom anchors on the mouse (`zoomAtClientPoint`, reuses `reanchorCameraPanAfterZoomSnap`); +/- buttons still zoom about the centre. System mouse pointer hidden only in `.pixel-cursor-mode` (drawing tool on a pixel-like layer); with a mouse the pixel cursor stays while hovering (the 500 ms fade is touch-only) and hides on mouseleave.

**Known open**
- Option B (drop PixelLayer's Proxy, keep both classes) decided, not implemented. A full-canvas PixelLayer bulk edit still builds a large string-keyed history Map + changes array (slow and memory-heavy on iOS near 999x999; won't hang).
- History is linear; whether to reintroduce branching is open (memory cost is per-entry size, not tree topology).
- Canvas size clamp 1-2000; raising to 4096 is a stretch goal (touch both clamp sites; don't merge with ReferenceLayer's unrelated 4096 buffer cap).
- Headless Playwright can't reproduce iOS Safari touch/memory behaviour; real-device checks still decide.

## 2. Principles

1. **Single file.** One HTML file, opens directly, no build step. CDN libraries are allowed for hard problems (e.g. 3D). **No new code comments (decided 2026-11-15):** don't write comments in new or changed code; explain the code in these docs instead. Leave existing comments alone unless the code around them changes (then update or remove them so they don't go stale).
2. **Touch-first, desktop-compatible.** Comfortable targets (44pt for handles), every operation reachable by touch; keyboard shortcuts are extras. iOS: native `confirm()` and `title` tooltips are unreliable (use tap-twice confirm and long-press tooltips).
3. **Document state > rendering > camera.** Document state is authoritative. Pan/zoom/rotate are presentation only: never document edits, undo entries, or layout rebuilds mid-gesture.
4. **Profiles:** Pixel Art (default), Portrait, Sprite, Mapart. `'photo'`/`'standard'` are legacy aliases normalized to `pixelArt`. Storage class is chosen by size, not profile: both sides <= 999 -> PixelLayer, else ImageLayer (Pixel Art only; Portrait, Sprite and Mapart always PixelLayer).
5. **Preserve entered dimensions** when switching profiles in New Canvas; validate at create/import.
6. **Pixel data is explicit**, separate from rendering, compositing, selection and overlays.
7. **Strokes are interpolated** between pointer events (`linePixels`); reuse it rather than re-inventing line walking.
8. **Tool semantics:** Pencil always 1px hard. Brush sized, optional soft. Soft Brush falloff. Hard Eraser removes pixels and selects the transparent swatch. Soft Eraser reduces alpha, doesn't select transparent. Choosing the eyedropper returns to the previous tool.
9. **Selection is data** (rect, wand mask, lasso; add/subtract; tolerance; contiguous/global). Marching ants and blue tint are visualization only and never become artwork.
10. **Colour-to-alpha** solves per channel for the minimum foreground alpha that explains the pixel over the sampled background (not exact-match fill). Hidden in Portrait.
11. **Layers vs groups:** `frame.layerTree` (groups hold children) is authoritative; `frame.layers` is a derived flat alias via `flattenLayerTree`.
12. **Portrait tiles are regions** of one document (`portraitTileKeyForPoint`), each with its own 15-colour palette. Isolation dims other tiles and blocks writes outside the active tile (`isPointOutsidePortraitIsolation`, called in `PixelLayer.plot()` and by the cursor).
13. **Import preserves information:** don't resize the canvas unexpectedly, keep transparency, name imports after the project. Portrait import only when both sides are multiples of 40, else fall back.
14. **History entries own their state** (sparse pixel deltas, tiles, snapshots; never live references to mutable objects). One user operation = one entry. Selection changes are history.
15. **Overlays never become artwork:** selection, ants, cursor, isolation, reference layers, future 3D.
16. **Performance:** no per-pixel DOM, no full rebuilds per pointer move, no huge allocations mid-gesture, typed arrays where sensible, deferred init that can't race a button.
17. **UI reflects real state:** a control is shown/enabled only when its prerequisites hold, and disabled means genuinely unavailable.
18. **Bottom bar scrolls** horizontally rather than shrinking buttons. The Panel tab is a panel-visibility manager.
19. **Hub stays focused** on projects; profile choice lives in New Canvas.
20. **3D is a separate subsystem**; **PSD and future formats never silently drop** unsupported data.
21. **Trace the runtime path.** Controls or classes existing is not a feature working.

## 3. Systems

### 3.1 Rendering and camera
- Canvas 2D only (WebGL2 removed: no benefit for a plain texture sample, 5-10x memory, iOS resize leak). ImageLayer renders through `Canvas2DImageRenderer`.
- Camera state: `cameraPanX/Y`, `cameraScale` (fluid during pinch), `cameraRotation` (persistent), applied by `applyCameraTransform()` on `#container` (origin centre). `scale` (document zoom, a `ZOOM_STEPS` value) is applied by `layoutAll()`.
- Two-finger gesture (`startTwoFingerGesture`/`updateCanvasPanZoomRotate` in `setupDrawingEvents`): anchor = the grid point under the finger midpoint, captured in untransformed local space; every move re-solves pan so it stays under the fingers. Rotation snaps to 90s within `ROTATION_SNAP_DEGREES` (3). On release: effective zoom snaps to the nearest `ZOOM_STEPS`, `cameraScale` folds to 1, rotation normalizes to 0-360, then `layoutAll()` and `reanchorCameraPanAfterZoomSnap()` keep the anchor fixed.
- Hit testing (`getPosFromClient`) inverts the same transform (rotation, cameraScale, scale), so drawing stays accurate while rotated.
- `bulkPixelWrite(fn)`: depth-counted; while open, `redrawFromData()` on either layer class only marks the layer dirty and `PixelLayer.plot` skips its 1x1 canvas paint; each dirty layer redraws once on exit (in `finally`).
- Checkerboard: shared `.checkerboard-bg` rule with CSS custom properties; per-screen profiles; canvas square size from `checkerSquareScreenPx()`.

### 3.2 Layers and data model
- PixelLayer: Proxy-tracked array-of-arrays; the Proxy costs ~7x vs no Proxy (benchmark 1000x700: 186ms vs 26ms; flat typed array 17ms). ImageLayer: flat `Uint8ClampedArray`, ~7x faster on large canvases.
- `window.ImageLayer = ImageLayer` is required; before V1_25 every size check read `undefined` and all canvases silently used PixelLayer. When it was fixed, ImageLayer paths ran at scale for the first time, which surfaced a string of latent ImageLayer bugs (V1_44 to V1_45).
- ImageLayer doesn't extend Layer; see the Class Methods rules.
- Mask/Clip: PixelLayer subclasses with `hookedTo`; must sit directly above their target and move with it as a pair. Vector layers can be masked. pixel_beta V2_12_4: `maskTargetNode(node)` is the attached layer or null, `rehookMaskNodes(nodes)` re-attaches moved masks after a drop or block move, a dragged layer takes its mask along, and nothing is inserted between a pair (`skipAttachedMask`). Deleting the target leaves the mask "not attached" on purpose; it never re-attaches by itself to the next layer down. V2_15_0: any number of masks/clips can sit above a layer and apply bottom to top. `hookStack(list, i)` is the visible stack, `layerBelowStack`/`attachedMaskNodes`/`maskCanMove` work on tree nodes. On the stage one hook still uses `drawHook`; two or more are combined per tile by `stageStackTile` (cached on the layer). V2_15_1: a mask/clip can attach to another mask/clip below it in the stack (Affects menu, `setHookTarget`). `hookStack` returns only what is attached to the base; each one's own visible attachments are in `_hookKids`, which is rebuilt on every `hookStack` call, so call it first. `hookFlat` lists them all. All combining goes through `hookTilePixels` (stage, export, reference masks, DOM fallback). `maskTargetNode` is the direct target, `hookRootNode` the base layer. Moving one takes its attachments; deleting one hands them to its own target (`releaseHookChildren`). Anything attached to a reference mask uses the picture's grid too (`HookLayer.refSpace`).
- Reference masks (pixel_beta V2_14_0): a `MaskLayer` with `refSpace` has the picture's own grid (`ReferenceLayer.maskSize()`; 3D layers use 1024 on the long side). `isPixelLike()` is false for it, so canvas-pixel tools leave it alone; use `isTileLayer()` for storage-level code. Strokes go through `newRefStroke`/`refStrokeTo` (distance to the finger's path, in canvas units). `ReferenceLayer.syncMask()` redraws only changed tiles of `el`; `_elPatch` makes `drawEl` upload only those. `hookMaskLayer()` resamples a mask between canvas and picture grids when it changes target. Clips on references draw on the stage's `clip` surface (`atop`/`blit`) and in `flattenTreeRegion`. In the DOM fallback a clip on a reference isn't shown.
- Export (V2_13_0): with visible references `saveImage`/`copyToClipboard` open `#export-modal`; `exportTreePngBlob(..., 'export', k)` renders at k times the canvas.
- Blend modes: 16 CSS modes (`BLEND_MODE_OPTIONS`). Per layer: `mix-blend-mode` on the canvas. Per group: member canvases move into a `.group-blend-wrap` div with `isolation:isolate` + `mix-blend-mode`; `reindexDom()` repositions wrappers every call.
- `flattenTreeToCanvas()` is the single compositor (export, spritesheet, thumbnails, gallery export); reference layers are excluded.
- ReferenceLayer: source image + transform, re-rendered every layout (non-destructive, smart-object-like), but guide-only.
- Gradients: a gradient is a vector spline with `stops`; one gradient per dedicated holder layer (it fills the whole canvas); backbone and stop markers draw in `#gradientBackboneOverlay` so masks never hide them.

### 3.3 History
- `undoStack`/`redoStack`, linear. Caps: `MAX_UNDO` 40 and `HISTORY_MEMORY_BUDGET` (default 64 MiB, 8-512, persisted in `debugOptions`); `pruneHistoryLimit()` drops oldest first. A big fill can evict older entries; check that before assuming undo registration broke.
- Entry types: `pixels` (sparse deltas), `imageTiles` (64x64 tiles), `imageFull`, `canvasResize`, `selection`, `selectionTransform`, `tree`, layer add/delete, `addSpline`/`removeSpline`/`editSplinePoints`/`clearVectorLayer`/`replaceSplines`.
- `beginEdit()`/`commitEdit()` wrap raster operations: PixelLayer via Proxy capture into a Map; ImageLayer via tile capture, switching to full mode for whole-layer operations (`clear`, `setImageData`, `setPixelData`, flips).
- Undo History panel rows route through `jumpToHistoryNode` (tree bookkeeping is live even though history is linear).
- Tree operations: `captureTreeState()` before, `pushTreeOperation(label, before)` after.
- pixel_beta V2_15_2: layers keep their object for life. A `tree` snapshot holds each layer plus its state (`captureLayerState`), and undo writes it back into the same object (`restoreLayerState`; add new undoable layer fields to `LAYER_HISTORY_KEYS`). Tiles are copy-on-write: `snapshotTiles()` marks them `shared`, so write pixels only through `tileForWrite()`/`setU32()`. Steps find splines by `splineHistoryId`, which `cloneSpline` keeps. `recountHistoryMemory()` counts each snapshot tile once, and only while the open picture no longer uses it. Budget 512 MiB by default (slider 16-1024); the newest layer operation is never pruned.
- pixel_beta V2_16_0: history is a tree with no step or branch limit, cleared when the project closes. `historyCurrent` is where the picture is; `undoStack`/`redoStack` are only the line through it (redo follows `lastVisitedChild`), so read them but never edit them. `jumpToHistoryNode()` reaches any step and redraws once at the end (`historyBatch`). `pruneHistoryLimit()` drops side branches used longest ago, tip by tip, then the oldest steps, then the far end of redo. Panel: `renderUndoHistory()` shows the current line, `appendHistoryFork()` the branches at a fork.
- pixel_beta V2_16_1: the toolbar choices are in the menu's Settings section as well as in Customise (a `pnMenus()` item with `pick`/`of`/`now` draws a button grid).

### 3.4 Persistence (V1_47)
- **Save format** (`currentProjectSaveData`, v7): name, gridW/H, profile, active frame/layer, frames (serialized layers + tree, hooks as frame-relative indexes), `portraitTilePalettes`, `portraitActiveTileKey`, `portraitTileIsolation`. Raster layers are PNG data URLs; vector layers are splines; reference layers are source image + transform. The same format is used by file export (`saveProject`, gallery Save File), file import (`loadProjectFile`), and the gallery.
- **Loading** (`openProjectFromSaveData` over `buildFramesFromSaveData`): builds off-screen, then swaps state; resets history and selection; fit-to-screen zoom; guarded Portrait overlay creation. An unreadable layer image becomes a blank layer (reference dropped) with a toast, instead of hanging.
- **Gallery store:** `projectStore` holds metadata only; project data lives in IndexedDB `pixelAppProjects` (`meta` + `data`), or in `projectDataMemory` when storage is unavailable or a write failed. Boot reads `meta` only, so gallery size can't exhaust memory at startup; thumbnails lazy-load.
- **Saves:** Main Menu (`goToMainMenu`), autosave on `visibilitychange` hidden (not during PMD frame editing), rename (meta only), duplicate (deep copy of data), delete.
- **Crash guards** (`pixelAppBootGuard`): startup sets `bootsUnfinished` and clears it 2.5s after the gallery settles or on `pagehide`. Still set at next launch means a crash, which gives sticky safe mode (storage not read) until Try Again / Reset Storage. `openingProjectId` works the same way per project; the gallery then names that project and offers Save as file / Delete / Dismiss.
- **Failure modes handled:** no IndexedDB, open error or 8s hang, read failure, quota exceeded (toast, keeps data in memory), DB closed by another tab (versionchange), second tab (warning + sync), unopenable DB (Reset Storage deletes the DB and keeps memory-only projects).
- **Durability:** IndexedDB is a cache (Safari clears it after 7 days unvisited; quota eviction is origin-wide). `.pxproj.json` is the backup; the gallery says so.
- localStorage keys: see the Renamed Identifiers doc.

### 3.5 Tools
- `TOOL_REGISTRY` (20 tools, with category and section) drives button generation, `PIXEL_ONLY_TOOL_IDS`, `VECTOR_ONLY_TOOL_IDS`, `RASTER_TOOL_IDS`.
- `handleToolBtn()` is the only tool-switch entry point.
- Pixel/vector smart switch restores `lastPixelTool`/`lastVectorTool`.
- Raster gate: area > `rasterToolGateThresholdPx` (default 1,000,000) disables raster tools (tappable, toasts); force-enable and threshold live in Debug. Separate from the 999px storage rule.
- pixel_beta V2_11_1: tool opacity (MediBang-style). `pixelToolState.opacity` holds a percent per slot (`TOOL_OPACITY_SLOT`: pencil, brush, softBrush, hardEraser, softEraser, shape = line/rect/ellipse, bucket = fill and fill selection), saved as appStore `pixelart.toolOpacity`; `toolOpacity(tool)` is 1 in Portrait and Mapart. Part-opacity writes go through a paint cover (`newPaintCover`/`paintCovered`): each pixel is recomposited from its value before the stroke at the strongest coverage it has had, so one stroke never passes the opacity and a new stroke builds up. The cover lives on `g.stroke` and is reset at stroke start/end; shapes and fills use one per call. Full strength still goes through `plot()` (Mapart snap, Portrait rules). Soft brush/eraser softness is now the fading fraction of the radius (0 = hard round edge), no longer strength. UI: `#toolOpacityRow` in `#pixelToolControls` (`.opacity-only` for tools with no size rows), Opacity in the Paint.NET options. Tests: `opacity` group.
- Selection transform: Resize (lock / free) and Rotate on rectangular selections; live preview on `#floatBuffer`, commit on release (Rotate waits for `#rotateConfirmBtn`; tool switch, re-grab or undo cancels). One `selectionTransform` undo entry.

### 3.6 Portrait
- 40x40 tiles, 15 colours per tile; the palette follows cursor position.
- Isolation enforced in `PixelLayer.plot()` and the vector Pen path; the cursor respects it.
- The palette DOM order is synced back to `portraitTilePalettes` on drag.
- The isolation overlay is lazily created; every activation path must guard-create it.

### 3.7 PMD sprite editor
- Separate peer screen. Reads/writes Multi Sheet packages: `AnimData.xml` + `{Name}-Anim/Offsets/Shadow.png`.
- Grid: columns = frames, rows = 1 or 8 directions, both from sheet size / FrameWidth/Height. Durations in 1/60s ticks. `CopyOf` aliases resolved in two passes.
- Offsets colours: black head, green body, red right hand, blue left hand.
- Names are exported byte-for-byte as imported.
- Hand-written ZIP (`readZip`/`writeZip`) over native Compression/DecompressionStream; DEFLATE export.
- Editing: `spriteAnimEnterFrameEditMode` snapshots editor globals, extracts one frame into a PixelLayer, and shows the pixel canvas with a Done button; exit writes back and restores. 15-colour cap per whole Anim sheet (`spritePaletteEditActive`).
- Offset markers are draggable on the preview. Onion skinning is edit-time only.
- Layout: controls drawer (onion, playback), floating scrubber and d-pad, tab bar.

### 3.8 Search and command palette
- `fuzzyScore`: exact 1200 > prefix 850 > substring 650 > ordered subsequence (20 per char) > -1.
- `buildSearchResults` merges layer-tree nodes (best of name / path / text) and `commandRegistry` entries (name + aliases; `hiddenWhen` excludes), top 30.
- The layer search covers layers only; the command palette (z 3000) covers both. Empty query shows the first 20 commands.

### 3.9 Debug
- `#debugDrawer` (z 9000, above the palette); reachable from the Hub, the canvas and the PMD screen.
- Stats: profile, size, render mode, zoom, frames/layers, undo depth, history MiB, raster estimate, saved projects + storage usage, DPR.
- Log: 300 entries; TOUCH/JS/TRACE toggles; capture-phase listeners installed first.
- New debug toggles follow the existing pattern: module flag, toggle function syncing `.active`, persist in `debugOptions`, re-layout if it affects rendering.

### 3.11 Mapart (V2_2)
- Canvas = whole Minecraft maps of 128x128 px, 1-7 per side (896 px max keeps it PixelLayer). New Canvas takes the size in maps; the resize screen is off; the number sheet and `applyCanvasResizeOffset` round to whole maps.
- `MAPART_DATA`: 61 colour sets for Minecraft 26.2, each `[id, dark, normal, light, [[block, survivalTier, anarchyTier], ...]]` (tier 0 = not survival-friendly, null = unknown). Generated by script from mapartcraft's `coloursJSON.json` and the reviewed tier sheet; regenerate rather than hand-edit.
- Palette: staircase off = the 61 normal shades, on = all 183. `syncMapartPalette` stashes the previous palette on entering Mapart and restores it on leaving; it is called from `selectProfile` and `openProjectFromSaveData`. Picker, Manage Colours and swatch-array import are hidden; `createSwatch` snaps instead of adding; `replaceVisiblePalette` refuses outside `mapartBuildingPalette`.
- Colour matching = mapartcraft's default ("Better Colour", `mapartLab`, ported exactly incl. its `/12` linear segment and 2.55 L scale), squared distance, cached per distinct RGB in `mapartSnapCache` (cleared when the palette changes). A test pins picks against mapartcraft's own code.
- `PixelLayer.plot()` snaps every Mapart write (alpha < 0.5 becomes empty), so every tool stays on-palette. Imports bypass `plot()`, so `importAsNewProjectFromImage` and `importImageAsNewLayer` call `mapartSnapLayerInPlace`. A Mapart import must be whole maps; otherwise it opens as Pixel Art with a toast (same rule as Portrait).
- Staircase off with light/dark pixels present asks first: convert (one `pixelsMulti` history entry across layers) or keep and flag (hint shows the live count).
- Soft brush, soft eraser and colour to alpha are hidden (`MAPART_TOOL_FALLBACK`). Vector layers are not snapped yet.
- Saved: `mapartStaircase` in the project data.
- Grid (View panel `#gridToggleBtn`, one toggle for all levels): pixel lines from 4x up; in Mapart also 2px dark grey chunk lines every 16 px (hidden below 0.5x) and 3px red map lines every 128 px (always shown). Chunk/map lines are divs in `#gridOverlay` at `Math.round(k*step*scale)` so they stay crisp at fractional zoom. On/off saved per project as `gridLines`; new projects start off.

### 3.14 Transform screen (V2_6, roadmap 12/18)
- `#xfScreen`, opened by `xfOpen` from the layer settings TRANSFORM button (all pixel-like layers and references; vector not yet) or the command palette. State `XF.st` = centre, size, rot, flips; `XF.st0` for Reset.
- On open the pixels are lifted once (`xfLayerRGBA`): with a selection (mask or rect) only selected cells, bounds = selection shape; otherwise bounds = visible pixels. `XF.base` = what stays behind. Live preview (`xfLiveComposite`, cached per state, one redraw per frame): the whole frame flattened with this layer's pixels swapped for the result (`xfPreviewOverride`, honoured by the flatten leaf draw and `compositeMaskOrClip`/`renderRawPixelLayer`), so opacity, blend mode, groups and masks show; the layer is shown even if hidden. The result comes from the same `xfComposeResult` as Done (exact, incl. mapart snap) unless the piece is very large with smooth resampling (quick drawImage while dragging).
- Done (`xfDone`) resamples once with `xfResample` (nearest, bilinear, Catmull-Rom bicubic; premultiplied; also moves the selection mask), composites over the base, cuts off-canvas content, one `layerTransform` history entry (pixel `changes` / image `before`/`after` / reference params, plus `selBefore`/`selAfter`). Unrotated (or 90-degree) results snap to whole cells (rotated extents). Mapart pixel layers snap to map colours. References are lossless (params only).
- Controls: handles (centre anchored), 2 fingers anywhere = zoom/pan view (V2_8_2), inside drag = move, outside drag = rotate, 2 fingers on the piece = scale/rotate/move, elsewhere = view zoom/pan, wheel zoom, Space pan, arrows/Esc/Enter. Steps (`pixelArtTransformPrefs`): move px, size px of width (height follows when ratio locked), rotate degrees; -/+ and rotate are centre anchored. Opens zoomed in on small pieces (`xfFocusView`). Debug FAB hidden while open (`body.xf-open`).
- Perspective (corner distort) and Puppet (pin warp) tabs are placeholders (toast); renamed from Free/Mesh in V2_8_5.
- Undo/redo inside the screen: `XF.hist`/`XF.histIdx` linear stack of piece states, pushed by `xfPushHist()` after each gesture/button/field change; local to the session (V2_8_5). Rotate step buttons read `⟲/⟳ N°`. On Done the whole session commits as ONE main-history `layerTransform` undo entry; Cancel commits nothing.
- V2_8_10: mapart reference matching is time-sliced (`mapartMatchJobs`, `queueMapartMatchJob`, `pumpMapartMatchJobs`, ~24 ms slices) with a progress-bar toast `#mapartProgressToast`; `ReferenceLayer.mapartMatched(sync)` - sync (default) finishes a job on the spot for eyedrop/thumbnails/exports, `layoutCSS` uses sync=false and keeps showing the last finished canvas. Each reference has `mapartMethod` (null = Customise default; `#refMapartMethodSelect`), matched via `mapartSnapRGBWith(method,…)` with per-method caches (`mapartMethodCaches`, cleared by `mapartResetPaletteCache`); saved per layer.
- V2_8_11: every drawer and panel (`.side-drawer`, `.floating-panel`) shares the layers drawer's glass look and spring open/close (visibility is delayed on close so the slide-out plays). The see-through slider moved from the layers drawer to Customise (`#customisationMenu6`, `#drawerGlassSliderSlot`), still stored as `layersDrawerPrefs.glass`, applied as `--drawer-glass` on `<html>` by `applyDrawerGlass()`. Transform screen: `xfRunAnim('in'|'out')` drives `XF.anim` {hs handle scale, ap ants progress}; all 8 handles pop together, each edge's ants draw from one corner clockwise and leave into the next corner on exit; bars slide via `.xf-pre`/`.xf-leaving` on `#xfScreen`; `xfClose()` sets `XF.closing` and `xfFinishClose()` cleans up. Gallery: `galleryAnimateExit` (canvas flies to its card, gallery fades from black, card scrolled into view) and `galleryPrepareOpen`/`galleryFinishOpen` (reverse). All skipped with Reduce Motion (`uiReducedMotion`).
- V2_8_12: mapart grid line thickness steps down with zoom (`updateGridOverlay`): pixel lines showing → chunk 2px / map 3px; pixel lines hidden → chunk 1px (same as the pixel lines) / map 2px; chunk lines hidden → map 1px. Lines are placed at `round(pos) - floor(thick/2)` so 1px lines land on whole pixels.
- pixel_beta V2_11_2 only: two more toolbar styles, SketchBook (`body.sk`, ids `sk*`) and MediBang (`body.mb`, ids `mb*`), shared code prefixed `tb`. Both sit on top of `body.pn` and reuse its tool lists, `pnOptionDefs()` bar, menus and shortcuts. `setToolbarStyle('paintnet'|'sketchbook'|'medibang'|'classic')`; saved as `style` in `pixelart.paintnetToolbar`. `tbLayout()` sets the `--pn-*` sizes inline and feeds `pnFitInsets()`. `tbDrag()` is the one-finger drag control behind the pucks, size/opacity buttons and HSV strips; `tbPutColour(done)` only touches recent colours when the drag ends. Brush pictures are `TB_SPRITES` (half sprites, mirrored). MediBang's grid popups are the `TB_POPS` table drawn in `#mbPop`; Colours and Layers dock to the right edge (`tbDock()`). New selection commands (invert, from layer opacity, expand / contract 1 px) build their `SelMask` a tile at a time in `tbBuildMask()`. Tests: `toolbars` group.
- pixel_beta V2_11_0 only: camera rewrite. `viewCam {x, y, zoom, rot}` (the canvas point in the middle of the viewport) is the only view state and `setCamera(to, live)` the only way to move it. It replaces `cameraScale`/`cameraPanX/Y`/`cameraRotation`/`zoomIndex` and scroll-based panning (3.1 still describes the main app). `camGeom`/`camMatrix`/`canvasToScreen`/`screenToCanvas` are the only screen maths; `camAnchored` keeps a canvas point under a screen point; `clampedCamera` keeps `CAMERA_PEEK` px of canvas on screen. `scale` is now just the zoom the DOM is laid out at, set by `layoutAll()` from `viewCam.zoom`; mid-gesture (`live`) the CSS transform covers the difference. `layoutAll()` never moves the view. Zoom stays where a pinch ends; +/- and the wheel go to the next `ZOOM_STEPS` value. Pixel grid lines at in-between zooms are an SVG background on whole device pixels. Saved `view` is `{x, y, zoom, rot}`; `restoreSavedView` still reads the V2_8_8 format. Tests: `camera` group.
- pixel_beta V2_12_3 only: the checkerboard is fixed to the drawing. `checkerSquare(zoom)` gives the square size in canvas px (8, doubled until it is at least 4 screen px, so zooming never slides it) and `checkerAt` is where the pattern starts, in canvas px. A canvas resize moves `checkerAt` with the drawing (also in resize undo), `resetHistory()` puts it back to 0,0. Used by the stage, the DOM container, the resize screen (`RS.gridAt`) and the transform screen. It replaces `checkerSquareScreenPx()`, which the main app still uses. Not saved with the project.
- pixel_beta V2_12_2 only: zoom floor and pan limit. `minZoom()` depends on the canvas: its longer side can shrink to `MIN_CANVAS_SCREEN_PX` (32), or 0.1x if that is smaller; `zoomPresets()` adds presets below `ZOOM_STEPS` for big canvases and `computeFitToScreenZoom()` fits any size. `clampedCamera` keeps `CAMERA_PEEK` (14) px of canvas out past the screen edges and every bar: `camFreeRect()` measures the bars on screen (`CAMERA_BARS`, add new bars there). `camKeepOut()` re-checks after bars change. MediBang right handle: `tbSwipeTab` (swipe or tap opens), hidden under the docked panel by `body.mb-docked`; `tbSwipeAway` closes a docked panel with a right swipe.
- pixel_beta V2_12_0 only: text layers and the Text tool (`tx` prefix, block "TEXT LAYERS" before `setupPaintnetToolbar`). A text layer is a normal `PixelLayer` with `textSpec` `{text, x, y, font ('pixel'|'sans'|'serif'|'mono'|'rounded'), scale (pixel font), size (px), bold, italic, align, letterSpacing, lineSpacing, smooth, color, outline 0-4, outlineColor}`; `txRender(layer)` remakes its pixels from the spec (`txRaster`, cached per layer in `_txRaster`), so render/export/masks/blend modes need nothing new. Saved as an extra `text` field on the pixel layer next to its pixels (older builds open it as plain pixels; `txSanitizeSpec` on load). `TX_FONT_DATA` = built-in 5x7 proportional pixel font (ASCII 32-126, 9 rows incl. 2 descender rows; unknown characters draw a box). Hard pixels unless Smooth is on and `pnHardAlpha()` is false; mapart colours snap. Undo: text changes are `textEdit` entries holding only before/after specs (re-rendered on undo); adding/deleting is a tree op ('Add text'/'Delete text'). Any other pixel edit on a text layer (stroke, fill, flip, transform, clear) turns it into plain pixels: `pushUndo` calls `txNoteRasterized`, which drops the spec onto `entry.textDrop` so undo restores it (`txApplyDrop` in `applyHistoryEntry`). "Turn into pixels" = a `textRasterize` entry. Text tool gestures: `startStroke`/`onMove`/`onEnd` call `txStart`/`txMove`/`txEnd` (tap empty = new text at the tap, tap text = edit, drag text = move; any visible text layer can be hit, top first). The Text sheet (`#txModal`, no dimming) live-previews on the layer, follows `visualViewport` above the iOS keyboard (`txFitViewport`) and glides the view so the text stays above it (`txKeepTextVisible`, restored on close). Last style in `pixelart.textStyle`. Off in Portrait. Paint.NET grid: Text (T) took the Line slot; Line moved into Shapes (Shape: Line/Rectangle/Ellipse) so phones keep 7x2 / 14x1. Canvas resize shifts `textSpec.x/y` and re-renders.
- V2_8_34 / pixel_beta V2_10_15: copy, cut and paste (both toolbars get the shortcuts). `pnCopy()` keeps the copied piece in `pnClip` (`w, h, x, y, data, mask`) and also puts a PNG on the system clipboard. While the page hasn't lost focus since the copy (`pnClipFresh`), paste uses `pnClip` with no permission prompt; otherwise it reads the system clipboard (`paste` event, or `navigator.clipboard.read()` from buttons) and `pnSameAsClip()` recognises our own picture so it keeps its position. Paste floats in the Transform screen: `XF.paste` makes `xfOpen()` call `xfSetupPaste()`, which cuts nothing from the layer. On vector / reference layers, and for Paste into new layer, `pnPasteNewLayer()`. A piece is capped at `PN_CLIP_MAX` (16 million) pixels; pictures larger than the canvas start shrunk to fit.
- V2_8_34 / pixel_beta V2_10_15: Paint.NET style toolbar, on by default (`#pnRoot`, `body.pn`, all code prefixed `pn`). Saved in `pixelart.paintnetToolbar` as `{on, tools}`; `setPaintnetToolbar(on)` switches to the classic bar (Customise > Toolbar). `PN_PIXEL_TOOLS` / `PN_VECTOR_TOOLS` hold the tool grid, `pnOptionDefs()` the options bar for the current tool, `pnMenus()` the menus, `pnKeydown()` the shortcuts (only while this toolbar is on). `pnSync()` redraws it once per frame and is called from wrappers around updateUI, setActiveLayer, openPanel and similar. The Tools drawer opens from More with its tool buttons hidden. `pnFitInsets()` keeps the fit view clear of the bars. Phone layout: under 760 px wide or up to 520 px high.
- V2_8_13: "Open this menu after selecting a colour" checkbox under both eyedroppers (Tools: `#eyedropReopenTools`, added after `#toolRow-utility` by `renderToolButtons`; Colours: `#eyedropReopenColours`). Saved in localStorage `pixelart.eyedropReopen` via `setEyedropReopen`. `eyedropSource` ('tools'|'colours') is set when the eyedropper is started; after a pick that returns to the previous tool, `eyedropAfterSample()` reopens that menu if ticked. `#eyedropToast` ("Your eyedropper is active") shows while the eyedropper is the tool, no side drawer is open, and no panel is open other than the layers drawer in compact view; `updateEyedropToast()` runs after openPanel/closePanel/openDrawer/closeDrawer/updateUI/applyLayersDrawerPrefs/xfOpen/xfClose/showGallery/goToMainMenu/handleToolBtn (wrapped at the end of the script).
- V2_8_9: `gestureDrawDelay` (Customise, `#customisationMenu5` slider 0-0.5 s, default 0.15, key `pixelAppGestureDrawDelay`): one-finger touches starting within that time after a pinch / pan / Pan-tool drag ends are ignored (`lastGestureEndAt`, set in `onEnd` when the last finger lifts after `g.hadGesture`).
- V2_8_8: projects save `view` {zoomIndex, cameraScale, panX, panY, rot}; `restoreSavedView()` reapplies it on open, falling back to fit + clean camera if invalid/off screen. Opening/new canvas now always reset the camera first (stale pan caused a black screen).
- V2_8_5 removed the old in-place reference TRANSFORM toggle + fields from the Layers panel; `transformActive()` now always returns false (its gesture branches using `g.xform` are dead code).

### 3.13 Background fill (V2_3, roadmap 9)
- `backgroundColor`: project-level hex or null (none). Saved as `backgroundColor`; new projects/imports reset via `resetBackgroundForNewProject` (Mapart `MAPART_DEFAULT_BACKGROUND` = white carpet `#DCDCDC`, else null).
- Live view: `#backgroundFill` div kept as `#container`'s first child by `updateBackgroundFill` (called from `layoutAll`; recreated if the container was emptied).
- Exports only: `flattenTreeToCanvas(..., bg)` fills first (top level only). Passed by `saveImage`, `copyToClipboard`, `exportSpritesheet`, gallery PNG export, thumbnails. `flattenToCanvas()` (bucket sample-all, eyedropper, resize screen) never includes it, so empty pixels stay empty and the eraser reveals the background.
- UI: Colours `#bgRow` (`#bgSwatchColours`, `#bgPickBtn`, `#bgNoneBtn`, hidden in Mapart) and Layers `#layersBgBtn` (`#layersBgSwatch`); `updateBackgroundUI` syncs both. Pick mode (`backgroundPickMode`): next swatch tap goes to `setBackgroundColor` instead of `selectedColor`; transparent swatch = none (Mapart: cancels). From Layers it returns to Layers after the pick; closing/switching panels cancels.
- Mapart: `mapartValidBackground` keeps it on an allowed colour (exact, else normal shade, else snapped); run from `syncMapartPalette`, so staircase off moves a light/dark background to its normal shade (not an undo step).
- Undo: user changes push `{type:'background', before, after}`.

### 3.12 Layers drawer
- `#panel-layers` is still panel `'layers'` (openPanel/closePanel), restyled as a frosted right-side drawer. No `#panelBackdrop` for it, so the canvas stays usable.
- Modes: `strip` (thumbnails only) and `full` (`#layersToolbar` Add / Select / Search / More above `#layersTopPane` layer settings, `#layersSplitHandle`, `#layersListPane`). Prefs in `layersDrawerPrefs` (`pixelArtLayersDrawerPrefs`): mode, returnAfterStroke, glass (40-100), split (15-85).
- A pointerdown on `#viewport` adds `.stroke-hidden`; when the last pointer lifts it comes back (and re-renders thumbnails) or closes, per returnAfterStroke.
- Selected layer/group settings (title, bin, broom, mask/clip move buttons, opacity, blend, reference transform) render into `#layerSettingsPane`, not into the list. Rows hold only colour tag, thumbnail, eye, name, badge.
- Drag to reorder (`beginTreeDrag`): 280 ms hold, floating `.layer-drag-ghost`, slot rects cached at drag start, rows slide with transforms, non-passive `touchmove` blocks iOS scroll, `pointercancel` restores everything, auto-scroll near the pane edges, 380 ms hover over a group's middle drops inside. Nothing re-renders until the drop; one undo step via `performTreeDrop`. Visual order is the reverse of array order: "above row X" = mode `after`, "below row X" = mode `before`.
- Debug: `openDrawer('debug')` no longer closes panels and `openPanel` keeps Debug open. `#debugFab` (z 9500) is always reachable.

### 3.10 Text input
- Native keyboard only (V1_46). Fields are 16px to stop iOS focus-zoom. Number fields use `inputmode="numeric"`.

## 4. Danger zones

- **Mapart writes:** anything that writes `pixelData` directly instead of `plot()` must snap in Mapart (`mapartSnapLayerInPlace`), or off-palette colours get in.

- **Choke points:** every pixel write must reach `PixelLayer.plot()` (isolation, lazy materialise, undo). The global `plot()` wrapper is not the choke point; tools call `layer.plot()` directly.
- **Proxy capture:** only writes through the Proxy are captured. Any wholesale `pixelData` replacement needs explicit before-capture (see `PixelLayer.setPixelData`).
- **ImageLayer parity:** it doesn't inherit from Layer. Grep what generic code calls on layers when adding features; copying a PixelLayer method without adapting it caused the V1_45 CLEAR crash and canvas detachment.
- **Bulk writes:** inside `bulkPixelWrite` the visible canvas is stale; read `pixelData`/`imageData`, never `layer.el`/`layer.ctx`.
- **One source of truth:** `canvasRotation` (V1_44_3) and the gallery's live `frames` references (V1_47) were second copies that drifted. Don't add parallel state.
- **Camera math:** pan is solved in rotated screen space against the current scale. Anything that changes `scale` after a gesture must re-anchor (`reanchorCameraPanAfterZoomSnap`). Don't `layoutAll()` mid-gesture.
- **Lazy init:** `#portraitTileIsolationOverlay` must be guard-created on every canvas-activation path (it silently no-oped on the import path once).
- **One-time positioning:** a helper that creates-and-positions once won't re-position when neighbours change (group blend wrappers stuck at `#container`'s first child). Re-run placement every call.
- **DOM vs data:** DOM edits (drag-reorder, inline edits) need an explicit write-back to the backing array, or the next re-render discards them.
- **Memory:** a large canvas isn't cheap just because Canvas 2D displays it. Mobile canvases past size limits stop rendering silently (ReferenceLayer cap). History budget evictions look like broken undo.
- **Storage:** never make IndexedDB the only copy; never clear-then-write; keep boot reading metadata only; clear crash guards only on success or `pagehide`.
- **Overlay canvases:** setting `canvas.width/height`, even to the same value, clears the canvas. Guard resizes in anything called per pointer move.
- **Flip buttons:** `pointerup` on purpose.
- **Confirmations:** `makeTapTwiceConfirm` / `elementTapTwiceConfirm` only; `confirm()` is a regression.
- **HTML vs JS escapes:** a JS-style unicode escape (backslash-u-2190) typed into raw HTML renders as those literal characters, not an arrow; in markup use the actual character.
- **One-finger pan:** `clampPanScrollWithinEdgeMargin` keeps a sliver visible; load-bearing, not dead code.

## 5. Verification harness

- **Static:** extract the inline script and run `node --check`; compare function inventories before and after (added/removed/duplicates); check duplicate ids and unresolved `getElementById` targets (9 known unresolved as of V1_47).
- **Behavioural:** Playwright + Chromium (`/opt/pw-browsers`). Serve over HTTP for IndexedDB tests. Drive real mouse events for tools; use synthetic `TouchEvent`s for pinch/twist.
- **Useful probes:** layer pixel counts (`pixelData` or `imageData` alpha), canvas alpha at a point (catches stale canvases), undo stack deltas, `bulkPixelWriteDepth` back to 0, grid point under the finger midpoint across pinch release, reload persistence. To fake a crash for the guard tests, stub `updateBootGuard` before navigating.
- **Limits:** no iOS touch semantics, memory pressure or Safari storage policy; real-device checks remain the final word.
