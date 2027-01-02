# Tests

Regression tests. They open the app in a real browser, drive it with real mouse events and check the results, so a change that breaks an existing feature shows up as a FAIL. Each app has its own suite:

| Suite | App |
|---|---|
| `run_main_tests.py` | the main app, `Pixel_Art_App.html` |
| `run_pixel_beta_tests.py` | the engine beta, `pixel_beta.html` |
| `run_beta_tests.py` | the older tiled engine test build, `beta/Pixel_Art_App.html` |

The first two are independent: changing a test in one doesn't touch the other. They share only `harness.py` (the runner, the static checks and a few helpers), so run both after editing it. `run_tests.py` is kept so older commands work; it just starts one of them. The examples below use the main app's suite; the beta's takes the same options.

## Run them

From the repo root:

```
pip install playwright
playwright install chromium
python3 tests/run_main_tests.py
```

Tests are grouped by the system they cover. Run only the groups for the code you changed:

```
python3 tests/run_main_tests.py --list          # groups and what code each covers
python3 tests/run_main_tests.py fill            # one group
python3 tests/run_main_tests.py fill resize     # several
```

Tests are also split into two halves, which you can add to any command:

```
python3 tests/run_main_tests.py no-render       # tests that only read the app's state and controls
python3 tests/run_main_tests.py render          # tests that look at what was drawn, or time animations
python3 tests/run_main_tests.py no-render fill  # one group, one half
```

Without either word both halves run, `no-render` first. `no-render` tests run several at a time (`JOBS=1` runs them one by one; the default is 2 per CPU core, up to 6), `render` tests always run one at a time because they depend on frames and timing. The renderer is on in both halves, so page errors are still caught. Which half a test is in is worked out from its code (`RENDER_MARKS`, including the helpers it calls); add a name to `RENDER_TESTS` to force it into `render`. A quick check while working is `no-render` for your groups; run both halves before pushing. `clipboard` tests never overlap, since they share one clipboard.

The static checks always run (under a second). If you changed shared code (layer classes, `plot()`, history, camera/layout, boot, the canvas gesture handlers), run everything. To run single tests, give part of their name: `ONLY=snap python3 tests/run_main_tests.py resize-screen`.

If you already have Chrome installed you can skip `playwright install chromium`; the script finds it. To point at a specific browser: `CHROME=/path/to/chrome python3 tests/run_main_tests.py`.

Each test prints how long it took, each group (static, browser) prints its total, and the last line gives the pass/fail count and the overall time. Anything other than `0 failed` means something broke.

## Groups

Groups marked `pixel_beta.html` only are in the beta's suite, and so is `opacity`. Use `--list` to see what each suite has.

| Group | Covers |
|---|---|
| `paintnet` | the Paint.NET style toolbar (the default): tool order (Line is in the Shapes slot since V2_12_0), options, shortcuts, colours, right mouse button, menus, windows, phone sizes, switching to classic. All other groups set the classic toolbar first (`CLASSIC_INIT`) |
| `toolbars` | the SketchBook and MediBang style toolbars: switching, brush strip, tool cards, library, puck and strip drags, quick menu, touch taps that open and close menus, swiping the MediBang side handle, MediBang popups, docked panels and selection commands, vector / Mapart layers, four screen sizes (`pixel_beta.html` only) |
| `text` | text layers and the Text tool: pixel font, Sans/Serif/Mono/Round, outline, bold, smooth vs hard pixels, live preview, cancel, edit, drag to move, undo/redo, painting turns it into pixels (undo brings the text back), Turn into pixels, save and reopen, canvas resize, Mapart, Portrait, both toolbars (`pixel_beta.html` only) |
| `clipboard` | copy, cut, paste: floating paste, undo, wand shapes, new layer, pictures from other apps, blocked clipboard, Mapart colours, 600 px canvas, top bar widths |
| `reference-mask` | Masks and clips on reference layers, and on each other there: painting, moving, undo, save, converting, resize, map colours, 3D, speed, all three renderers (`pixel_beta.html` only) |
| `camera` | the V2_11_0 camera: what must not move the view (frames, window size, layouts, canvas resize), Pan tool, Space, pinch, wheel, +/-, reset rotation, limits (32 px smallest size, 14 px always out past every bar), saved views old and new, overlays and grid lines at in-between zooms (`pixel_beta.html` only) |
| `core` | boot, New Canvas, pencil, `plot()`, undo/redo |
| `tiles` | tiled layer storage, tile undo, partial alpha, old photo-layer saves (`pixel_beta.html` only) |
| `stage` | the stage renderer: WebGL2 / WebGL1 / Canvas2D (`?renderer=`), matches the old layer canvases (`stageForceDom` switches to them for side-by-side checks), follows pan/pinch/rotation/scroll, all 16 blend modes, groups, masks, clips, vector and reference layers, falls back to DOM layers for a vector layer with a mask, undo, zoomed-out mip levels, nothing drawn while idle (`pixel_beta.html` only) |
| `big-canvas` | big canvases (`MAX_CANVAS_SIDE` 11000): size limits, a 4096×4096 canvas (paint, whole-canvas bucket fill, undo, flip, save and reopen, export, gallery thumbnail, zoomed-out stage), strip PNG and spritesheet exports match the normal ones, and an 11000×11000 canvas (only painted tiles, windowed fill, wand, transform screen, vector layer tiles, resize screen) (`pixel_beta.html` only) |
| `tile-select` | tile-aware bucket fill and selections: windowed fill matches a whole-picture fill (close gaps, 8-way, grow), global fill by tiles, window-sized preview, `SelMask` selections (wand, lasso, add/subtract, undo, copy-on-write snapshots), the screen-sized selection overlay, 4096 canvas (`pixel_beta.html` only) |
| `layout` | floating bars, panels and drawers |
| `fill` | bucket fill and its gestures |
| `resize` | resize engine and the number sheet |
| `resize-screen` | the resize screen |
| `settings` | Customise settings and saved preferences |
| `new-canvas` | New Canvas sheet and Create Canvas → resize screen |
| `mapart` | Mapart profile: palette lock, snapping, staircase, import, save/load, MAPART COLOURS on reference layers |
| `mirror` | Mirror mode: per-layer settings, between / on-pixel maths, 4-way, brush, shapes, fill, knob drag, second-finger cancel, save |
| `select` | Select tool box: marching ants and handles while drawing, resize, move, flip, rotated canvas, one-pixel box, second finger |
| `gallery` | hub, saving, long-press menu, example projects, pinch to zoom, cards per row, version label, the beta's own storage |
| `cloud` | Cloud Sync against a fake GitHub (two devices): nothing syncs until Save to Cloud, files in `pixel-app/`, upload/download, edits on both, deletes, unlink, relinking with a different cloud version (the choice sheet, Decide later), the open project left alone, disconnect; share links (drawing-in-the-link, Gist links, broken and unsafe links) |
| `3d` | 3D layers: GLB import (three.js served from `tests/node_modules/three` when present), stage drawing, offline message, animation and idle, Pixel look, map colours (colour table vs exact), Orbit 3D pad and light orbs, sky slider reset, Bake, save/reopen (also offline), Duplicate vs undo, demo (`pixel_beta.html` only) |
| `mem-probe` | Debug › Memory Probe: grow and hold, stop, crash reported on the next load (`pixel_beta.html` only) |
| `pxtiles` | Opening `.pxtiles` files from the tiled-engine beta: size, paint/reference/3D layers, partial alpha, blend modes, wrong-file message, Load Project sniffing (`pixel_beta.html` only) |

## What's covered

- **Static:** the script parses, no duplicate element ids, no new missing `getElementById` targets, `BUILD_VERSION` is present.
- **Pencil:** draws, undo removes it.
- **File button:** floats top-left, 44 px tall, opens the File panel.
- **Fill:** close gaps holds inside a gappy square without leaking, tap fill + undo, hold-and-drag threshold, swipe fill across three areas (lines not recoloured, one undo).
- **Resize (baseline for the resize-screen rework):** top-left and centre anchors, cropping, undo, the current Resize sheet.

## Limits

Headless Chromium can't reproduce iOS Safari touch behaviour or memory limits. Real-device checks still decide.

## Adding a test

Add an `async def test_something(pg):` function in the suite of the app you changed that uses `check('name', condition)`, and add its name to a group in `GROUPS` (make a new group for a new system). A test that isn't in a group fails the run. If both apps have the feature, add it to both suites. It runs automatically on a fresh 32×32 canvas and gets its own timing line.

## Rules

- Every test, and every group of tests, prints how long it took (times of 120 s or more also in minutes, e.g. `2m 05s (125.3s)`); the end shows time per group and the 3 slowest tests.
- Run the groups for the code you changed; run everything after changing shared code, and before pushing a new version.
- **Feature deleted or changed on request:** the agent deletes or updates that feature's tests (and empty groups) itself, without asking again. It lists in its report which tests it removed or changed and why. A test failing in a feature nobody asked to change is a regression: fix the app, don't edit the test.
- Run the tests before every commit; add a test with each new feature.

## Tiled engine beta

`beta/Pixel_Art_App.html` (the stage 1 tiled engine test build) has its own suite, grouped the same way:

```
python3 tests/run_beta_tests.py            # static, render, engine, input, stress
python3 tests/run_beta_tests.py render     # one group
```

The `3d` group serves three.js 0.187.0 from a local copy so it runs offline. Install it once with `npm install --prefix tests three@0.187.0` (the folder is git-ignored). Without it the tests try jsDelivr directly.

### three.js for the 3D tests

The `3d` and `pxtiles` groups serve three.js from `tests/node_modules/three` if it's there (it's git-ignored), so they run offline and don't hit the CDN:

```
cd tests && npm pack three@0.187.0 && mkdir -p node_modules && tar xzf three-0.187.0.tgz && mv package node_modules/three && rm three-0.187.0.tgz
```

Without it they fetch three.js from jsDelivr. Set `THREE_DIR` to use a copy somewhere else.
