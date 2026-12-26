# Tiled engine rewrite — done

The new engine lives in `beta/Pixel_Art_App.html` (served at `liangforstudy.github.io/pixelart-app/beta/Pixel_Art_App.html`). Work happens on the `tiled-engine` branch; each beta is also published to `main`. Tests: `python tests/run_beta_tests.py [group ...]`.

Goal: canvases up to ~11000 px a side, crisp when zoomed in, smooth when zoomed out, no frames pushed while idle.

## Beta 1 — the engine
- 256 px tiles with mip levels (zoomed-out copies)
- Renderer picks WebGL2, then WebGL1, then Canvas2D
- Tile-based undo
- Stress tools (11000² fill, render cost at fit and 100%)

## Beta 2 — no flicker, no idle frames
- Stand-in tiles stop flicker while zooming
- Nothing is drawn while the app is idle
- Zoomed-out copies stored by quarter (tile memory on scattered paint: 81% → 45%)

## Beta 3 — faster drawing
- Pixel brush paints only leading edges
- Zoomed-out copies rebuild on a time budget while drawing
- Undo stores only the changed rectangle of each tile

## Beta 4 — Show tiles view
- Tile grid with GPU / stand-in / stroke colours, pixel lines at 400%+

## Beta 5 — layers, brushes, import
- Layers: opacity, hide, reorder, Normal / Multiply / Screen / Add / Overlay (GPU composite cache)
- Stroke-buffer brushes: stroke opacity vs flow, pressure size/flow, grain, erase
- Import image as reference, paint layer or new canvas
- Tiled reference layers with move / scale / rotate
- Pick tool

## Beta 6 — rotation
- Pinch-twist rotates the canvas, snaps within 4° of 0/90/180/270
- Rotation reset button and R key

## Beta 7 — 3D layer (7 – 7.4)
- Import GLB/glTF (three.js 0.187.0, GLTFLoader, OrbitControls from jsDelivr); offline message if it can't load
- Shared WebGL2 context with full state restore
- Sharp / Pixel look, Edit 3D view with orbit controls
- Draggable light orbs (sun / point / spot, colour, strength, sky light), + Light, Reset view, Orbit 3D button
- Animation clips: play / pause / loop / scrub
- Bake to paint layer; move / scale / rotate placement
- Built-in demo model and `beta/demo_knot.glb`; picker without a type filter (iOS greyed-out .glb fix)
- Minecraft map colours: Flat (61) or Staircase (183), all 7 colour-matching methods, "same as main app" follows the main app live, applied every frame, exact matching on Bake
- Side-by-side layers drawer: resizable, snaps to a thumbnail strip, Strip/Full toggle, width remembered
- Memory probe: finds the crash point, tests app switching, reports after a crash

## Beta 8 — tools and selections (8 – 8.2)
- Fill: tolerance, contiguous / all matching, whole-tile fast path
- Line / Rect / Ellipse (outline or filled) through the brush engine
- Select / Lasso / Wand with New / Add / Subtract; every tool clips to the selection
- Deselect / Invert / Delete / Fill; Move selected pixels
- Compact UI: two scrollable top-bar rows, context row, one-row layers footer with Import menu, resizable Debug drawer
- Undo budget: default 512 MB, slider 16 MB – 1 GB (iPhone probe died at 1408 MB once, survived app switching at 1024 MB)
- Selection tint no longer lags; Working… box on big Delete/Fill

## Beta 9 — save and load (9 – 9.2)
- Autosave to IndexedDB (only changed tiles, deflate-compressed); reopens on reload
- File sheet with project list, open / delete
- Full-size PNG export in 256-row strips
- `.pxtiles` project files (save / open)
- Copy-in of main-app projects
- 3D layers saved with their GLB
- Saving runs in the background with a small “Saving %” pill, so strokes drawn during an autosave are no longer lost; it pauses while you draw, and switching, deleting or exporting a project waits for it
- Tidier phone panels: Brush drawer, layer rows (thumbnail + name + eye, ⋯ for settings and rename), single + Add menu, Debug closes to a pill

## iPhone stress test
- Done on a real iPhone: fast strokes, pinch-zoom, flips and rotation — response and gesture feel signed off
