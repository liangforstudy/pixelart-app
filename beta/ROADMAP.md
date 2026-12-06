# Tiled engine rewrite — what's next

What's already built is in [done.md](done.md). This file is only what's left before the tiled engine can replace `Pixel_Art_App.html`.

## 1. Stress test on iPhone (next up)
- Fast strokes, fast pinch-zoom, canvas flips and rotation on a real 11000 px canvas
- Save / reload of a big project: autosave time, IndexedDB size, PNG export time
- Watch memory with several layers + a 3D layer at once
- Fix whatever breaks before adding more features

## 2. Main-app features the beta doesn't have yet
Ported in roughly this order, most-used first:
- **Colour**: swatches / palette, eyedropper "open this menu after selecting a colour"
- **Mirror mode** (per layer, between 2 pixels or on a pixel, vertical / horizontal / 4-way)
- **Gradients**
- **Canvas profiles** (Portrait, Sprite, Mapart) and the mapart grid lines
- **Mapart colour matching on 2D reference layers** (chunked with progress, per-layer method) — the 3D layer already has it
- **Resize / crop screen** (drag rectangle, SketchUp-style edge numbers, pinch to resize new canvas) and the New Canvas flow
- **Transform** for paint layers (the beta only has it for references, 3D and selected pixels)
- **Gallery home screen** (2-column cards, long-press menus, fly-to-card)
- **Cloud sync** (GitHub token, opt-in Save to Cloud, "decide later" on conflicts, share-as-link)
- **Settle delay** after pinch/pan before drawing
- Drawer glass + spring motion to match the main app

## 3. Moving over
- Open main-app projects fully (today they're copied in once); decide one-way convert vs. reading both formats
- Keep `pixelArtMapartPrefs` and other shared settings working for both while they live side by side
- Port the main app's test groups that still apply to `run_beta_tests.py`
- Swap: tiled engine becomes `Pixel_Art_App.html`, old one kept in git history; bump `BUILD_VERSION`

## 4. After the move (from the main roadmap)
- Layer groups / folders
- Bucket / Wand feather
- Nudge
- Undo per spline point
- Pinch-to-zoom CSS transform refactor — probably not needed any more with the new renderer; check before dropping
- 3D: decide whether to keep OrbitControls on iPhone or replace it

## Open questions
- Does the beta keep its own project store after the swap, or migrate main-app projects in place?
- Minimum device: WebGL1 / Canvas2D fallbacks — how big a canvas should they allow?
