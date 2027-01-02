#!/usr/bin/env python3
"""Regression tests for pixel_beta.html (the engine beta).

Run from the repo root:   python3 tests/run_pixel_beta_tests.py              (everything)
                          python3 tests/run_pixel_beta_tests.py fill resize  (only those groups)
                          python3 tests/run_pixel_beta_tests.py no-render    (only tests that don't look at the drawing)
                          python3 tests/run_pixel_beta_tests.py --list       (groups + what code each covers)
The main app has its own file, run_main_tests.py. The runner and shared helpers are in harness.py.

To add a test: write `async def test_something(pg):` below that uses
check(...), and add its name to a group in GROUPS. Every test gets a fresh
32x32 canvas. A test in no group, or a group naming a missing test, fails.
"""
from harness import *

# ---------------------------------------------------------------- groups
# group -> (what it covers in Pixel_Art_App.html, [test names])
GROUPS = {
    'paintnet': ('Paint.NET style toolbar (default): #pnRoot, pnPrefs, pnApply, pnToolset, pnOptionDefs, pnMenus, pnKeydown, pnRightDown, pnFitInsets, setPaintnetToolbar. Every other group runs on the classic toolbar.',
                 ['test_pn_layout_and_tools', 'test_pn_options', 'test_pn_shortcuts', 'test_pn_colours_and_right_button', 'test_pn_menus_and_windows', 'test_pn_menu_toolbar_picker', 'test_pn_layer_kinds', 'test_pn_phone', 'test_pn_classic_switch']),
    'toolbars': ('SketchBook and MediBang style toolbars (body.sk / body.mb): setToolbarStyle, tbLayout, tbOpen, tbDrag, tbBrushDrag, tbColourDrag, tbPutColour, tbSync, #skBar, #skPal, #skLib, #skMark, #mbTools, #mbPop (TB_POPS), #mbSide, #mbBar, tbDock, selection helpers tbBuildMask / tbInvertSelection / tbSelectOpaque / tbGrowSelection.',
                 ['test_tb_switching', 'test_tb_sketchbook', 'test_tb_sketchbook_drags', 'test_tb_quick_menu', 'test_tb_medibang', 'test_tb_medibang_menus', 'test_tb_layer_kinds', 'test_tb_sizes', 'test_tb_touch_toggle', 'test_tb_handle_swipe']),
    'text': ('Text layers and the Text tool (V2_12_0): textSpec on PixelLayer, txRaster (pixel font, system fonts, outline), txRender, txStart/txMove/txEnd, the Text sheet (txOpenNew/txOpenEditor/txDone/txCancel), textEdit and textDrop undo, txNoteRasterized, save/load, canvas resize.',
        ['test_text_add_pixel_font', 'test_text_cancel', 'test_text_edit_move', 'test_text_turns_into_pixels', 'test_text_styles', 'test_text_save_and_canvas', 'test_text_profiles_and_toolbar']),
    'clipboard': ('Copy, cut and paste: pnClip, pnCopy, pnCut, pnPaste, pnPasteEvent, pnPasteFloating + xfSetupPaste (XF.paste in xfOpen), pnPasteNewLayer, pnClipFromBlob, pnPlacePaste.',
                  ['test_clip_copy_paste', 'test_clip_shapes_and_cut', 'test_clip_new_layer', 'test_clip_outside_pictures', 'test_clip_profiles_and_layers', 'test_clip_photo_canvas', 'test_clip_toolbar_widths']),
    'zoom-indicator': ('On-screen zoom readout: #zoomIndicator, formatZoom, updateZoomIndicator, live during pinch (applyCameraTransform).',
                       ['test_zoom_indicator']),
    'layers-drawer': ('Right-side glass layers drawer (#panel-layers.layers-drawer): strip/full mode, layersDrawerPrefs, hide while drawing, #layerSettingsPane, #layersToolbar (Add / Select / Search / More, toggleLayersMenu), layerAct tiles, blendModeLabel, #layersSplitHandle, beginTreeDrag drag-to-reorder, #debugFab.',
                      ['test_layers_drawer_modes', 'test_layers_toolbar_menus', 'test_layers_settings_card', 'test_layers_drawer_hides_while_drawing', 'test_layers_drawer_closes_after_three_strokes', 'test_layers_drag_reorder', 'test_layers_drag_into_group_and_cancel', 'test_layers_debug_on_top', 'test_layers_back_to_strip_and_done', 'test_drawer_splits_collapse_on_phone', 'test_layers_duplicate_reachable', 'test_layers_mask_attach', 'test_layers_new_layer_selected', 'test_hook_stack_layers', 'test_hook_stack_draws', 'test_hook_nested_pixels', 'test_hook_nested_tree', 'test_hook_nested_menu', 'test_layers_type_labels', 'test_drawers_share_glass_and_motion']),
    'colour-triangle': ('Colour triangle in the Colours panel (V2_9): krt state, krtHsvToRgb/krtRgbToHsv, krtBuildRing/krtBuildTriangle/krtDraw, krtPointerDown/Move/End, krtEmit, krtSyncFromSelected, krtRefreshUI, krtAddSwatch, krtMapPoints/krtDrawMapPoints/krtDrawSnapMarker (map dots, hue ticks, snap marker, DOTS toggle), krtNearest/krtRenderSuggest/krtPickSuggestion (6 suggested map colours), #krtCanvas, #krtReadout, #krtAddBtn; snaps to the map colours in Mapart via mapartSnapColor.',
                        ['test_colour_triangle_layout', 'test_colour_triangle_free_colour', 'test_colour_triangle_mapart_snaps', 'test_colour_triangle_syncs_from_drawing_colour', 'test_colour_triangle_one_pointer_and_background_pick', 'test_colour_triangle_suggestions', 'test_colour_triangle_map_dots']),
    'palette': ('Colour swatches: createSwatch, handleManageClick edit mode, setupPaletteDragEvents drag-to-swap, delete badges.',
                ['test_palette_drag_swaps']),
    'transform': ('Transform screen (V2_6): xfOpen/xfClose/xfDone/xfCancel, xfResample, xfNudge/xfStepSize/xfStepRotate/xfFlip, xfFieldChanged, handles (xfPointerDown/Move), layerTransform history, #xfScreen, buildTransformOpenRow.',
                  ['test_transform_basics', 'test_transform_selection_and_kinds', 'test_transform_live_preview', 'test_transform_intro_outro', 'test_transform_keeps_view', 'test_transform_resets_rotation']),
    'eyedrop': ('Eyedropper (Colours drawer #coloursEyedropBtn, startEyedropFromColours, #currentColourChip) and sample size: EYEDROP_SAMPLE_SIZES, setEyedropSampleSize, renderEyedropSampleRow, averageCanvasColour, open-this-menu-after-selecting checkboxes (eyedropReopenPrefs, setEyedropReopen, eyedropAfterSample), #eyedropToast (updateEyedropToast), #eyedropControls, doToolAt eyedrop, cursor square.',
                ['test_eyedrop_sample_size', 'test_eyedrop_faded_reference', 'test_eyedrop_from_colours', 'test_eyedrop_reopen_and_toast']),
    'space-pan': ('Hold Space to pan: spacePanHeld, setSpacePanHeld, keyTargetIsTextField, setupKeyboardShortcuts keydown/keyup, onStart viaSpace manualPan, window mousemove forwarding manualPan.',
                  ['test_space_pan', 'test_wheel_zoom_anchor', 'test_mouse_cursor_visibility']),
    'reference': ('Reference layers: ReferenceLayer (drawSource, isPixelated, layoutCSS, setActualSize, drawInto, sampleAt), sampling modes, buildReferenceTransformUI, eyedropper (doToolAt eyedrop), flattenTreeToCanvas includeRefs, generateThumbnailDataURL, reference save/load. Mapart colours on references: see the mapart group.',
                  ['test_reference_layer', 'test_reference_blend', 'test_reference_export']),
    'reference-mask': ('Masks and clips on reference layers (V2_14_0): MaskLayer.refSpace, hookMaskLayer, resampleMaskTiles, refToCanvasMatrix, newRefStroke/refStrokeTo, ReferenceLayer.syncMask/maskTilesInto/maskedSource/clipLayer, drawEl patches, stage atop/blit, flattenTreeRegion clips on references, mapart and 3D references.',
                       ['test_refmask_paint', 'test_refmask_follows', 'test_refmask_history_and_save', 'test_refmask_attach_convert', 'test_refmask_tools_and_resize', 'test_refmask_mapart', 'test_refmask_3d', 'test_refmask_speed', 'test_refclip', 'test_refmask_stack', 'test_refmask_nested', 'test_refmask_renderers']),
    'camera': ('The camera (V2_11_0): viewCam, setCamera, camGeom, canvasToScreen/screenToCanvas, camAnchored, clampedCamera, fitCamera, glideCamera, restoreSavedView; every way to move the view, and what must not move it.',
               ['test_camera_kept', 'test_camera_pan', 'test_camera_pinch', 'test_camera_zoom_steps', 'test_camera_min_zoom', 'test_camera_reset_rotation', 'test_camera_limits', 'test_camera_bars', 'test_camera_saved_view', 'test_camera_overlays']),
    'pinch': ('Two-finger camera gesture: startTwoFingerGesture (ends an in-progress stroke as an undo step), updateCanvasPanZoomRotate, setCamera live (re-lays out when the zoom drifts, so the transformed container never stays huge). Main app: rebaseLivePinchScale, reanchorCameraPanAfterZoomSnap.',
              ['test_pinch_after_stroke_is_undoable', 'test_pinch_rebases_live']),
    'core': ('Boot, New Canvas, pencil, plot(), undo/redo (history). Also run after editing SHARED_CODE.',
             ['test_boot_and_canvas', 'test_pencil_and_undo']),
    'branches': ('Branching history (V2_16_0): pushUndo, undo, redo, newHistoryNode, jumpToHistoryNode, historyBatch, deleteHistoryBranch, pruneHistoryLimit, renderUndoHistory, appendHistoryFork.',
                 ['test_branch_basics', 'test_branch_random_jumps', 'test_branch_prune_order', 'test_branch_no_step_cap', 'test_branch_panel']),
    'history': ('Undo snapshots and memory (V2_15_2): captureTreeState/restoreTreeState, captureLayerState, restoreLayerState, copy-on-write tiles (tile.shared, snapshotTiles), splineHistoryId, recountHistoryMemory, pruneHistoryLimit.',
                ['test_history_tree_then_pixels', 'test_history_splines_keep_identity', 'test_history_random_walk', 'test_history_memory_is_real', 'test_history_shared_tiles']),
    'tiles': ('Tiled layer storage and undo (V2_9_0): PixelLayer tiles, pixelData view, packColor/unpackColor, tileCaptureDiff, swapTileDelta, resizeAnchored, old image-layer saves, partial alpha.',
              ['test_tiles_undo_across_edges', 'test_tiles_random_undo', 'test_tiles_alpha_survives_save', 'test_tiles_large_canvas_and_old_saves', 'test_tiles_masked_layer_saves_unmasked', 'test_tiles_wand', 'test_tiles_resize_undo']),
    'stage': ('Stage renderer (engine move phase 1): makeStage, stageRender, stageEligible, stageSetOn, stageMatrix, stageMipState/stageFlushMips, makeStageGL/makeStageC2D, stageKick, PixelLayer.stageTakeDirty, .stage-on, ?renderer=.',
              ['test_stage_draws_layers', 'test_stage_follows_camera', 'test_stage_blend_modes', 'test_stage_groups_masks_clips', 'test_stage_vector_and_reference', 'test_stage_falls_back_to_dom', 'test_stage_undo_and_zoom_out', 'test_stage_idle', 'test_stage_renderers']),
    'big-canvas': ('Canvases up to MAX_CANVAS_SIDE (11000): New Canvas/resize limits, paint, bucket fill, undo, flip, save and reopen, export, spritesheet strips, gallery thumbnail, stage zoomed out; at 11000: vector layer tiles, transform screen, resize screen, image import in strips.',
                   ['test_big_canvas_4096', 'test_big_paths_match', 'test_big_canvas_11000', 'test_tiled_previews_iphone']),
    'tile-select': ('Tile-aware bucket fill and selections (engine move 4b step 2): buildBucketSample (sampler), computeBucketMask windows (bucketFillWindow, bucketGlobalFill, bucketPass), computeBucketMaskMirrored parts, showBucketPreview, SelMask (wandSelection), wandWindowed, performWandSelection/performReferenceWandSelection, performLassoSelection, applySelectionMask, selection undo, the screen-space #selectionOverlay (drawSelectionAnts).',
                    ['test_fill_window_matches_whole', 'test_selection_tiles', 'test_selection_big_canvas']),
    'layout': ('Floating bars, top-left #topBar, bottom #floatingBar, panels/drawers opening (togglePanel, closePanel).',
               ['test_file_button_top']),
    'fill': ('Bucket fill: computeBucketMask, buildBucketSample, applyBucketMask, bucket gestures (startBucketGesture, swipe, threshold HUD), bucket controls.',
             ['test_fill_close_gaps', 'test_fill_tap_and_undo', 'test_fill_hold_threshold', 'test_fill_swipe']),
    'resize': ('Canvas resize engine and the number sheet: applyCanvasResize, applyCanvasResizeOffset, anchorOffset, resize*LayerAnchored, snapshot/restoreCanvasResizeState, #resize-canvas-modal.',
               ['test_resize_anchor_top_left', 'test_resize_anchor_centre', 'test_resize_crop', 'test_resize_sheet', 'test_resize_offset_engine']),
    'resize-screen': ('The resize screen: RS, enterResizeScreen, rs* functions, #resizeScreen, openResizeFor, NUMBERS (sheet with target rect).',
                      ['test_resize_screen_grow_edge', 'test_resize_screen_draw_outside', 'test_resize_screen_move_inside',
                       'test_resize_screen_crop_two_taps', 'test_resize_screen_discard', 'test_resize_screen_keeps_view', 'test_resize_screen_resets_rotation', 'test_resize_hint_clear_of_debug', 'test_resize_from_view_panel', 'test_resize_screen_animations', 'test_checker_stays_put', 'test_resize_screen_lock_ratio',
                       'test_resize_screen_snap', 'test_resize_screen_second_finger_guard', 'test_resize_screen_numbers_button',
                       'test_resize_portrait_sprite_use_sheet']),
    'settings': ('Customise panel settings and saved preferences: resizePrefs, #customisationSection-*, localStorage prefs.',
                 ['test_resize_prefs']),
    'new-canvas': ('New Canvas sheet (openNewCanvasModal, #newCanvasSizeBox, #newCanvasCreateBtn), startNewProjectFromGallery, the resize screen in "new" mode.',
                   ['test_new_canvas_size_on_screen', 'test_new_canvas_pinch_resizes', 'test_new_canvas_grid_follows_pinch', 'test_new_canvas_button_morphs', 'test_new_canvas_card_shape', 'test_new_canvas_discard', 'test_new_canvas_portrait_keeps_fields']),
    'mapart': ('Mapart profile: MAPART_DATA, mapartSnapColor/mapartSnapRGB/mapartLab, syncMapartPalette, toggleMapartStaircase, resolveMapartStaircaseOff, mapartConvertToFlat (pixelsMulti history), mapart import snapping, New Canvas size in maps, mapart save/load, reference layer MAPART COLOURS (ReferenceLayer.mapartMatched, MAPART_REF_SCALINGS, lanczosResizeImage, refreshMapartReferenceLayers, #refMapartMatchBtn, #refMapartScalingRow, #refMapartMethodSelect, mapartSnapRGBWith, #mapartProgressToast).',
               ['test_mapart_new_canvas_in_maps', 'test_mapart_reference_reopen', 'test_resize_sheet_no_autoselect_outside_mapart', 'test_mapart_resize_sheet_in_maps', 'test_mapart_palette_locked', 'test_mapart_snap_matches_mapartcraft',
                'test_mapart_staircase_toggle', 'test_mapart_staircase_off_convert_undo', 'test_mapart_save_load_and_leave',
                'test_mapart_import_snaps', 'test_mapart_resize_whole_maps', 'test_mapart_grid_lines', 'test_mapart_colour_methods', 'test_mapart_reference_match', 'test_mapart_pencil_after_empty_pick']),
    'background': ('Background fill (roadmap 9): backgroundColor, setBackgroundColor, updateBackgroundFill/UI, background pick mode (Colours + Layers), flattenTreeToCanvas bg argument, saveImage, save/load, mapart default and snapping.',
                   ['test_background_fill', 'test_background_mapart']),
    'cloud': ('Cloud Sync and share links (V2_8): opt-in per project (#ctx-cloud, cloudLinkProject/cloudUnlinkProject, relink choice sheet cloudResolveChoice), pixel-app/ folder, cloud, cloudState, cloudSync/cloudSyncOnce, cloudConnect, cloudMarkDirty/cloudMarkDeleted (hooked into persistProject/deleteProjectRecord), #galleryCloudBar, #cloud-modal sheets, openShareSheet, shareCompress, checkIncomingShare, saveDataLooksValid, #ctx-share.',
              ['test_cloud_sync_two_devices', 'test_cloud_share_links']),
    'opacity': ('Tool opacity (V2_11_1): pixelToolState.opacity, TOOL_OPACITY_SLOT, toolOpacity/toolOpacitySlot/toolOpacityAllowed/setToolOpacity, appStore pixelart.toolOpacity, newPaintCover/paintCovered (per-stroke cap), applyPixelToolAt (softness = edge fade), commitShape, applyBucketMask, pnFillSelection, #toolOpacityRow / #pixel-tool-opacity, pn Opacity option, shape/fill preview opacity.',
                ['test_opacity_stroke_cap', 'test_opacity_tools', 'test_opacity_ui_and_profiles']),
    'mirror': ('Mirror mode (roadmap 23, V2_8_14): layer.mirror (per layer), mirrorSnap, mirrorTargets, mirrorPointList, computeBucketMaskMirrored, setMirrorAxis/setMirrorOnPixel/centreMirror, refreshMirrorUI, renderMirrorOverlay, mirrorKnobAt, #mirrorControls, #mirrorOverlay, applyPixelToolAt, commitShape/showShapePreview, onStart/onMove/onEnd mirrorDrag, endMirrorDrag, layer save/load.',
                ['test_mirror_between_and_undo', 'test_mirror_on_pixel', 'test_mirror_four_way_and_brush', 'test_mirror_shapes_and_fill', 'test_mirror_per_layer_and_save', 'test_mirror_knob_drag', 'test_mirror_second_finger']),
    'select': ('Select tool box: SEL_BOX_HANDLES, selBox* (selBoxShown, selBoxHit, selBoxDragged, selBoxDraw), #selBoxOverlay, startSelectionDrag/startSelBoxDrag/endSelBoxDrag, commitRectSelection, cancelSelectionDraw, MOVE SEL.',
               ['test_select_box_draw', 'test_select_box_adjust', 'test_select_box_rotated_small', 'test_select_box_second_finger']),
    'gallery': ('Hub/gallery and saving: version label (BUILD_LABEL), pinch to zoom (GZ, galleryZoom*, galleryApplyZoom, setupGalleryZoom), projectStore, IndexedDB, goToMainMenu, saveCurrentStateToStore, openProjectFromStore, gallery long-press menu (#gallery-ctx-menu), example projects (EXAMPLE_PROJECTS, openExampleProject, isUntouchedExample), the beta\'s own storage (appStore, STORE_PREFIX, PROJECT_DB_NAME, copyMainSettingsOnce, copyMainProjectsOnce).',
                ['test_version_label', 'test_gallery_columns', 'test_gallery_pinch_zoom', 'test_resize_from_gallery', 'test_gallery_thumbnail_privacy', 'test_gallery_canvas_flies_to_card', 'test_gallery_example_project', 'test_beta_own_storage', 'test_save_retries']),
    '3d': ('3D layers (engine move phase 5, from the tiled-engine beta): Model3DLayer (a ReferenceLayer), m3LoadThree (three.js from jsDelivr via the import map), m3Frame/m3Render/m3TargetSize (renders only when something changed), m3Attach/m3Setup/m3Restore/m3SaveState, look Sharp/Pixel, Minecraft map colours (m3GetLut/m3BuildLut/m3ApplyLut/m3ApplyExact), lights and orbs (m3MakeLight, m3AddLight, #orbitPad, #orbitBar, m3EnterEdit/m3ExitEdit, orb drag), animation (m3Play/m3Scrub/m3SelectClip), m3Bake, m3BuildUI (#m3Settings), m3CloneLayer (history share vs Duplicate copy), m3Serialize/m3FromSave, #model3dInput, #add3dLayerBtn, m3AddDemo (#m3DemoBtn).',
           ['test_3d_import_and_render', 'test_3d_offline_message', 'test_3d_animation_and_idle', 'test_3d_pixel_look_and_map_colours', 'test_3d_orbit_and_light_orb', 'test_3d_bake', 'test_3d_save_and_reopen', 'test_3d_duplicate_and_undo', 'test_3d_demo']),
    'mem-probe': ('Memory probe in the Debug drawer: memProbeStart/memProbeStep/memProbeStop, memProbeShow, setupMemProbe (crash detection on the next load, app-switch survival), #memProbeHold, #memProbeOut.',
                  ['test_mem_probe']),
    'pxtiles': ('Opening .pxtiles project files from the tiled-engine beta: pxtilesToSaveData, openPxtilesFile, #pxtilesInput, #openPxtilesBtn, loadProjectFile sniffing PXTILES1.',
                ['test_pxtiles_open']),
}
# Editing any of these can break every group: run them all.
SHARED_CODE = 'PixelLayer (tiles), plot() / layer.plot(), bulkPixelWrite, history (pushUndo, beginEdit, commitEdit, undo, redo), layoutAll / camera, boot / init, the canvas gesture handlers (onStart, onMove, onEnd), CSS shared by many screens.'


# ---------------------------------------------------------------- tests
KRT_POINT = """([kind, a, b]) => {
    const r = krt.canvas.getBoundingClientRect(), m = krtMetrics(), f = r.width / krt.px;
    let x, y;
    if (kind === 'ring') { const rad = (m.outerR + m.innerR) / 2, t = a * Math.PI / 180; x = m.cx + rad * Math.cos(t); y = m.cy + rad * Math.sin(t); }
    else { const { A, B, C } = krtVertices(m), wA = a * b, wB = (1 - a) * b, wC = 1 - b; x = wA * A.x + wB * B.x + wC * C.x; y = wA * A.y + wB * B.y + wC * C.y; }
    return [r.left + x * f, r.top + y * f];
}"""

async def krt_drag(pg, kind, a, b=0):
    x, y = await pg.evaluate(KRT_POINT, [kind, a, b])
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.up()
    await pg.wait_for_timeout(60)

PN_ON = "() => new Promise(r => { setPaintnetToolbar(true); requestAnimationFrame(() => requestAnimationFrame(r)); })"
PN_WAIT = "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
PN_TOOL = "() => [currentTool, document.querySelector('#pnToolGrid .on').dataset.pnTool]"

async def pn_tool(pg, name):
    await pg.locator(f'#pnToolGrid [data-pn-tool="{name}"]').click(); await pg.evaluate(PN_WAIT)

async def pn_opt(pg, text):
    await pg.locator('#pnOptBody button', has_text=text).first.click(); await pg.evaluate(PN_WAIT)

async def test_pn_layout_and_tools(pg):
    await pg.evaluate(PN_ON)
    check('pn: tools window shown, old bottom bar hidden', await pg.locator('#pnTools').is_visible() and not await pg.locator('#floatingBar').is_visible())
    order = await pg.evaluate("() => [...document.querySelectorAll('#pnToolGrid button')].map(b => b.dataset.pnTool)")
    has_text = await pg.evaluate("() => typeof txRender === 'function'")  # V2_12_0 beta: Text took Line's slot, Line is in Shapes
    mid = ['shapes','text'] if has_text else ['line','shapes']
    check('pn: 14 tools in order', order == ['select','move','lasso','pan','wand','bucket','vgradient','brush','eraser','pencil','eyedrop'] + mid + ['colorToAlpha'], order)
    want = {'select':'select','lasso':'lasso','pan':'pan','wand':'wand','bucket':'bucket','vgradient':'vgradient','brush':'brush','eraser':'hardEraser','pencil':'pencil','eyedrop':'eyedrop','shapes':'rect','colorToAlpha':'colorToAlpha'}
    want.update({'text': 'text'} if has_text else {'line': 'line'})
    bad = []
    for b, tool in want.items():
        await pn_tool(pg, b); got = await pg.evaluate(PN_TOOL)
        if got != [tool, b]: bad.append((b, got))
    check('pn: every tool button picks its tool and lights up', not bad, bad)
    small = await pg.evaluate("() => [...document.querySelectorAll('#pnTop button, #pnToolGrid button, #pnOpts button')].filter(b => b.offsetParent).map(b => [b.id || b.textContent, b.getBoundingClientRect()]).filter(([n, r]) => r.width < 43.5 || r.height < 41.5).map(([n]) => n)")
    check('pn: buttons are full touch size', not small, small)

async def test_pn_options(pg):
    await pg.evaluate(PN_ON)
    await pn_tool(pg, 'brush')
    await pg.get_by_label('Brush width up').click(); await pg.evaluate(PN_WAIT)
    check('pn options: brush width stepper', await pg.evaluate("() => pixelToolState.brushSize") == 9)
    await pg.locator('#pnOptBody input[type=range]').first.fill('20'); await pg.evaluate(PN_WAIT)
    check('pn options: slider sets width and the readout', await pg.evaluate("() => [pixelToolState.brushSize, document.querySelector('.pn-val').textContent]") == [20, '20 px'])
    await pn_opt(pg, 'Soft')
    await pn_tool(pg, 'pencil'); await pn_tool(pg, 'brush')
    check('pn options: paintbrush remembers Soft', await pg.evaluate(PN_TOOL) == ['softBrush', 'brush'])
    await pn_tool(pg, 'shapes'); await pn_opt(pg, 'Ellipse')
    check('pn options: Shapes switches to ellipse', await pg.evaluate(PN_TOOL) == ['ellipse', 'shapes'])
    await pn_tool(pg, 'bucket'); await pn_opt(pg, 'Global')
    await pg.get_by_label('Tolerance up').click(); await pg.evaluate(PN_WAIT)
    check('pn options: bucket flood mode and tolerance', await pg.evaluate("() => [bucketGlobal, bucketFuzzy, bucketTolerance]") == [True, True, 1])
    await pg.get_by_label('Tolerance down').click()
    check('pn options: tolerance 0 is an exact match', await pg.evaluate("() => bucketFuzzy") is False)
    await pg.locator('#pnMore').click(); await pg.wait_for_timeout(400)
    check('pn options: More opens the drawer without duplicate tool buttons', await pg.locator('#mirrorControls').is_visible() and await pg.evaluate("() => ![...document.querySelectorAll('#toolsDrawer .tool-btn')].some(b => b.offsetParent)"))

async def test_pn_shortcuts(pg):
    await pg.evaluate(PN_ON)
    got = []
    for k in 'bepfghkosssoo': 
        await pg.keyboard.press(k); await pg.evaluate(PN_WAIT); got.append(await pg.evaluate("() => currentTool"))
    check('pn keys: tool letters, S and O cycle', got == ['brush','hardEraser','pencil','bucket','vgradient','pan','eyedrop','line','select','lasso','wand','line','rect'], got)
    await pg.keyboard.press('b'); await pg.keyboard.press(']'); await pg.keyboard.press(']'); await pg.keyboard.press('[')
    check('pn keys: brackets change brush width', await pg.evaluate("() => pixelToolState.brushSize") == 9)
    await pg.evaluate(DRAW, [[[5, 5], [6, 6]], '#FF0000'])
    await pg.keyboard.press('Control+a'); await pg.evaluate(PN_WAIT)
    check('pn keys: Ctrl+A selects the whole canvas', await pg.evaluate("() => selection && [selection.x0, selection.y0, selection.x1, selection.y1]") == [0, 0, 31, 31])
    await pg.keyboard.press('Delete')
    check('pn keys: Delete erases the selection', await px(pg, 5, 5) is None)
    await pg.keyboard.press('Control+z')
    check('pn keys: and undo brings it back', await px(pg, 5, 5) == '#FF0000')
    await pg.evaluate("() => { selectedColor = '#00FF00'; }"); await pg.keyboard.press('Backspace')
    check('pn keys: Backspace fills the selection', await px(pg, 20, 20) == '#00FF00', await px(pg, 20, 20))
    await pg.keyboard.press('Control+d')
    check('pn keys: Ctrl+D deselects', await pg.evaluate("() => !selection && !hasWandSelection()"))
    await pg.keyboard.press('p'); await pg.evaluate("() => openGlobalCommandPalette()"); await pg.wait_for_timeout(200)
    await pg.locator('#globalCommandInput').press('b')
    check('pn keys: typing in a text field does not switch tools', await pg.evaluate("() => currentTool") == 'pencil')

async def test_pn_colours_and_right_button(pg):
    await pg.evaluate(PN_ON)
    await pn_tool(pg, 'pencil')
    await pg.evaluate("() => handleSwatchClick('#FF0000')")
    await tap(pg, 10, 10)
    x, y = await grid_point(pg, 12, 12)
    await pg.mouse.move(x, y); await pg.mouse.down(button='right'); await pg.mouse.up(button='right'); await pg.wait_for_timeout(80)
    check('pn colours: left paints primary, right paints secondary', [await px(pg, 10, 10), await px(pg, 12, 12)] == ['#FF0000', '#FFFFFF'], [await px(pg, 10, 10), await px(pg, 12, 12)])
    check('pn colours: primary is back after a right-button stroke', await pg.evaluate("() => selectedColor") == '#FF0000')
    await pg.keyboard.press('x'); await pg.evaluate(PN_WAIT)
    check('pn colours: X swaps', await pg.evaluate("() => [selectedColor, pnSecondaryColour]") == ['#FFFFFF', '#FF0000'])
    await pg.locator('#pnSwap').click(); await pn_tool(pg, 'eraser')
    check('pn colours: the eraser keeps showing the primary colour', await pg.evaluate("() => [selectedColor, pnPrimaryColour()]") == [None, '#FF0000'])
    await pg.keyboard.press('x'); await tap(pg, 10, 10)
    check('pn colours: swapping with the eraser still erases', await px(pg, 10, 10) is None)
    await pn_tool(pg, 'pencil')
    check('pn colours: and the pencil gets the swapped colour', await pg.evaluate("() => selectedColor") == '#FFFFFF')

async def test_pn_menus_and_windows(pg):
    await pg.evaluate(PN_ON)
    await pg.evaluate(DRAW, [[[3, 3]], '#FF0000'])
    await pg.locator('[data-menu="Layers"]').click()
    await pg.get_by_role('menuitem', name='Clear layer').click()
    check('pn menus: Clear layer asks for a second tap', await px(pg, 3, 3) == '#FF0000' and await pg.locator('#pnMenu').is_visible())
    await pg.locator('.pn-mi.arm').click()
    check('pn menus: second tap clears and closes the menu', await px(pg, 3, 3) is None and not await pg.locator('#pnMenu').is_visible())
    await pg.locator('[data-menu="View"]').click(); await pg.get_by_role('menuitem', name='Pixel grid').click(); await pg.evaluate(PN_WAIT)
    check('pn menus: Pixel grid toggles', await pg.evaluate("() => showGridLines && document.getElementById('pnGrid').classList.contains('on')"))
    await pg.locator('[data-menu="Edit"]').click(); await pg.keyboard.press('Escape')
    check('pn menus: Escape closes', not await pg.locator('#pnMenu').is_visible())
    for key, name in [('F6', 'history'), ('F7', 'layers'), ('F8', 'colors')]:
        await pg.keyboard.press(key); a = await pg.evaluate("() => openPanelName"); await pg.keyboard.press(key); b = await pg.evaluate("() => openPanelName")
        check(f'pn windows: {key} toggles {name}', [a, b] == [name, None], [a, b])
    await pg.keyboard.press('F5'); await pg.evaluate(PN_WAIT)
    check('pn windows: F5 hides the tools window', not await pg.locator('#pnTools').is_visible())
    await pg.keyboard.press('F5')
    await pg.keyboard.press('Control+b'); await pg.wait_for_timeout(200)
    r = await pg.evaluate("() => { const c = container.getBoundingClientRect(), t = document.getElementById('pnOpts').getBoundingClientRect(), l = document.getElementById('pnTools').getBoundingClientRect(), s = document.getElementById('pnStatus').getBoundingClientRect(); return [c.top - t.bottom, s.top - c.bottom, c.left - l.right]; }")
    check('pn windows: Ctrl+B fits the canvas between the bars', min(r) >= 0, r)
    x, y = await grid_point(pg, 4, 9); await pg.mouse.move(x, y)
    check('pn status: shows the pixel under the pointer', await pg.locator('#pnCursor').text_content() == '4, 9', await pg.locator('#pnCursor').text_content())

async def test_pn_layer_kinds(pg):
    await pg.evaluate(PN_ON)
    await pg.evaluate("() => addVectorLayer()"); await pg.evaluate(PN_WAIT)
    ids = await pg.evaluate("() => [...document.querySelectorAll('#pnToolGrid button')].map(b => b.dataset.pnTool)")
    check('pn layers: vector layer shows the vector tools', ids == ['vpen','vshape','vedit','vmove','vgradient','eyedrop','pan'], ids)
    await pg.evaluate("() => { setActiveLayer(0); selectedProfile = 'mapart'; updateToolVisibility(); }"); await pg.evaluate(PN_WAIT)
    check('pn layers: Colour to Alpha is greyed out in Mapart', await pg.locator('[data-pn-tool="colorToAlpha"]').get_attribute('aria-disabled') == 'true')
    await pn_tool(pg, 'brush')
    check('pn layers: no soft brush in Mapart', await pg.locator('#pnOptBody button', has_text='Soft').count() == 0)

async def test_pn_phone(pg):
    await pg.evaluate(PN_ON)
    for w, h in [(390, 844), (320, 568), (844, 390)]:
        await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(200)
        r = await pg.evaluate("""() => { const v = [...document.querySelectorAll('#pnTop button, #pnToolGrid button, #pnToolChip, #pnMore')].filter(b => b.offsetParent).map(b => [b.id || b.dataset.pnTool, b.getBoundingClientRect()]);
            const dbg = document.getElementById('debugFab').getBoundingClientRect();
            return { off: v.filter(([n, q]) => q.left < 0 || q.right > innerWidth + .5 || q.bottom > innerHeight + .5).map(x => x[0]), under: v.filter(([n, q]) => q.right > dbg.left + 1 && q.top < dbg.bottom && q.bottom > dbg.top).map(x => x[0]), small: v.filter(([n, q]) => q.width < 43 || q.height < 43).map(x => x[0]), gap: document.getElementById('pnTools').getBoundingClientRect().top - document.getElementById('pnOpts').getBoundingClientRect().bottom, scroll: document.documentElement.scrollWidth - innerWidth }; }""")
        check(f'pn phone {w}x{h}: everything on screen, clear of Debug, big enough', not r['off'] and not r['under'] and not r['small'] and abs(r['gap']) <= 1.5 and r['scroll'] <= 0, r)
    await pg.set_viewport_size({'width': 390, 'height': 844}); await pg.wait_for_timeout(200)
    await pg.locator('#pnToolChip').click()
    check('pn phone: tapping the tool name folds the tools away', not await pg.locator('#pnTools').is_visible())
    await pg.locator('#pnToolChip').click()
    await pg.locator('#pnMenuBtn').click()
    check('pn phone: one menu button holds every menu', await pg.locator('.pn-menu-h').count() == 6)

async def tb_on(pg, name, w=390, h=780):
    await pg.set_viewport_size({'width': w, 'height': h})
    await pg.evaluate("n => { setToolbarStyle(n); pnFitWindow(); }", name); await pg.wait_for_timeout(300)

async def tb_drag(pg, sel, dx, dy):
    r = await pg.locator(sel).bounding_box(); x, y = r['x'] + r['width'] / 2, r['y'] + r['height'] / 2
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + dx, y + dy, steps=6); await pg.mouse.up(); await pg.evaluate(PN_WAIT)

async def test_tb_switching(pg):
    seen = []
    for b, sel in [('Sketchbook', '#skBar'), ('Medibang', '#mbBar'), ('Paintnet', '#pnTools'), ('Classic', '#floatingBar')]:
        await pg.evaluate("() => openPanel('customisation')"); await pg.wait_for_timeout(350)
        await pg.locator('#toolbarPref' + b).click(); await pg.wait_for_timeout(300)
        vis = await pg.evaluate("() => ['#skBar', '#mbBar', '#pnTools', '#floatingBar'].filter(s => document.querySelector(s).getClientRects().length)")
        seen.append(vis == [sel])
    check('tb switch: each choice shows only its own toolbar', all(seen), seen)
    await pg.evaluate("() => setToolbarStyle('sketchbook')")
    saved = await pg.evaluate("() => JSON.parse(appStore.getItem('pixelart.paintnetToolbar'))")
    check('tb switch: remembered', saved['on'] is True and saved['style'] == 'sketchbook', saved)
    await pg.evaluate("() => setToolbarStyle('paintnet')")
    check('tb switch: leaves no layout sizes behind', await pg.evaluate("() => document.body.style.getPropertyValue('--pn-top')") == '')

async def test_tb_sketchbook(pg):
    await tb_on(pg, 'sketchbook'); bad = []
    for t in ['pencil', 'brush', 'softBrush', 'hardEraser', 'softEraser', 'line', 'bucket', 'eyedrop', 'pan']:
        await pg.locator(f'#skPalList [data-tb="{t}"]').click(); await pg.evaluate(PN_WAIT)
        if await pg.evaluate("() => [currentTool, document.querySelector('#skPalList .on').dataset.tb]") != [t, t]: bad.append(t)
    check('sk: every brush in the strip picks its tool', not bad, bad)
    for t, want in [('select', 'select'), ('wand', 'wand'), ('shapes', 'rect'), ('vgradient', 'vgradient')]:
        await pg.locator('#skToolsBtn').click(); await pg.locator(f'#skTools [data-tb="{t}"]').click(); await pg.evaluate(PN_WAIT)
        check(f'sk: tool card {t}', await pg.evaluate("() => [currentTool, document.getElementById('skTools').classList.contains('open')]") == [want, False])
    check('sk: shape tools show the options bar', await pg.evaluate("() => { handleToolBtn('rect'); pnSyncNow(); return document.getElementById('pnOpts').getClientRects().length; }") == 1)
    await pg.locator('#skLibBtn').click(); await pg.locator('#skLib [data-tb="softBrush"]').click(); await pg.locator('[id="skTab-props"]').click(); await pg.evaluate(PN_WAIT)
    await pg.locator('.sk-prop input').first.fill('20'); await pg.evaluate(PN_WAIT)
    check('sk library: settings sliders', await pg.evaluate("() => [currentTool, pixelToolState.brushSize, document.querySelectorAll('.sk-prop').length]") == ['softBrush', 20, 3])
    await pg.locator('#skReset').click(); await pg.evaluate(PN_WAIT)
    check('sk library: Reset', await pg.evaluate("() => [pixelToolState.brushSize, +document.querySelector('.sk-prop input').value]") == [8, 8])
    await pg.mouse.click(380, 700); await pg.evaluate(PN_WAIT)
    check('sk library: a tap outside closes it without drawing', await pg.evaluate("() => tbPop === null && undoStack.length === 0"))
    await pg.locator('#skColour').click(); await pg.wait_for_timeout(400)
    check('sk: colour panel is above the brush strip', await pg.evaluate("() => { const r = document.getElementById('panel-colors').getBoundingClientRect(); return document.getElementById('panel-colors').contains(document.elementFromPoint(r.left + 20, r.top + 80)); }"))
    await pg.locator('#skColour').click(); await pg.locator('#skFullBtn').click(); await pg.wait_for_timeout(200)
    check('sk: full screen hides the bars', not await pg.locator('#skBar').is_visible() and not await pg.locator('#skPal').is_visible())
    await pg.locator('#skFullExit').click(); await pg.wait_for_timeout(200)
    check('sk: and brings them back', await pg.locator('#skBar').is_visible())

async def test_tb_sketchbook_drags(pg):
    await tb_on(pg, 'sketchbook'); await pg.evaluate("() => { handleToolBtn('softBrush'); handleSwatchClick('#C04020'); }"); await pg.evaluate(PN_WAIT)
    await tb_drag(pg, '#skPuck', 0, -45)
    check('sk puck: dragging up doubles the size, opacity untouched', await pg.evaluate("() => [pixelToolState.brushSize, pixelToolState.brushSoftness, pixelToolState.opacity.softBrush]") == [16, 100, 100])
    await pg.locator('#skRing').click()
    await tb_drag(pg, '#skBig', -40, 0)
    check('sk puck: dragging sideways changes opacity only', await pg.evaluate("() => [pixelToolState.brushSize, pixelToolState.brushSoftness, pixelToolState.opacity.softBrush]") == [16, 100, 72], await pg.evaluate("() => [pixelToolState.brushSize, pixelToolState.brushSoftness, pixelToolState.opacity.softBrush]"))
    n = await pg.evaluate("() => recentSwatchColors.join()")
    await tb_drag(pg, '#skCol', 0, 60)
    c = await pg.evaluate("() => [selectedColor, recentSwatchColors.length, recentSwatchColors[1]]")
    check('sk colour puck: dragging down darkens, one entry in recents', c[0] != '#C04020' and int(c[0][1:3], 16) < 0xC0 and c[1:] == [2, '#C04020'], [n, c])
    await pg.keyboard.press('Escape')
    await pg.evaluate("() => handleToolBtn('hardEraser')"); await pg.locator('#skRing').click(); await tb_drag(pg, '#skCol', 0, -30)
    check('sk colour puck: the eraser stays an eraser', await pg.evaluate("() => [currentTool, selectedColor]") == ['hardEraser', None])

async def test_tb_quick_menu(pg):
    await tb_on(pg, 'sketchbook'); await pg.evaluate(DRAW, [[[3, 3]], '#FF0000'])
    await pg.evaluate("() => { handleToolBtn('brush'); pnSyncNow(); handleToolBtn('bucket'); pnSyncNow(); }")
    await pg.locator('#skRing').click(); await pg.locator('[data-mk="last"]').click(); await pg.evaluate(PN_WAIT)
    check('sk quick menu: last tool', await pg.evaluate("() => currentTool") == 'brush')
    await pg.locator('#skRing').click(); await pg.locator('[data-mk="erase"]').click(); await pg.evaluate(PN_WAIT); a = await pg.evaluate("() => currentTool")
    await pg.locator('#skRing').click(); await pg.locator('[data-mk="erase"]').click(); await pg.evaluate(PN_WAIT)
    check('sk quick menu: eraser and back', [a, await pg.evaluate("() => currentTool")] == ['hardEraser', 'brush'])
    await pg.locator('#skRing').click(); await pg.locator('[data-mk="clear"]').click()
    check('sk quick menu: clear asks for a second tap', await px(pg, 3, 3) == '#FF0000')
    await pg.locator('[data-mk="clear"]').click(); await pg.evaluate(PN_WAIT)
    check('sk quick menu: then clears', await px(pg, 3, 3) is None)
    await pg.locator('#skRing').click(); await pg.locator('[data-mk="undo"]').click(); await pg.evaluate(PN_WAIT)
    check('sk quick menu: undo works and the menu stays open', await px(pg, 3, 3) == '#FF0000' and await pg.locator('#skDouble').is_visible())

async def mb_pop(pg, kind, name):
    if await pg.evaluate("() => tbPop") != 'mbPop:' + kind: await pg.locator('#mb-' + kind).click(); await pg.evaluate(PN_WAIT)
    await pg.locator('#mbPop button', has_text=name).first.click(); await pg.evaluate(PN_WAIT)

async def test_tb_medibang(pg):
    await tb_on(pg, 'medibang')
    for t, want in [('select', 'select'), ('brush', 'brush'), ('eraser', 'hardEraser')]:
        await pg.locator('#pnToolChip').click(); await pg.locator(f'#mbTools [data-tb="{t}"]').click(); await pg.evaluate(PN_WAIT)
        check(f'mb: tool list picks {t}', await pg.evaluate("() => [currentTool, tbPop]") == [want, None])
    await pg.locator('#mbErase').click(); await pg.evaluate(PN_WAIT)
    check('mb: brush/eraser switch goes back to the brush', await pg.evaluate("() => currentTool") == 'brush')
    await pg.locator('#mbPickBrush').click(); await pg.locator('#skLib [data-tb="softBrush"]').click(); await pg.keyboard.press('Escape'); await pg.evaluate(PN_WAIT)
    check('mb: Select picks a brush and names it', await pg.evaluate("() => [currentTool, document.getElementById('mbName').textContent, tbPop]") == ['softBrush', 'Soft Brush', None])
    await tb_drag(pg, '#mbSize', 0, -45); await tb_drag(pg, '#mbSoft', 0, -200); await tb_drag(pg, '#mbSoft', 0, 40)
    check('mb: size and opacity circles', await pg.evaluate("() => [pixelToolState.brushSize, pixelToolState.brushSoftness, pixelToolState.opacity.softBrush]") == [16, 100, 72])
    await pg.evaluate("() => handleSwatchClick('#FF0000')"); await pg.evaluate(PN_WAIT)
    r = await pg.locator('[data-ch="h"]').bounding_box(); await pg.mouse.click(r['x'] + 20, r['y'] + r['height'] / 3); await pg.evaluate(PN_WAIT)
    hsv = "() => { const c = parseStoredColor(selectedColor), q = krtRgbToHsv(c.r, c.g, c.b); return [Math.round(q.h), q.s, q.v]; }"
    h = await pg.evaluate(hsv); check('mb: hue strip, one tap', 112 <= h[0] <= 128, h)
    r = await pg.locator('[data-ch="v"]').bounding_box(); await pg.mouse.click(r['x'] + 20, r['y'] + r['height'] * .3); await pg.evaluate(PN_WAIT)
    h = await pg.evaluate(hsv); check('mb: brightness strip is black at the top', .22 < h[2] < .38, h)
    n = await pg.evaluate("() => projectStore.length"); await pg.locator('#mbSave').click(); await pg.wait_for_timeout(200)
    await pg.locator('#mbSave').click(); await pg.wait_for_timeout(200)
    check('mb: Save puts one copy in the gallery', await pg.evaluate("() => projectStore.length") == n + 1)
    await pg.locator('#mbTabL').click(); await pg.wait_for_timeout(200)
    check('mb: left tab folds the colour column', not await pg.locator('#mbSide').is_visible())
    await pg.locator('#mbTabL').click()
    await pg.locator('#mbColour').click(); await pg.wait_for_timeout(400)
    r = await pg.evaluate("() => { const p = document.getElementById('panel-colors').getBoundingClientRect(), t = p, o = document.getElementById('pnOpts').getBoundingClientRect(), b = document.getElementById('mbBar').getBoundingClientRect(); return [innerWidth - p.right, p.top - o.bottom, b.top - p.bottom]; }")
    check('mb: colours dock between the bars', all(abs(v) <= 1.5 for v in r), r)
    check('mb: the right handle is hidden while they are open', not await pg.locator('#mbTabR').is_visible())
    await pg.locator('#mbColour').click(force=True); await pg.wait_for_timeout(500)
    check('mb: colours button closes them and the handle is back', await pg.evaluate("() => openPanelName") is None and await pg.locator('#mbTabR').is_visible())
    await pg.locator('#mbTabR').click(); await pg.wait_for_timeout(500)
    check('mb: tapping the handle opens the last panel', await pg.evaluate("() => openPanelName") == 'colors')
    await pg.evaluate("() => { closePanel(); pnSyncNow(); }"); await pg.wait_for_timeout(500)
    await pg.locator('#mbFull').click(); await pg.wait_for_timeout(100); hid = not await pg.locator('#mbBar').is_visible()
    await pg.locator('#skFullExit').click(); await pg.wait_for_timeout(100)
    check('mb: full screen and back', hid and await pg.locator('#mbBar').is_visible())

async def test_tb_medibang_menus(pg):
    await tb_on(pg, 'medibang'); await pg.evaluate(DRAW, [[[5, 5], [6, 5], [7, 5], [5, 6], [6, 6], [7, 6], [5, 7], [6, 7], [7, 7]], '#FF0000'])
    cnt = "() => [wandSelectionCount, !!(wandSelection && wandSelection.get(6, 6)), !!(wandSelection && wandSelection.get(4, 6))]"
    await mb_pop(pg, 'sel', 'From Layer Opacity'); check('mb selection: from layer opacity', await pg.evaluate(cnt) == [9, True, False])
    await mb_pop(pg, 'sel', 'Expand'); check('mb selection: expand keeps the menu open', await pg.evaluate(cnt) == [21, True, True] and await pg.evaluate("() => tbPop") == 'mbPop:sel')
    await mb_pop(pg, 'sel', 'Contract'); check('mb selection: contract', await pg.evaluate(cnt) == [9, True, False], await pg.evaluate(cnt))
    await mb_pop(pg, 'sel', 'Invert'); check('mb selection: invert', await pg.evaluate(cnt) == [32 * 32 - 9, False, True])
    await pg.locator('#mbUndo').click(); await pg.evaluate(PN_WAIT); check('mb selection: undo', await pg.evaluate(cnt) == [9, True, False])
    await mb_pop(pg, 'sel', 'Deselect'); await pg.evaluate("() => { selection = { x0: 0, y0: 0, x1: 31, y1: 15 }; updateSelectionBox(); }"); await pg.evaluate(PN_WAIT)
    await mb_pop(pg, 'sel', 'Invert'); check('mb selection: invert a rectangle', await pg.evaluate("() => [wandSelectionCount, selection.y0, selection.y1]") == [512, 16, 31])
    await mb_pop(pg, 'view', 'Rotate Left'); await mb_pop(pg, 'view', 'Rotate Left'); a = await pg.evaluate("() => viewCam.rot"); await mb_pop(pg, 'view', 'Rotate Back')
    check('mb rotate: two steps, then back', [a, await pg.evaluate("() => viewCam.rot")] == [330, 0], a)
    await pg.keyboard.press('Escape'); await mb_pop(pg, 'ruler', '4-Way')
    check('mb ruler: mirror', await pg.evaluate("() => activeLayer().mirror.axis") == 'both')
    await mb_pop(pg, 'ruler', 'Ellipse'); check('mb ruler: shapes', await pg.evaluate("() => currentTool") == 'ellipse')
    await mb_pop(pg, 'edit', 'Pixel Grid'); check('mb edit: pixel grid', await pg.evaluate("() => showGridLines"))
    await pg.locator('#mbClear').click(); kept = await px(pg, 6, 6); await pg.locator('#mbClear').click(); await pg.evaluate(PN_WAIT)
    check('mb: clear layer needs two taps', [kept, await px(pg, 6, 6)] == ['#FF0000', None])

async def test_tb_layer_kinds(pg):
    await pg.evaluate("() => addVectorLayer()"); await tb_on(pg, 'sketchbook')
    check('sk vector layer: vector brushes', await pg.evaluate("() => [...document.querySelectorAll('#skPalList button')].map(b => b.dataset.tb)") == ['vpen', 'vshape', 'vedit', 'vmove', 'eyedrop', 'pan'])
    await pg.evaluate("() => { setActiveLayer(0); selectedProfile = 'mapart'; updateToolVisibility(); }"); await pg.evaluate(PN_WAIT)
    ids = await pg.evaluate("() => [...document.querySelectorAll('#skPalList button')].map(b => b.dataset.tb)")
    check('sk mapart: no soft brushes', 'softBrush' not in ids and 'softEraser' not in ids, ids)
    await pg.evaluate("() => { handleToolBtn('brush'); handleSwatchClick(mapartSnapColor('#C04020')); }"); await pg.locator('#skRing').click(); await tb_drag(pg, '#skCol', 0, 40)
    check('sk mapart: a dragged colour is still a map colour', await pg.evaluate("() => mapartSnapColor(selectedColor) === selectedColor"))

async def test_tb_touch_toggle(pg):
    # V2_12_2: with touch, the tap that closed a menu on its shade also clicked the button underneath and opened it again.
    ctx = await pg.context.browser.new_context(viewport={'width': 390, 'height': 780}, has_touch=True, is_mobile=True)
    await ctx.add_init_script(CLASSIC_INIT)
    try:
        p = await ctx.new_page(); await new_canvas(p)
        async def tap_on(sel):
            r = await p.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", sel)
            await p.touchscreen.tap(*r); await p.wait_for_timeout(350)
            return await p.evaluate("() => [pnOpenMenu, tbPop]")
        for style, menu, pops in [('paintnet', '#pnMenuBtn', []), ('sketchbook', '#skMenu', ['#skToolsBtn', '#skLibBtn']), ('medibang', '#mbMenu', ['#mb-edit', '#mb-view'])]:
            await tb_on(p, style, 390, 780)
            for sel in [menu] + pops:
                got = [any(await tap_on(sel)) for _ in range(4)]
                check(f'touch {style}: {sel} opens, closes, opens, closes', got == [True, False, True, False], got)
            if pops:
                await tap_on(menu); a = await tap_on(pops[0]); b = await tap_on(pops[1]); c = await tap_on(menu); d = await tap_on(menu)
                check(f'touch {style}: another button switches in one tap', a[0] is None and a[1] and b[1] and b[1] != a[1] and c == ['all', None] and d == [None, None], [a, b, c, d])
    finally:
        await ctx.close()

async def test_tb_handle_swipe(pg):
    # V2_12_2: swiping the right handle opens the side panel; the handle slides under it and comes back.
    ctx = await pg.context.browser.new_context(viewport={'width': 393, 'height': 780}, has_touch=True, is_mobile=True)
    await ctx.add_init_script(CLASSIC_INIT)
    try:
        p = await ctx.new_page(); await new_canvas(p); await tb_on(p, 'medibang', 393, 780)
        cdp = await ctx.new_cdp_session(p)
        async def swipe(x0, y0, x1, y1):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y0}]})
            for i in range(1, 9): await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / 8, 'y': y0 + (y1 - y0) * i / 8}]}); await p.wait_for_timeout(12)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        ST = "() => { const t = document.getElementById('mbTabR'), c = getComputedStyle(t), r = t.getBoundingClientRect(); return { open: openPanelName, vis: c.visibility, x: r.left, w: innerWidth, dur: c.transitionDuration }; }"
        y = await p.evaluate("() => { const r = document.getElementById('mbTabR').getBoundingClientRect(); return r.top + r.height / 2; }")
        n = await p.evaluate("() => undoStack.length")
        for name, x in (('on the handle', 388), ('just beside it', 358)):
            await swipe(x, y, x - 90, y + 6); mid = await p.evaluate(ST); await p.wait_for_timeout(600); s = await p.evaluate(ST)
            check(f'mb handle: a swipe starting {name} opens Layers', s['open'] == 'layers', s)
            check(f'mb handle: it slides out under the panel ({name})', mid['vis'] == 'visible' and s['vis'] == 'hidden' and s['x'] >= s['w'] - 1, (mid, s))
            await swipe(330, y + 150, 392, y + 152); await p.wait_for_timeout(700); s = await p.evaluate(ST)
            check(f'mb handle: swiping the panel right closes it and the handle slides back ({name})', s['open'] is None and s['vis'] == 'visible' and abs(s['x'] - (s['w'] - 40)) < 1, s)
        await swipe(388, y - 30, 386, y + 30); await p.wait_for_timeout(300)
        check('mb handle: an up/down drag does nothing, and nothing was drawn', await p.evaluate("() => openPanelName") is None and await p.evaluate("() => undoStack.length") == n)
        await p.locator('#mbLayers').click(); await p.wait_for_timeout(600); s = await p.evaluate(ST)
        check('mb handle: hidden too when the Layers button opens it', s['open'] == 'layers' and s['vis'] == 'hidden', s)
        await p.locator('#mbLayers').click(); await p.wait_for_timeout(700); s = await p.evaluate(ST)
        check('mb handle: back when the Layers button closes it', s['open'] is None and s['vis'] == 'visible', s)
        await p.evaluate("() => { openPanel('customisation'); pnSyncNow(); }"); await p.wait_for_timeout(600)
        r = await p.evaluate("""() => { const q = document.getElementById('panel-customisation'), a = q.getBoundingClientRect(); return ['mbTabL', 'mbTabR'].map(i => { const b = document.getElementById(i).getBoundingClientRect(); return q.contains(document.elementFromPoint(Math.max(a.left, b.left) + 4, b.top + b.height / 2)); }); }""")
        check('mb handle: both handles go behind an open panel', r == [True, True], r)
    finally:
        await ctx.close()

async def test_tb_sizes(pg):
    for style in ('sketchbook', 'medibang'):
        for w, h in [(390, 780), (320, 568), (844, 390), (1000, 760)]:
            await tb_on(pg, style, w, h); await pg.evaluate("() => handleToolBtn('wand')"); await pg.evaluate(PN_WAIT)
            for pop in (['', 'skTools', 'skLib', 'skMark'] if style == 'sketchbook' else ['', 'mbTools', 'skLib', 'mbPop:edit', 'mbPop:sel', 'mbPop:view', 'mbPop:ruler', 'mbPop:mat']):
                if pop.startswith('mbPop') and w < 360 and pop.endswith('mat'): continue
                if pop: await pg.evaluate("p => tbOpen(p)", pop); await pg.wait_for_timeout(60)
                r = await pg.evaluate("""() => { const box = e => e.getBoundingClientRect(), dbg = box(document.getElementById('debugFab')), tops = '#skBar button, #skPalHead button, #skFav, #skRing, #mbBar button, #mbSide .mb-drag, #mbFull, #mbPop.open button, #mbTools.open button, .tb-pop.open, .sk-mk';
                    const v = [...document.querySelectorAll(tops)].filter(b => b.getClientRects().length && getComputedStyle(b).visibility !== 'hidden').map(b => [b.id || b.className, box(b)]);
                    const mk = [...document.querySelectorAll('.sk-mk, #skRing, #skDouble')].filter(b => b.getClientRects().length).map(box), hit = document.body.classList.contains('sk-mark') && mk.some((a, i) => mk.some((b, j) => j > i && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1));
                    return { off: v.filter(([n, q]) => q.left < -.5 || q.top < -.5 || q.right > innerWidth + .5 || q.bottom > innerHeight + .5).map(x => x[0]), small: v.filter(([n, q]) => q.width < 41.5 || q.height < 41.5).map(x => x[0]), under: v.filter(([n, q]) => !/tb-pop/.test(n) && dbg.width && q.right > dbg.left + 1 && q.left < dbg.right && q.top < dbg.bottom && q.bottom > dbg.top && !document.body.classList.contains('tb-pop-open')).map(x => x[0]), hit, scroll: document.documentElement.scrollWidth - innerWidth }; }""")
                check(f'tb sizes: {style} {w}x{h} {pop or "bars"}', not r['off'] and not r['small'] and not r['under'] and not r['hit'] and r['scroll'] <= 0, r)
                await pg.evaluate("() => tbClose()")

async def test_pn_menu_toolbar_picker(pg):
    await pg.set_viewport_size({'width': 393, 'height': 750}); await pg.evaluate(PN_ON)
    on = "() => [pnPrefs.on, pnPrefs.style, document.body.classList.contains('pn-menu-open')]"
    for name, style in [('SketchBook', 'sketchbook'), ('MediBang', 'medibang'), ('Paint.NET', 'paintnet')]:
        await pg.locator('[data-menu="all"]:visible').first.click(); b = pg.get_by_role('menuitemradio', name=name, exact=True); await b.scroll_into_view_if_needed()
        check(f'pn toolbar picker: four choices that fit ({name})', await pg.evaluate("() => { const m = document.getElementById('pnMenu'), r = m.getBoundingClientRect(); return [...m.querySelectorAll('.pn-pick button')].every(b => { const q = b.getBoundingClientRect(); return q.height >= 43.5 && q.left >= r.left && q.right <= r.right && b.scrollWidth <= b.clientWidth; }) && m.querySelectorAll('.pn-pick button').length === 4 && m.querySelectorAll('[aria-checked=true]').length === 1; }"))
        await b.click(); await pg.evaluate(PN_WAIT); r = await pg.evaluate(on)
        check(f'pn toolbar picker: {name} switches and closes the menu', r == [True, style, False], r)
    await pg.locator('[data-menu="all"]:visible').first.click(); await pg.get_by_role('menuitemradio', name='Classic').click(); await pg.wait_for_timeout(300)
    check('pn toolbar picker: Classic switches back', await pg.locator('#floatingBar').is_visible() and not await pg.locator('#pnRoot').is_visible())

async def test_pn_classic_switch(pg):
    await pg.evaluate(PN_ON)
    await pg.evaluate("() => openPanel('customisation')"); await pg.wait_for_timeout(400)
    await pg.locator('#toolbarPrefClassic').click(); await pg.wait_for_timeout(300)
    check('pn switch: classic toolbar is back', await pg.locator('#floatingBar').is_visible() and not await pg.locator('#pnRoot').is_visible())
    check('pn switch: remembered', await pg.evaluate("() => JSON.parse(appStore.getItem('pixelart.paintnetToolbar')).on") is False)
    await pg.keyboard.press('b')
    check('pn switch: tool letters are off in classic', await pg.evaluate("() => currentTool") == 'pencil')
    p2 = await pg.context.browser.new_page()
    await p2.goto(BASE_URL + APP_FILE); await p2.wait_for_timeout(1200)
    check('pn switch: a new visitor gets the Paint.NET style', await p2.evaluate("() => document.body.classList.contains('pn')"))
    await p2.close()

XF_SHUT = "() => new Promise(r => { const t0 = performance.now(); (function w() { if (!XF.open && !XF.closing || performance.now() - t0 > 5000) return r(); setTimeout(w, 30); })(); })"

async def clip_done(pg):
    await pg.evaluate("() => xfDone()"); await pg.evaluate(XF_SHUT)

async def clip_event(pg, w, h, colour):
    await pg.evaluate("""([w, h, col]) => new Promise(r => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.fillStyle = col; g.fillRect(0, 0, w, h);
        c.toBlob(b => { const d = new DataTransfer(); d.items.add(new File([b], 'x.png', { type: 'image/png' })); document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); setTimeout(r, 500); }); })""", [w, h, colour])

# ---------------------------------------------------------------- text layers (V2_12_0)
TX_OPEN = "() => document.getElementById('txModal').classList.contains('open')"
async def tx_type_done(pg, text):
    await pg.locator('#txInput').fill(text); await pg.evaluate(PN_WAIT)
    await pg.locator('#txDone').click(); await pg.evaluate(PN_WAIT)

async def test_text_add_pixel_font(pg):
    await pg.evaluate("() => { selectedColor = '#FF0000'; handleToolBtn('text'); localStorage.removeItem('pixelart.textStyle'); }")
    n_layers, n_undo = await pg.evaluate("() => [layers.length, undoStack.length]")
    await tap(pg, 2, 2)
    check('text: a tap opens the Text sheet with the keyboard field focused', await pg.evaluate(TX_OPEN) and await pg.evaluate("() => document.activeElement.id") == 'txInput')
    check('text: nothing is added before typing', await pg.evaluate("() => [layers.length, undoStack.length]") == [n_layers, n_undo])
    await tx_type_done(pg, 'Hi')
    r = await pg.evaluate("() => { const l = activeLayer(); return [layers.length, l.textSpec && l.textSpec.text, l.name, l.textSpec && l.textSpec.font, undoStack.length, historyEntryLabel(undoStack[undoStack.length - 1], 0)]; }")
    check('text: Done adds one text layer named after the text, one undo step', r == [n_layers + 1, 'Hi', 'Hi', 'pixel', n_undo + 1, 'Add text'], r)
    got = [await px(pg, x, y) for x, y in [(2, 2), (6, 2), (3, 2), (4, 5), (8, 2), (8, 3), (8, 4), (8, 8)]]
    check('text: pixel font draws H and i at the tap, in the colour', got == ['#FF0000', '#FF0000', None, '#FF0000', '#FF0000', None, '#FF0000', '#FF0000'], got)
    check('text: layers panel calls it a text layer', await pg.evaluate("() => { openPanel('layers'); const t = document.querySelector('.layer-settings-title small'); return t && t.textContent; }") == 'text')
    await pg.evaluate("() => { closePanel(); undo(); }")
    check('text: undo removes the text layer', await pg.evaluate("() => [layers.length, layers.some(l => l.textSpec)]") == [n_layers, False])
    await pg.evaluate("() => redo()")
    check('text: redo brings it back, still editable', await pg.evaluate("() => { const l = layers.find(l => l.textSpec); return l ? [l.textSpec.text, l.getU32(2, 2) !== 0] : null; }") == ['Hi', True])

async def test_text_cancel(pg):
    await pg.evaluate("() => handleToolBtn('text')")
    n = await pg.evaluate("() => [layers.length, undoStack.length]")
    await tap(pg, 3, 3); await pg.locator('#txInput').fill('abc'); await pg.evaluate(PN_WAIT)
    check('text: typing previews live on a new layer', await pg.evaluate("() => [layers.length, !!activeLayer().textSpec]") == [n[0] + 1, True])
    await pg.locator('#txCancel').click()
    check('text: Cancel removes it and leaves no undo step', await pg.evaluate("() => [layers.length, undoStack.length]") == n and not await pg.evaluate(TX_OPEN))
    await tap(pg, 3, 3); await pg.locator('#txInput').fill('abc'); await pg.keyboard.press('Escape')
    check('text: Escape cancels too', await pg.evaluate("() => [layers.length, undoStack.length]") == n and not await pg.evaluate(TX_OPEN))
    await tap(pg, 3, 3); await pg.locator('#txDone').click()
    check('text: Done with nothing typed adds nothing', await pg.evaluate("() => [layers.length, undoStack.length]") == n)

async def test_text_edit_move(pg):
    await pg.evaluate("() => { selectedColor = '#0000FF'; handleToolBtn('text'); }")
    await tap(pg, 2, 2); await tx_type_done(pg, 'Hi')
    n = await pg.evaluate("() => undoStack.length")
    await tap(pg, 4, 4)
    check('text: tapping the text opens it for editing', await pg.evaluate(TX_OPEN) and await pg.locator('#txTitle').text_content() == 'Edit Text' and await pg.locator('#txInput').input_value() == 'Hi')
    await tx_type_done(pg, 'HI')
    r = await pg.evaluate("() => [activeLayer().textSpec.text, activeLayer().name, undoStack.length, historyEntryLabel(undoStack[undoStack.length - 1], 0)]")
    check('text: editing is one undo step and renames an auto-named layer', r == ['HI', 'HI', n + 1, 'Edit text'], r)
    check('text: the new text is drawn (I has a top bar)', [await px(pg, 8, 2), await px(pg, 9, 2), await px(pg, 9, 5)] == ['#0000FF'] * 3)
    await pg.evaluate("() => undo()")
    check('text: undo puts the old text back', await pg.evaluate("() => activeLayer().textSpec.text") == 'Hi' and await px(pg, 9, 2) is None)
    a = await grid_point(pg, 4, 5); b = await grid_point(pg, 7, 7)
    await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move(*b, steps=6); await pg.mouse.up(); await pg.evaluate(PN_WAIT)
    r = await pg.evaluate("() => [activeLayer().textSpec.x, activeLayer().textSpec.y, historyEntryLabel(undoStack[undoStack.length - 1], 0)]")
    check('text: dragging the text moves it, one undo step', r == [5, 4, 'Move text'] and not await pg.evaluate(TX_OPEN), r)
    check('text: pixels moved with it', [await px(pg, 5, 4), await px(pg, 2, 2)] == ['#0000FF', None])
    await pg.evaluate("() => undo()")
    check('text: undo moves it back', await pg.evaluate("() => [activeLayer().textSpec.x, activeLayer().textSpec.y]") == [2, 2] and await px(pg, 2, 2) == '#0000FF')
    await pg.evaluate("() => setActiveLayer(0)")
    await tap(pg, 4, 4)
    check('text: tapping text on another layer selects that text layer', await pg.evaluate("() => [activeLayer().textSpec && activeLayer().textSpec.text, document.getElementById('txModal').classList.contains('open')]") == ['Hi', True])
    await pg.locator('#txInput').fill(''); await pg.locator('#txDone').click()
    check('text: emptying the text deletes the layer (undoable)', await pg.evaluate("() => [layers.some(l => l.textSpec), historyEntryLabel(undoStack[undoStack.length - 1], 0)]") == [False, 'Delete text'])
    await pg.evaluate("() => undo()")
    check('text: undo brings the deleted text layer back', await pg.evaluate("() => layers.some(l => l.textSpec && l.textSpec.text === 'Hi')"))

async def test_text_turns_into_pixels(pg):
    await pg.evaluate("() => { selectedColor = '#00AA00'; handleToolBtn('text'); }")
    await tap(pg, 2, 2); await tx_type_done(pg, 'Hi')
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor = '#FF00FF'; }"); await pg.wait_for_timeout(400); await tap(pg, 20, 20)
    check('text: painting on a text layer turns it into plain pixels', await pg.evaluate("() => activeLayer().textSpec") is None and await px(pg, 20, 20) == '#FF00FF' and await px(pg, 2, 2) == '#00AA00')
    await pg.evaluate("() => undo()")
    check('text: undo removes the paint and makes it text again', await pg.evaluate("() => activeLayer().textSpec && activeLayer().textSpec.text") == 'Hi' and await px(pg, 20, 20) is None)
    await pg.evaluate("() => redo()")
    check('text: redo turns it back into pixels', await pg.evaluate("() => activeLayer().textSpec") is None and await px(pg, 20, 20) == '#FF00FF')
    await pg.evaluate("() => { undo(); flipActiveLayerH(); }")
    check('text: flipping a text layer turns it into pixels too', await pg.evaluate("() => activeLayer().textSpec") is None and await px(pg, 29, 2) == '#00AA00')
    await pg.evaluate("() => undo()")
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); }"); await pg.wait_for_timeout(300); await pg.locator('.layer-text-btn', has_text='Turn into pixels').click()
    check('text: Turn into pixels keeps the picture, one undo step', await pg.evaluate("() => [activeLayer().textSpec, historyEntryLabel(undoStack[undoStack.length - 1], 0)]") == [None, 'Turn text into pixels'] and await px(pg, 2, 2) == '#00AA00')
    await pg.evaluate("() => undo()")
    check('text: undo makes it text again', await pg.evaluate("() => !!activeLayer().textSpec"))

async def test_text_styles(pg):
    await pg.evaluate("() => { selectedColor = '#000000'; handleToolBtn('text'); }")
    await tap(pg, 4, 4); await pg.locator('#txInput').fill('I')
    await pg.locator('#txOutline button[data-outline="1"]').click(); await pg.evaluate(PN_WAIT)
    await pg.locator('#txOutlineChip').click(); await pg.locator('#txSwatches .tx-sw[title="#FFFFFF"]').click()
    await pg.locator('#txDone').click(); await pg.evaluate(PN_WAIT)
    got = [await px(pg, x, y) for x, y in [(4, 4), (5, 5), (3, 3), (3, 4), (4, 5), (4, 11), (4, 12)]]
    check('text: a 1 px outline goes round the letters in the outline colour', got == ['#000000', '#000000', '#FFFFFF', '#FFFFFF', '#FFFFFF', '#FFFFFF', None], got)
    b1 = await pg.evaluate("() => { const b = txBounds(activeLayer()); return b.x1 - b.x0; }")
    await tap(pg, 5, 5); await pg.locator('#txBold').click(); await pg.locator('#txDone').click(); await pg.evaluate(PN_WAIT)
    b2 = await pg.evaluate("() => { const b = txBounds(activeLayer()); return b.x1 - b.x0; }")
    check('text: bold makes it wider', b2 == b1 + 1, [b1, b2])
    await tap(pg, 5, 5); await pg.locator('#txFonts button[data-font="sans"]').click()
    await pg.locator('#txSmooth').click(); await pg.locator('#txInput').fill('Ag'); await pg.locator('#txDone').click(); await pg.evaluate(PN_WAIT)
    alphas = await pg.evaluate("() => { const s = new Set(); activeLayer().eachCell(v => s.add(v >>> 24)); return [...s]; }")
    check('text: Sans with Smooth on has soft edges', any(0 < a < 255 for a in alphas), alphas)
    await tap(pg, 5, 6)
    smooth_off_state = await pg.evaluate(TX_OPEN)
    await pg.locator('#txSmooth').click(); await pg.locator('#txDone').click(); await pg.evaluate(PN_WAIT)
    alphas = await pg.evaluate("() => { const s = new Set(); activeLayer().eachCell(v => s.add(v >>> 24)); return [...s]; }")
    check('text: Smooth off gives hard pixels only', smooth_off_state and alphas == [255], alphas)
    st = await pg.evaluate("() => JSON.parse(localStorage.getItem('pixelart.textStyle') || localStorage.getItem('pixelBeta:pixelart.textStyle') || 'null') || (typeof appStore !== 'undefined' && JSON.parse(appStore.getItem('pixelart.textStyle')))")
    check('text: the last style is remembered for new text', bool(st) and st['font'] == 'sans' and st['outline'] == 1 and st['bold'], st)

async def test_text_save_and_canvas(pg):
    await pg.evaluate("() => { selectedColor = '#FF0000'; handleToolBtn('text'); }")
    await tap(pg, 2, 2); await tx_type_done(pg, 'Hi')
    r = await pg.evaluate("""() => new Promise(ok => {
        const data = JSON.parse(JSON.stringify(currentProjectSaveData('t')));
        const saved = data.frames[0].layers.find(l => l.text);
        buildFramesFromSaveData(data, fr => { const l = fr[0].layers.find(l => l.textSpec); ok([!!saved, saved && !!(saved.dataURL || saved.tiles), l && l.textSpec.text, l && l.getU32(2, 2) !== 0]); });
    })""")
    check('text: saved with its text and its pixels, and reopens as a text layer', r == [True, True, 'Hi', True], r)
    r = await pg.evaluate("() => { const c = cloneLayer(activeLayer()); return [c.textSpec && c.textSpec.text, c.textSpec !== activeLayer().textSpec]; }")
    check('text: copies of the layer (duplicate, frames, history) keep the text', r == ['Hi', True], r)
    await pg.evaluate("() => applyCanvasResizeOffset(40, 40, 3, 1)")
    check('text: canvas resize moves the text with the picture', await pg.evaluate("() => { const l = layers.find(l => l.textSpec); return [l.textSpec.x, l.textSpec.y, l.getU32(5, 3) !== 0]; }") == [5, 3, True])
    await pg.evaluate("() => undo()")
    check('text: undoing the resize puts it back', await pg.evaluate("() => { const l = layers.find(l => l.textSpec); return [l.textSpec.x, l.textSpec.y, gridW]; }") == [2, 2, 32])

async def test_text_profiles_and_toolbar(pg):
    await pg.evaluate(PN_ON)
    ids = await pg.evaluate("() => [...document.querySelectorAll('#pnToolGrid button')].map(b => b.dataset.pnTool)")
    check('text: Paint.NET toolbar has a Text tool', 'text' in ids, ids)
    await pg.keyboard.press('t'); await pg.evaluate(PN_WAIT)
    check('text: T picks the Text tool', await pg.evaluate(PN_TOOL) == ['text', 'text'])
    check('text: the options bar offers New text', await pg.locator('#pnOptBody button', has_text='New text').count() == 1)
    await pg.keyboard.press('o'); await pg.evaluate(PN_WAIT); a = await pg.evaluate("() => currentTool")
    await pg.keyboard.press('o'); await pg.evaluate(PN_WAIT); b = await pg.evaluate("() => currentTool")
    check('text: Line now lives in the Shapes slot (O cycles line, rectangle, ellipse)', a in ('line', 'rect', 'ellipse') and b != a and await pg.evaluate(PN_TOOL) in ([a, 'shapes'], [b, 'shapes']), [a, b])
    await pg.evaluate("() => { selectedProfile = 'mapart'; handleToolBtn('text'); selectedColor = '#7FB238'; }")
    await tap(pg, 2, 2); await pg.locator('#txFonts button[data-font="sans"]').click(); await pg.locator('#txInput').fill('Ag')
    check('text: Smooth is locked off in Mapart', await pg.locator('#txSmooth').is_disabled())
    await pg.locator('#txDone').click(); await pg.evaluate(PN_WAIT)
    alphas = await pg.evaluate("() => { const s = new Set(); activeLayer().eachCell(v => s.add(v >>> 24)); return [...s]; }")
    check('text: Mapart text is hard pixels', alphas == [255], alphas)
    await pg.evaluate("() => { selectedProfile = 'portrait'; updateToolVisibility(); }"); await pg.evaluate(PN_WAIT)
    check('text: greyed out in Portrait', await pg.locator('[data-pn-tool="text"]').get_attribute('aria-disabled') == 'true' and await pg.evaluate("() => currentTool") != 'text')
    await pg.evaluate("() => { selectedProfile = 'pixelArt'; setPaintnetToolbar(false); updateToolVisibility(); openDrawer('tools'); }"); await pg.wait_for_timeout(500)
    check('text: classic Tools drawer has a TEXT button', await pg.locator('#textToolBtn').is_visible())

async def test_clip_copy_paste(pg):
    await pg.evaluate(PN_ON)
    await pg.evaluate(DRAW, [[[5, 5], [6, 5]], '#FF0000']); await pg.evaluate(DRAW, [[[15, 5]], '#0000FF'])
    await pg.evaluate("() => { handleToolBtn('select'); selection = { x0: 5, y0: 5, x1: 6, y1: 5 }; updateSelectionBox(); }")
    await pg.keyboard.press('Control+c')
    check('clip: copy keeps the picture and takes the selected pixels', await px(pg, 5, 5) == '#FF0000' and await pg.evaluate("() => [pnClip.w, pnClip.h, pnClip.x, pnClip.y]") == [2, 1, 5, 5])
    n = await pg.evaluate("() => undoStack.length")
    await pg.keyboard.press('Control+v'); await pg.wait_for_timeout(700)
    check('clip: paste floats in the Transform screen, nothing changed yet', await pg.evaluate("() => XF.open && XF.pasting && undoStack.length") == n)
    for _ in range(10): await pg.evaluate("() => xfNudge(1, 0)")
    moved = await pg.evaluate("() => XF.st.cx - XF.st0.cx")
    await pg.keyboard.press('Enter'); await pg.evaluate(XF_SHUT)
    got = [await px(pg, x, 5) for x in (5, 6, 15, 16)]
    check('clip: pasting leaves the original pixels alone', moved == 10 and got == ['#FF0000'] * 4, [moved, got])
    check('clip: one undo step, named Paste', await pg.evaluate("() => [undoStack.length, historyEntryLabel(undoStack[undoStack.length - 1], 0)]") == [n + 1, 'Paste'])
    check('clip: what was pasted stays selected', await pg.evaluate("() => { const b = pnCopyBounds(activeLayer()); return [b.x0, b.y0, b.x1, b.y1]; }") == [15, 5, 16, 5])
    await pg.evaluate("() => undo()")
    check('clip: undo brings back what was underneath', [await px(pg, 15, 5), await px(pg, 16, 5)] == ['#0000FF', None])
    await pg.evaluate("() => redo()")
    check('clip: redo pastes again', await px(pg, 15, 5) == '#FF0000')
    n = await pg.evaluate("() => undoStack.length")
    await pg.keyboard.press('Control+v'); await pg.wait_for_timeout(700); await pg.keyboard.press('Escape'); await pg.evaluate(XF_SHUT)
    check('clip: Escape cancels a paste', await pg.evaluate("() => undoStack.length") == n)

async def test_clip_shapes_and_cut(pg):
    await pg.evaluate(PN_ON)
    await pg.evaluate(DRAW, [[[x, y] for x in range(4, 8) for y in range(4, 8)], '#00AA00'])
    await pg.evaluate(DRAW, [[[4, 4], [5, 5]], '#FFAA00'])
    await pg.evaluate("() => { handleToolBtn('wand'); wandGlobal = true; }"); await tap(pg, 4, 4)
    await pg.keyboard.press('Control+x')
    check('clip: cut with the wand takes only the selected colour', [await px(pg, 4, 4), await px(pg, 5, 5), await px(pg, 6, 6)] == [None, None, '#00AA00'])
    a = await pg.evaluate("() => { const u = new Uint32Array(pnClip.data.buffer); return [pnClip.w, pnClip.h, [...pnClip.mask], [...u].map(v => v >>> 24)]; }")
    check('clip: the copied shape is not a full rectangle', a == [2, 2, [1, 0, 0, 1], [255, 0, 0, 255]], a)
    await pg.keyboard.press('Control+v'); await pg.wait_for_timeout(600); await clip_done(pg)
    check('clip: pastes back in the same place', [await px(pg, 4, 4), await px(pg, 5, 5), await px(pg, 4, 5)] == ['#FFAA00', '#FFAA00', '#00AA00'])
    await pg.evaluate("() => deselect()"); await pg.keyboard.press('Control+x')
    check('clip: cut with no selection takes the whole layer', await pg.evaluate("() => pnClip.w === 4 && pnClip.h === 4 && activeLayer().pixelData.every(c => c.every(v => v == null))"))
    await pg.evaluate("() => undo()")
    check('clip: and undo restores it', await px(pg, 6, 6) == '#00AA00')

async def test_clip_new_layer(pg):
    await pg.evaluate(PN_ON)
    await pg.evaluate(DRAW, [[[3, 4]], '#FF0000'])
    await pg.keyboard.press('Control+c'); n = await pg.evaluate("() => layers.length")
    await pg.keyboard.press('Control+Shift+v'); await pg.wait_for_timeout(300)
    check('clip new layer: added, active and holding the pixels in place', await pg.evaluate("() => [layers.length, activeLayer().name]") == [n + 1, 'Pasted'] and await px(pg, 3, 4) == '#FF0000')
    await pg.evaluate("() => undo()")
    check('clip new layer: one undo removes it', await pg.evaluate("() => layers.length") == n)
    await pg.evaluate("() => redo()")
    check('clip new layer: redo brings it back with its pixels', await pg.evaluate("() => layers.some(l => l.name === 'Pasted' && l.pixelData[3][4] === '#FF0000')"))
    await pg.evaluate("() => { addVectorLayer(); }"); await pg.keyboard.press('Control+v'); await pg.wait_for_timeout(300)
    check('clip new layer: pasting on a vector layer makes a pixel layer', await pg.evaluate("() => !XF.open && isPixelLike(activeLayer()) && layers.filter(l => l.name === 'Pasted').length") == 2)

async def test_clip_outside_pictures(pg):
    await pg.evaluate(PN_ON)
    await clip_event(pg, 6, 4, '#12AB34')
    check('clip outside: a picture from another app opens as a paste, centred', await pg.evaluate("() => XF.open && [XF.st.w, XF.st.h, XF.st.cx, XF.st.cy]") == [6, 4, 16, 16])
    await clip_done(pg)
    check('clip outside: its pixels land exactly', [await px(pg, 13, 14), await px(pg, 18, 17), await px(pg, 19, 17)] == ['#12AB34', '#12AB34', None])
    await clip_event(pg, 200, 100, '#0000FF')
    check('clip outside: a big picture shrinks to fit', await pg.evaluate("() => XF.open && [XF.st.w, XF.st.h]") == [32, 16])
    await pg.evaluate("() => xfCancel()"); await pg.evaluate(XF_SHUT)
    await pg.evaluate("() => { deselect(); const l = activeLayer(); l.plot(2, 2, '#FF00FF'); l.redrawFromData(); selection = { x0: 2, y0: 2, x1: 3, y1: 3 }; pnCopy(); pnClipFresh = false; }")
    await pg.evaluate("""() => new Promise(r => pnClipCanvas(pnClip.data, 2, 2).toBlob(b => { const d = new DataTransfer(); d.items.add(new File([b], 'x.png', { type: 'image/png' })); document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); setTimeout(r, 500); }))""")
    check('clip outside: the app recognises its own copy and keeps its place', await pg.evaluate("() => XF.open && [XF.st.cx, XF.st.cy]") == [3, 3])
    await pg.evaluate("() => xfCancel()"); await pg.evaluate(XF_SHUT)
    await pg.evaluate("() => { pnClip = null; document.dispatchEvent(new ClipboardEvent('paste', { clipboardData: new DataTransfer(), cancelable: true })); }"); await pg.wait_for_timeout(100)
    check('clip outside: nothing to paste says so', 'no picture to paste' in await pg.locator('#appToast').text_content())
    await pg.evaluate("() => { Object.defineProperty(navigator, 'clipboard', { value: { read: () => Promise.reject(new Error('no')) }, configurable: true }); return pnPaste(false); }")
    check('clip outside: a blocked clipboard says so', 'read the clipboard' in await pg.locator('#appToast').text_content())

async def test_clip_profiles_and_layers(pg):
    await mapart_canvas(pg); await pg.evaluate(PN_ON)
    await clip_event(pg, 5, 5, 'rgba(18,171,52,0.9)')
    await clip_done(pg)
    got = await pg.evaluate("() => { const c = Math.floor(gridW / 2), v = activeLayer().pixelData[c][Math.floor(gridH / 2)]; return [v, mapartAllowedHexes().includes(v)]; }")
    check('clip mapart: pasted colours become solid map colours', got[1], got)
    await clip_event(pg, 5, 5, '#12AB34'); await pg.evaluate("() => xfCancel()"); await pg.evaluate(XF_SHUT)
    await pg.evaluate("() => { deselect(); pnCopy(); return pnPaste(true); }")
    check('clip mapart: into a new layer too', await pg.evaluate("() => { const l = activeLayer(); return l.name === 'Pasted' && mapartAllowedHexes().includes(l.pixelData[Math.floor(gridW / 2)][Math.floor(gridH / 2)]); }"))

async def test_clip_photo_canvas(pg):
    await pg.evaluate("() => applyCanvasResize(600, 600, 0, 0)"); await pg.wait_for_timeout(400)
    await pg.evaluate(PN_ON); await pg.evaluate(DRAW, [[[500, 500], [501, 500]], '#FF0000'])
    await pg.evaluate("() => { addPixelLayer(); }"); await pg.evaluate(DRAW, [[[300, 300]], '#00FF00'])
    t0 = time.time(); await pg.keyboard.press('Control+c'); await pg.evaluate("() => pnPaste(true)"); dt = time.time() - t0
    check('clip big: copy and paste into a new layer on 600x600', await px(pg, 300, 300) == '#00FF00' and dt < 3, [await px(pg, 300, 300), dt])
    await pg.evaluate("() => { selection = { x0: 300, y0: 300, x1: 320, y1: 320 }; pnCopy(); return pnPaste(false); }"); await pg.wait_for_timeout(600)
    await pg.evaluate("() => { XF.st.cx += 100; }"); await clip_done(pg)
    check('clip big: floating paste lands and leaves the original', [await px(pg, 300, 300), await px(pg, 400, 300)] == ['#00FF00', '#00FF00'])

async def test_clip_toolbar_widths(pg):
    await pg.evaluate(PN_ON)
    for w in (760, 768, 834, 1024, 1080, 1280):
        await pg.set_viewport_size({'width': w, 'height': 900}); await pg.wait_for_timeout(120)
        r = await pg.evaluate("() => { const d = document.getElementById('debugFab').getBoundingClientRect().left, v = [...document.querySelectorAll('#pnTop button')].filter(b => b.offsetParent); return Math.max(...v.map(b => b.getBoundingClientRect().right)) - d; }")
        check(f'clip toolbar: top bar fits at {w} px', r <= 1, r)
    check('clip toolbar: Cut, Copy and Paste buttons show on a PC', await pg.locator('#pnCutBtn').is_visible() and await pg.locator('#pnCopyBtn').is_visible() and await pg.locator('#pnPasteBtn').is_visible())
    await pg.evaluate(DRAW, [[[5, 5]], '#FF0000'])
    await pg.locator('#pnCopyBtn').click(); await pg.locator('#pnPasteBtn').click(); await pg.wait_for_timeout(500)
    check('clip toolbar: the buttons copy and paste', await pg.evaluate("() => XF.open && XF.pasting"))

async def test_colour_triangle_layout(pg):
    await mapart_canvas(pg)
    await pg.evaluate("() => openPanel('colors')")
    box = await pg.evaluate("() => { const c = document.getElementById('krtCanvas').getBoundingClientRect(), s = document.getElementById('mapartStaircaseBtn').getBoundingClientRect(); return { cw: c.width, ch: c.height, cb: c.bottom, st: s.top }; }")
    check('colour triangle: shown in the Colours panel at a usable size', box['cw'] >= 150 and abs(box['cw'] - box['ch']) < 2, box)
    check('colour triangle: sits above the STAIRCASE button', box['cb'] <= box['st'], box)
    lit = await pg.evaluate("() => { const d = krt.ctx.getImageData(0, 0, krt.px, krt.px).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n; }")
    check('colour triangle: ring and triangle are drawn', lit > 5000, lit)

async def test_colour_triangle_free_colour(pg):
    await pg.evaluate("() => openPanel('colors')"); await pg.wait_for_timeout(350)
    check('colour triangle: add-to-swatches button shows outside Mapart', await pg.locator('#krtAddBtn').is_visible())
    await krt_drag(pg, 'ring', 120)
    await krt_drag(pg, 'tri', 0.8, 0.9)
    got = await pg.evaluate("() => [selectedColor, krtRawHex(), krt.h]")
    check('colour triangle: drawing colour is exactly the wheel colour outside Mapart', got[0] == got[1] and abs(got[2] - 120) < 3, got)
    check('colour triangle: readout shows the colour', await pg.locator('#krtReadout').text_content() == got[1], await pg.locator('#krtReadout').text_content())
    n0 = len(await pg.evaluate(SWATCHES))
    await pg.locator('#krtAddBtn').click(); await pg.wait_for_timeout(100)
    sw = await pg.evaluate(SWATCHES)
    check('colour triangle: add-to-swatches saves the colour', len(sw) == n0 + 1 and got[1] in sw, [n0, len(sw)])
    await krt_drag(pg, 'tri', 0.5, 0.0)
    check('colour triangle: dragging to the black corner gives black and keeps the hue', await pg.evaluate("() => selectedColor === '#000000' && Math.abs(krt.h - 120) < 3"))

async def test_colour_triangle_mapart_snaps(pg):
    await mapart_canvas(pg)
    await pg.evaluate("() => openPanel('colors')")
    check('colour triangle: add-to-swatches hidden in Mapart', not await pg.locator('#krtAddBtn').is_visible())
    spots = [('ring', 10, 0), ('tri', 0.6, 0.8), ('ring', 200, 0), ('tri', 0.35, 0.55), ('ring', 300, 0), ('tri', 0.9, 0.95)]
    bad = []
    for kind, a, b in spots:
        await krt_drag(pg, kind, a, b)
        sel, ok, raw = await pg.evaluate("() => [selectedColor, mapartAllowedHexes().includes(selectedColor), krtRawHex()]")
        if not ok: bad.append((kind, a, b, sel))
    check('colour triangle: every pick in Mapart is a real map colour', not bad, bad)
    await krt_drag(pg, 'ring', 0); await krt_drag(pg, 'tri', 1.0, 1.0)
    got = await pg.evaluate("() => [selectedColor, mapartSnapColor(krtRawHex()), krtRawHex()]")
    check('colour triangle: Mapart pick is the nearest map colour to the wheel colour', got[0] == got[1], got)
    check('colour triangle: readout names the map colour', '\u00B7' in await pg.locator('#krtReadout').text_content(), await pg.locator('#krtReadout').text_content())
    await pg.evaluate("() => { selectedColor = null; toggleMapartStaircase(); openPanel('colors'); }")
    await krt_drag(pg, 'ring', 0); await krt_drag(pg, 'tri', 1.0, 1.0)
    check('colour triangle: with staircase on the pick can be a shaded colour', await pg.evaluate("() => mapartAllowedHexes().length === 183 && mapartAllowedHexes().includes(selectedColor)"))
    await pg.evaluate(DRAW, [[[5, 5]], await pg.evaluate("() => selectedColor")])
    check('colour triangle: the picked colour draws as a map colour', await px(pg, 5, 5) == await pg.evaluate("() => selectedColor"))

async def test_colour_triangle_syncs_from_drawing_colour(pg):
    await pg.evaluate("() => { openPanel('colors'); handleSwatchClick('#FF0000'); }")
    st = await pg.evaluate("() => [krt.h, krt.s, krt.v]")
    check('colour triangle: follows a swatch tap', st[0] < 1 and abs(st[1] - 1) < 0.01 and abs(st[2] - 1) < 0.01, st)
    await pg.evaluate("() => handleSwatchClick('#808080')")
    st = await pg.evaluate("() => [krt.h, krt.s, krt.v]")
    check('colour triangle: grey keeps the old hue so the triangle does not jump', st[0] < 1 and st[1] < 0.01 and abs(st[2] - 0.502) < 0.01, st)
    await pg.evaluate("() => handleSwatchClick('#0000FF')")
    check('colour triangle: follows the eyedropper-style colour change to blue', await pg.evaluate("() => Math.abs(krt.h - 240) < 1"))

async def test_colour_triangle_one_pointer_and_background_pick(pg):
    await pg.evaluate("() => { openPanel('colors'); handleSwatchClick('#FF0000'); }")
    await pg.evaluate("""() => {
        const c = krt.canvas, r = c.getBoundingClientRect(), m = krtMetrics(), f = r.width / krt.px;
        const ring = (deg) => { const t = deg * Math.PI / 180, rad = (m.outerR + m.innerR) / 2; return [r.left + (m.cx + rad * Math.cos(t)) * f, r.top + (m.cy + rad * Math.sin(t)) * f]; };
        const fire = (type, id, [x, y]) => c.dispatchEvent(new PointerEvent(type, { pointerId: id, pointerType: 'touch', clientX: x, clientY: y, bubbles: true, cancelable: true, isPrimary: id === 1 }));
        window.__krtA = fire('pointerdown', 1, ring(90));
        fire('pointerdown', 2, ring(270));
        fire('pointermove', 2, ring(270));
        window.__krtHue = krt.h;
        fire('pointerup', 1, ring(90));
        fire('pointerup', 2, ring(270));
    }""")
    check('colour triangle: a second finger does not steal an active drag', await pg.evaluate("() => Math.abs(window.__krtHue - 90) < 3"), await pg.evaluate("() => window.__krtHue"))
    await pg.evaluate("() => { toggleBackgroundPickMode(); }")
    before = await pg.evaluate("() => [backgroundColor, selectedColor]")
    await krt_drag(pg, 'ring', 200)
    after = await pg.evaluate("() => [backgroundColor, selectedColor, backgroundPickMode]")
    check('colour triangle: while picking a background it changes nothing', after[0] == before[0] and after[1] == before[1] and after[2] is True, [before, after])
    await pg.evaluate("() => exitBackgroundPickMode()")

async def test_colour_triangle_suggestions(pg):
    await pg.evaluate("() => openPanel('colors')")
    check('colour triangle: suggestions and dots toggle hidden outside Mapart', await pg.evaluate("() => document.getElementById('krtSuggest').style.display === 'none' && document.getElementById('krtDotsBtn').style.display === 'none'"))
    await mapart_canvas(pg)
    await pg.evaluate("() => openPanel('colors')")
    await krt_drag(pg, 'ring', 30); await krt_drag(pg, 'tri', 0.7, 0.8)
    info = await pg.evaluate("() => ({ n: document.querySelectorAll('#krtSuggest .krt-chip').length, hexes: krt.suggest, ok: krt.suggest.every(h => mapartAllowedHexes().includes(h)), sel: selectedColor, h: document.querySelector('#krtSuggest .krt-chip').getBoundingClientRect().height })")
    check('colour triangle: six suggested map colours, all real', info['n'] == 6 and len(set(info['hexes'])) == 6 and info['ok'], info)
    check('colour triangle: first suggestion is the colour it snapped to', info['hexes'][0] == info['sel'], info)
    check('colour triangle: chips are at least 44 px tall', info['h'] >= 44, info['h'])
    order = info['hexes']
    pick = order[3]
    await pg.locator('#krtSuggest .krt-chip').nth(3).click(); await pg.wait_for_timeout(80)
    after = await pg.evaluate("() => ({ sel: selectedColor, raw: krtRawHex(), order: krt.suggest, selected: [...document.querySelectorAll('#krtSuggest .krt-chip')].map(b => b.classList.contains('selected')) })")
    check('colour triangle: tapping a suggestion picks it', after['sel'] == pick and after['raw'] == pick, after)
    check('colour triangle: the chips stay put after a tap and the tapped one is marked', after['order'] == order and after['selected'] == [False, False, False, True, False, False], after)
    await pg.evaluate("() => { toggleMapartStaircase(); openPanel('colors'); }")
    await krt_drag(pg, 'ring', 0); await krt_drag(pg, 'tri', 0.9, 0.9)
    check('colour triangle: with staircase on the suggestions come from the 183 colours', await pg.evaluate("() => krt.suggest.length === 6 && krt.suggest.every(h => mapartAllowedHexes().includes(h)) && mapartAllowedHexes().length === 183"))

async def test_colour_triangle_map_dots(pg):
    await mapart_canvas(pg)
    await pg.evaluate("() => { appStore.removeItem('pixelAppKrtDots'); krt.dots = true; openPanel('colors'); krt.h = 0; krt.s = 1; krt.v = 1; krtRefreshUI(); }")
    vis = await pg.evaluate("() => krtVisibleMapPoints().map(p => [p.s, krtHueGap(p.h, 0)])")
    greys = await pg.evaluate("() => krtMapPoints().filter(p => p.s <= KRT_GREY_SAT).length")
    check('map dots: near-hue colours and every grey are shown, nothing else', len(vis) > greys and all(s <= 0.08 or g <= 8 for s, g in vis), [len(vis), greys])
    check('map dots: only a handful at once', len(vis) < 25, len(vis))
    on = await pg.evaluate("() => krt.canvas.toDataURL()")
    await pg.locator('#krtDotsBtn').click(); await pg.wait_for_timeout(80)
    off = await pg.evaluate("() => krt.canvas.toDataURL()")
    check('map dots: DOTS toggle removes them from the wheel', on != off and await pg.locator('#krtDotsBtn').text_content() == 'DOTS: OFF')
    check('map dots: the toggle is remembered', await pg.evaluate("() => appStore.getItem('pixelAppKrtDots') === '0'"))
    await pg.locator('#krtDotsBtn').click(); await pg.wait_for_timeout(80)
    check('map dots: toggling back restores them', await pg.evaluate("() => krt.canvas.toDataURL()") == on)
    await pg.evaluate("() => { krt.h = 0; krt.s = 0.9; krt.v = 0.8; krtEmit(); }")
    lone = await pg.evaluate("() => { const s = mapartSnapColor(krtRawHex()); return [s, krtRawHex(), krtMapPoints().some(p => p.hex === s)]; }")
    check('map dots: the snapped colour is one of the dots', lone[2], lone)
    await pg.evaluate("() => { appStore.removeItem('pixelAppKrtDots'); }")

async def test_zoom_indicator(pg):
    txt = lambda: pg.evaluate("() => document.getElementById('zoomIndicator').textContent")
    vis = await pg.evaluate("() => { const r = document.getElementById('zoomIndicator').getBoundingClientRect(); return r.width > 0 && r.height > 0; }")
    check('zoom-indicator: visible on the canvas screen', vis)
    check('zoom-indicator: shows current zoom', await txt() == await pg.evaluate("() => formatZoom(scale)"))
    await pg.evaluate("() => zoomIn()")
    check('zoom-indicator: updates on zoom in', await txt() == await pg.evaluate("() => formatZoom(scale)"))
    await pg.evaluate("() => { window.__z0 = tView().k; if (tCam()) setCamera({ zoom: __z0 * 1.4 }, true); else { cameraScale = 1.4; applyCameraTransform(); } }")
    check('zoom-indicator: live during pinch', await txt() == await pg.evaluate("() => formatZoom(window.__z0 * 1.4)"))
    await pg.evaluate("() => tZoom(10)")
    check('zoom-indicator: below 1x shows percent', await pg.evaluate("() => formatZoom(0.25) === '25%'"))

async def touch_session(pg):
    cdp = await pg.context.new_cdp_session(pg)
    await cdp.send('Emulation.setTouchEmulationEnabled', {'enabled': True, 'maxTouchPoints': 5})
    async def t(kind, pts):
        await cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
    return t

async def test_pinch_after_stroke_is_undoable(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor = '#112233'; }")
    t = await touch_session(pg)
    x0, y0 = await grid_point(pg, 2, 10)
    u0 = await pg.evaluate("() => undoStack.length")
    await t('touchStart', [(x0, y0)]); await pg.wait_for_timeout(100)
    for k in range(1, 8):
        await t('touchMove', [(x0 + k * 25, y0)]); await pg.wait_for_timeout(16)
    await t('touchStart', [(x0 + 175, y0), (x0 + 100, y0 + 150)]); await pg.wait_for_timeout(30)
    for k in range(1, 4):
        await t('touchMove', [(x0 + 175 - k * 10, y0), (x0 + 100 + k * 10, y0 + 150)]); await pg.wait_for_timeout(16)
    await t('touchEnd', []); await pg.wait_for_timeout(200)
    check('pinch: stroke ended by a second finger is one undo step', await pg.evaluate("() => undoStack.length") == u0 + 1)
    check('pinch: the stroke pixels are there', await px(pg, 2, 10) == '#112233')
    await pg.evaluate("() => undo()")
    check('pinch: undo removes the stroke', await px(pg, 2, 10) is None)

CENTRE = "() => screenToCanvas(innerWidth / 2, innerHeight / 2)"
AT = "([x, y]) => screenToCanvas(x, y)"
def near(a, b, tol): return all(abs(p - q) <= tol for p, q in zip(a, b))

async def test_camera_kept(pg):
    await pg.evaluate("() => { selectedProfile = 'sprite'; lastEnteredProfile = 'sprite'; addFrame(); handleToolBtn('pan'); }")
    x, y = await grid_point(pg, 16, 16)
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x - 150, y - 90, steps=8); await pg.mouse.up()
    V = "() => { const v = tView(); return [v.cx, v.cy, v.k]; }"
    was = await pg.evaluate(V)
    for what, js in (('switching frames', "() => switchFrame(0)"), ('adding a frame', "() => addFrame()"), ('a full layout', "() => layoutAll()")):
        await pg.evaluate(js); await pg.wait_for_timeout(120)
        check('camera: ' + what + ' keeps the view', near(await pg.evaluate(V), was, 0.6), (await pg.evaluate(V), was))
    c = await pg.evaluate(CENTRE)
    size = pg.viewport_size
    await pg.set_viewport_size({'width': size['width'], 'height': size['height'] - 60}); await pg.wait_for_timeout(200)
    check('camera: a shorter window keeps the same point in the middle', near(await pg.evaluate(CENTRE), c, 0.1), (await pg.evaluate(CENTRE), c))
    await pg.set_viewport_size(size); await pg.wait_for_timeout(200)
    check('camera: and back again', near(await pg.evaluate(V), was, 0.6), (await pg.evaluate(V), was))
    await pg.evaluate("() => applyCanvasResize(40, 48)")
    check('camera: resizing the canvas keeps its middle in place', near((await pg.evaluate(V))[:2], was[:2], 1.1), (await pg.evaluate(V), was))
    await pg.evaluate("() => undo()")
    check('camera: undoing the resize too', near(await pg.evaluate(V), was, 0.6), (await pg.evaluate(V), was))

async def test_camera_pan(pg):
    for rot in (0, 37, 90, 200):
        for how in ('pan tool', 'space'):
            await pg.evaluate("(r) => { tZoom(12); tRot(r); handleToolBtn('" + ('pan' if how == 'pan tool' else 'pencil') + "'); }", rot)
            x, y = await grid_screen(pg, 14, 17)
            g0 = await pg.evaluate(AT, [x, y])
            if how == 'space': await pg.keyboard.down('Space')
            await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + 111, y - 73, steps=6); await pg.mouse.up()
            if how == 'space': await pg.keyboard.up('Space')
            g1 = await pg.evaluate(AT, [x + 111, y - 73])
            check(f'camera: {how} at {rot} degrees keeps the grabbed point under the mouse', near(g0, g1, 0.1), (g0, g1))

async def test_camera_pinch(pg):
    import math
    t = await touch_session(pg)
    for rot, turn in ((0, 0), (0, 40), (37, -25)):
        await pg.evaluate("(r) => { tZoom(8); tRot(r); handleToolBtn('pencil'); }", rot)
        mx, my, d = 430, 360, 90
        def pts(cx, cy, dist, a): r = math.radians(a); return [(cx - dist * math.cos(r), cy - dist * math.sin(r)), (cx + dist * math.cos(r), cy + dist * math.sin(r))]
        g0 = await pg.evaluate(AT, [mx, my])
        await t('touchStart', pts(mx, my, d, 0))
        for k in range(1, 9):
            await t('touchMove', pts(mx + 6 * k, my + 4 * k, d * (1 + 0.115 * k), turn * k / 8)); await pg.wait_for_timeout(16)
        live = await pg.evaluate("() => ({ ...viewCam })")
        g1 = await pg.evaluate(AT, [mx + 48, my + 32])
        await t('touchEnd', []); await pg.wait_for_timeout(250)
        done = await pg.evaluate("() => ({ ...viewCam, laid: scale })")
        name = f'camera: pinch from {rot} degrees turning {turn}'
        check(name + ' keeps the point between the fingers', near(g0, g1, 0.15), (g0, g1))
        check(name + ' zooms and turns by the fingers', abs(live['zoom'] - 8 * 1.92) < 0.1 and abs((live['rot'] - rot - turn + 180) % 360 - 180) < 0.6, live)
        check(name + ' stays put on release', all(live[k] == done[k] for k in live) and done['laid'] == live['zoom'], (live, done))
        gx, gy = [int(v) for v in g1]
        await pg.evaluate("() => { selectedColor = '#00AA55'; }")
        x, y = await grid_screen(pg, gx, gy)
        await pg.mouse.click(x, y); await pg.wait_for_timeout(120)
        check(name + ': drawing lands on the pixel under the mouse', await px(pg, gx, gy) == '#00AA55')
        c = await screen_px(pg, [[x, y]])
        check(name + ': and shows there', near_rgb(c[0], [0, 170, 85], 8), c[0])
        await pg.evaluate("() => undo()")
    await pg.evaluate("() => { tZoom(8); tRot(0); }")
    await t('touchStart', pts(500, 400, 100, 0))
    for a in (1, 2, 2.5): await t('touchMove', pts(500, 400, 100, a)); await pg.wait_for_timeout(16)
    check('camera: a twist under 3 degrees stays square', await pg.evaluate("() => viewCam.rot") == 0)
    await t('touchEnd', [])

async def test_camera_zoom_steps(pg):
    for rot in (0, 37):
        await pg.evaluate("(r) => { tZoom(8); tRot(r); setCamera({ zoom: 7.3 }); tPan(70, -40); layoutAll(); }", rot)
        c = await pg.evaluate(CENTRE)
        await pg.evaluate("() => zoomIn()"); up = await pg.evaluate("() => viewCam.zoom")
        await pg.evaluate("() => setCamera({ zoom: 7.3 })"); await pg.evaluate("() => zoomOut()"); down = await pg.evaluate("() => viewCam.zoom")
        check(f'camera: from 7.3x, + goes to 8x and - to 6x ({rot} degrees)', [up, down] == [8, 6], [up, down])
        check(f'camera: +/- keep the middle of the view and the rotation ({rot} degrees)', near(await pg.evaluate(CENTRE), c, 0.15) and await pg.evaluate("() => viewCam.rot") == rot, (await pg.evaluate(CENTRE), c))
        await pg.evaluate("() => setCamera({ zoom: 7.3 })")
        x, y = 420, 330
        g0 = await pg.evaluate(AT, [x, y]); await pg.mouse.move(x, y); await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(80)
        check(f'camera: the wheel goes to the next preset about the mouse ({rot} degrees)', near(await pg.evaluate(AT, [x, y]), g0, 0.15) and await pg.evaluate("() => viewCam.zoom") == 8)
    await pg.evaluate("() => { for (let i = 0; i < 30; i++) zoomIn(); }"); hi = await pg.evaluate("() => viewCam.zoom")
    await pg.evaluate("() => { for (let i = 0; i < 40; i++) zoomOut(); }"); lo = await pg.evaluate("() => viewCam.zoom")
    check('camera: zoom stops at 64x and 0.1x', [hi, lo] == [64, 0.1], [hi, lo])

async def test_camera_min_zoom(pg):
    # V2_12_2: any canvas shrinks until its longer side is 32 screen px (small ones keep 0.1x).
    await pg.set_viewport_size({'width': 390, 'height': 780})
    for w, h in [(1024, 1024), (4096, 1000), (11000, 11000)]:
        await open_tiles(pg, w, h)
        r = await pg.evaluate("""() => {
          const long = () => Math.max(gridW, gridH) * viewCam.zoom; pnFitWindow(); const fit = [gridW * viewCam.zoom, gridH * viewCam.zoom];
          setCamera({ zoom: 1e-9 }); const pinch = long(), label = document.getElementById('zoomLabel').innerText;
          setCamera({ zoom: 1 }); let n = 0, falls = true; for (let z = viewCam.zoom; n < 40; n++) { zoomOut(); if (viewCam.zoom === z) break; falls = falls && viewCam.zoom < z; z = viewCam.zoom; }
          const step = long(), p = canvasToScreen(gridW / 3, gridH / 4), q = screenToCanvas(p[0], p[1]);
          return { fit, pinch, step, n, falls, label, back: [q[0] / gridW, q[1] / gridH] }; }""")
        check(f'camera: {w}x{h} shrinks to 32 px by pinch and by -', abs(r['pinch'] - 32) < .01 and abs(r['step'] - 32) < .01 and r['falls'] and r['n'] < 20, r)
        check(f'camera: {w}x{h} fits the screen, label is not 0%, points still map', r['fit'][0] <= 391 and r['fit'][1] <= 781 and not r['label'].startswith('0%') and near(r['back'], [1 / 3, .25], .001), r)

async def test_camera_reset_rotation(pg):
    await pg.evaluate("() => { tZoom(20); tRot(130); tPan(150, 60); }")
    c = await pg.evaluate(CENTRE)
    await pg.evaluate("() => resetCanvasRotation()")
    check('camera: reset rotation turns about the middle of the view', near(await pg.evaluate(CENTRE), c, 0.06) and await pg.evaluate("() => viewCam.rot === 0 && document.getElementById('rotationLabel').textContent === '0\u00B0'"), (await pg.evaluate(CENTRE), c))

async def test_camera_limits(pg):
    bad = await pg.evaluate("""() => { const bad = [], W = innerWidth, H = innerHeight;
      for (const zoom of [0.1, 3, 7.3, 40]) for (const rot of [0, 30, 45, 90, 135, 250]) for (const [x, y] of [[9e4, 0], [-9e4, 0], [0, 9e4], [9e4, 9e4], [-9e4, 9e4], [9e4, -9e4]]) {
        setCamera({ zoom, rot, x, y });
        let seen = false;
        for (let i = 0; i <= 200 && !seen; i++) for (let j = 0; j <= 200; j++) { const p = canvasToScreen(gridW * i / 200, gridH * j / 200); const f = camFreeRect(); if (p[0] >= f.l + 11 && p[1] >= f.t + 11 && p[0] <= f.r - 11 && p[1] <= f.b - 11) { seen = true; break; } }
        if (!seen) bad.push([zoom, rot, x, y]);
      } return bad; }""")
    check('camera: the canvas can never leave the screen, at any zoom or angle', bad == [], bad[:5])
    await pg.evaluate("() => { tZoom(10); tRot(0); setCamera({ x: NaN, zoom: Infinity }); }")
    check('camera: bad numbers are ignored', await pg.evaluate("() => viewCam.zoom === 10 && viewCam.x === 16"), await pg.evaluate("() => ({ ...viewCam })"))

async def test_camera_bars(pg):
    # V2_12_2: 14 px of canvas always poke out past every edge and bar, see-through ones too.
    for w, h in [(393, 852), (844, 390), (1000, 800)]:
        await pg.set_viewport_size({'width': w, 'height': h})
        for style in ('classic', 'paintnet', 'sketchbook', 'medibang'):
            for state in ('bars', 'tools hidden', 'full screen', 'layers', 'colors'):
                if style == 'classic' and state != 'bars' or style == 'paintnet' and state == 'full screen': continue
                await pg.evaluate("s => { setToolbarStyle(s); pnPrefs.tools = true; pnApply(); }", style)
                await pg.evaluate("s => { if (s === 'tools hidden') pnToggleTools(); else if (s === 'full screen') tbFull(true); else if (s !== 'bars') openPanel(s); }", state); await pg.wait_for_timeout(420)
                r = await pg.evaluate("""() => { const f = camFreeRect(), out = [];
                  // the canvas edge must be exactly 14 px inside the free part, and the pixels just past the bars must be the canvas's, not a bar's
                  for (const zoom of [0.1, 10, 40]) { const k = 32 * zoom, peek = 14, mx = (f.l + f.r) / 2, my = (f.t + f.b) / 2;
                    const go = (sx, sy) => { setCamera({ rot: 0, zoom }); setCamera(camAnchored({ ...viewCam }, 16, 16, sx, sy)); const a = canvasToScreen(0, 0), b = canvasToScreen(32, 32); return { l: a[0], t: a[1], r: b[0], b: b[1] }; };
                    out.push(go(-9e3, my).r - f.l - peek, go(9e3, my).l - f.r + peek, go(mx, -9e3).b - f.t - peek, go(mx, 9e3).t - f.b + peek); }
                  const bar = (x, y) => { const e = document.elementFromPoint(x, y); return !!e && !!e.closest('#pnTop,#pnOpts,#pnTools,#pnStatus,#skBar,#skPal,#mbSide,#mbBar,#floatingBar'); };
                  const hid = []; for (let i = 1; i < 10; i++) { const x = f.l + (f.r - f.l) * i / 10, y = f.t + (f.b - f.t) * i / 10; [[x, f.t + 2], [x, f.b - 2], [f.l + 2, y], [f.r - 2, y]].forEach(p => { if (bar(...p)) hid.push(p); }); }
                  return { f, worst: Math.max(...out.map(Math.abs)), hid }; }""")
                check(f'camera bars {w}x{h} {style}, {state}: 14 px stay out on every side', r['worst'] <= 1 and not r['hid'], r)
                await pg.evaluate("() => { document.body.classList.remove('sk-full'); closePanel(); }")
    await pg.set_viewport_size({'width': 393, 'height': 852})
    await pg.evaluate("() => { setToolbarStyle('medibang'); tbFull(true); setCamera({ zoom: 10, rot: 0 }); setCamera(camAnchored({ ...viewCam }, 16, 16, 200, -9e3)); tbFull(false); }")
    r = await pg.evaluate("() => [canvasToScreen(32, 32)[1], camFreeRect().t]")
    check('camera bars: leaving full screen brings the canvas out from behind the bars', abs(r[0] - r[1] - 14) <= 1, r)
    await pg.evaluate("() => { fitCamera(0); layoutAll(); }"); a = await pg.evaluate("() => ({ ...viewCam })")
    await pg.evaluate("() => { openPanel('layers'); closePanel(); pnToggleTools(); pnToggleTools(); }")
    check('camera bars: a canvas in view is not moved by bars', await pg.evaluate("() => ({ ...viewCam })") == a)

async def test_camera_saved_view(pg):
    OPEN = "(d) => new Promise(r => openProjectFromSaveData(d, {}, r))"
    await pg.evaluate("() => { setCamera({ zoom: 7.3, rot: 37, x: 20, y: 11 }); }")
    was = await pg.evaluate("() => ({ ...viewCam })")
    data = await pg.evaluate("() => JSON.parse(JSON.stringify(currentProjectSaveData('v')))")
    await pg.evaluate("() => { tRot(0); tZoom(3); }")
    await pg.evaluate(OPEN, data); await pg.wait_for_timeout(300)
    now = await pg.evaluate("() => ({ ...viewCam })")
    check('camera: a project reopens at its exact view', all(abs(was[k] - now[k]) < 1e-6 for k in was), (was, now))
    data['view'] = {'zoomIndex': 11, 'cameraScale': 1, 'panX': 60, 'panY': -30, 'rot': 37}
    await pg.evaluate(OPEN, data); await pg.wait_for_timeout(300)
    v = await pg.evaluate("() => { const v = tView(); return [v.cx - innerWidth / 2, v.cy - innerHeight / 2, v.k, v.rot]; }")
    check('camera: a view saved before V2_11_0 opens in the same place', near(v, [60, -30, 6, 37], 0.6), v)
    FIT = "() => viewCam.x === 16 && viewCam.y === 16 && viewCam.rot === 0 && viewCam.zoom === ZOOM_STEPS[computeFitToScreenZoomIndex(gridW, gridH)]"
    for name, view in (('off screen', {'zoomIndex': 11, 'cameraScale': 1, 'panX': 9000, 'panY': 0, 'rot': 0}), ('broken', {'zoom': None, 'x': 'a', 'rot': 0}), ('missing', None)):
        data['view'] = view
        await pg.evaluate(OPEN, data); await pg.wait_for_timeout(250)
        check('camera: a ' + name + ' saved view falls back to the whole canvas', await pg.evaluate(FIT), await pg.evaluate("() => ({ ...viewCam })"))

async def test_camera_overlays(pg):
    await pg.evaluate("() => { const l = activeLayer(); bulkPixelWrite(() => { for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) l.plot(x, y, (x + y) % 2 ? '#FFFFFF' : '#FF0000'); }); l.mirror = { axis: 'v', onPixel: false, vx: 9, hy: 16 }; selection = { x0: 5, y0: 6, x1: 11, y1: 9 }; layoutAll(); }")
    for zoom in (7.313, 12, 13.77):
        for live in (False, True):
            r = await pg.evaluate("""([zoom, live]) => {
              setCamera({ zoom, rot: 0, x: 15.2, y: 17.9 }); if (live) setCamera({ zoom: zoom * 1.2 }, true);
              setGridLines(true); const b = document.getElementById('gridOverlay').getBoundingClientRect(), p = canvasToScreen(0, 0), q = canvasToScreen(gridW, gridH);
              const c = document.getElementById('container').getBoundingClientRect(), g0 = canvasToScreen(0, 0), g1 = canvasToScreen(gridW, gridH);
              const edge = 0.05, m = document.querySelector('.mirror-line.v'), mb = m ? m.getBoundingClientRect() : null;
              return { box: Math.max(Math.abs(b.left - p[0]), Math.abs(b.top - p[1]), Math.abs(b.right - q[0]), Math.abs(b.bottom - q[1])),
                cont: Math.max(Math.abs((c.left + c.right) / 2 - (g0[0] + g1[0]) / 2), Math.abs((c.top + c.bottom) / 2 - (g0[1] + g1[1]) / 2)), edge,
                mirror: mb ? Math.abs((mb.left + mb.right) / 2 - canvasToScreen(9, 0)[0]) : 99 }; }""", [zoom, live])
            check(f'camera: grid, mirror line and canvas line up at {zoom}x' + (' mid-pinch' if live else ''), r['box'] <= r['edge'] and r['cont'] < 0.05 and r['mirror'] < 1.5, r)
    # the marching ants are drawn on a screen-sized canvas: find their left edge there
    for rot in (0, 90):
        r = await pg.evaluate("""(rot) => { setGridLines(false); selBoxLive = true; setCamera({ zoom: 13.77, rot }); selBoxKey = ''; selBoxDraw(0); const o = document.getElementById('selBoxOverlay'), f = o.width / innerWidth, y = 0;
          const pts = [[5, 6], [12, 6], [12, 10], [5, 10]].map(p => canvasToScreen(...p)), l = Math.min(...pts.map(p => p[0])), r = Math.max(...pts.map(p => p[0])), t = Math.min(...pts.map(p => p[1])), b = Math.max(...pts.map(p => p[1]));
          const d = o.getContext('2d').getImageData(0, Math.round((t + (b - t) * 0.25) * f), o.width, 1).data; let a = -1; for (let x = 0; x < o.width; x++) if (d[x * 4 + 3] > 100) { a = x / f; break; } return [a, l, r]; }""", rot)
        check(f'camera: the selection outline sits on the selection at 13.77x, {rot} degrees', abs(r[0] - r[1]) <= 1.6, r)
    await pg.evaluate("() => { setCamera({ rot: 0 }); selBoxLive = false; selection = null; activeLayer().mirror = null; setCamera({ zoom: 12, x: 15.03, y: 16.41, rot: 0 }); }"); await pg.wait_for_timeout(120)
    import base64
    runs = """async ([b64, y, x0, n]) => { const i = new Image(); i.src = 'data:image/png;base64,' + b64; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0);
      const f = i.width / innerWidth, d = g.getImageData(0, Math.round(y * f), i.width, 1).data, out = []; let last = null, len = 0;
      for (let x = Math.round(x0 * f); x < Math.round((x0 + n) * f); x++) { const v = d[x * 4 + 1] > 128; if (v === last) len++; else { if (last !== null) out.push(len); last = v; len = 1; } } return out.slice(1); }"""
    async def widths():
        x, y = await grid_screen(pg, 4, 16)
        return await pg.evaluate(runs, [base64.b64encode(await pg.screenshot()).decode(), y, x, 200])
    w = await widths()
    check('camera: every pixel is the same width at a whole-number zoom, wherever the view is', len(set(w)) == 1, w)
    await pg.evaluate("() => setCamera({ zoom: 7.3 })"); await pg.wait_for_timeout(120)
    w = await widths()
    check('camera: in between, widths differ by one screen pixel at most', w and max(w) - min(w) <= 1, w)
    await pg.evaluate("() => { bulkPixelWrite(() => { for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) activeLayer().plot(x, y, '#000000'); }); setGridLines(true); }"); await pg.wait_for_timeout(250)
    shot = base64.b64encode(await pg.screenshot()).decode()
    y = (await grid_screen(pg, 4, 16))[1]; x0 = await pg.evaluate("() => canvasToScreen(3, 0)[0]")
    g = await pg.evaluate("""async ([b64, y, x0, k]) => { const i = new Image(); i.src = 'data:image/png;base64,' + b64; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0);
      const d = g.getImageData(0, Math.round(y), i.width, 1).data, lit = []; for (let x = Math.round(x0) - 1; x < x0 + k * 12 - 2; x++) if (d[x * 4] > 12) lit.push([x, d[x * 4]]); return lit; }""", [shot, y, x0, 7.3])
    xs = [a for a, _ in g]
    check('camera: grid lines at 7.3x are sharp, one per pixel edge', len(xs) == 12 and len(set(v for _, v in g)) == 1 and all(abs(x - (x0 + 7.3 * n)) <= 1.01 for n, x in enumerate(xs)), g)

async def test_pinch_rebases_live(pg):
    await pg.evaluate("() => { tZoom(12); }")
    t = await touch_session(pg)
    await t('touchStart', [(300, 200), (700, 600)])
    seen = []
    for k in range(1, 8):
        await t('touchMove', [(300 + k * 25, 200 + k * 25), (700 - k * 25, 600 - k * 25)]); await pg.wait_for_timeout(16)
        seen.append(await pg.evaluate("() => [scale, tView().k / scale]"))
    check('pinch: zooming out lowers the real scale mid-gesture', seen[-1][0] < 12, seen)
    check('pinch: camera scale stays near 1 while pinching', all(0.6 <= c <= 1.6 for _, c in seen), seen)
    before = await pg.evaluate("() => tView()")
    await t('touchEnd', []); await pg.wait_for_timeout(200)
    after = await pg.evaluate("() => tView()")
    check('pinch: the zoom stays exactly where it was let go', after['k'] == before['k'] and await pg.evaluate("() => scale === viewCam.zoom && !ZOOM_STEPS.includes(scale)"), (before, after))
    check('pinch: letting go does not move the canvas', abs(after['cx'] - before['cx']) < 0.6 and abs(after['cy'] - before['cy']) < 0.6, (before, after))

TILE_OPEN = "([w, h]) => new Promise(r => { const d = currentProjectSaveData('t'); d.gridW = w; d.gridH = h; d.frames.forEach(f => f.layers.forEach(l => l.dataURL = (() => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.toDataURL(); })())); openProjectFromSaveData(d, {}, () => r()); })"
TILE_HASH = "() => { const u = activeLayer().toU32(); let h = 2166136261; for (let i = 0; i < u.length; i++) h = Math.imul(h ^ u[i], 16777619); return h >>> 0; }"
async def shown_matches_data(pg, pts):
    await pg.evaluate("() => { tZoom(4); }")
    worst = 0
    for gx, gy in pts:
        x, y = await grid_screen(pg, gx, gy)
        await pg.evaluate("([x, y]) => tPan(innerWidth / 2 - x, innerHeight / 2 - y)", [x, y])
        sp = [await grid_screen(pg, gx + dx, gy + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        a = await screen_px(pg, sp)
        await pg.evaluate("() => { stageForceDom = true; stageKick(); }"); await pg.wait_for_timeout(80)
        b = await screen_px(pg, sp)
        await pg.evaluate("() => { stageForceDom = false; stageKick(); }"); await pg.wait_for_timeout(80)
        d = max(abs(p - q) for u, v in zip(a, b) for p, q in zip(u, v))
        if d > worst: worst = d; bad = [gx, gy, a, b]
    if worst > 8: print('      shown vs data:', bad)
    return worst <= 8

async def open_tiles(pg, w, h):
    await pg.evaluate(TILE_OPEN, [w, h]); await pg.wait_for_timeout(500)

async def test_tiles_undo_across_edges(pg):
    await open_tiles(pg, 600, 520)
    r = await pg.evaluate("() => { selectedColor = '#FF0000'; const s = beginEdit(); for (let x = 250; x < 262; x++) plot(x, 255); for (let y = 250; y < 262; y++) plot(256, y); plot(599, 519); commitEdit(s); return [activeLayer().tiles.size, undoStack.length, undoStack[0].tiles.length]; }")
    check('tiles: a stroke over a tile corner touches only those tiles', r == [4, 1, 4], r)
    await pg.evaluate("() => undo()")
    check('tiles: undo empties every tile', await pg.evaluate("() => activeLayer().tiles.size") == 0)
    check('tiles: undo repaints', await shown_matches_data(pg, [(255, 255), (256, 261), (300, 300)]))
    await pg.evaluate("() => redo()")
    check('tiles: redo restores', [await px(pg, 255, 255), await px(pg, 256, 261), await px(pg, 599, 519)] == ['#FF0000'] * 3)
    check('tiles: redo repaints', await shown_matches_data(pg, [(255, 255), (256, 261), (300, 300)]))

async def test_tiles_random_undo(pg):
    await open_tiles(pg, 400, 300)
    r = await pg.evaluate("""() => {
        let seed = 7; const rnd = n => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return (seed >>> 8) % n; };
        const hash = () => { const u = activeLayer().toU32(); let h = 0; for (let i = 0; i < u.length; i++) h = Math.imul(h ^ u[i], 16777619); return h; };
        const l = activeLayer(), hs = [hash()];
        for (let n = 0; n < 40; n++) {
            const s = beginEdit(), kind = rnd(6);
            if (kind === 0) l.flipHorizontal(); else if (kind === 1) l.flipVertical(); else if (kind === 2 && n % 4 === 0) l.clear();
            bulkPixelWrite(() => { for (let i = 0; i < 300; i++) l.plot(rnd(400), rnd(300), rnd(4) ? 'rgba(' + rnd(256) + ',' + rnd(256) + ',9,0.' + (1 + rnd(9)) + ')' : null); });
            const before = undoStack.length; commitEdit(s); if (undoStack.length > before) hs.push(hash());
        }
        const n = undoStack.length;
        for (let pass = 0; pass < 2; pass++) {
            for (let i = n - 1; i >= 0; i--) { undo(); if (hash() !== hs[i]) return 'undo ' + i; }
            for (let i = 1; i <= n; i++) { redo(); if (hash() !== hs[i]) return 'redo ' + i; }
        }
        const sum = undoStack.reduce((a, e) => a + e.__historyBytes, 0);
        return sum === historyMemoryBytes ? 'ok' : 'bytes ' + sum + ' vs ' + historyMemoryBytes;
    }""")
    check('tiles: 40 random edits undo and redo exactly, twice, and the byte count stays right', r == 'ok', r)
    check('tiles: canvas matches the data afterwards', await shown_matches_data(pg, [(20, 20), (200, 150), (390, 290)]))

async def test_tiles_alpha_survives_save(pg):
    r = await pg.evaluate("""() => new Promise(res => { const l = activeLayer(); l.plot(3, 3, 'rgba(255,0,0,0.5020)'); l.plot(4, 4, '#00FF00');
        openProjectFromSaveData(JSON.parse(JSON.stringify(currentProjectSaveData('t'))), {}, () => res([activeLayer().pixelData[3][3], activeLayer().pixelData[4][4], activeLayer().pixelData[5][5]])); })""")
    check('tiles: half-transparent pixels survive save and reopen', r == ['rgba(255,0,0,0.5020)', '#00FF00', None], r)

async def test_tiles_large_canvas_and_old_saves(pg):
    r = await pg.evaluate("""() => new Promise(res => { const d = JSON.parse(JSON.stringify(currentProjectSaveData('t'))); d.gridW = 1300; d.gridH = 1100;
        const c = document.createElement('canvas'); c.width = 1300; c.height = 1100; const x = c.getContext('2d'); x.fillStyle = '#123456'; x.fillRect(1200, 1000, 50, 50);
        d.frames[0].layers = [{ ...d.frames[0].layers[0], type: 'image', blendMode: 'multiply', dataURL: c.toDataURL() }];
        openProjectFromSaveData(d, {}, () => { addPixelLayer(); res([layers.map(l => l.type), layers[0].pixelData[1210][1010], layers[0].blendMode, layers[0].tiles.size, currentProjectSaveData('t').frames[0].layers[0].type]); }); })""")
    check('tiles: an old photo-layer save opens as a normal layer', r[0] == ['pixel', 'pixel'] and r[1] == '#123456' and r[2] == 'multiply' and r[4] == 'pixel', r)
    check('tiles: only painted tiles take memory', r[3] <= 2, r)

async def test_tiles_masked_layer_saves_unmasked(pg):
    r = await pg.evaluate("""() => new Promise(res => { const l = activeLayer(); l.plot(3, 3, '#FF0000'); addHookedLayer('mask');
        const m = activeLayer(); const s = beginEdit(); m.plot(3, 3, '#000000'); commitEdit(s); refreshHookedComposites();
        const shown = compositeMaskOrClip(l, m).getContext('2d').getImageData(3, 3, 1, 1).data[3];
        openProjectFromSaveData(JSON.parse(JSON.stringify(currentProjectSaveData('t'))), {}, () => res([m.type, shown, layers[0].pixelData[3][3]])); })""")
    check('tiles: saving a masked layer keeps the hidden pixels', r == ['mask', 0, '#FF0000'], r)

async def test_tiles_wand(pg):
    r = await pg.evaluate("""() => { const l = activeLayer(); for (let x = 2; x < 8; x++) l.plot(x, 2, '#FF0000'); l.plot(5, 2, 'rgba(255,0,0,0.5020)'); l.plot(20, 20, '#FF0000'); l.plot(8, 2, '#F00000');
        const run = (f, t, g) => { wandFuzzy = f; wandTolerance = t; wandGlobal = g; pixelSelectionMode = 'replace'; performWandSelection(2, 2); return wandSelectionCount; };
        return [run(false, 0, false), run(false, 0, true), run(true, 10, true), run(true, 60, false)]; }""")
    check('tiles: wand exact/global/tolerance, with part-transparent pixels', r == [3, 6, 7, 7], r)

async def test_tiles_resize_undo(pg):
    await open_tiles(pg, 300, 300)
    await pg.evaluate("() => { selectedColor = '#0000FF'; const s = beginEdit(); plot(0, 0); plot(299, 299); plot(150, 150); commitEdit(s); }")
    h = await pg.evaluate(TILE_HASH)
    await pg.evaluate("() => applyCanvasResizeOffset(700, 500, 130, -100)")
    check('tiles: resize moves pixels across tiles and crops', [await px(pg, 280, 50), await px(pg, 429, 199), await pg.evaluate("() => { let n = 0; activeLayer().eachCell(() => n++); return n; }")] == ['#0000FF', '#0000FF', 2])
    await pg.evaluate("() => undo()")
    check('tiles: resize undo is exact', await pg.evaluate(TILE_HASH) == h)
    await pg.evaluate("() => undo()")
    check('tiles: the stroke before the resize still undoes', await pg.evaluate("() => activeLayer().tiles.size") == 0)

async def test_boot_and_canvas(pg):
    check('boot: 32x32 pixel canvas created', await pg.evaluate("() => gridW === 32 && gridH === 32 && activeLayer().type === 'pixel'"))

SCREEN_PX = """async (pts) => {
    const img = new Image(); img.src = 'data:image/png;base64,' + window.__shot;
    await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    return pts.map(([x, y]) => Array.from(g.getImageData(Math.round(x), Math.round(y), 1, 1).data.slice(0, 3)));
}"""

async def screen_px(pg, pts):
    import base64
    await pg.wait_for_timeout(150)
    b = await pg.screenshot()
    await pg.evaluate("s => { window.__shot = s; }", base64.b64encode(b).decode())
    return await pg.evaluate(SCREEN_PX, pts)

async def grid_screen(pg, gx, gy):
    return await pg.evaluate("""([gx, gy]) => {
        const r = container.getBoundingClientRect(), k = tView().k, a = tView().rot * Math.PI / 180;
        const dx = (gx + 0.5 - gridW / 2) * k, dy = (gy + 0.5 - gridH / 2) * k;
        return [r.left + r.width / 2 + dx * Math.cos(a) - dy * Math.sin(a), r.top + r.height / 2 + dx * Math.sin(a) + dy * Math.cos(a)];
    }""", [gx, gy])

def near_rgb(a, b, tol=6):
    return all(abs(x - y) <= tol for x, y in zip(a, b))

async def checker_rgbs(pg):
    return await pg.evaluate("""() => { const cs = getComputedStyle(container); return ['--checker-a', '--checker-b'].map(v => { const p = parseStoredColor(cs.getPropertyValue(v).trim()); return [p.r, p.g, p.b]; }); }""")

async def test_stage_draws_layers(pg):
    await pg.evaluate("() => { selectedColor = '#ff0000'; plot(3, 3); selectedColor = '#00ff00'; plot(7, 2); selectedColor = 'rgba(0,0,255,0.5)'; plot(12, 12); }")
    info = await pg.evaluate("() => ({ name: stage && stage.name, on: stage && stage.on, hidden: getComputedStyle(activeLayer().el).visibility })")
    check('stage: WebGL renderer is on for plain pixel layers', info['on'] and info['name'].startswith('WebGL'), info)
    check('stage: the old layer canvas is hidden', info['hidden'] == 'hidden', info)
    pts = [await grid_screen(pg, 3, 3), await grid_screen(pg, 7, 2), await grid_screen(pg, 20, 20), await grid_screen(pg, 12, 12)]
    c = await screen_px(pg, pts)
    ca, cb = await checker_rgbs(pg)
    check('stage: red pixel drawn', near_rgb(c[0], [255, 0, 0]), c[0])
    check('stage: green pixel drawn', near_rgb(c[1], [0, 255, 0]), c[1])
    check('stage: empty pixel shows the checker', near_rgb(c[2], ca) or near_rgb(c[2], cb), [c[2], ca, cb])
    check('stage: half-transparent blue blends over the checker', c[3][2] > 120 and c[3][0] < 110 and c[3][0] > 20, c[3])
    origin = (await screen_px(pg, [await grid_screen(pg, 0, 0)]))[0]
    check('stage: checker starts with colour A at the top-left, like the CSS checker', near_rgb(origin, ca), [origin, ca])

async def test_stage_follows_camera(pg):
    await pg.evaluate("() => { selectedColor = '#ff0000'; plot(24, 6); }")
    await pg.evaluate("() => { if (tCam()) { setCamera({ rot: 37 }); setCamera({ zoom: viewCam.zoom * 1.4 }, true); tPan(60, -30); } else { cameraRotation = 37; cameraScale = 1.4; cameraPanX = 60; cameraPanY = -30; applyCameraTransform(); } }")
    c = await screen_px(pg, [await grid_screen(pg, 24, 6)])
    check('stage: pixel follows pan, pinch scale and rotation', near_rgb(c[0], [255, 0, 0], 10), c[0])
    await pg.evaluate("() => tPan(-30, -20)")
    c = await screen_px(pg, [await grid_screen(pg, 24, 6)])
    check('stage: pixel follows a second pan', near_rgb(c[0], [255, 0, 0], 10), c[0])

STAGE_SCENE = """() => {
  const l1 = activeLayer();
  bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=0;x<32;x++) l1.setU32(x, y, packRGBA(x*8, 255-y*8, (x*y)&255, y < 4 ? 120 : 255)); });
  l1.redrawFromData();
  addPixelLayer();
  const l2 = activeLayer();
  bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=4;x<28;x++) l2.setU32(x, y, packRGBA(255-x*8, (x*5+y*3)&255, y*8, x > 24 ? 90 : 255)); });
  l2.redrawFromData();
  l2.opacity = 0.85; l2.applyVisualState();
  window.__l1 = l1; window.__l2 = l2;
}"""
STAGE_GRID = [(x, y) for y in range(2, 32, 4) for x in range(2, 32, 4)]

async def stage_vs_dom(pg):
    pts = [await grid_screen(pg, x, y) for x, y in STAGE_GRID]
    a = await screen_px(pg, pts)
    on = await pg.evaluate("() => stage.on")
    await pg.evaluate("() => { stageForceDom = true; stageKick(); }")
    await pg.wait_for_timeout(100)
    b = await screen_px(pg, pts)
    await pg.evaluate("() => { stageForceDom = false; stageKick(); }")
    await pg.wait_for_timeout(100)
    return on, max(abs(p - q) for u, v in zip(a, b) for p, q in zip(u, v))

async def test_stage_blend_modes(pg):
    await pg.evaluate(STAGE_SCENE)
    worst = {}
    for m in ['source-over', 'multiply', 'screen', 'overlay', 'darken', 'lighten', 'color-dodge', 'color-burn', 'hard-light', 'soft-light', 'difference', 'exclusion', 'hue', 'saturation', 'color', 'luminosity']:
        await pg.evaluate(f"() => {{ __l2.blendMode = '{m}'; __l2.applyVisualState(); }}")
        on, d = await stage_vs_dom(pg)
        worst[m] = d if on else 'off'
    check('stage: all 16 layer blend modes draw on the stage and match the DOM layers', all(v != 'off' and v <= 12 for v in worst.values()), worst)

async def test_stage_groups_masks_clips(pg):
    await pg.evaluate(STAGE_SCENE)
    await pg.evaluate("""() => { setActiveLayer(layers.indexOf(__l1)); addMaskLayer(); const mk = activeLayer();
        bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=0;x<16;x++) mk.setU32(x, y, packRGBA(y*8, y*8, y*8, x < 8 ? 255 : 128)); }); mk.redrawFromData();
        mk.opacity = 0.9; mk.applyVisualState(); refreshHookedComposites(); window.__mk = mk; }""")
    on, d = await stage_vs_dom(pg)
    check('stage: a mask draws on the stage and matches', on and d <= 12, [on, d])
    await pg.evaluate("""() => { const mk = __mk; layers.splice(layers.indexOf(mk), 1); mk.el.remove(); setActiveLayer(layers.indexOf(__l1)); addClipLayer(); const c = activeLayer();
        bulkPixelWrite(() => { for (let y=8;y<24;y++) for (let x=0;x<32;x++) c.setU32(x, y, packRGBA(255, 0, 200, x < 16 ? 255 : 100)); }); c.redrawFromData();
        c.opacity = 0.7; c.applyVisualState(); refreshHookedComposites(); }""")
    on, d = await stage_vs_dom(pg)
    check('stage: a clip layer draws on the stage and matches', on and d <= 12, [on, d])
    await pg.evaluate("""() => { setActiveLayer(layers.indexOf(__l2)); createGroupFromSelected(); const g = frames[activeFrameIndex].layerTree.find(n => n.kind === 'group'); g.blendMode = 'multiply'; applyGroupBlendMode(g); window.__g = g; }""")
    on, d = await stage_vs_dom(pg)
    check('stage: a group blend mode draws on the stage and matches', on and d <= 12, [on, d])
    await pg.evaluate("() => { __g.blendMode = 'screen'; applyGroupBlendMode(__g); __g.opacity = 0.6; applyGroupVisualState(__g); }")
    on, d = await stage_vs_dom(pg)
    check('stage: group opacity draws on the stage and matches', on and d <= 12, [on, d])
    await pg.evaluate("() => { __g.visible = false; applyGroupVisualState(__g); }")
    on, d = await stage_vs_dom(pg)
    check('stage: a hidden group is hidden on the stage too', on and d <= 12, [on, d])

async def test_stage_vector_and_reference(pg):
    await pg.evaluate(STAGE_SCENE)
    await pg.evaluate("""() => { addVectorLayer(); const v = activeLayer();
        v.splines.push({closed:false, filled:false, color:'#0000ff', width:2, points:[{x:2,y:2},{x:28,y:20},{x:10,y:30}]});
        v.splines.push({closed:true, filled:true, color:'rgba(255,200,0,0.6)', width:1, points:[{x:20,y:2},{x:30,y:6},{x:24,y:12}]});
        v.render(); v.opacity = 0.8; v.blendMode = 'difference'; v.applyVisualState(); }""")
    on, d = await stage_vs_dom(pg)
    check('stage: a vector layer draws on the stage and matches', on and d <= 12, [on, d])
    await pg.evaluate("""async () => { const c = document.createElement('canvas'); c.width = 40; c.height = 30; const g = c.getContext('2d');
        const gr = g.createLinearGradient(0, 0, 40, 30); gr.addColorStop(0, '#f00'); gr.addColorStop(1, 'rgba(0,0,255,0.5)'); g.fillStyle = gr; g.fillRect(0, 0, 40, 30); g.fillStyle = '#0f0'; g.fillRect(5, 5, 6, 6);
        const img = new Image(); img.src = c.toDataURL(); await img.decode(); const l = new ReferenceLayer('ref', img); addLayer(l); reindexDom();
        l.gx = 3; l.gy = 4; l.gw = 20; l.gh = 15; l.layoutCSS(); window.__r = l; }""")
    on, d = await stage_vs_dom(pg)
    check('stage: a reference layer draws on the stage and matches', on and d <= 12, [on, d])
    await pg.evaluate("() => { __r.gw = 40; __r.gh = 30; __r.gx = -4; __r.gy = 0; __r.flipH = true; __r.layoutCSS(); }")
    on, d = await stage_vs_dom(pg)
    check('stage: moving and flipping a reference redraws the stage', on and d <= 12, [on, d])

async def test_stage_falls_back_to_dom(pg):
    await pg.evaluate("() => { selectedColor = '#ff0000'; plot(6, 6); }")
    await pg.wait_for_timeout(100)
    check('stage: the old full-size pixel layer canvases are freed while the stage draws', await pg.evaluate("() => stage.on && layers.every(l => !isPixelLike(l) || (l.el.width === 1 && l.el.height === 1))"))
    await pg.evaluate("() => { addVectorLayer(); const v = activeLayer(); v.splines.push({closed:false, filled:false, color:'#0000ff', width:2, points:[{x:2,y:2},{x:28,y:20}]}); v.render(); addMaskLayer(); const m = activeLayer(); const s = beginEdit(); for (let x = 0; x < 16; x++) for (let y = 0; y < 32; y++) m.plot(x, y, '#000000'); commitEdit(s); }")
    await pg.wait_for_timeout(150)
    st = await pg.evaluate("() => ({ on: stage.on, why: stage.why, w: layers.find(l => l.type === 'vector').el.width })")
    check('stage: a vector layer with a mask draws on the stage from its tiles (no DOM fallback)', st['on'] and st['w'] == 1, st)
    on, d = await stage_vs_dom(pg)
    check('stage: the masked vector layer matches the DOM layers', on and d <= 12, [on, d])
    await pg.evaluate("() => { stageForceDom = true; stageKick(); }")
    await pg.wait_for_timeout(150)
    r = await pg.evaluate("() => { const l = layers[0], v = layers.find(l => l.type === 'vector'); return [stage.on, l.el.width, l.el.height, Array.from(l.el.getContext('2d').getImageData(6, 6, 1, 1).data), v.el.width]; }")
    check('stage: falling back restores the old canvases with their pixels', r[0] is False and r[1:3] == [32, 32] and r[3] == [255, 0, 0, 255] and r[4] == 32, r)
    await pg.evaluate("() => { stageForceDom = false; stageKick(); }")
    await pg.wait_for_timeout(150)
    check('stage: back on after the fallback', await pg.evaluate("() => stage.on"))

async def test_stage_undo_and_zoom_out(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor = '#112233'; }")
    await tap(pg, 9, 9)
    await pg.mouse.move(2, 400)
    await pg.evaluate("() => { pixelCursor.style.display = 'none'; }")
    p = await grid_screen(pg, 9, 9)
    c = await screen_px(pg, [p])
    check('stage: pencil stroke shows on screen', near_rgb(c[0], [0x11, 0x22, 0x33]), c[0])
    await pg.evaluate("() => undo()")
    c = await screen_px(pg, [p])
    ca, cb = await checker_rgbs(pg)
    check('stage: undo clears it on screen', near_rgb(c[0], ca) or near_rgb(c[0], cb), c[0])
    await pg.evaluate("""() => { const l = activeLayer(); l.resizeAnchored(2000, 2000, 0, 0); gridW = 2000; gridH = 2000;
        bulkPixelWrite(() => { for (let y = 0; y < 2000; y++) for (let x = 0; x < 2000; x++) l.setU32(x, y, 0xff0000ff); }); l.redrawFromData();
        tZoom(0.25); }""")
    await pg.wait_for_timeout(300)
    info = await pg.evaluate("() => ({ on: stage.on, level: stage.level, blanks: stage.blanks })")
    check('stage: zoomed out on a big canvas uses a smaller copy (mip level)', info['on'] and info['level'] >= 1, info)
    c = await screen_px(pg, [await grid_screen(pg, 1000, 1000), await grid_screen(pg, 1900, 1900)])
    check('stage: zoomed-out copy shows the content', all(near_rgb(x, [255, 0, 0], 10) for x in c), c)

async def test_big_paths_match(pg):
    await pg.evaluate(STAGE_SCENE)
    await pg.evaluate("""() => { __l2.blendMode = 'overlay'; __l2.applyVisualState(); setActiveLayer(layers.indexOf(__l1)); addClipLayer(); const c = activeLayer();
        bulkPixelWrite(() => { for (let y = 8; y < 24; y++) for (let x = 0; x < 32; x++) c.setU32(x, y, packRGBA(255, 0, 200, x < 16 ? 255 : 100)); }); c.redrawFromData(); c.opacity = 0.7;
        setActiveLayer(layers.indexOf(__l2)); createGroupFromSelected(); const g = frames[activeFrameIndex].layerTree.find(n => n.kind === 'group'); g.blendMode = 'multiply'; g.opacity = 0.8; applyGroupBlendMode(g);
        setBackgroundColor('#336699'); }""")
    r = await pg.evaluate("""async () => {
        const ref = flattenLayersToCanvas(frames[activeFrameIndex].layerTree, backgroundColor).getContext('2d').getImageData(0, 0, gridW, gridH).data;
        const blob = await exportTreePngBlob(frames[activeFrameIndex].layerTree, gridW, gridH, backgroundColor, false);
        const img = new Image(); img.src = URL.createObjectURL(blob); await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d').drawImage(img, 0, 0);
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let worst = 0; for (let i = 0; i < d.length; i++) worst = Math.max(worst, Math.abs(d[i] - ref[i]));
        return [img.width, img.height, worst]; }""")
    check('big paths: the strip PNG export matches the normal export (blend modes, clip, group, background)', r[:2] == [32, 32] and r[2] <= 1, r)
    r = await pg.evaluate("""async () => {
        const blob = await exportTreePngBlob(frames[activeFrameIndex].layerTree, gridW, gridH, null, false);
        const saved = window.CompressionStream; window.CompressionStream = undefined;
        let blob2; try { blob2 = await exportTreePngBlob(frames[activeFrameIndex].layerTree, gridW, gridH, null, false); } finally { window.CompressionStream = saved; }
        const read = async b => { const img = new Image(); img.src = URL.createObjectURL(b); await img.decode(); const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d').drawImage(img, 0, 0); return c.getContext('2d').getImageData(0, 0, c.width, c.height).data; };
        const a = await read(blob), b = await read(blob2); let same = a.length === b.length; for (let i = 0; same && i < a.length; i++) same = a[i] === b[i];
        return [same, blob2.size > blob.size]; }""")
    check('big paths: PNG export also works without CompressionStream (older iOS)', r == [True, True], r)
    r = await pg.evaluate("""() => new Promise(res => { const hash = l => { const u = l.toU32(); let h = 2166136261; for (let i = 0; i < u.length; i++) h = Math.imul(h ^ u[i], 16777619); return h >>> 0; };
        const plain = JSON.parse(JSON.stringify(currentProjectSaveData('t'))); bigPathMinArea = 0;
        const d = JSON.parse(JSON.stringify(currentProjectSaveData('t'))); bigPathMinArea = CANVAS_AREA_LIMIT;
        const tiled = d.frames[0].layers.filter(l => l.type !== 'vector').every(l => Array.isArray(l.tiles) && !l.dataURL);
        openProjectFromSaveData(plain, {}, () => { const before = layers.filter(isPixelLike).map(hash);
            openProjectFromSaveData(d, {}, () => res([tiled, saveDataLooksValid(d), JSON.stringify(layers.filter(isPixelLike).map(hash)) === JSON.stringify(before), layers.map(l => l.type).join(','), layers.some(l => l.type === 'clip' && l.hookedTo === layers[layers.indexOf(l) - 1].id)])); }); })""")
    check('big paths: tiled save stores only tiles and reopens the same pixels as a normal save, clip still hooked', r[0] and r[1] and r[2] and r[4], r)
    r = await pg.evaluate("""() => new Promise(res => { const d = currentProjectSaveData('t'); d.gridW = 1000; d.gridH = 700; d.frames.forEach(f => f.layers.forEach(l => { const c = document.createElement('canvas'); c.width = 1000; c.height = 700; const g = c.getContext('2d'); g.fillStyle = '#ff0000'; g.fillRect(0, 0, 500, 700); l.dataURL = c.toDataURL(); }));
        openProjectFromSaveData(d, {}, () => { const url = generateThumbnailDataURL(frames, gridW, gridH, null); const img = new Image(); img.onload = () => { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const g = c.getContext('2d'); g.drawImage(img, 0, 0);
            res([img.width, Array.from(g.getImageData(100, 200, 1, 1).data), Array.from(g.getImageData(300, 200, 1, 1).data)]); }; img.src = url; }); })""")
    check('big paths: gallery thumbnail of a canvas bigger than the thumbnail is drawn from the tiles', r[0] == 400 and r[1][0] > 200 and r[1][3] == 255 and r[2][3] < 255, r)
    r = await pg.evaluate("""async () => { addFrame && addFrame(); selectedColor = '#00ff88'; plot(3, 4);
        const sheet = document.createElement('canvas'); sheet.width = gridW * frames.length; sheet.height = gridH; const g = sheet.getContext('2d');
        frames.forEach((f, i) => g.drawImage(flattenLayersToCanvas(f.layerTree, backgroundColor), i * gridW, 0)); const ref = g.getImageData(0, 0, sheet.width, sheet.height).data;
        const img = new Image(); img.src = URL.createObjectURL(await spritesheetPngBlob()); await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d').drawImage(img, 0, 0);
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let worst = 0; for (let i = 0; i < d.length; i++) worst = Math.max(worst, Math.abs(d[i] - ref[i]));
        return [frames.length, img.width, img.height, worst, gridW * frames.length, gridH]; }""")
    check('big paths: the strip spritesheet export matches the canvas one', r[0] >= 2 and r[1:3] == r[4:6] and r[3] <= 1, r)

async def test_big_canvas_4096(pg):
    check('big: the size limit is 11000', await pg.evaluate("() => MAX_CANVAS_SIDE === 11000 && document.getElementById('resize-new-w').max === '11000'"))
    await pg.evaluate(TILE_OPEN, [4096, 4096]); await pg.wait_for_timeout(500)
    check('big: a 4096x4096 canvas opens on the stage', await pg.evaluate("() => gridW === 4096 && gridH === 4096 && stage.on"))
    r = await pg.evaluate("""() => { const l = activeLayer(), s = beginEdit(); bulkPixelWrite(() => { for (let y = 0; y < 2048; y++) for (let x = 0; x < 2048; x++) l.setU32(x, y, 0xff3366ff); }); commitEdit(s);
        const s2 = beginEdit(); selectedColor = '#00ff00'; const m = computeBucketMask(buildBucketSample(l), 4000, 4000, 0); applyBucketMask(m); commitEdit(s2);
        return [l.tiles.size, l.pixelData[4095][4095], l.pixelData[10][10]]; }""")
    check('big: painting and a whole-canvas bucket fill work', r == [256, '#00FF00', '#FF6633'], r)
    r = await pg.evaluate("() => { undo(); return [activeLayer().tiles.size, activeLayer().pixelData[4095][4095]]; }")
    check('big: undo of the big fill', r == [64, None], r)
    r = await pg.evaluate("() => { flipActiveLayerH(); return [activeLayer().pixelData[4095][10], activeLayer().pixelData[10][10]]; }")
    check('big: flip', r == ['#FF6633', None], r)
    r = await pg.evaluate("""() => new Promise(res => { const d = JSON.parse(JSON.stringify(currentProjectSaveData('t')));
        openProjectFromSaveData(d, {}, () => res([gridW, activeLayer().tiles.size, activeLayer().pixelData[4095][10], activeLayer().pixelData[2047][2047]])); })""")
    check('big: save and reopen keeps the pixels', r == [4096, 64, '#FF6633', None], r)
    r = await pg.evaluate("() => { const c = flattenLayersToCanvas(frames[activeFrameIndex].layerTree, null); const d = c.getContext('2d').getImageData(4095, 10, 1, 1).data; return [c.width, c.height, d[0], d[3]]; }")
    check('big: export is full size', r == [4096, 4096, 255, 255], r)
    check('big: gallery thumbnail renders', await pg.evaluate("() => generateThumbnailDataURL(frames, gridW, gridH, null).length > 1000"))
    await pg.evaluate("() => { tZoom(ZOOM_STEPS[0]); }")
    await pg.wait_for_timeout(300)
    info = await pg.evaluate("() => ({ on: stage.on, level: stage.level })")
    c = await screen_px(pg, [await grid_screen(pg, 3900, 100)])
    check('big: zoomed all the way out the stage shows the content', info['on'] and info['level'] >= 3 and c[0][0] > 200 and c[0][1] < 150, [info, c])

async def test_big_canvas_11000(pg):
    await pg.evaluate(TILE_OPEN, [11000, 11000]); await pg.wait_for_timeout(600)
    r = await pg.evaluate("""() => { const l = activeLayer(), s = beginEdit(); bulkPixelWrite(() => { for (let y = 10000; y < 10400; y++) for (let x = 10000; x < 10400; x++) l.setU32(x, y, 0xff3366ff);
        for (let x = 600; x <= 640; x++) { l.setU32(x, 600, 0xff000000); l.setU32(x, 640, 0xff000000); } for (let y = 600; y <= 640; y++) { l.setU32(600, y, 0xff000000); l.setU32(640, y, 0xff000000); } }); commitEdit(s);
        return [gridW, gridH, stage.on, l.tiles.size, l.el.width]; }""")
    check('big 11000: an 11000x11000 canvas opens on the stage with only painted tiles', r[:3] == [11000, 11000, True] and r[3] <= 8 and r[4] == 1, r)
    r = await pg.evaluate("""() => { const l = activeLayer(), s = beginEdit(); selectedColor = '#00ff00'; const m = computeBucketMask(buildBucketSample(l), 620, 620); applyBucketMask(m); commitEdit(s);
        return [m.count, m.w, m.h, l.pixelData[620][620], l.pixelData[700][700]]; }""")
    check('big 11000: a small fill stays in a 1024 window', r == [39 * 39, 1024, 1024, '#00FF00', None], r)
    r = await pg.evaluate("""() => { wandGlobal = false; wandFuzzy = false; pixelSelectionMode = 'replace'; performWandSelection(10100, 10100); return [wandSelectionCount, JSON.stringify(selection)]; }""")
    check('big 11000: wand selects the painted block', r == [160000, '{"x0":10000,"y0":10000,"x1":10399,"y1":10399}'], r)
    r = await pg.evaluate("""() => { xfPrefs = { moveStep: 1, sizeStep: 1, rotStep: 15, interp: 'nearest', lock: true }; xfOpen(); const live = xfLiveComposite({ x: 9900, y: 9900, w: 700, h: 700, k: 1 }); XF.st.cx -= 300; xfDone();
        const l = activeLayer(); return [live.width, l.pixelData[9750][10100], l.pixelData[10300][10300], wandSelectionCount, JSON.stringify(selection)]; }""")
    check('big 11000: transform screen moves the selection from tiles (region preview, no whole-picture buffers)', r == [700, '#FF6633', None, 160000, '{"x0":9700,"y0":10000,"x1":10099,"y1":10399}'], r)
    r = await pg.evaluate("""() => { undo(); setSelectionRaw(null, 0, null); addVectorLayer(); const v = activeLayer(); v.splines.push({ closed: false, filled: false, color: '#0000ff', width: 3, points: [{ x: 10500, y: 10500 }, { x: 10900, y: 10800 }] }); v.render();
        return [v.tiles.size, v.el.width, [...v.tiles.keys()].every(k => tileKeyX(k) >= 40 && tileKeyY(k) >= 40), activeLayer().pixelData ? 1 : 0]; }""")
    check('big 11000: a vector layer keeps only the tiles its splines touch', r[0] >= 1 and r[0] <= 6 and r[1] == 1 and r[2], r)
    r = await pg.evaluate("""() => { enterResizeScreen('canvas'); RS.rect = { x: 0, y: 0, w: 10200, h: 11000 }; const n = rsCroppedPixelCount(); const art = RS.art.width; exitResizeScreen(); return [n, art]; }""")
    check('big 11000: the resize screen counts cropped pixels from tiles, preview capped at 4096', r[0] > 0 and r[1] <= 4096, r)

async def test_stage_idle(pg):
    await pg.evaluate("() => { selectedColor = '#ff0000'; plot(1, 1); }")
    await pg.wait_for_timeout(400)
    a = await pg.evaluate("() => stage.renders")
    await pg.wait_for_timeout(1000)
    b = await pg.evaluate("() => stage.renders")
    check('stage: nothing is drawn while idle', a == b, [a, b])
    await pg.evaluate("() => { selectedColor = '#00ff00'; plot(2, 2); }")
    await pg.wait_for_timeout(100)
    check('stage: a change draws again', await pg.evaluate("() => stage.renders") > b)

async def test_stage_renderers(pg):
    out = {}
    for mode in ['webgl1', 'canvas2d']:
        await pg.goto(BASE_URL + APP_FILE + '?renderer=' + mode)
        await pg.wait_for_timeout(1200)
        await pg.get_by_text('NEW CANVAS').click(); await pg.wait_for_timeout(600)
        await pg.get_by_role('button', name='Create Canvas', exact=True).click(); await pg.wait_for_timeout(400)
        await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(800)
        await pg.evaluate("() => { selectedColor = '#ff0000'; plot(5, 5); }")
        c = await screen_px(pg, [await grid_screen(pg, 5, 5)])
        out[mode] = await pg.evaluate("() => stage.name + ' ' + stage.on")
        check('stage: ' + mode + ' renderer draws the pixel', near_rgb(c[0], [255, 0, 0]), [out[mode], c[0]])
    check('stage: ?renderer= picks WebGL1 and Canvas2D', out['webgl1'] == 'WebGL1 true' and out['canvas2d'] == 'Canvas2D true', out)

HIST_JS = """() => {
    window.hxHash = a => { let h = 7; for (let i = 0; i < a.length; i++) if (a[i]) h = (h * 31 + a[i] % 65521 + i) % 1000000007; return h; };
    window.hxSig = () => JSON.stringify([gridW, gridH, (function walk(ns) { return ns.map(n => n.kind === 'group' ? [n.name, n.opacity, walk(n.children)]
        : [n.layer.id, n.layer.name, n.layer.type, n.layer.opacity, n.layer.visible, n.layer.hookedTo ?? null, isTileLayer(n.layer) ? hxHash(n.layer.toU32()) : n.layer.splines ? n.layer.splines.map(s => [s.color, s.points]) : 0]); })(frames[activeFrameIndex].layerTree)]);
    window.hxPick = l => setActiveLayer(layers.indexOf(l));
    window.hxDot = (x, y, c) => { const p = beginEdit(); activeLayer().setU32(x, y, c >>> 0); commitEdit(p); };
    window.hxShape = (l, n) => { const sp = { closed: false, filled: false, color: '#ff0000', width: 1, points: [{ x: n, y: 1 }, { x: 5, y: n }], stops: null }; l.splines.push(sp);
        pushUndo({ type: 'addSpline', frameIndex: activeFrameIndex, layerId: l.id, spline: sp, index: l.splines.length - 1 }); return sp; };
    resetHistory();
}"""

async def test_history_tree_then_pixels(pg):
    await pg.evaluate(HIST_JS)
    r = await pg.evaluate("""() => { const l = layers[0], s = [hxSig()];
        addEmptyGroup(); s.push(hxSig()); hxPick(l); hxDot(3, 3, 0xff0000ff); s.push(hxSig()); addEmptyGroup(); s.push(hxSig());
        undo(); undo(); undo(); const a = hxSig() === s[0]; redo(); redo(); redo(); const b = hxSig() === s[3]; undo();
        return [a, b, hxSig() === s[2], layers[0] === l]; }""")
    check('history: pixels survive undo all, redo all, undo one', r == [True] * 4, r)

async def test_history_splines_keep_identity(pg):
    await pg.evaluate(HIST_JS)
    r = await pg.evaluate("""() => { addVectorLayer(); const l = layers.find(x => x.type === 'vector'), s = [hxSig()]; const mark = () => s.push(hxSig());
        const sp = hxShape(l, 2); mark();
        const before = sp.points.map(p => ({ ...p })); sp.points[0].x = 9; pushUndo({ type: 'editSplinePoints', frameIndex: activeFrameIndex, layerId: l.id, spline: sp, before, after: sp.points.map(p => ({ ...p })) }); mark();
        addEmptyGroup(); mark(); applyCanvasResize(40, 40); mark();
        const out = []; for (let round = 0; round < 2; round++) { for (let i = 3; i >= 0; i--) { undo(); out.push(hxSig() === s[i]); } for (let i = 1; i <= 4; i++) { redo(); out.push(hxSig() === s[i]); } }
        return out; }""")
    check('history: shapes undo and redo across layer operations and a resize', all(r) and len(r) == 16, r)

async def test_history_random_walk(pg):
    await pg.evaluate(HIST_JS)
    r = await pg.evaluate("""() => { let seed = 12345; const rnd = n => (seed = (seed * 1103515245 + 12345) % 2147483648) % n;
        addVectorLayer(); addPixelLayer(); resetHistory();
        const tl = () => layers.filter(l => isTileLayer(l)), s = [hxSig()], kinds = {};
        const ops = { dot: () => { const t = tl(); if (!t.length) return addPixelLayer(); hxPick(t[rnd(t.length)]); hxDot(rnd(gridW), rnd(gridH), 0xff000000 + rnd(16777215)); },
            group: () => addEmptyGroup(), layer: () => addPixelLayer(), shape: () => { const v = layers.find(l => l.type === 'vector'); if (v) hxShape(v, rnd(30)); else addVectorLayer(); },
            size: () => applyCanvasResizeOffset(300 + rnd(30), 290 + rnd(30), rnd(9) - 4, rnd(9) - 4),
            dup: () => { const t = tl(); if (!t.length) return addPixelLayer(); hxPick(t[rnd(t.length)]); duplicateActiveLayer(); },
            del: () => { const f = frames[activeFrameIndex], all = f.layerTree.filter(n => n.kind === 'layer'); if (all.length < 3) return addPixelLayer(); clearLayerTreeSelection(); selectTreeNode(all[rnd(all.length)], true); performDeleteSelectedItems(); } };
        const names = Object.keys(ops); const bad = [];
        for (let step = 0; step < 260; step++) {
            const c = rnd(10), at = undoStack.length;
            if (c < 5) { const k = names[rnd(names.length)]; ops[k](); if (undoStack.length > at) { kinds[k] = 1; s.length = at + 1; s.push(hxSig()); } else if (hxSig() !== s[at]) bad.push([step, k, 'changed without a step']); }
            else for (let i = rnd(6); i >= 0; i--) { if (c < 8) undo(); else redo(); if (hxSig() !== s[undoStack.length]) { bad.push([step, c < 8 ? 'undo' : 'redo', undoStack.length]); break; } }
            if (bad.length) break;
        }
        return [bad, Object.keys(kinds).length, undoStack.length]; }""")
    check('history: 260 random edits, undos and redos always give the exact earlier picture', r[0] == [] and r[1] == 7, r)

async def test_history_memory_is_real(pg):
    await pg.evaluate(HIST_JS)
    r = await pg.evaluate("""() => { const MB = 1048576, m = () => Math.round(historyMemoryBytes / MB * 10) / 10, out = {};
        applyCanvasResize(2048, 2048); const l = layers.find(x => x.type === 'pixel'); for (let y = 0; y < 2048; y += 256) for (let x = 0; x < 2048; x += 256) l.setU32(x, y, 0xff0000ff);
        resetHistory(); for (let i = 0; i < 20; i++) addEmptyGroup(); out.groups = m();
        hxPick(l); hxDot(5, 5, 0xff00ff00); out.oneTile = m();
        clearLayerTreeSelection(); selectTreeNode(findLayerNode(frames[activeFrameIndex].layerTree, l.id).node, true); performDeleteSelectedItems(); out.deleted = m();
        undo(); out.undone = m(); redo();
        const was = HISTORY_MEMORY_BUDGET; HISTORY_MEMORY_BUDGET = 4 * MB; pruneHistoryLimit(); out.kept = undoStack.length; undo(); out.back = layers.includes(l) && l.getU32(5, 5) === 0xff00ff00;
        HISTORY_MEMORY_BUDGET = was; resetHistory(); out.reset = historyMemoryBytes; return out; }""")
    check('history memory: unchanged tiles are free, one changed tile costs one tile', r['groups'] < .2 and .2 <= r['oneTile'] <= .6, r)
    check('history memory: a deleted 2048 layer counts its 16 MB, and not while it is back', 16 <= r['deleted'] <= 17 and r['undone'] < 1, r)
    check('history memory: over budget, the newest layer delete can still be undone', r['kept'] == 1 and r['back'] and r['reset'] == 0, r)

async def test_history_shared_tiles(pg):
    await pg.evaluate(HIST_JS)
    r = await pg.evaluate("""() => { const l = layers.find(x => x.type === 'pixel'); hxPick(l); hxDot(1, 1, 0xff0000ff); duplicateActiveLayer();
        const d = layers.find(x => x !== l && x.type === 'pixel'); hxPick(d); hxDot(1, 1, 0xff00ff00); hxPick(l); hxDot(2, 2, 0xffff0000);
        return [l.getU32(1, 1), d.getU32(1, 1), d.getU32(2, 2), l.pixelData[1][1]]; }""")
    check('history: painting a duplicate never shows on the original', r == [0xff0000ff, 0xff00ff00, 0, '#FF0000'], r)

# Checks the tree and the two stacks against each other, and the byte count against a fresh one.
BRANCH_JS = """() => { window.hxAll = () => { const a = [historyRoot]; for (let i = 0; i < a.length; i++) a.push(...a[i].children); return a; };
    window.hxOK = () => { const up = []; for (let n = historyCurrent; n.parent; n = n.parent) up.unshift(n.entry); const down = []; for (let n = historyCurrent.lastVisitedChild; n; n = n.lastVisitedChild) down.unshift(n.entry);
        if (up.length !== undoStack.length || up.some((e, i) => e !== undoStack[i])) return 'undo line'; if (down.length !== redoStack.length || down.some((e, i) => e !== redoStack[i])) return 'redo line';
        for (const n of hxAll()) { if (n.children.some(c => c.parent !== n) || (n.children.length ? !n.children.includes(n.lastVisitedChild) : n.lastVisitedChild)) return 'links'; if (n.entry && n.entry.__historyNode !== n) return 'entry link'; }
        const sum = hxAll().reduce((a, n) => a + (n.entry ? n.entry.__historyBytes : 0), 0); return sum === historyEntryBytes ? 'ok' : 'bytes ' + sum + ' vs ' + historyEntryBytes; }; }"""

async def test_branch_basics(pg):
    await pg.evaluate(HIST_JS); await pg.evaluate(BRANCH_JS)
    r = await pg.evaluate("""() => { const at = (x, y) => layers[0].getU32(x, y), R = 0xff0000ff, G = 0xff00ff00, B = 0xffff0000, out = [];
        hxDot(1, 1, R); hxDot(2, 2, R); hxDot(3, 3, R); const a = historyCurrent; undo(); undo(); hxDot(2, 2, G); const b = historyCurrent; hxDot(4, 4, G); undo(); undo(); hxDot(2, 2, B);
        out.push(historyCurrent.parent.children.length, redoStack.length, hxOK());
        jumpToHistoryNode(a); out.push(at(2, 2) === R && at(3, 3) === R && at(4, 4) === 0);
        undo(); undo(); redo(); out.push(at(2, 2) === R);
        jumpToHistoryNode(b); out.push(at(2, 2) === G && at(4, 4) === 0 && redoStack.length === 1); redo(); out.push(at(4, 4) === G);
        out.push(deleteHistoryBranch(b), deleteHistoryBranch(a.parent), hxAll().length, hxOK()); return out; }""")
    check('branches: drawing after undo keeps the old steps; redo follows the last used branch', r[:7] == [3, 0, 'ok', True, True, True, True], r)
    check('branches: the branch in use cannot be deleted, another one can', r[7:] == [False, True, 5, 'ok'], r)

async def test_branch_random_jumps(pg):
    await pg.evaluate(HIST_JS); await pg.evaluate(BRANCH_JS)
    r = await pg.evaluate("""() => { let seed = 777; const rnd = n => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return (seed >>> 8) % n; };
        addVectorLayer(); addPixelLayer(); resetHistory(); const tl = () => layers.filter(isTileLayer), sig = new Map([[historyRoot, hxSig()]]);
        const ops = [() => { const t = tl(); if (!t.length) return addPixelLayer(); hxPick(t[rnd(t.length)]); hxDot(rnd(gridW), rnd(gridH), 0xff000000 + rnd(16777215)); }, addEmptyGroup, addPixelLayer,
            () => { const v = layers.find(l => l.type === 'vector'); if (v) hxShape(v, rnd(30)); else addVectorLayer(); }, () => applyCanvasResizeOffset(280 + rnd(40), 270 + rnd(40), rnd(9) - 4, rnd(9) - 4),
            () => { const t = tl(); if (!t.length) return addPixelLayer(); hxPick(t[rnd(t.length)]); duplicateActiveLayer(); },
            () => { const all = frames[activeFrameIndex].layerTree.filter(n => n.kind === 'layer'); if (all.length < 3) return addPixelLayer(); clearLayerTreeSelection(); selectTreeNode(all[rnd(all.length)], true); performDeleteSelectedItems(); }];
        let forks = 0, dels = 0;
        for (let step = 0; step < 320; step++) {
            const c = rnd(10), was = historyCurrent;
            if (c < 4) { ops[rnd(ops.length)](); if (historyCurrent !== was) sig.set(historyCurrent, hxSig()); }
            else if (c < 6) for (let i = rnd(5); i >= 0; i--) undo();
            else if (c === 6) redo();
            else if (c < 9) { const a = hxAll(); jumpToHistoryNode(a[rnd(a.length)]); }
            else if (rnd(4) === 0) { const a = hxAll(); if (deleteHistoryBranch(a[rnd(a.length)])) dels++; }
            if (hxSig() !== sig.get(historyCurrent)) return ['picture', step, c]; const ok = hxOK(); if (ok !== 'ok') return [ok, step, c];
        }
        for (const n of hxAll()) { jumpToHistoryNode(n); if (historyCurrent !== n || hxSig() !== sig.get(n)) return ['final', n.entry && n.entry.type]; if (n.children.length > 1) forks++; }
        return ['ok', forks, dels, hxAll().length]; }""")
    check('branches: 320 random edits, undos, jumps and deletes give the exact picture at every step', r[0] == 'ok' and r[1] >= 10 and r[2] >= 2, r)
    ok = await pg.evaluate("""() => { stageForceDom = true; stageKick(); return new Promise(res => setTimeout(() => { const bad = []; const all = hxAll(); for (let i = 0; i < all.length; i += 5) { jumpToHistoryNode(all[i]);
        for (const l of layers) if (l.type === 'pixel') { const u = new Uint32Array(l.ctx.getImageData(0, 0, gridW, gridH).data.buffer), d = l.toU32(); for (let k = 0; k < d.length; k++) if (u[k] !== d[k]) { bad.push([i, l.name, k]); break; } } }
        stageForceDom = false; stageKick(); res([stageOwnsPixels(), bad]); }, 300)); }""")
    check('branches: after a long jump the drawn layers match their data (no WebGL)', ok == [False, []], ok)

async def test_branch_prune_order(pg):
    await pg.evaluate(HIST_JS); await pg.evaluate(BRANCH_JS)
    r = await pg.evaluate("""() => { const l = layers[0], c = [0xff0000ff, 0xff00ff00, 0xffff0000, 0xff00ffff], fill = v => { const p = beginEdit(); for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) l.setU32(x, y, v); commitEdit(p); return historyCurrent; };
        const base = fill(1e9), m1 = fill(c[0]), m2 = fill(c[1]); jumpToHistoryNode(base); const a1 = fill(c[2]), a2 = fill(c[3]); jumpToHistoryNode(base); const b1 = fill(c[3]); jumpToHistoryNode(a2); jumpToHistoryNode(m2); undo();
        const has = n => hxAll().includes(n), now = l.getU32(3, 3), out = [], was = HISTORY_MEMORY_BUDGET;
        const limit = b => { HISTORY_MEMORY_BUDGET = b; pruneHistoryLimit(); out.push([b1, a2, a1, base, m1, m2].map(has).map(Number).join('') + (historyMemoryBytes <= b ? '' : ' over') + ' ' + hxOK() + (l.getU32(3, 3) === now ? '' : ' picture')); };
        const one = historyEntryBytes / 6; limit(one * 5.2); limit(one * 4.2); limit(one * 3.2); limit(one * 2.2); limit(one * .1);
        undo(); redo(); out.push(undoStack.length + redoStack.length, historyTrimmed); HISTORY_MEMORY_BUDGET = was; hxDot(1, 1, c[0]); undo(); out.push(l.getU32(1, 1) === now, hxOK()); return out; }""")
    check('branches: over budget, oldest side branch goes first, tip by tip, then the oldest steps', r[:3] == ['011111 ok', '001111 ok', '000111 ok'], r)
    check('branches: a tiny budget empties the history but keeps the picture and keeps working', r[4].endswith('ok') and r[5:] == [0, True, True, 'ok'], r)

async def test_branch_no_step_cap(pg):
    await pg.evaluate(HIST_JS); await pg.evaluate(BRANCH_JS)
    r = await pg.evaluate("""() => { const l = layers[0], t0 = performance.now(); for (let i = 0; i < 5000; i++) hxDot(i % 32, (i >> 5) % 32, 0xff000000 + i + 1); const tip = historyCurrent, mid = undoStack[2500].__historyNode, t1 = performance.now();
        togglePanel('history'); const rows = document.querySelectorAll('#historyList .history-entry').length; jumpToHistoryNode(historyRoot); const empty = l.toU32().every(v => v === 0); jumpToHistoryNode(mid); hxDot(0, 0, 0xffffffff); jumpToHistoryNode(tip);
        return [undoStack.length, rows < 200, empty, l.getU32(4999 % 32, (4999 >> 5) % 32) === 0xff000000 + 5000, hxOK(), Math.round(t1 - t0), Math.round(performance.now() - t1)]; }""")
    check('branches: 5000 steps, no step limit, and the panel stays short', r[:5] == [5000, True, True, True, 'ok'], r)
    check('branches: 5000 steps stay fast', r[5] < 8000 and r[6] < 8000, r)

async def test_branch_panel(pg):
    await pg.evaluate(HIST_JS); await pg.evaluate(BRANCH_JS)
    await pg.evaluate("() => { hxDot(1, 1, 0xff0000ff); hxDot(2, 2, 0xff0000ff); undo(); hxDot(2, 2, 0xff00ff00); hxDot(3, 3, 0xff00ff00); undo(); undo(); hxDot(2, 2, 0xffff0000); togglePanel('history'); }")
    await pg.wait_for_timeout(300)
    chip = pg.locator('.history-fork')
    check('branch panel: a fork shows how many branches it has', await chip.count() == 1 and '3 branches' in await chip.inner_text())
    await chip.click(); rows = pg.locator('.history-branch')
    check('branch panel: unfolding lists them, the current one cannot be deleted', await rows.count() == 3 and await pg.locator('.history-branch-del').count() == 2 and await pg.locator('.history-branch.on').count() == 1)
    await rows.nth(1).locator('.history-branch-go').click()
    check('branch panel: tapping a branch goes to its last step', await pg.evaluate("() => [layers[0].getU32(2, 2), layers[0].getU32(3, 3), hxOK()]") == [0xff00ff00, 0xff00ff00, 'ok'])
    d = pg.locator('.history-branch').nth(0).locator('.history-branch-del'); await d.click()
    check('branch panel: one tap on delete only asks', await pg.evaluate("() => hxAll().length") == 6 and await d.inner_text() == 'Delete?')
    await d.click()
    check('branch panel: the second tap deletes', await pg.evaluate("() => [hxAll().length, hxOK()]") == [5, 'ok'] and '2 branches' in await pg.locator('.history-fork').inner_text())
    await pg.locator('#historyList .history-entry').first.click()
    check('branch panel: Initial state goes back to the start', await pg.evaluate("() => layers[0].toU32().every(v => v === 0) && historyCurrent === historyRoot"))

async def test_pencil_and_undo(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor = '#112233'; }")
    await tap(pg, 5, 5)
    check('pencil: tap draws a pixel', await px(pg, 5, 5) == '#112233', await px(pg, 5, 5))
    await pg.evaluate("() => undo()")
    check('pencil: undo removes it', await px(pg, 5, 5) is None)

ALPHA = "([x, y]) => activeLayer().getU32(x, y) >>> 24"
OP_RESET = "() => { Object.keys(pixelToolState.opacity).forEach(k => pixelToolState.opacity[k] = 100); }"

async def op_drag(pg, pts):
    a = await grid_point(pg, *pts[0]); await pg.mouse.move(*a); await pg.mouse.down()
    for p in pts[1:]: await pg.mouse.move(*(await grid_point(pg, *p)), steps=6)
    await pg.mouse.up(); await pg.wait_for_timeout(80)

async def test_opacity_stroke_cap(pg):
    await pg.evaluate(OP_RESET)
    await pg.evaluate("() => { selectedColor = '#FF0000'; handleToolBtn('brush'); const s=document.getElementById('pixel-brush-size'); s.value=4; s.dispatchEvent(new Event('input')); setToolOpacity('brush', 50); }")
    await op_drag(pg, [(4, 10), (20, 10), (4, 10), (12, 4), (12, 20)])
    al = await pg.evaluate("() => { const out=new Set(); for(let x=0;x<32;x++) for(let y=0;y<32;y++){ const a=activeLayer().getU32(x,y)>>>24; if(a) out.add(a); } return [...out]; }")
    check('opacity: a self-crossing brush stroke stays at 50% everywhere', al == [128], al)
    check('opacity: colour is kept', await pg.evaluate("() => activeLayer().getU32(10,10) & 0xFFFFFF") == 0x0000FF)
    await op_drag(pg, [(4, 10), (20, 10)])
    a2 = await pg.evaluate(ALPHA, [10, 10])
    check('opacity: a second stroke builds up (~75%)', abs(a2 - 191) <= 2, a2)
    await pg.evaluate("() => undo()")
    check('opacity: one undo removes the whole second stroke', await pg.evaluate(ALPHA, [10, 10]) == 128)
    await pg.evaluate("() => { handleToolBtn('pencil'); setToolOpacity('pencil', 25); setMirrorAxis('v'); }")
    await op_drag(pg, [(2, 28), (8, 28), (2, 28)])
    check('opacity: pencil back-and-forth stays at 25%, mirrored', await pg.evaluate(ALPHA, [5, 28]) == 64 and await pg.evaluate(ALPHA, [26, 28]) == 64)
    await pg.evaluate("() => { setMirrorAxis('off'); handleToolBtn('hardEraser'); setToolOpacity('hardEraser', 50); }")
    await op_drag(pg, [(4, 10), (6, 10), (4, 10)])
    a3 = await pg.evaluate(ALPHA, [5, 10])
    check('opacity: hard eraser at 50% halves alpha once per stroke', abs(a3 - 64) <= 1, a3)

async def test_opacity_tools(pg):
    await pg.evaluate(OP_RESET)
    await pg.evaluate("() => { selectedColor = '#0000FF'; handleToolBtn('softBrush'); const s=document.getElementById('pixel-brush-size'); s.value=9; s.dispatchEvent(new Event('input')); const f=document.getElementById('pixel-brush-softness'); f.value=0; f.dispatchEvent(new Event('input')); setToolOpacity('softBrush', 100); }")
    await tap(pg, 10, 10)
    check('softness 0: hard round edge at full strength', await pg.evaluate(ALPHA, [10, 10]) == 255 and await pg.evaluate(ALPHA, [13, 10]) == 255 and await pg.evaluate(ALPHA, [14, 14]) == 0)
    await pg.evaluate("() => { undo(); const f=document.getElementById('pixel-brush-softness'); f.value=100; f.dispatchEvent(new Event('input')); setToolOpacity('softBrush', 60); }")
    await tap(pg, 10, 10)
    c, e = await pg.evaluate(ALPHA, [10, 10]), await pg.evaluate(ALPHA, [13, 10])
    check('soft brush: centre capped at 60%, edge fades', c <= 154 and c > 120 and 0 < e < c, (c, e))
    await pg.evaluate("() => { undo(); handleToolBtn('line'); setToolOpacity('line', 40); }")
    await op_drag(pg, [(2, 3), (20, 3)])
    check('opacity: line tool paints at its opacity', await pg.evaluate(ALPHA, [10, 3]) == 102)
    check('opacity: rect and ellipse share the line slot', await pg.evaluate("() => [toolOpacity('rect'), toolOpacity('ellipse')]") == [0.4, 0.4])
    await pg.evaluate("() => { undo(); handleToolBtn('bucket'); setToolOpacity('bucket', 50); }")
    await tap(pg, 5, 5)
    check('opacity: fill at 50%', await pg.evaluate(ALPHA, [5, 5]) == 128 and await pg.evaluate(ALPHA, [31, 31]) == 128)
    await pg.evaluate("() => undo()")
    check('opacity: fill undo', await pg.evaluate(ALPHA, [5, 5]) == 0)
    check('opacity: saved between sessions', await pg.evaluate("() => JSON.parse(appStore.getItem('pixelart.toolOpacity')).bucket") == 50)
    await pg.reload(); await pg.wait_for_timeout(1200)
    check('opacity: loaded again after reload', await pg.evaluate("() => [pixelToolState.opacity.bucket, pixelToolState.opacity.shape, pixelToolState.opacity.brush]") == [50, 40, 100])
    await pg.evaluate("() => appStore.removeItem('pixelart.toolOpacity')")

async def test_opacity_ui_and_profiles(pg):
    await pg.evaluate(OP_RESET)
    await pg.evaluate("() => handleToolBtn('pencil')")
    check('opacity UI: pencil shows only the Opacity row', await pg.evaluate("() => { const p=document.getElementById('pixelToolControls'); return p.style.display==='block' && p.classList.contains('opacity-only') && getComputedStyle(document.getElementById('brushSizeRow')).display==='none'; }"))
    await pg.evaluate("() => { const e=document.getElementById('pixel-tool-opacity'); e.value=30; e.dispatchEvent(new Event('input')); }")
    check('opacity UI: slider sets the current tool only', await pg.evaluate("() => [pixelToolState.opacity.pencil, pixelToolState.opacity.brush, document.getElementById('pixel-tool-opacity-value').textContent]") == [30, 100, '30%'])
    await pg.evaluate("() => handleToolBtn('brush')")
    check('opacity UI: each tool keeps its own value', await pg.evaluate("() => document.getElementById('pixel-tool-opacity').value") == '100')
    await pg.evaluate("() => { selectedProfile = 'mapart'; updateUI(); }")
    check('opacity: Mapart paints at 100% and hides the row', await pg.evaluate("() => [toolOpacity('pencil'), document.getElementById('toolOpacityRow').style.display]") == [1, 'none'])
    await pg.evaluate("() => { selectedProfile = 'portrait'; updateUI(); }")
    check('opacity: Portrait paints at 100%', await pg.evaluate("() => toolOpacity('pencil')") == 1)
    await pg.evaluate("() => { selectedProfile = 'pixelArt'; updateUI(); appStore.removeItem('pixelart.toolOpacity'); }")

async def test_mirror_between_and_undo(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor = '#112233'; setMirrorAxis('v'); }")
    check('mirror: default line between pixels at the centre', await pg.evaluate("() => activeLayer().mirror.vx === 16 && !activeLayer().mirror.onPixel"))
    await tap(pg, 5, 5)
    check('mirror between: tap mirrors 5 -> 26', await px(pg, 5, 5) == '#112233' and await px(pg, 26, 5) == '#112233')
    await tap(pg, 15, 7)
    check('mirror between: 15 -> 16 (no shared column)', await px(pg, 16, 7) == '#112233')
    await pg.evaluate("() => undo()")
    check('mirror: one undo removes both halves', await px(pg, 15, 7) is None and await px(pg, 16, 7) is None and await px(pg, 26, 5) == '#112233')
    check('mirror: overlay shows a dashed line and a knob', await pg.evaluate("() => !!document.querySelector('#mirrorOverlay .mirror-line.v.between') && !!document.querySelector('#mirrorOverlay .mirror-knob.v')"))

async def test_mirror_on_pixel(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor = '#112233'; setMirrorAxis('v'); setMirrorOnPixel(true); }")
    check('mirror on pixel: line sits on a pixel centre', await pg.evaluate("() => activeLayer().mirror.vx === 16.5"))
    await tap(pg, 5, 5)
    check('mirror on pixel: 5 -> 27', await px(pg, 27, 5) == '#112233' and await px(pg, 26, 5) is None)
    await tap(pg, 16, 9)
    check('mirror on pixel: shared column maps to itself', await px(pg, 16, 9) == '#112233' and await px(pg, 17, 9) is None)
    check('mirror on pixel: overlay highlights the shared column', await pg.evaluate("() => !!document.querySelector('#mirrorOverlay .mirror-col.v')"))

async def test_mirror_four_way_and_brush(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor = '#112233'; setMirrorAxis('both'); }")
    await tap(pg, 3, 4)
    check('mirror 4-way: all four corners', all([await px(pg, 3, 4), await px(pg, 28, 4), await px(pg, 3, 27), await px(pg, 28, 27)]))
    await pg.evaluate("() => { undo(); setMirrorAxis('v'); selectPixelTool('brush'); const s=document.getElementById('pixel-brush-size'); s.value=3; s.dispatchEvent(new Event('input')); }")
    await tap(pg, 6, 10)
    sym = await pg.evaluate("() => { const d=activeLayer().pixelData; let n=0; for(let x=0;x<32;x++) for(let y=0;y<32;y++){ if(!!d[x][y]!==!!d[31-x][y]) return -1; if(d[x][y]) n++; } return n; }")
    check('mirror brush: footprint is mirrored exactly', sym > 2, sym)

async def test_mirror_shapes_and_fill(pg):
    await pg.evaluate("() => { selectedColor = '#112233'; setMirrorAxis('v'); handleToolBtn('line'); }")
    a = await grid_point(pg, 2, 3); b = await grid_point(pg, 9, 12)
    await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move(*b, steps=6); await pg.mouse.up(); await pg.wait_for_timeout(80)
    ok = await pg.evaluate("() => { const d=activeLayer().pixelData; let n=0; for(let x=0;x<32;x++) for(let y=0;y<32;y++){ if(!!d[x][y]!==!!d[31-x][y]) return false; if(d[x][y]) n++; } return n > 10; }")
    check('mirror line tool: mirrored copy, no gaps', ok and await px(pg, 29, 3) == '#112233' and await px(pg, 22, 12) == '#112233')
    await pg.evaluate("() => { undo(); for(let y=0;y<32;y++) plot(10,y); setMirrorAxis('off'); for(let y=0;y<32;y++) plot(21,y); setMirrorAxis('v'); selectedColor='#AA0000'; handleToolBtn('bucket'); }")
    await tap(pg, 2, 2)
    check('mirror fill: mirrored tap fills the other side too', await px(pg, 2, 20) == '#AA0000' and await px(pg, 29, 20) == '#AA0000' and await px(pg, 15, 20) is None)

async def test_mirror_per_layer_and_save(pg):
    await pg.evaluate("() => { setMirrorAxis('h'); setMirrorOnPixel(true); }")
    await pg.evaluate("() => addPixelLayer()")
    check('mirror per layer: a new layer starts with mirror off', await pg.evaluate("() => !activeMirror() && document.getElementById('mirrorAxis-off').classList.contains('active')"))
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor='#112233'; }")
    await tap(pg, 4, 4)
    check('mirror per layer: no mirror on the other layer', await px(pg, 4, 27) is None and await px(pg, 4, 26) is None)
    saved = await pg.evaluate("() => serializeLayer(layers.find(l => l.mirror && l.mirror.axis === 'h'))")
    check('mirror: saved with the layer', saved.get('mirror') == {'axis': 'h', 'onPixel': True, 'vx': saved['mirror']['vx'], 'hy': 16.5}, saved.get('mirror'))

async def test_mirror_knob_drag(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); selectedColor='#112233'; setMirrorAxis('v'); }")
    k = await pg.evaluate("() => { const r=document.querySelector('#mirrorOverlay .mirror-knob.v').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
    tx, _ = await grid_point(pg, 22, 0)
    await pg.mouse.move(*k); await pg.mouse.down(); await pg.mouse.move(tx + 2, k[1], steps=8); await pg.mouse.up(); await pg.wait_for_timeout(80)
    vx = await pg.evaluate("() => activeLayer().mirror.vx")
    check('mirror knob: dragging moves the line and snaps between pixels', vx in (22, 23), vx)
    check('mirror knob: dragging draws nothing', await pg.evaluate("() => activeLayer().pixelData.every(c => c.every(v => !v))"))

async def test_mirror_second_finger(pg):
    await pg.evaluate("() => { handleToolBtn('pencil'); setMirrorAxis('v'); }")
    t = await touch_session(pg)
    k = await pg.evaluate("() => { const r=document.querySelector('#mirrorOverlay .mirror-knob.v').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
    await t('touchStart', [(k[0], k[1])]); await pg.wait_for_timeout(40)
    await t('touchMove', [(k[0] + 60, k[1])]); await pg.wait_for_timeout(30)
    await t('touchStart', [(k[0] + 60, k[1]), (k[0] + 20, k[1] + 150)]); await pg.wait_for_timeout(30)
    await t('touchMove', [(k[0] + 90, k[1]), (k[0] + 40, k[1] + 190)]); await pg.wait_for_timeout(30)
    await t('touchEnd', []); await pg.wait_for_timeout(80)
    check('mirror knob: a second finger cancels the drag and puts the line back', await pg.evaluate("() => activeLayer().mirror.vx === 16"))

class FakeGitHub:
    """In-memory stand-in for the parts of api.github.com Cloud Sync and share links use."""
    def __init__(self):
        import hashlib
        self.h = lambda b: hashlib.sha1(b).hexdigest()
        self.blobs, self.trees, self.commits, self.gists = {}, {}, {}, {}
        self.head = None
        self.calls = 0
    def tree_of_head(self):
        return dict(self.trees[self.commits[self.head]]) if self.head else {}
    def remote_projects(self):
        import re as _re
        return sorted({_re.match(r'pixel-app/projects/(\d+)/', p).group(1) for p in self.tree_of_head() if p.startswith('pixel-app/projects/')})
    def deleted_ids(self):
        import json as _j
        t = self.tree_of_head()
        return _j.loads(self.blobs[t['pixel-app/deleted.json']])['ids'] if 'pixel-app/deleted.json' in t else []
    def project_data(self, pid):
        import json as _j
        return _j.loads(self.blobs[self.tree_of_head()['pixel-app/projects/%s/project.json' % pid]])
    async def handle(self, route):
        import json as _j, base64 as _b, re as _re
        req = route.request
        url = req.url.split('api.github.com', 1)[1]
        path, _, _q = url.partition('?')
        m, body = req.method, (_j.loads(req.post_data) if req.post_data else None)
        self.calls += 1
        def ok(o, status=200): return route.fulfill(status=status, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=_j.dumps(o))
        def err(status, msg): return route.fulfill(status=status, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=_j.dumps({'message': msg}))
        if m == 'OPTIONS': return await route.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'})
        if path.startswith('/gists'):
            if m == 'POST':
                gid = self.h(_j.dumps(body).encode())[:20]
                self.gists[gid] = body
                return await ok({'id': gid}, 201)
            g = self.gists.get(path.split('/')[2])
            if not g: return await err(404, 'Not Found')
            return await ok({'owner': {'login': 'tester'}, 'files': {n: {'filename': n, 'content': f['content'], 'truncated': False} for n, f in g['files'].items()}})
        if req.headers.get('authorization') != 'Bearer good-token': return await err(401, 'Bad credentials')
        if path == '/user': return await ok({'login': 'tester'})
        if path == '/repos/tester/saves': return await ok({'default_branch': 'main', 'private': True})
        if not path.startswith('/repos/tester/saves/'): return await err(404, 'Not Found')
        rest = path[len('/repos/tester/saves/'):]
        if rest == 'git/ref/heads/main':
            return await (ok({'object': {'sha': self.head}}) if self.head else err(409, 'Git Repository is empty.'))
        if rest == 'contents/pixel-app/README.md' and m == 'PUT':
            data = _b.b64decode(body['content']); bs = self.h(data); self.blobs[bs] = data.decode()
            ts = self.h(b'tree' + bs.encode()); self.trees[ts] = {'pixel-app/README.md': bs}
            cs = self.h(b'c0'); self.commits[cs] = ts; self.head = cs
            return await ok({'content': {}}, 201)
        if rest.startswith('git/commits/'): return await ok({'sha': rest[12:], 'tree': {'sha': self.commits[rest[12:]]}})
        if rest.startswith('git/trees/') and m == 'GET':
            return await ok({'tree': [{'path': p, 'type': 'blob', 'sha': s} for p, s in self.trees[rest[10:]].items()], 'truncated': False})
        if rest == 'git/blobs' and m == 'POST':
            bs = self.h(body['content'].encode()); self.blobs[bs] = body['content']
            return await ok({'sha': bs}, 201)
        if rest.startswith('git/blobs/'):
            return await ok({'encoding': 'base64', 'content': _b.b64encode(self.blobs[rest[10:]].encode()).decode()})
        if rest == 'git/trees' and m == 'POST':
            t = dict(self.trees[body['base_tree']])
            for e in body['tree']:
                if e['sha'] is None: t.pop(e['path'], None)
                else: t[e['path']] = e['sha']
            ts = self.h(_j.dumps(sorted(t.items())).encode()); self.trees[ts] = t
            return await ok({'sha': ts}, 201)
        if rest == 'git/commits' and m == 'POST':
            cs = self.h((body['tree'] + body['parents'][0] + str(len(self.commits))).encode())
            self.commits[cs] = body['tree']; self.parent = getattr(self, 'parent', {}); self.parent[cs] = body['parents'][0]
            return await ok({'sha': cs}, 201)
        if rest == 'git/refs/heads/main' and m == 'PATCH':
            if self.parent.get(body['sha']) != self.head: return await err(422, 'Update is not a fast forward')
            self.head = body['sha']
            return await ok({'object': {'sha': self.head}})
        return await err(404, 'Not Found ' + rest)

async def cloud_connect_ui(pg, token='good-token', open_sheet=True):
    if open_sheet: await pg.locator('#galleryCloudBar .cloud-bar-btn').click(); await pg.wait_for_timeout(200)
    await pg.locator('#cloud-box input[type=password]').fill(token)
    await pg.locator('#cloud-box input[type=text]').fill('saves')
    await pg.locator('#cloud-box button', has_text='CONNECT').click()

async def cloud_wait_idle(pg, timeout=8000):
    await pg.wait_for_function("() => typeof cloud !== 'undefined' && !cloud.running && !cloud.timer && (cloud.status === 'idle' || cloud.status === 'error') && !cloudPendingCount()", timeout=timeout)
    await pg.wait_for_timeout(150)

async def cloud_sync(pg):
    await pg.evaluate("() => cloudSync()")
    await cloud_wait_idle(pg)

async def ctx_cloud(pg, pid):
    await pg.evaluate("() => closeCloudSheet()")
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    await pg.locator('#ctx-cloud').click(); await pg.wait_for_timeout(150)

async def second_device(pg, gh):
    ctx = await pg.context.browser.new_context(viewport={'width': 1000, 'height': 800})
    await ctx.add_init_script(CLASSIC_INIT)
    await ctx.route('https://api.github.com/**', gh.handle)
    p2 = await ctx.new_page()
    errs = []
    p2.on('pageerror', lambda e: errs.append(str(e)))
    await p2.goto(BASE_URL + APP_FILE); await p2.wait_for_timeout(1000)
    return ctx, p2, errs

STORED_PIXEL = """async ([id, x, y]) => { const d = await getProjectDataP(id); const img = new Image(); img.src = d.frames[0].layers[0].dataURL; await img.decode(); const c = document.createElement('canvas'); c.width = d.gridW; c.height = d.gridH; const g = c.getContext('2d'); g.drawImage(img, 0, 0); return Array.from(g.getImageData(x, y, 1, 1).data).slice(0, 3).join(','); }"""

async def test_cloud_sync_two_devices(pg):
    gh = FakeGitHub()
    await pg.context.route('https://api.github.com/**', gh.handle)
    await pg.evaluate(DRAW, [[[1, 1]], '#FF0000'])
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(500)
    check('cloud: gallery shows the Sync with GitHub bar', 'Sync with GitHub' in await pg.locator('#galleryCloudBar').inner_text())
    small = await pg.evaluate("() => document.querySelector('#galleryCloudBar .cloud-bar-btn').getBoundingClientRect().height")
    check('cloud: bar is a 44px+ touch target', small >= 44, small)
    await pg.locator('#galleryCloudBar .cloud-bar-btn').click(); await pg.wait_for_timeout(200)
    await pg.locator('#cloud-box input[type=password]').fill('wrong'); await pg.locator('#cloud-box input[type=text]').fill('saves')
    await pg.locator('#cloud-box button', has_text='CONNECT').click(); await pg.wait_for_timeout(400)
    check('cloud: a bad token shows an in-page error and stays disconnected', 'rejected the token' in await pg.locator('#cloud-box .cloud-err').inner_text() and not await pg.evaluate("() => cloudConnected()"))
    check('cloud: token and repo inputs are 16px (no iOS zoom)', await pg.evaluate("() => [...document.querySelectorAll('#cloud-box input')].every(i => getComputedStyle(i).fontSize === '16px')"))
    await pg.evaluate("() => closeCloudSheet()")
    pid = await pg.evaluate("() => projectStore[0].id")
    await cloud_connect_ui(pg); await cloud_wait_idle(pg)
    check('cloud: connecting does not upload anything by itself', gh.remote_projects() == [] and await pg.evaluate("() => cloudLinkedCount() === 0"), gh.remote_projects())
    check('cloud: repo setup file goes in the pixel-app folder, not the root', list(gh.tree_of_head()) == ['pixel-app/README.md'], list(gh.tree_of_head()))
    await pg.evaluate("() => { cloudDisconnect(); closeCloudSheet(); }")
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    check('cloud: long-press offers Save to Cloud', 'Save to Cloud' in await pg.locator('#ctx-cloud').inner_text())
    await pg.locator('#ctx-cloud').click(); await pg.wait_for_timeout(200)
    check('cloud: Save to Cloud while disconnected opens the connect sheet', await pg.evaluate("() => cloudSheetMode === 'settings' && !!document.querySelector('#cloud-box input[type=password]')"))
    await cloud_connect_ui(pg, open_sheet=False); await cloud_wait_idle(pg)
    check('cloud: after connecting, that project is saved to the cloud', gh.remote_projects() == [str(pid)], gh.remote_projects())
    check('cloud: files live under pixel-app/', all(p.startswith('pixel-app/') for p in gh.tree_of_head()), list(gh.tree_of_head()))
    check('cloud: card shows a cloud badge', await pg.locator('.gallery-card[data-id="%s"] .card-cloud' % pid).count() == 1)
    check('cloud: token is stored only in this browser (localStorage)', await pg.evaluate("() => appStore.getItem('pixelAppCloudToken') === 'good-token' && cloud.repo === 'tester/saves'"))
    await pg.evaluate("() => closeCloudSheet()")
    await pg.evaluate("() => { const n = projectStore.length; saveCurrentStateToStore(null, 'Local only'); }"); await pg.wait_for_timeout(200)
    await cloud_sync(pg)
    check('cloud: projects not saved to the cloud stay local', gh.remote_projects() == [str(pid)] and await pg.evaluate("() => projectStore.length === 2"), gh.remote_projects())
    local_only = await pg.evaluate("() => projectStore.find(p => p.name === 'Local only').id")
    await pg.evaluate("(id) => { const i = projectStore.findIndex(p => p.id === id); projectStore.splice(i, 1); deleteProjectRecord(id); renderGallery(); }", local_only)
    ctx2, p2, errs2 = await second_device(pg, gh)
    try:
        await cloud_connect_ui(p2); await cloud_wait_idle(p2)
        check('cloud: second device gets the project', await p2.evaluate("(id) => projectStore.some(p => p.id === id)", pid))
        check('cloud: second device has the same pixels', await p2.evaluate(STORED_PIXEL, [pid, 1, 1]) == '255,0,0')
        check('cloud: synced card shows in the gallery', await p2.locator('.gallery-card[data-id="%s"]' % pid).count() == 1)
        await p2.evaluate("(id) => new Promise(r => openProjectFromStore(id, r))", pid); await p2.wait_for_timeout(400)
        await p2.evaluate(DRAW, [[[2, 2]], '#0000FF'])
        await p2.evaluate("() => goToMainMenu()"); await p2.wait_for_timeout(300)
        await cloud_wait_idle(p2)
        check('cloud: saving on device 2 uploads the edit', '0,0,255' == await p2.evaluate(STORED_PIXEL, [pid, 2, 2]) and gh.project_data(pid)['frames'] is not None)
        await cloud_sync(pg)
        check('cloud: device 1 picks up the edit', await pg.evaluate(STORED_PIXEL, [pid, 2, 2]) == '0,0,255')
        await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'From A'; persistProject(p, null); }", pid)
        await p2.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'From B'; persistProject(p, null); }", pid)
        await cloud_sync(pg); await cloud_sync(p2)
        names2 = await p2.evaluate("() => projectStore.map(p => p.name).sort()")
        check('cloud: edited on both devices keeps both versions', names2 == ['From A (other device)', 'From B'], names2)
        await cloud_sync(pg)
        names1 = await pg.evaluate("() => projectStore.map(p => p.name).sort()")
        check('cloud: both devices end up with the same projects', names1 == names2, names1)
        copy_id = await pg.evaluate("() => projectStore.find(p => p.name.endsWith('(other device)')).id")
        await pg.evaluate("() => closeCloudSheet()")
        await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", copy_id)
        await pg.locator('#ctx-delete').click(); await pg.wait_for_timeout(200)
        await cloud_wait_idle(pg)
        check('cloud: deleting uploads the delete', str(copy_id) not in gh.remote_projects() and str(copy_id) in gh.deleted_ids(), gh.remote_projects())
        await cloud_sync(p2)
        check('cloud: the delete reaches the other device', not await p2.evaluate("(id) => projectStore.some(p => p.id === id)", copy_id))
        await p2.evaluate("(id) => new Promise(r => openProjectFromStore(id, r))", pid); await p2.wait_for_timeout(300)
        await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'Renamed on A'; persistProject(p, null); }", pid)
        await cloud_wait_idle(pg)
        await p2.evaluate("() => cloudSync()"); await cloud_wait_idle(p2)
        check('cloud: the project open in the editor is not replaced mid-drawing', await p2.evaluate("(id) => projectStore.find(p => p.id === id).name === 'From B' && currentProjectId === id", pid))
        await p2.evaluate("() => goToMainMenu()"); await p2.wait_for_timeout(300); await cloud_wait_idle(p2)
        check('cloud: drawing session ends without losing either side', len(gh.remote_projects()) == 2, gh.remote_projects())
        await cloud_wait_idle(p2)
        await cloud_sync(pg)
        other = await pg.evaluate("() => projectStore.find(p => p.name.endsWith('(other device)')).id")
        await ctx_cloud(pg, other); await cloud_wait_idle(pg)
        check('cloud: unlink takes it out of the cloud', str(other) not in gh.remote_projects() and str(other) not in gh.deleted_ids(), gh.remote_projects())
        check('cloud: unlinked project stays on this device without the badge', await pg.evaluate("(id) => projectStore.some(p => p.id === id) && !cloudIsLinked(id)", other) and await pg.locator('.gallery-card[data-id="%s"] .card-cloud' % other).count() == 0)
        await cloud_sync(p2)
        check('cloud: other device keeps its copy, no longer synced', await p2.evaluate("(id) => projectStore.some(p => p.id === id) && !cloudIsLinked(id)", other))
        await p2.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'Edited after unlink'; persistProject(p, null); }", other)
        await cloud_sync(p2)
        check('cloud: edits to an unlinked project are not uploaded', str(other) not in gh.remote_projects())
        NAME = "(id) => (projectStore.find(p => p.id === id) || {}).name"
        pg_name = await pg.evaluate(NAME, other)
        await ctx_cloud(p2, other); await cloud_wait_idle(p2)
        check('relink: linking again uploads it when the cloud has no copy', str(other) in gh.remote_projects() and await p2.evaluate("() => cloudSheetMode !== 'choice'"))
        await cloud_sync(pg)
        check('relink: another device with an unlinked copy leaves it alone', await pg.evaluate(NAME, other) == pg_name and not await pg.evaluate("(id) => cloudIsLinked(id)", other))
        await ctx_cloud(pg, other); await cloud_wait_idle(pg); await pg.wait_for_timeout(300)
        check('relink: different cloud version asks which to keep', await pg.evaluate("() => cloudSheetMode === 'choice' && document.querySelectorAll('#cloud-box .cloud-choice-side img').length === 2"))
        check('relink: nothing was overwritten while asking', await pg.evaluate(NAME, other) == pg_name and str(other) in gh.remote_projects())
        small = await pg.evaluate("() => [...document.querySelectorAll('#cloud-box .cloud-btn')].filter(b => b.getBoundingClientRect().height < 44).length")
        check('relink: choice buttons are 44px+', small == 0, small)
        await pg.locator('#cloud-box button', has_text='DECIDE LATER').click(); await pg.wait_for_timeout(200)
        check('later: sheet closes and the project waits, still linked', await pg.evaluate("(id) => cloudSheetMode === null && cloudIsLinked(id) && cloudState.ask[id] === 'later'", other))
        check('later: card is marked as waiting', '\u26a0' in await pg.locator('.gallery-card[data-id="%s"] .card-cloud' % other).inner_text())
        check('later: gallery bar says a choice is waiting', 'waiting for your choice' in await pg.locator('#galleryCloudBar').inner_text())
        cloud_before = gh.tree_of_head()['pixel-app/projects/%s/project.json' % other]
        await pg.evaluate("(id) => new Promise(r => openProjectFromStore(id, r))", other); await pg.wait_for_timeout(300)
        await pg.evaluate(DRAW, [[[9, 9]], '#00FFFF'])
        await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(400)
        await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'Edited while deciding'; persistProject(p, null); }", other)
        await cloud_wait_idle(pg); await cloud_sync(pg)
        check('later: editing the local copy uploads nothing and does not nag', gh.tree_of_head()['pixel-app/projects/%s/project.json' % other] == cloud_before and await pg.evaluate("() => cloudSheetMode === null"))
        check('later: the local edits are kept', await pg.evaluate(STORED_PIXEL, [other, 9, 9]) == '0,255,255')
        await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", other)
        check('later: long-press offers Choose Cloud Version', 'Choose Cloud Version' in await pg.locator('#ctx-cloud').inner_text())
        await pg.locator('#ctx-cloud').click(); await cloud_wait_idle(pg); await pg.wait_for_timeout(300)
        check('later: choosing reopens the sheet with the edited local copy', await pg.evaluate("() => cloudSheetMode === 'choice'") and 'Edited while deciding' in await pg.locator('#cloud-box').inner_text())
        await pg.locator('#cloud-box button', has_text="USE THE CLOUD").click(); await pg.wait_for_timeout(200); await cloud_wait_idle(pg)
        check("relink: Use the cloud's replaces this device's copy", await pg.evaluate(NAME, other) == 'Edited after unlink' and await pg.evaluate("(id) => cloudIsLinked(id)", other))
        await ctx_cloud(p2, other); await cloud_wait_idle(p2)
        await p2.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'P2 version'; persistProject(p, null); }", other)
        await cloud_sync(pg)
        check('relink: unlinking elsewhere unlinks here but keeps the project', not await pg.evaluate("(id) => cloudIsLinked(id)", other) and await pg.evaluate(NAME, other) == 'Edited after unlink')
        await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'PG version'; persistProject(p, null); }", other)
        await ctx_cloud(pg, other); await cloud_wait_idle(pg)
        await ctx_cloud(p2, other); await cloud_wait_idle(p2); await p2.wait_for_timeout(300)
        check('relink: the other device gets asked too', await p2.evaluate("() => cloudSheetMode === 'choice'"))
        await p2.locator('#cloud-box button', has_text='KEEP BOTH').click(); await p2.wait_for_timeout(200); await cloud_wait_idle(p2)
        names = await p2.evaluate("() => projectStore.map(p => p.name).sort()")
        check('relink: Keep both keeps this one and brings the cloud one in as a copy', 'P2 version' in names and 'PG version (other device)' in names, names)
        check('relink: both versions end up in the cloud', await p2.evaluate("() => projectStore.filter(p => cloudIsLinked(p.id)).length") == len(gh.remote_projects()), gh.remote_projects())
        before = await p2.evaluate("() => projectStore.length")
        await p2.evaluate("() => openCloudSheet('settings')")
        off = p2.locator('#cloud-box .cloud-btn.danger')
        await off.click(); await p2.wait_for_timeout(100)
        check('cloud: disconnect needs a second tap', await p2.evaluate("() => cloudConnected()"))
        await off.click(); await p2.wait_for_timeout(100)
        check('cloud: disconnect forgets the token but keeps projects', await p2.evaluate("() => !cloudConnected() && !appStore.getItem('pixelAppCloudToken') && projectStore.length === " + str(before) + ""))
        check('cloud: device 2 had no page errors', not errs2, errs2[:3])
    finally:
        await ctx2.close()

async def test_cloud_share_links(pg):
    gh = FakeGitHub()
    await pg.context.route('https://api.github.com/**', gh.handle)
    await pg.evaluate(DRAW, [[[3, 4]], '#00FF00'])
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(500)
    pid = await pg.evaluate("() => projectStore[0].id")
    await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); p.name = 'Green dot'; persistProject(p, null); }", pid)
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    await pg.locator('#ctx-share').click()
    await pg.wait_for_function("() => cloudSheetArg && cloudSheetArg.inlineLink")
    check('share: gist button is off until Cloud Sync is connected', await pg.locator('#cloud-box button', has_text='GITHUB GIST').is_disabled())
    await pg.locator('#cloud-box button', has_text='DRAWING INSIDE').click(); await pg.wait_for_timeout(100)
    link = await pg.evaluate("() => cloudSheetArg.link")
    check('share: inline link holds the drawing', '#p=' in link)
    check('share: small drawing fits in a Discord message', len(link) <= 2000 and 'Fits in a Discord' in await pg.locator('#cloud-box').inner_text(), len(link))
    await pg.evaluate("() => closeCloudSheet()")
    ctx2, p2, errs2 = await second_device(pg, gh)
    try:
        await p2.goto(link); await p2.wait_for_timeout(1200)
        check('share: opening the link shows the shared project', 'Green dot' in await p2.locator('#cloud-box').inner_text())
        check('share: preview thumbnail is drawn', await p2.locator('#cloud-box .cloud-incoming-thumb img').count() == 1)
        await p2.locator('#cloud-box button', has_text='OPEN MY COPY').click(); await p2.wait_for_timeout(800)
        check('share: recipient gets their own copy with the pixels', await px(p2, 3, 4) == '#00FF00' and await p2.evaluate("() => currentProjectId === null && currentProjectName === 'Green dot' && !location.hash"))
        await p2.evaluate("() => goToMainMenu()"); await p2.wait_for_timeout(500)
        check('share: the copy joins the recipient gallery', await p2.evaluate("() => projectStore.length === 1 && projectStore[0].name === 'Green dot'"))
        await p2.goto(BASE_URL + APP_FILE + '#p=AAAA'); await p2.wait_for_timeout(900)
        check('share: a broken or cut-off link shows an in-page message', 'cut off' in (await p2.locator('#cloud-box .cloud-err').inner_text()))
        bad = '#p=' + await p2.evaluate("async () => shareCompress(JSON.stringify({version: 7, gridW: 2, gridH: 2, frames: [{layers: [{type: 'pixel', dataURL: 'https://example.com/x.png'}]}]}))")
        await p2.goto(BASE_URL + APP_FILE + bad); await p2.wait_for_timeout(900)
        check('share: links whose images point at other websites are refused', await p2.locator('#cloud-box .cloud-err').count() == 1 and await p2.locator('#cloud-box button', has_text='OPEN MY COPY').count() == 0)
        await cloud_connect_ui(pg); await cloud_wait_idle(pg)
        await pg.evaluate("(id) => openShareSheet(id)", pid)
        await pg.wait_for_function("() => cloudSheetArg && cloudSheetArg.data")
        await pg.locator('#cloud-box button', has_text='GITHUB GIST').click()
        await pg.wait_for_function("() => cloudSheetArg.linkKind === 'gist'")
        glink = await pg.evaluate("() => cloudSheetArg.link")
        check('share: gist link is short', '#gist=' in glink and len(glink) < 200, glink)
        await p2.goto('about:blank'); await p2.goto(glink); await p2.wait_for_timeout(1200)
        txt = await p2.locator('#cloud-box').inner_text()
        check('share: gist link opens without a token and names the sharer', 'Green dot' in txt and 'shared by tester' in txt)
        check('share: recipient had no page errors', not errs2, errs2[:3])
    finally:
        await ctx2.close()

LAYER_ORDER = "() => [...document.querySelectorAll('#layersList .layer-row')].map(r => r.querySelector('.layer-name') ? r.querySelector('.layer-name').innerText : '?')"

async def open_layers_full(pg, n_extra=2):
    for _ in range(n_extra):
        await pg.evaluate("() => addPixelLayer()")
    await pg.evaluate("() => { layers.forEach((l, i) => l.name = 'L' + i); openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }")
    await pg.wait_for_timeout(350)

async def drag_row(pg, from_idx, to_y_fn, hold=True, cancel=False):
    rows = pg.locator('#layersList .layer-row')
    b = await rows.nth(from_idx).bounding_box()
    x, y = b['x'] + b['width'] * 0.75, b['y'] + b['height'] / 2
    await pg.mouse.move(x, y); await pg.mouse.down()
    if hold: await pg.wait_for_timeout(380)
    ty = await to_y_fn()
    steps = 8
    for k in range(1, steps + 1):
        await pg.mouse.move(x, y + (ty - y) * k / steps); await pg.wait_for_timeout(30)
    return x, ty

async def test_layers_drawer_modes(pg):
    await open_layers_full(pg, 1)
    box = await pg.locator('#panel-layers').bounding_box()
    check('layers drawer: sits on the right side', box and box['x'] + box['width'] > 990 and box['x'] > 500, box)
    check('layers drawer: no backdrop covering the canvas', not await pg.evaluate("() => document.getElementById('panelBackdrop').classList.contains('open')"))
    check('layers drawer: full mode shows settings for the selected layer', await pg.locator('#layerSettingsPane .layer-settings-title').count() == 1)
    check('layers drawer: rows have no up/down arrows any more', await pg.evaluate("() => [...document.querySelectorAll('#layersList .layer-row')].every(r => !/\\u2B06|\\u2B07/.test(r.innerText))"))
    check('layers drawer: bin and broom live in the settings', await pg.evaluate("() => /\\u{1F5D1}/u.test(document.getElementById('layerSettingsPane').innerText) && /\\u{1F9F9}/u.test(document.getElementById('layerSettingsPane').innerText)"))
    check('layers drawer: no sideways scrolling', await pg.evaluate("() => { const p = document.getElementById('layersTopPane'); return p.scrollWidth <= p.clientWidth + 1; }"))
    small = await pg.evaluate("() => [...document.querySelectorAll('#panel-layers .layers-icon-btn, #panel-layers .layers-hdr-btn')].filter(b => b.offsetParent && (b.getBoundingClientRect().height < 44)).length")
    check('layers drawer: icon buttons at least 44px tall', small == 0, small)
    await pg.locator('#layersWidthBtn').click(); await pg.wait_for_timeout(300)
    w = (await pg.locator('#panel-layers').bounding_box())['width']
    check('layers drawer: collapses to a thin strip', w < 120, w)
    check('layers drawer: strip hides the settings pane', not await pg.locator('#layersTopPane').is_visible())
    act = pg.locator('#layersList .layer-row.active-layer')
    await act.click(); await pg.wait_for_timeout(300)
    check('layers drawer: tapping the selected thumbnail widens it', not await pg.evaluate("() => isLayersStrip()"))
    check('layers drawer: mode is remembered', await pg.evaluate("() => JSON.parse(appStore.getItem(LAYERS_DRAWER_PREFS_KEY)).mode === 'full'"))

async def test_layers_toolbar_menus(pg):
    await pg.set_viewport_size({'width': 390, 'height': 844}); await pg.wait_for_timeout(200)
    await open_layers_full(pg, 0)
    vis = lambda s: pg.locator(s).is_visible()
    check('layers toolbar: menus start closed', not await vis('#layersAddMenu') and not await vis('#layersMoreMenu'))
    await pg.locator('#layersAddMenuBtn').click()
    check('layers toolbar: Add opens the layer types', await vis('#layersAddMenu') and await pg.locator('#layersAddMenuBtn').get_attribute('aria-expanded') == 'true')
    small = await pg.evaluate("() => [...document.querySelectorAll('#layersToolbar button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44).length")
    check('layers toolbar: every button at least 44px tall', small == 0, small)
    check('layers toolbar: nothing overflows sideways', await pg.evaluate("() => { const t = document.getElementById('layersToolbar'); return t.scrollWidth <= t.clientWidth + 1; }"))
    await pg.locator('#layersMoreMenuBtn').click()
    check('layers toolbar: More replaces Add', await vis('#layersMoreMenu') and not await vis('#layersAddMenu'))
    await pg.locator('#layerSearchOpenBtn').click()
    check('layers toolbar: Search replaces More', await vis('#layerSearchInput') and not await vis('#layersMoreMenu'))
    await pg.locator('#layersAddMenuBtn').click()
    check('layers toolbar: Add replaces Search', await vis('#layersAddMenu') and not await vis('#layerSearchInput'))
    n = await pg.evaluate("() => layers.length")
    await pg.locator('#layersAddMenu button', has_text='Vector').click(); await pg.wait_for_timeout(100)
    check('layers toolbar: picking a type adds it and closes the menu', await pg.evaluate("() => layers.length") == n + 1 and await pg.evaluate("() => activeLayer().type") == 'vector' and not await vis('#layersAddMenu'))
    await pg.locator('#layersMoreMenuBtn').click()
    await pg.evaluate("() => setLayersDrawerMode('strip')"); await pg.wait_for_timeout(300)
    check('layers toolbar: hidden in the strip', not await vis('#layersToolbar'))
    await pg.evaluate("() => setLayersDrawerMode('full')"); await pg.wait_for_timeout(300)
    check('layers toolbar: menu is closed again after the strip', not await vis('#layersMoreMenu'))

async def test_layers_settings_card(pg):
    await open_layers_full(pg, 1)
    blend = pg.locator('#layerSettingsPane select')
    check('layer settings: blend mode reads Normal', await blend.evaluate("s => s.selectedOptions[0].innerText") == 'Normal')
    await blend.select_option('color-dodge')
    check('layer settings: blend mode is stored and reads Color dodge', await pg.evaluate("() => activeLayer().blendMode") == 'color-dodge' and await blend.evaluate("s => s.selectedOptions[0].innerText") == 'Color dodge')
    labels = await pg.evaluate("() => [...document.querySelectorAll('#layerSettingsPane .layer-act')].map(b => b.dataset.label)")
    check('layer settings: every action has a label', labels == ['Transform', 'Duplicate', 'Clear', 'Delete'], labels)
    bin_ = pg.locator('#layerSettingsPane .layer-act.danger')
    await bin_.click()
    check('layer settings: first Delete tap asks to tap again', await pg.evaluate("() => layers.length") == 2 and await bin_.evaluate("b => getComputedStyle(b, '::after').content") == '"Tap again"')
    await bin_.click(); await pg.wait_for_timeout(100)
    check('layer settings: second tap deletes', await pg.evaluate("() => layers.length") == 1)
    check('layer settings: Delete is off for the only layer', await bin_.is_disabled())

async def test_layers_drawer_hides_while_drawing(pg):
    await open_layers_full(pg, 0)
    x1, y1 = await grid_point(pg, 5, 5); x2, y2 = await grid_point(pg, 8, 8); x3, y3 = await grid_point(pg, 12, 12)
    await pg.mouse.move(x1, y1); await pg.mouse.down(); await pg.wait_for_timeout(50)
    check('layers drawer: hides while a stroke is down', await pg.evaluate("() => document.getElementById('panel-layers').classList.contains('stroke-hidden')"))
    await pg.mouse.move(x2, y2); await pg.mouse.up(); await pg.wait_for_timeout(50)
    check('layers drawer: comes back after the stroke', await pg.evaluate("() => openPanelName === 'layers' && !document.getElementById('panel-layers').classList.contains('stroke-hidden')"))
    check('layers drawer: the stroke was drawn', await px(pg, 5, 5) is not None)
    await pg.evaluate("() => setLayersDrawerMode('full')"); await pg.wait_for_timeout(300)
    await pg.locator('#layersMoreMenuBtn').click(); await pg.locator('#layersReturnPrefBtn').click(); await pg.wait_for_timeout(100)
    await pg.mouse.move(x3, y3); await pg.mouse.down(); await pg.mouse.up(); await pg.wait_for_timeout(50)
    check('layers drawer: with the setting off it stays closed', await pg.evaluate("() => openPanelName === null"))

async def test_layers_drawer_closes_after_three_strokes(pg):
    await open_layers_full(pg, 0)
    open_ = "() => openPanelName === 'layers' && !document.getElementById('panel-layers').classList.contains('stroke-hidden')"
    async def stroke(i):
        x, y = await grid_point(pg, 3 + i * 3, 4)
        await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + 10, y + 10); await pg.mouse.up(); await pg.wait_for_timeout(50)
    await stroke(0); await stroke(1)
    check('layers drawer: still comes back after 2 strokes', await pg.evaluate(open_))
    await stroke(2)
    check('layers drawer: fully closes after the 3rd stroke', await pg.evaluate("() => openPanelName === null"))
    await pg.evaluate("() => openPanel('layers')"); await pg.wait_for_timeout(300)
    await stroke(3)
    check('layers drawer: reopening resets the count', await pg.evaluate(open_))

async def test_layers_drag_reorder(pg):
    await open_layers_full(pg, 2)
    before = await pg.evaluate(LAYER_ORDER)
    check('drag: starts as L2, L1, L0 from the top', before == ['L2', 'L1', 'L0'], before)
    async def above_top():
        b = await pg.locator('#layersList .layer-row').nth(0).bounding_box(); return b['y'] + 4
    x, _ = await drag_row(pg, 2, above_top)
    check('drag: a floating copy follows the finger', await pg.locator('.layer-drag-ghost').count() == 1)
    await pg.mouse.up(); await pg.wait_for_timeout(300)
    after = await pg.evaluate(LAYER_ORDER)
    check('drag: bottom layer dropped on top', after == ['L0', 'L2', 'L1'], after)
    check('drag: ghost removed after drop', await pg.locator('.layer-drag-ghost').count() == 0)
    check('drag: one undo step', await pg.evaluate("() => { undo(); renderLayersPanel(); return true; }") and await pg.evaluate(LAYER_ORDER) == ['L2', 'L1', 'L0'], await pg.evaluate(LAYER_ORDER))
    async def below_bottom():
        b = await pg.locator('#layersList .layer-row').nth(2).bounding_box(); return b['y'] + b['height'] - 4
    await drag_row(pg, 0, below_bottom); await pg.mouse.up(); await pg.wait_for_timeout(300)
    after2 = await pg.evaluate(LAYER_ORDER)
    check('drag: top layer dropped at the bottom', after2 == ['L1', 'L0', 'L2'], after2)
    async def far_below():
        b = await pg.locator('#layersListPane').bounding_box(); return b['y'] + b['height'] + 120
    await drag_row(pg, 1, far_below); await pg.mouse.up(); await pg.wait_for_timeout(300)
    after3 = await pg.evaluate(LAYER_ORDER)
    check('drag: dragging past the end of the list lands at the bottom', after3 == ['L1', 'L2', 'L0'], after3)
    b0 = await pg.locator('#layersList .layer-row').nth(0).bounding_box()
    await pg.mouse.move(b0['x'] + b0['width'] * 0.75, b0['y'] + 10); await pg.mouse.down(); await pg.mouse.move(b0['x'] + b0['width'] * 0.75, b0['y'] + 60, steps=4); await pg.mouse.up(); await pg.wait_for_timeout(300)
    check('drag: a quick swipe without holding does not reorder', await pg.evaluate(LAYER_ORDER) == after3)

MASK_SCENE = """() => { const f = frames[activeFrameIndex]; const a = activeLayer(); a.name = 'A'; addPixelLayer(); const b = activeLayer(); b.name = 'B';
    window.__n = n => f.layerTree.find(x => x.layer && x.layer.name === n); window.__o = () => frames[activeFrameIndex].layerTree.map(x => x.layer.name).join(',');
    setActiveLayer(layers.indexOf(a)); addMaskLayer(); activeLayer().name = 'M'; window.__n = n => frames[activeFrameIndex].layerTree.find(x => x.layer && x.layer.name === n);
    window.__t = () => { const t = maskTargetNode(__n('M')); return t ? t.layer.name : null; }; openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); return [__o(), __t()]; }"""

async def test_layers_mask_attach(pg):
    r = await pg.evaluate(MASK_SCENE)
    check('mask attach: a new mask attaches to its layer', r == ['A,M,B', 'A'], r)
    r = await pg.evaluate("() => { performTreeDrop([__n('M')], __n('B'), 'after'); const o = [__o(), __t()]; undo(); return [...o, __o(), __t()]; }")
    check('mask attach: dragging a mask onto another layer attaches it there, undo puts it back', r == ['A,B,M', 'B', 'A,M,B', 'A'], r)
    r = await pg.evaluate("() => { performTreeDrop([__n('A')], __n('B'), 'after'); const o = [__o(), __t()]; undo(); return o; }")
    check('mask attach: dragging a masked layer takes its mask along', r == ['B,A,M', 'A'], r)
    r = await pg.evaluate("() => { performTreeDrop([__n('B')], __n('A'), 'after'); const o = [__o(), __t()]; performTreeDrop([__n('A')], __n('M'), 'after'); return [...o, __o(), __t()]; }")
    check('mask attach: nothing can be dropped between a layer and its mask', r == ['A,M,B', 'A', 'A,M,B', 'A'], r)
    r = await pg.evaluate("() => { setActiveLayer(layers.indexOf(__n('A').layer)); addPixelLayer(); const o = [__o().replace(/Layer \\d+/, 'new'), __t()]; undo(); return o; }")
    check('mask attach: a new layer goes above the mask, not under it', r == ['A,M,new,B', 'A'], r)
    r = await pg.evaluate("() => { performTreeDrop([__n('M')], __n('A'), 'before'); setActiveLayer(layers.indexOf(__n('M').layer)); renderLayersPanel(); const o = [__o(), __t(), document.querySelector('.layer-row.active-layer .layer-type-badge').textContent, !!document.querySelector('.layer-loose-note')]; reorderLayerTreeNode(__n('M'), 1); return [...o, __o(), __t(), !!document.querySelector('.layer-loose-note')]; }")
    check('mask attach: a mask with nothing under it says so, and Move up attaches it', r == ['M,A,B', None, 'mask: not attached', True, 'A,M,B', 'A', False], r)
    r = await pg.evaluate("() => { __n('M').layer.hookedTo = null; renderLayersPanel(); const has = [...document.querySelectorAll('#layerSettingsPane .layer-act')].some(b => b.dataset.label === 'Attach below'); reorderLayerTreeNode(__n('M'), -1); return [has, __o(), __t()]; }")
    check('mask attach: a loose mask above a pixel layer can be attached in place', r == [True, 'A,M,B', 'A'], r)
    r = await pg.evaluate("""() => new Promise(res => { const c = document.createElement('canvas'); c.width = c.height = 8; c.getContext('2d').fillRect(0, 0, 8, 8); const im = new Image();
        im.onload = () => { try { const l = new ReferenceLayer('R', im); addLayer(l); setActiveLayer(layers.indexOf(l)); const ref = l; const n = layers.length; addMaskLayer(); const same = layers.length === n;
            copyReferencesAs([ref], 'mask'); const m = activeLayer(); m.name = 'RM'; res([!same, m.type, m.hookedTo, document.getElementById('appToast').textContent.includes('Not attached yet')]); } catch (e) { res(String(e)); } }; im.src = c.toDataURL(); })""")
    check('mask attach: a picture copied as a mask says it still needs a place', r == [True, 'mask', None, True], r)
    r = await pg.evaluate("() => { performTreeDrop([__n('RM')], __n('B'), 'after'); const t = maskTargetNode(__n('RM')); return t && t.layer.name; }")
    check('mask attach: that mask attaches once dragged above a pixel layer', r == 'B', r)

async def test_layers_new_layer_selected(pg):
    r = await pg.evaluate("() => { const a = activeLayer(); addPixelLayer(); setActiveLayer(0); const out = []; for (const add of [addPixelLayer, addVectorLayer]) { const had = new Set(layers); add(); const n = layers.find(l => !had.has(l)); out.push(activeLayer() === n, layers.indexOf(n)); setActiveLayer(0); } return out; }")
    check('new layer: one added in the middle is the one selected', r == [True, 1, True, 1], r)

STACK_HELP = """() => { window.o = () => frames[0].layerTree.map(x => x.layer.name).join(','); window.n = s => frames[0].layerTree.find(x => x.layer.name === s);
    window.t = s => { const q = maskTargetNode(n(s)); return q ? q.layer.name : null; }; window.ts = () => frames[0].layerTree.filter(isMaskNode).map(x => x.layer.name + '>' + t(x.layer.name)).join(','); }"""

async def test_hook_stack_layers(pg):
    await pg.evaluate(STACK_HELP)
    r = await pg.evaluate("() => { activeLayer().name = 'A'; addPixelLayer(); activeLayer().name = 'B'; setActiveLayer(0); addMaskLayer(); activeLayer().name = 'M1'; addMaskLayer(); activeLayer().name = 'M2'; addClipLayer(); activeLayer().name = 'C'; return [o(), ts()]; }")
    check('stack: adding with a mask selected stacks another on the same layer', r == ['A,M1,M2,C,B', 'M1>A,M2>A,C>A'], r)
    r = await pg.evaluate("() => { setActiveLayer(0); addMaskLayer(); activeLayer().name = 'M3'; addPixelLayer(); const q = [o().replace(/Layer \\d+/, 'P'), ts()]; undo(); return q; }")
    check('stack: adding with the layer selected goes on top, and new layers go above the stack', r == ['A,M1,M2,C,M3,P,B', 'M1>A,M2>A,C>A,M3>A'], r)
    r = await pg.evaluate("() => { const out = []; reorderLayerTreeNode(n('M1'), 1); out.push(o(), ts()); reorderLayerTreeNode(n('M3'), 1); out.push(o(), t('M3')); reorderLayerTreeNode(n('M3'), -1); out.push(o(), t('M3')); return out; }")
    check('stack: Move up and down reorder inside the stack, then hop to the next layer', r == ['A,M2,M1,C,M3,B', 'M2>A,M1>A,C>A,M3>A', 'A,M2,M1,C,B,M3', 'B', 'A,M2,M1,C,M3,B', 'A'], r)
    r = await pg.evaluate("() => { const out = []; reorderLayerTreeNode(n('A'), 1); out.push(o(), ts()); reorderLayerTreeNode(n('B'), 1); out.push(o(), ts()); performTreeDrop([n('A')], n('B'), 'before'); out.push(o(), ts()); undo(); undo(); undo(); out.push(o(), ts()); return out; }")
    stack = 'M2>A,M1>A,C>A,M3>A'
    check('stack: moving or dragging the layer takes the whole stack, undo too', r == ['B,A,M2,M1,C,M3', stack, 'A,M2,M1,C,M3,B', stack, 'A,M2,M1,C,M3,B', stack, 'A,M2,M1,C,M3,B', stack] or r[1::2] == [stack] * 4 and r[0] == 'B,A,M2,M1,C,M3' and r[2] == 'A,M2,M1,C,M3,B', r)
    r = await pg.evaluate("() => { performTreeDrop([n('M1')], n('C'), 'after'); const q = [o(), t('M1')]; performTreeDrop([n('M1')], n('B'), 'after'); return [...q, o(), t('M1')]; }")
    check('stack: dragging a mask inside the stack or onto another layer', r == ['A,M2,C,M1,M3,B', 'A', 'A,M2,C,M3,B,M1', 'B'], r)
    r = await pg.evaluate("() => new Promise(res => buildFramesFromSaveData(JSON.parse(JSON.stringify(currentProjectSaveData('r'))), b => { const l = b[0].layers; res([hookStack(l, 0).map(x => x.name).join(), hookStack(l, 4).map(x => x.name).join()]); }))")
    check('stack: saved and opened again', r == ['M2,C,M3', 'M1'], r)

async def test_hook_stack_draws(pg):
    await pg.evaluate(STAGE_SCENE)
    await pg.evaluate("""() => { setActiveLayer(layers.indexOf(__l2)); const paint = (f) => { const l = activeLayer(); bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=0;x<32;x++) { const v = f(x, y); if (v) l.setU32(x, y, v); } }); l.redrawFromData(); return l; };
        addMaskLayer(); window.__a = paint((x, y) => x < 14 ? packRGBA(0,0,0,255) : 0); addClipLayer(); window.__c = paint((x, y) => y > 16 ? packRGBA(0,255,200,220) : 0); addMaskLayer(); window.__b = paint((x, y) => y > 24 ? packRGBA(0,0,0,255) : y < 8 ? packRGBA(120,120,120,255) : 0); __c.opacity = 0.8; __c.applyVisualState(); }""")
    on, d = await stage_vs_dom(pg)
    check('stack: two masks and a clip draw on the stage and match the DOM layers', on and d <= 12, [on, d])
    r = await pg.evaluate("() => { const l1 = __l1.visible; __l1.visible = false; const g = flattenLayersToCanvas(frames[0].layerTree).getContext('2d'); __l1.visible = l1; const a = (x, y) => [...g.getImageData(x, y, 1, 1).data]; return [a(10, 12)[3], a(20, 28)[3], a(20, 12)[3], a(20, 4)[3], a(20, 20)]; }")
    check('stack: every mask and clip counts in the export', r[0] == 0 and r[1] == 0 and r[2] > 210 and 90 < r[3] < 110 and r[4][1] > 190, r)
    await pg.evaluate("() => { const s = beginEdit(); setActiveLayer(layers.indexOf(__a)); __a.clear(); stageKick(); }")
    on, d = await stage_vs_dom(pg)
    check('stack: editing one of them updates the picture', on and d <= 12, [on, d])
    await pg.evaluate("() => { tZoom(0.25); __c.visible = false; stageKick(); }"); await pg.wait_for_timeout(200)
    check('stack: hiding one and zooming out still draws', await pg.evaluate("() => stage.on && stage.drawn > 0"))

NEST_HELP = """() => { window.fill = (l, f) => { l.clear(); bulkPixelWrite(() => { for (let y=0;y<l.gridH;y++) for (let x=0;x<l.gridW;x++) { const v = f(x, y); if (v) l.setU32(x, y, v); } }); l.redrawFromData(); stageKick(); };
    window.K = packRGBA(0,0,0,255); window.W = packRGBA(255,255,255,255); window.addOn = (kind, target, name) => { setActiveLayer(layers.indexOf(n(target).layer)); addHookedLayer(kind); const l = activeLayer(); l.name = name; if (!isMaskableNode(n(target))) setHookTarget(n(name), n(target)); return l; };
    window.px = (x, y) => [...flattenLayersToCanvas(frames[0].layerTree).getContext('2d').getImageData(x, y, 1, 1).data]; }"""

async def nest_scene(pg):
    await pg.evaluate(STACK_HELP); await pg.evaluate(NEST_HELP)
    await pg.evaluate("() => { const a = activeLayer(); a.name = 'A'; fill(a, () => packRGBA(255,0,0,255)); }")

async def test_hook_nested_pixels(pg):
    await nest_scene(pg)
    r = await pg.evaluate("() => { fill(addOn('clip', 'A', 'C'), (x) => x < 20 ? packRGBA(0,255,0,255) : 0); fill(addOn('mask', 'C', 'CM'), (x, y) => y < 10 ? K : 0); const o = [t('CM'), px(5, 5), px(5, 20), px(25, 5)]; n('CM').layer.visible = false; o.push(px(5, 5)); n('CM').layer.visible = true; n('C').layer.visible = false; o.push(px(5, 20), px(5, 5)); n('C').layer.visible = true; return o; }")
    red, green, blue = [255, 0, 0, 255], [0, 255, 0, 255], [0, 0, 255, 255]
    check('nested: a mask on a clip hides the clip only, not the artwork', r == ['C', red, green, red, green, red, red], r)
    r = await pg.evaluate("() => { fill(addOn('clip', 'C', 'CC'), () => packRGBA(0,0,255,255)); return [px(5, 20), px(25, 20), px(5, 5)]; }")
    check('nested: a clip on a clip paints only where that clip has paint', r[0] == blue and r[1] == red, r)
    on, d = await stage_vs_dom(pg); check('nested: clip chain on the stage matches the DOM layers', on and d <= 12, [on, d])
    await pg.evaluate("() => { deleteLayer(layers.indexOf(n('CC').layer)); deleteLayer(layers.indexOf(n('CM').layer)); deleteLayer(layers.indexOf(n('C').layer)); }")
    r = await pg.evaluate("() => { fill(addOn('mask', 'A', 'M'), (x) => x < 16 ? K : 0); fill(addOn('mask', 'M', 'MM'), (x, y) => y < 10 ? K : 0); const o = [px(5, 5)[3], px(5, 20)[3], px(25, 20)[3]]; n('M').layer.opacity = 0.5; o.push(px(5, 5)[3], px(25, 20)[3]); n('M').layer.opacity = 1; return o; }")
    check('nested: black on a mask of a mask brings the artwork back there', r[:3] == [255, 0, 255] and r[3] == 255 and abs(r[4] - 128) < 3, r)
    r = await pg.evaluate("() => { n('MM').layer.clear(); fill(addOn('clip', 'M', 'MC'), (x, y) => y > 24 ? (x < 16 ? W : K) : 0); return [px(5, 28)[3], px(25, 28)[3], px(5, 5)[3], n('M').layer.getU32(25, 28)]; }")
    check('nested: a clip on a mask paints over it, unpainted parts too, and leaves its pixels alone', r == [255, 0, 0, 0], r)
    r = await pg.evaluate("() => { fill(addOn('mask', 'MC', 'D'), (x) => x < 8 ? K : 0); return [px(5, 28)[3], px(12, 28)[3]]; }")
    check('nested: a third level works', r == [0, 255], r)
    on, d = await stage_vs_dom(pg); check('nested: mask chain on the stage matches the DOM layers', on and d <= 12, [on, d])
    await pg.evaluate("() => { const s = beginEdit(); n('D').layer.clear(); commitEdit(s); }"); on, d = await stage_vs_dom(pg)
    check('nested: editing the deepest one updates the picture', on and d <= 12, [on, d])

async def test_hook_nested_tree(pg):
    await nest_scene(pg)
    r = await pg.evaluate("() => { addPixelLayer(); activeLayer().name = 'B'; addOn('clip', 'A', 'C'); addOn('mask', 'C', 'K'); addOn('mask', 'K', 'J'); addOn('mask', 'A', 'M'); return [o(), ts()]; }")
    check('nested tree: links', r == ['A,C,K,J,M,B', 'C>A,K>C,J>K,M>A'], r)
    r = await pg.evaluate("() => { const out = []; reorderLayerTreeNode(n('C'), 1); out.push(o(), ts()); undo(); performTreeDrop([n('C')], n('B'), 'after'); out.push(o(), ts()); undo(); out.push(o(), ts()); return out; }")
    check('nested tree: moving one carries everything attached to it, undo too', r == ['A,M,C,K,J,B', 'M>A,C>A,K>C,J>K', 'A,M,B,C,K,J', 'M>A,C>B,K>C,J>K', 'A,C,K,J,M,B', 'C>A,K>C,J>K,M>A'], r)
    r = await pg.evaluate("() => { const out = []; reorderLayerTreeNode(n('K'), -1); out.push(o(), ts()); undo(); deleteLayer(layers.indexOf(n('K').layer)); out.push(ts()); undo(); deleteLayer(layers.indexOf(n('C').layer)); out.push(ts()); undo(); out.push(ts()); return out; }")
    check('nested tree: below its target it takes the next one down; deleting hands attachments on', r == ['A,K,J,C,M,B', 'K>A,J>K,C>A,M>A', 'C>A,J>C,M>A', 'K>A,J>K,M>A', 'C>A,K>C,J>K,M>A'], r)
    r = await pg.evaluate("() => new Promise(res => buildFramesFromSaveData(JSON.parse(JSON.stringify(currentProjectSaveData('r'))), b => { const l = b[0].layers; hookStack(l, 0); res(hookFlat(hookStack(l, 0)).map(x => x.name + '>' + l.find(q => q.id === x.hookedTo).name).join()); }))")
    check('nested tree: saved and opened again', r == 'C>A,K>C,J>K,M>A', r)
    r = await pg.evaluate("() => { clearLayerTreeSelection(); ['A','C','K','J','M'].forEach(s => selectTreeNode(n(s), true)); duplicateSelectedItems(); const a = frames[0].layerTree, at = a.findIndex(x => x.layer.name === 'A copy'); const q = attachedMaskNodes(a[at]).map(x => x.layer.name + '>' + maskTargetNode(x).layer.name).join(); undo(); addFrame(true); const l = frames[1].layers; const s = hookFlat(hookStack(l, 0)).length; return [q, s]; }")
    check('nested tree: duplicating layers or a frame keeps the links', r == ['C copy>A copy,K copy>C copy,J copy>K copy,M copy>A copy', 4], r)

async def test_hook_nested_menu(pg):
    await nest_scene(pg)
    await pg.evaluate("() => { addOn('clip', 'A', 'C'); setActiveLayer(0); addMaskLayer(); activeLayer().name = 'M'; openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(300)
    sel = pg.locator('#layerHookTarget')
    check('nested menu: new masks go on the base layer, and the menu lists everything below', await sel.evaluate("e => [e.selectedOptions[0].textContent, [...e.options].map(o => o.textContent).join()]") == ['A', 'A,C (clip)'])
    n0 = await pg.evaluate("() => undoStack.length"); await sel.select_option(label='C (clip)')
    r = await pg.evaluate("() => { const q = s => parseFloat([...document.querySelectorAll('.layer-row')].find(x => x.querySelector('.layer-name').textContent === s).style.paddingLeft); const b = document.getElementById('layerHookTarget').getBoundingClientRect(), p = document.getElementById('panel-layers').getBoundingClientRect(); return [t('M'), undoStack.length, q('M') > q('C'), b.height >= 44 && b.right <= p.right && b.left >= p.left]; }")
    check('nested menu: picking a clip attaches to it in one undo step, indents the row and fits', r == ['C', n0 + 1, True, True], r)
    await pg.evaluate("() => undo()"); check('nested menu: undo', await pg.evaluate("() => t('M')") == 'A')

async def test_refmask_nested(pg):
    await ref_mask_scene(pg); await drag_grid(pg, (8, 16), (24, 16))
    await pg.evaluate(STACK_HELP); await pg.evaluate(NEST_HELP)
    r = await pg.evaluate("""() => { __ref.name = 'R'; __m.name = 'M'; const a = (x, y) => { __ref.syncMask(true); return __ref.ctx.getImageData(x, y, 1, 1).data[3]; }; const at = a(320, 320); const k = addOn('mask', 'M', 'K'); const o = [at, k.refSpace, k.gridW, refMaskOwner(k) === __ref]; fill(k, x => x < 400 ? K : 0); o.push(a(320, 320), a(440, 320));
        const c = addOn('clip', 'M', 'C'); o.push(c.refSpace); fill(c, (x, y) => y < 100 ? K : 0); o.push(a(440, 50), a(440, 200), a(320, 50)); return o; }""")
    check('ref nested: a mask and a clip on a reference mask use the picture pixels and work', r == [0, True, 640, True, 255, 0, True, 0, 255, 255], r)
    r = await pg.evaluate("() => { setHookTarget(n('C'), n('R')); const o = [n('C').layer.refSpace, n('C').layer.gridW]; undo(); o.push(n('C').layer.refSpace); return o; }")
    check('ref nested: a clip moved from the mask to the picture goes back to the canvas grid, undo too', r == [False, 32, True], r)
    r = await pg.evaluate("() => new Promise(res => buildFramesFromSaveData(JSON.parse(JSON.stringify(currentProjectSaveData('r'))), b => { const l = b[0].layers, i = l.findIndex(x => x.type === 'reference'); res(hookFlat(hookStack(l, i)).map(x => x.name + x.refSpace + x.gridW).join()); }))")
    check('ref nested: saved and opened again', r == 'Mtrue640,Ctrue640,Ktrue640', r)
    await pg.evaluate("() => { ['M','K','C'].forEach(s => deleteLayer(layers.indexOf(n(s).layer))); fill(addOn('clip', 'R', 'P'), () => packRGBA(0,255,0,255)); fill(addOn('mask', 'P', 'Q'), (x, y) => y < 16 ? K : 0); }"); await pg.wait_for_timeout(300)
    r = await pg.evaluate(READ_PNG, {'refs': 'export', 'k': 1, 'at': [[15, 10], [15, 22]]})
    img = await screen_px(pg, [await grid_screen(pg, 15, 10), await grid_screen(pg, 15, 22)])
    check('ref nested: a mask on a clip on a reference, on screen and exported', r[-1][:3] == [0, 255, 0] and r[-2][:3] != [0, 255, 0] and img[1][1] > 240 and img[1][0] < 20 and not (img[0][1] > 240 and img[0][0] < 20), [r, img])

async def test_layers_type_labels(pg):
    await pg.evaluate(MASK_SCENE); await pg.wait_for_timeout(350)
    for w in (340, 281, 200, 150):
        r = await pg.evaluate("""w => { layersDrawerPrefs.width = w; applyLayersDrawerPrefs(); renderLayersPanel(); return [...document.querySelectorAll('#layersList .layer-row')].map(row => { const b = row.querySelector('.layer-type-badge'), n = row.querySelector('.layer-name'), q = b.getBoundingClientRect(), k = n.getBoundingClientRect(), o = row.getBoundingClientRect();
            return [b.textContent, q.width > 0 && q.height > 0 && q.right <= o.right && q.bottom <= o.bottom, k.width > 4, k.bottom <= q.top + 1 || k.right <= q.left + 1]; }); }""", w)
        check(f'labels: type and name both readable at {w}px', [x[0] for x in r] == ['pixel', '\u2193 mask', 'pixel'] and all(all(x[1:]) for x in r), r)
    r = await pg.evaluate("() => { setLayersDrawerMode('strip'); return [...document.querySelectorAll('#layersList .layer-row')].map(row => [row.querySelector('.layer-type-badge').getBoundingClientRect().width > 0, row.querySelector('.layer-name').getBoundingClientRect().width]); }")
    check('labels: the strip shows the type without the name', all(x == [True, 0] for x in r), r)

async def test_layers_duplicate_reachable(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(300)
    await pg.locator('#layerDuplicateBtn').click(); await pg.wait_for_timeout(200)
    check('dup: layer settings DUPLICATE copies the active layer and selects the copy', await pg.evaluate("() => layers.length === 2 && activeLayer().name === 'Layer 1 copy'"))
    await pg.evaluate("() => undo()")
    check('dup: one undo removes the copy', await pg.evaluate("() => layers.length === 1"))
    await pg.locator('#layerSelectBtn').click(); await pg.wait_for_timeout(300)
    hit = await pg.evaluate("""() => { const b = [...document.querySelectorAll('#layerSelectionActions button')].find(b => b.textContent.includes('Duplicate')); const r = b.getBoundingClientRect();
        const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return el === b || b.contains(el); }""")
    check('dup: Select mode DUPLICATE is on screen and not covered', hit)
    check('dup: add-layer buttons hidden while selecting', await pg.evaluate("() => getComputedStyle(document.querySelector('.layers-icon-grid')).display === 'none'"))

async def test_layers_drag_into_group_and_cancel(pg):
    await open_layers_full(pg, 1)
    await pg.evaluate("() => { addEmptyGroup(); const f = frames[activeFrameIndex]; const g = f.layerTree.find(n => n.kind === 'group'); g.name = 'G'; renderLayersPanel(); }")
    await pg.wait_for_timeout(200)
    names = await pg.evaluate(LAYER_ORDER)
    gi = names.index('G')
    li = len(names) - 1
    async def on_group():
        b = await pg.locator('#layersList .layer-row').nth(gi).bounding_box(); return b['y'] + b['height'] / 2
    await drag_row(pg, li, on_group); await pg.wait_for_timeout(500)
    check('drag: hovering over a group highlights it', await pg.locator('#layersList .layer-row.drop-inside').count() == 1)
    await pg.mouse.up(); await pg.wait_for_timeout(300)
    inside = await pg.evaluate("() => { const g = frames[activeFrameIndex].layerTree.find(n => n.kind === 'group'); return g ? g.children.map(n => n.layer && n.layer.name) : null; }")
    check('drag: layer dropped inside the group', inside == ['L0'], inside)
    order0 = await pg.evaluate(LAYER_ORDER)
    async def top():
        b = await pg.locator('#layersList .layer-row').nth(0).bounding_box(); return b['y'] + 4
    await drag_row(pg, len(order0) - 1, top)
    await pg.evaluate("() => document.dispatchEvent(new PointerEvent('pointercancel', { pointerId: 1, bubbles: true }))")
    await pg.wait_for_timeout(100)
    await pg.mouse.up(); await pg.wait_for_timeout(200)
    check('drag: a cancelled drag changes nothing', await pg.evaluate(LAYER_ORDER) == order0, await pg.evaluate(LAYER_ORDER))
    check('drag: a cancelled drag leaves no ghost or shifted rows', await pg.evaluate("() => !document.querySelector('.layer-drag-ghost') && [...document.querySelectorAll('#layersList .layer-row')].every(r => !r.style.transform) && treeDragState === null"))
    async def top2():
        b = await pg.locator('#layersList .layer-row').nth(0).bounding_box(); return b['y'] + 4
    cur = await pg.evaluate(LAYER_ORDER)
    await drag_row(pg, cur.index('L0'), top2); await pg.mouse.up(); await pg.wait_for_timeout(300)
    out = await pg.evaluate("() => frames[activeFrameIndex].layerTree.find(n => n.kind === 'group').children.length")
    check('drag: layer dragged back out of the group', out == 0, [out, await pg.evaluate(LAYER_ORDER), order0])

async def test_layers_debug_on_top(pg):
    await open_layers_full(pg, 0)
    await pg.locator('#debugFab').click(); await pg.wait_for_timeout(300)
    check('debug: opening Debug keeps the layers drawer open', await pg.evaluate("() => openPanelName === 'layers' && drawerOpenName === 'debug'"))
    z = await pg.evaluate("() => [getComputedStyle(document.getElementById('debugDrawer')).zIndex, getComputedStyle(document.getElementById('panel-layers')).zIndex].map(Number)")
    check('debug: drawer sits above the layers drawer', z[0] > z[1], z)
    fz = await pg.evaluate("() => Number(getComputedStyle(document.getElementById('debugFab')).zIndex)")
    check('debug: debug button sits above every drawer', fz > z[0], fz)
    await pg.evaluate("() => { closeDrawer(); openDrawer('tools'); }")
    b = await pg.locator('#debugFab').bounding_box()
    hit = await pg.evaluate("([x, y]) => document.elementFromPoint(x, y) && document.elementFromPoint(x, y).id", [b['x'] + 20, b['y'] + 20])
    check('debug: debug button still tappable with the tools drawer open', hit == 'debugFab', hit)

async def test_layers_back_to_strip_and_done(pg):
    await open_layers_full(pg, 0)
    x1, y1 = await grid_point(pg, 4, 4)
    await pg.mouse.move(x1, y1); await pg.mouse.down(); await pg.mouse.up(); await pg.wait_for_timeout(100)
    check('layers drawer: after a stroke it comes back as the strip', await pg.evaluate("() => isLayersStrip() && openPanelName === 'layers'"))
    await pg.evaluate("() => { setLayersDrawerMode('full'); toggleLayerSelectionMode(); }"); await pg.wait_for_timeout(200)
    hdr = pg.locator('#layersQuickAddBtn')
    check('selection mode: header button becomes a blue Done', await hdr.inner_text() == 'Done' and await pg.evaluate("() => document.getElementById('layersQuickAddBtn').classList.contains('done')"))
    done = pg.locator('#layerSelectionDoneBtn')
    db = await done.bounding_box()
    check('selection mode: big Done button at the top of the actions', db and db['height'] >= 44 and await done.is_visible(), db)
    await hdr.click(); await pg.wait_for_timeout(200)
    check('selection mode: header Done leaves selection mode', await pg.evaluate("() => !layerSelectionMode") and await hdr.inner_text() == '＋')

async def test_drawer_splits_collapse_on_phone(pg):
    await pg.set_viewport_size({'width': 390, 'height': 844}); await pg.wait_for_timeout(200)
    await open_layers_full(pg, 0)
    h = pg.locator('#layersSplitHandle')
    await pg.locator('#layersDrawerHeader .layers-drawer-title').click(); await pg.wait_for_timeout(500)
    hb = await h.bounding_box()
    check('split: collapses to a 20px strip after tapping elsewhere', hb and abs(hb['height'] - 20) < 1.5, hb)
    await pg.mouse.move(hb['x'] + hb['width'] / 2, hb['y'] + 6); await pg.mouse.down(); await pg.mouse.up(); await pg.wait_for_timeout(400)
    hb2 = await h.bounding_box()
    check('split: tapping the strip opens it to 44px', hb2 and abs(hb2['height'] - 44) < 1.5, hb2)
    await pg.evaluate("() => { closePanel(); openDrawer('debug'); }"); await pg.wait_for_timeout(500)
    check('split: debug drawer divider uses the same collapsing split', await pg.evaluate("() => document.getElementById('debugDrawerSplitHandle').classList.contains('cdsplit')"))
    db = await pg.locator('#debugDrawerSplitHandle').bounding_box()
    check('split: debug divider is 44px or a 20px strip', db and (abs(db['height'] - 20) < 1.5 or abs(db['height'] - 44) < 1.5), db)
    await pg.set_viewport_size({'width': 1000, 'height': 800})

async def test_palette_drag_swaps(pg):
    await pg.evaluate("() => { openPanel('colors'); ['#111111','#222222','#333333','#444444','#555555'].forEach(c => createSwatch(c)); }")
    await pg.wait_for_timeout(200)
    before = await pg.evaluate(SWATCHES)
    i1, i2 = before.index('#111111'), before.index('#444444')
    await pg.evaluate("() => handleManageClick()"); await pg.wait_for_timeout(100)
    check('palette: edit mode shows delete badges', await pg.locator('#palette .swatch-wrapper .delete-badge').first.is_visible())
    shape = await pg.evaluate("() => { const w = document.querySelector('#palette .swatch-wrapper'); const cs = getComputedStyle(w); return [cs.borderTopLeftRadius, getComputedStyle(w.querySelector('.swatch')).borderTopLeftRadius, cs.animationName]; }")
    check('palette: swatches are rounded squares that wiggle in edit mode', shape == ['22%', '20%', 'wiggle'], shape)
    await pg.evaluate("() => { const p = document.getElementById('panel-colors'); p.scrollTop = p.scrollHeight; }")
    w = pg.locator('#palette .swatch-wrapper')
    a = await w.nth(i1).bounding_box(); b = await w.nth(i2).bounding_box()
    await pg.mouse.move(a['x'] + a['width'] / 2, a['y'] + a['height'] / 2); await pg.mouse.down()
    await pg.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, steps=4); await pg.mouse.up(); await pg.wait_for_timeout(100)
    check('palette: a quick swipe (scroll) does not start a drag or swap', await pg.evaluate(SWATCHES) == before and await pg.locator('.swatch-drag-ghost').count() == 0 and await pg.locator('#palette .swatch-wrapper.dragging').count() == 0)
    await pg.mouse.move(a['x'] + a['width'] / 2, a['y'] + a['height'] / 2); await pg.mouse.down(); await pg.wait_for_timeout(320)
    check('palette: holding a swatch still picks it up', await pg.locator('#palette .swatch-wrapper.dragging').count() == 1)
    await pg.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, steps=8); await pg.wait_for_timeout(50)
    check('palette: target swatch is highlighted', await pg.locator('#palette .swatch-wrapper.swap-target').count() == 1)
    await pg.mouse.up(); await pg.wait_for_timeout(100)
    after = await pg.evaluate(SWATCHES)
    expect = list(before); expect[i1], expect[i2] = expect[i2], expect[i1]
    check('palette: the two colours swap and nothing else moves', after == expect, [before, after])
    check('palette: drag ghost removed', await pg.locator('.swatch-drag-ghost').count() == 0)
    check('palette: a big Done button shows while rearranging', await pg.locator('#paletteDoneBtn').is_visible())
    await pg.evaluate("() => { for (let i = 0; i < 160; i++) createSwatch('#' + (0x100000 + i * 4099).toString(16).slice(-6).toUpperCase()); let el = document.getElementById('palette'); while (el && !(el.scrollHeight > el.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(el).overflowY))) el = el.parentElement; if (el) el.scrollTop = el.scrollHeight; }")
    await pg.wait_for_timeout(150)
    vis = await pg.evaluate("() => { const b = document.getElementById('paletteDoneBtn'), r = b.getBoundingClientRect(), el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return r.top >= 0 && r.bottom <= innerHeight && (el === b || b.contains(el)); }")
    check('palette: Done stays on screen after scrolling down a long palette', vis)
    await pg.locator('#paletteDoneBtn').click(); await pg.wait_for_timeout(100)
    check('palette: Done leaves rearrange mode', await pg.evaluate("() => !isEditing") and not await pg.locator('#paletteDoneBtn').is_visible())

async def test_file_button_top(pg):
    box = await pg.locator('#tab-file').bounding_box()
    check('file button: floats at the top-left', box and box['y'] < 80 and box['x'] < 80, box)
    check('file button: at least 44px tall', box and box['height'] >= 44, box)
    await pg.locator('#tab-file').click(); await pg.wait_for_timeout(300)
    check('file button: opens the File panel', await pg.evaluate("() => openPanelName === 'file'"))

async def gappy_square(pg):
    pts = [[i, 10] for i in range(10, 31) if not 19 <= i <= 21] + [[i, 30] for i in range(10, 31)] + \
          [[10, i] for i in range(10, 31)] + [[30, i] for i in range(10, 31)]
    await pg.evaluate(DRAW, [pts, '#000000'])

async def test_fill_close_gaps(pg):
    await gappy_square(pg)
    r = await pg.evaluate("""() => { const s = buildBucketSample(activeLayer());
        bucketGapClose = 0; const leak = computeBucketMask(s, 20, 20).count;
        bucketGapClose = 2; const m = computeBucketMask(s, 20, 20); bucketGapClose = 0;
        let outside = 0; for (let y = 0; y < gridH; y++) for (let x = 0; x < gridW; x++)
            if (bucketPartHas(m, x, y) && (x < 10 || x > 30 || y < 10 || y > 30)) outside++;
        return {leak, held: m.count, outside}; }""")
    check('fill: without close-gaps the fill leaks out', r['leak'] > 361, r)
    check('fill: close-gaps 2px keeps it inside (19x19 = 361)', r['held'] == 361, r)
    check('fill: close-gaps leaks nothing outside the square', r['outside'] == 0, r)

async def test_fill_tap_and_undo(pg):
    await gappy_square(pg)
    await pg.evaluate("() => { handleToolBtn('bucket'); selectedColor = '#FF0000'; bucketGapClose = 2; }")
    await tap(pg, 20, 20)
    check('fill tap: inside filled', await px(pg, 20, 20) == '#FF0000')
    check('fill tap: outside untouched', await px(pg, 2, 2) is None)
    await pg.evaluate("() => undo()")
    check('fill tap: one undo removes the fill', await px(pg, 20, 20) is None)

async def test_fill_hold_threshold(pg):
    await pg.evaluate("() => { handleToolBtn('bucket'); selectedColor = '#00FF00'; }")
    x, y = await grid_point(pg, 16, 16)
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.wait_for_timeout(450)
    await pg.mouse.move(x + 60, y, steps=4); await pg.wait_for_timeout(100)
    hud = await pg.evaluate("() => { const h = document.getElementById('bucketThresholdHud'); return h ? h.style.display : 'none'; }")
    check('fill hold: threshold HUD shows after holding still', hud == 'block', hud)
    await pg.mouse.up(); await pg.wait_for_timeout(150)
    check('fill hold: release commits the fill', await px(pg, 16, 16) == '#00FF00')
    check('fill hold: preview and HUD hidden after release', await pg.evaluate("() => document.getElementById('shapePreview').style.display === 'none' && document.getElementById('bucketThresholdHud').style.display === 'none'"))

async def test_fill_swipe(pg):
    pts = [[c, y] for c in (10, 21) for y in range(32)]
    await pg.evaluate(DRAW, [pts, '#000000'])
    await pg.evaluate("() => { handleToolBtn('bucket'); selectedColor = '#00AA00'; }")
    a = await grid_point(pg, 3, 16); b = await grid_point(pg, 28, 16)
    await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move(*b, steps=12); await pg.mouse.up()
    await pg.wait_for_timeout(150)
    got = [await px(pg, 3, 2), await px(pg, 15, 2), await px(pg, 28, 2), await px(pg, 10, 2)]
    check('fill swipe: all three areas filled', got[:3] == ['#00AA00'] * 3, got)
    check('fill swipe: the lines crossed are not recoloured', got[3] == '#000000', got)
    await pg.evaluate("() => undo()")
    check('fill swipe: one undo removes the whole swipe', await px(pg, 3, 2) is None and await px(pg, 28, 2) is None)

FILL_SCENE = """() => { const l = activeLayer(), s = beginEdit(); let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
    bulkPixelWrite(() => { for (let n = 0; n < 60; n++) { const x0 = rnd() * gridW | 0, y0 = rnd() * gridH | 0, x1 = rnd() * gridW | 0, y1 = rnd() * gridH | 0, c = n % 5 ? 0xff000000 : 0xff2050e0;
        const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)); for (let i = 0; i <= steps; i++) { if (rnd() < 0.004) { i += 3; continue; } l.setU32(Math.round(x0 + (x1 - x0) * i / steps), Math.round(y0 + (y1 - y0) * i / steps), c); } }
        for (let n = 0; n < 25; n++) { const cx = rnd() * gridW | 0, cy = rnd() * gridH | 0, r = 8 + rnd() * 120 | 0; for (let a = 0; a < 6.3; a += 0.5 / r) l.setU32(Math.round(cx + r * Math.cos(a)), Math.round(cy + r * Math.sin(a)), 0xff000000); } });
    commitEdit(s); }"""
FILL_SAME = """([pts, combos]) => { const out = []; const smp = buildBucketSample(activeLayer());
    for (const [gap, eight, grow] of combos) { bucketGapClose = gap; bucket8Way = eight; bucketGrow = grow;
        for (const [x, y] of pts) { const a = computeBucketMask(smp, x, y), b = computeBucketMask(smp, x, y, undefined, 1 << 20);
            let miss = 0; bucketEach(a, (px, py) => { if (!bucketPartHas(b, px, py)) miss++; });
            out.push([gap, eight, grow, x, y, a.count, b.count, miss, a.w, a.h]); } }
    bucketGapClose = 0; bucket8Way = false; bucketGrow = 0; return out; }"""

async def test_fill_window_matches_whole(pg):
    await pg.evaluate(TILE_OPEN, [1500, 1300]); await pg.wait_for_timeout(300)
    await pg.evaluate(FILL_SCENE)
    pts = [[5, 5], [750, 650], [1490, 1290], [300, 1100], [1200, 200], [40, 700]]
    rows = await pg.evaluate(FILL_SAME, [pts, [[0, False, 0], [2, False, 0], [0, True, 1], [3, True, 2]]])
    bad = [r for r in rows if r[5] != r[6] or r[7]]
    check('fill window: windowed fill = whole-picture fill (gaps 0/2/3, 4/8-way, grow 0-2, 6 seeds)', not bad and len(rows) == 24, bad or rows[:3])
    check('fill window: some fills stay inside a window smaller than the picture', any(r[8] * r[9] < 1500 * 1300 for r in rows), [r[8:] for r in rows])
    r = await pg.evaluate("""() => { const l = activeLayer(), s = beginEdit(); for (let x = 600; x <= 640; x++) { l.setU32(x, 600, 0xff000000); l.setU32(x, 640, 0xff000000); } for (let y = 600; y <= 640; y++) { l.setU32(600, y, 0xff000000); l.setU32(640, y, 0xff000000); } commitEdit(s);
        const m = computeBucketMask(buildBucketSample(l), 620, 620); showBucketPreview(m); const c = document.getElementById('shapePreview'); const out = [m.count, m.w, m.h, c.width, c.height, parseFloat(c.style.left) / scale]; hideShapePreview(); return out; }""")
    check('fill window: a small closed shape fills in a 1024 window, preview canvas is window-sized and placed on it', 0 < r[0] <= 39 * 39 and r[1] == 1024 and r[2] == 1024 and r[3] == 1024 and r[5] == 620 - 512, r)
    r = await pg.evaluate("""() => { bucketGlobal = true; const l = activeLayer(), smp = buildBucketSample(l), m = computeBucketMask(smp, 3, 3); bucketGlobal = false;
        const u = l.regionU32(0, 0, gridW, 1); let row0 = 0; for (let x = 0; x < gridW; x++) if (!u[x]) row0++;
        let n0 = 0; bucketEach({ parts: m.parts.filter(p => p.y0 === 0) }, (x, y) => { if (y === 0) n0++; });
        let empty = 0; for (let y = 0; y < gridH; y += 7) { const r = l.regionU32(0, y, gridW, 1); for (let x = 0; x < gridW; x++) if (!r[x]) empty++; }
        let got = 0; bucketEach(m, (x, y) => { if (y % 7 === 0) got++; });
        return [m.parts.every(p => p.w <= 256 && p.h <= 256), n0 === row0, got === empty, m.parts.some(p => p.mask === BUCKET_ONES)]; }""")
    check('fill window: global fill works tile by tile and matches every empty pixel', all(r), r)
    r = await pg.evaluate("""() => { const l = activeLayer(); const sel = new SelMask(); sel.fillRect(0, 0, 99, 99); setSelectionRaw(sel, sel.count, sel.bounds());
        const m = computeBucketMask(buildBucketSample(l), 5, 5); let out = 0; bucketEach(m, (x, y) => { if (x > 99 || y > 99) out++; }); setSelectionRaw(null, 0, null); return [m.count > 0, out]; }""")
    check('fill window: a fill stays inside the selection', r == [True, 0], r)

async def test_selection_tiles(pg):
    await pg.evaluate("() => { const l = activeLayer(); for (let x = 4; x < 12; x++) for (let y = 4; y < 12; y++) l.plot(x, y, '#FF0000'); l.plot(20, 20, '#FF0000'); }")
    r = await pg.evaluate("""() => { wandFuzzy = false; wandGlobal = false; pixelSelectionMode = 'replace'; performWandSelection(5, 5);
        const a = [wandSelection instanceof SelMask, wandSelectionCount, JSON.stringify(selection)];
        pixelSelectionMode = 'add'; performWandSelection(20, 20); a.push(wandSelectionCount);
        pixelSelectionMode = 'subtract'; performLassoSelection([{x: 4, y: 4}, {x: 8, y: 4}, {x: 8, y: 12}, {x: 4, y: 12}]); a.push(wandSelectionCount, wandSelection.get(5, 5), wandSelection.get(9, 5));
        undo(); a.push(wandSelectionCount); undo(); a.push(wandSelectionCount); redo(); redo(); a.push(wandSelectionCount); pixelSelectionMode = 'replace'; return a; }""")
    check('selection: wand / add / lasso subtract on tile masks, undo and redo', r == [True, 64, '{"x0":4,"y0":4,"x1":11,"y1":11}', 65, 33, 0, 1, 65, 64, 33], r)
    await pg.evaluate("() => { tZoom(8); }")
    await pg.wait_for_timeout(300)
    info = await pg.evaluate("() => { const o = document.getElementById('selectionOverlay'); return [o.style.display, o.parentElement.id, o.width === Math.round(innerWidth * (devicePixelRatio || 1))]; }")
    check('selection: overlay is one screen-sized canvas over the viewport', info == ['block', 'viewport', True], info)
    c = await screen_px(pg, [await grid_screen(pg, 10, 6), await grid_screen(pg, 2, 2)])
    check('selection: tint shows on selected pixels only', c[0][2] > c[0][1] + 10 and abs(c[1][2] - c[1][1]) < 8, c)
    r = await pg.evaluate("() => { selectedColor = '#00FF00'; fillWholeSelection(); const l = activeLayer(); const a = [l.pixelData[10][6], l.pixelData[5][5], l.pixelData[20][20]]; undo(); performWandDelete(); a.push(l.pixelData[10][6], l.pixelData[5][5], wandSelectionCount); return a; }")
    check('selection: fill selection and delete pixels use the tile mask', r == ['#00FF00', '#FF0000', '#00FF00', None, '#FF0000', 0], r)
    await pg.evaluate("() => { const l = activeLayer(); l.plot(1, 1, '#123456'); }")
    r = await pg.evaluate("""() => { const sel = new SelMask(); sel.fillRect(0, 0, 3, 3); setSelectionRaw(sel, sel.count, sel.bounds()); const snap = selectionSnapshot();
        wandSelection.set(0, 0, 0); return [snap.mask.get(0, 0), wandSelection.get(0, 0), snap.mask.count, wandSelection.count]; }""")
    check('selection: snapshots share tiles but copy on write', r == [1, 0, 16, 15], r)
    await pg.evaluate("() => setSelectionRaw(null, 0, null)")
    await pg.wait_for_timeout(100)
    check('selection: overlay hidden with no selection', await pg.evaluate("() => document.getElementById('selectionOverlay').style.display === 'none'"))

async def test_selection_big_canvas(pg):
    await pg.evaluate(TILE_OPEN, [4096, 4096]); await pg.wait_for_timeout(400)
    r = await pg.evaluate("""() => { const l = activeLayer(), s = beginEdit(); for (let x = 3000; x < 3100; x++) l.setU32(x, 3050, 0xff0000ff); commitEdit(s);
        const t0 = performance.now(); wandFuzzy = false; wandGlobal = false; pixelSelectionMode = 'replace'; performWandSelection(10, 10);
        const a = [wandSelectionCount, wandSelection.tiles.size, JSON.stringify(selection)]; performWandSelection(3050, 3050); a.push(wandSelectionCount, wandSelection.tiles.size, JSON.stringify(selection));
        return a.concat([Math.round(performance.now() - t0)]); }""")
    check('big selection: wand on a 4096 canvas, whole-canvas and small selections', r[0] == 4096 * 4096 - 100 and r[1] == 256 and r[3] == 100 and r[4] == 2 and r[5] == '{"x0":3000,"y0":3050,"x1":3099,"y1":3050}', r)
    await pg.evaluate("() => { performWandSelection(10, 10); tZoom(ZOOM_STEPS[0]); }")
    await pg.wait_for_timeout(400)
    r = await pg.evaluate("() => { const o = document.getElementById('selectionOverlay'); return [o.style.display, o.width <= Math.round(innerWidth * (devicePixelRatio || 1)), selOv.L, selOv.tint.size]; }")
    check('big selection: zoomed out the overlay draws small tile copies, no whole-picture canvas', r[0] == 'block' and r[1] and r[2] >= 2 and 0 < r[3] <= 256, r)
    r = await pg.evaluate("""() => { selectedColor = '#00FF00'; const l = activeLayer(), s = beginEdit(); fillWholeSelection(); commitEdit(s);
        const a = [l.tiles.size, l.pixelData[0][0], l.pixelData[3050][3050]]; undo(); setSelectionRaw(null, 0, null); return a; }""")
    check('big selection: fill whole selection on 4096', r == [256, '#00FF00', '#0000FF'] or r[1] == '#00FF00', r)

# Baseline for the resize rework: how applyCanvasResize behaves today.
async def test_resize_anchor_top_left(pg):
    await pg.evaluate(DRAW, [[[0, 0], [31, 31]], '#ABCDEF'])
    await pg.evaluate("() => applyCanvasResize(40, 36, 0, 0)")
    ok = await pg.evaluate("() => gridW === 40 && gridH === 36")
    check('resize: grows to 40x36', ok)
    check('resize: top-left anchor keeps pixel at (0,0)', await px(pg, 0, 0) == '#ABCDEF')
    check('resize: and the far pixel at (31,31)', await px(pg, 31, 31) == '#ABCDEF')
    await pg.evaluate("() => undo()")
    check('resize: undo restores 32x32 with the pixels', await pg.evaluate("() => gridW === 32 && gridH === 32") and await px(pg, 0, 0) == '#ABCDEF')

async def test_resize_anchor_centre(pg):
    await pg.evaluate(DRAW, [[[0, 0]], '#ABCDEF'])
    await pg.evaluate("() => applyCanvasResize(40, 40, .5, .5)")
    check('resize: centre anchor shifts by half the growth (4,4)', await px(pg, 4, 4) == '#ABCDEF' and await px(pg, 0, 0) is None)

async def test_resize_crop(pg):
    await pg.evaluate(DRAW, [[[2, 2], [20, 20]], '#ABCDEF'])
    await pg.evaluate("() => applyCanvasResize(16, 16, 0, 0)")
    check('resize: shrinking crops to 16x16', await pg.evaluate("() => gridW === 16 && gridH === 16"))
    check('resize: crop keeps pixels inside', await px(pg, 2, 2) == '#ABCDEF')
    await pg.evaluate("() => undo()")
    check('resize: undo brings back the cropped pixel', await px(pg, 20, 20) == '#ABCDEF')

async def test_resize_sheet(pg):
    await pg.evaluate("() => openResizeCanvasSheet(false)")
    check('resize sheet: opens', await pg.evaluate("() => document.getElementById('resize-canvas-modal').classList.contains('open')"))
    await pg.evaluate("() => { setResizeDimension('w', 48); setResizeDimension('h', 24); }")
    await pg.locator('#resize-apply-btn').click(); await pg.wait_for_timeout(200)
    check('resize sheet: apply resizes to 48x24', await pg.evaluate("() => gridW === 48 && gridH === 24"))
    check('resize sheet: closes after apply', await pg.evaluate("() => !document.getElementById('resize-canvas-modal').classList.contains('open')"))

# ---------------------------------------------------------------- resize screen (V2_0)
async def rs_point(pg, gx, gy):
    """Screen position of grid point (gx, gy) on the resize screen."""
    return await pg.evaluate(f"""() => {{ const b = document.getElementById('rsCanvas').getBoundingClientRect();
        const [x, y] = rsToScreen({gx}, {gy}); return [b.left + x, b.top + y]; }}""")

async def rs_drag(pg, a, b):
    await pg.mouse.move(*(await rs_point(pg, *a))); await pg.mouse.down()
    await pg.mouse.move(*(await rs_point(pg, *b)), steps=8); await pg.mouse.up()
    await pg.wait_for_timeout(60)

async def rs_open_from_file_panel(pg):
    await pg.locator('#tab-file').click(); await pg.wait_for_timeout(250)
    await pg.locator('#fileResizeBtn').click(); await pg.wait_for_timeout(250)

RECT = "() => [RS.rect.x, RS.rect.y, RS.rect.w, RS.rect.h]"
SCREEN_OPEN = "() => RS.open"

async def test_resize_offset_engine(pg):
    await pg.evaluate(DRAW, [[[0, 0]], '#ABCDEF'])
    await pg.evaluate("() => applyCanvasResizeOffset(40, 40, 5, 3)")
    check('offset engine: old (0,0) lands at (5,3)', await px(pg, 5, 3) == '#ABCDEF' and await px(pg, 0, 0) is None)
    await pg.evaluate("() => applyCanvasResizeOffset(40, 40, -5, -3)")
    check('offset engine: same size, shifted back (negative offset crops top/left)', await px(pg, 0, 0) == '#ABCDEF')
    await pg.evaluate("() => { undo(); undo(); }")
    check('offset engine: undo twice restores 32x32', await pg.evaluate("() => gridW === 32 && gridH === 32") and await px(pg, 0, 0) == '#ABCDEF')

async def test_resize_screen_grow_edge(pg):
    await rs_open_from_file_panel(pg)
    check('screen: File panel button opens it', await pg.evaluate(SCREEN_OPEN))
    check('screen: rectangle starts as the canvas', await pg.evaluate(RECT) == [0, 0, 32, 32])
    await rs_drag(pg, (32, 16), (40.2, 16))
    check('screen: dragging the right handle grows to 40 x 32', await pg.evaluate(RECT) == [0, 0, 40, 32], await pg.evaluate(RECT))
    sz = await pg.evaluate("() => document.getElementById('rsSize').textContent")
    check('screen: info shows the new size', sz == '40 \u00d7 32', repr(sz))
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(200)
    check('screen: confirm (no crop) applies in one tap', await pg.evaluate("() => gridW === 40 && gridH === 32"))
    check('screen: from the editor it returns to the editor', not await pg.evaluate(SCREEN_OPEN) and await pg.evaluate("() => document.getElementById('pixel-canvas-screen').style.display !== 'none'"))

async def test_resize_screen_draw_outside(pg):
    await pg.evaluate(DRAW, [[[0, 0]], '#ABCDEF'])
    await rs_open_from_file_panel(pg)
    await rs_drag(pg, (-4.1, -4.1), (36.1, 36.1))
    check('screen: drawing outside makes a new 40 x 40 rectangle at (-4,-4)', await pg.evaluate(RECT) == [-4, -4, 40, 40], await pg.evaluate(RECT))
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(200)
    check('screen: confirm adds 4 px on every side', await pg.evaluate("() => gridW === 40 && gridH === 40") and await px(pg, 4, 4) == '#ABCDEF')

async def test_resize_screen_move_inside(pg):
    await rs_open_from_file_panel(pg)
    await rs_drag(pg, (16, 16), (21, 13))
    check('screen: dragging inside moves the rectangle', await pg.evaluate(RECT) == [5, -3, 32, 32], await pg.evaluate(RECT))

async def test_resize_screen_crop_two_taps(pg):
    await pg.evaluate(DRAW, [[[2, 2], [30, 30]], '#ABCDEF'])
    await rs_open_from_file_panel(pg)
    await rs_drag(pg, (32, 32), (16.1, 16.1))
    check('screen: corner drag shrinks to 16 x 16', await pg.evaluate(RECT) == [0, 0, 16, 16], await pg.evaluate(RECT))
    check('screen: info warns about the crop', 'crops 1 px' in await pg.locator('#rsDetail').inner_text(), await pg.locator('#rsDetail').inner_text())
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(100)
    label = await pg.locator('#rsConfirmBtn').inner_text()
    check('screen: first tap on a crop only arms ("tap again")', 'TAP AGAIN' in label and await pg.evaluate("() => gridW === 32"), label)
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(200)
    check('screen: second tap crops to 16 x 16', await pg.evaluate("() => gridW === 16 && gridH === 16") and await px(pg, 2, 2) == '#ABCDEF')
    await pg.evaluate("() => undo()")
    check('screen: one undo brings the cropped pixel back', await px(pg, 30, 30) == '#ABCDEF')

async def test_resize_screen_discard(pg):
    await rs_open_from_file_panel(pg)
    await rs_drag(pg, (32, 16), (50.2, 16))
    await pg.locator('#rsDiscardBtn').click(); await pg.wait_for_timeout(150)
    check('screen: discard closes it and changes nothing', not await pg.evaluate(SCREEN_OPEN) and await pg.evaluate("() => gridW === 32 && gridH === 32"))

MAIN_VIEW = "() => { const r = container.getBoundingClientRect(), s = tView().k; return [s, r.left + r.width / 2 - gridW * s / 2, r.top + r.height / 2 - gridH * s / 2]; }"

def same_view(a, b): return abs(a[0] / b[0] - 1) < 0.005 and abs(a[1] - b[1]) < 1.5 and abs(a[2] - b[2]) < 1.5

async def test_resize_screen_keeps_view(pg):
    seen = "() => { const v = rsViewOnScreen(); return [v.s, v.x + RS.rect.x * v.s, v.y + RS.rect.y * v.s]; }"
    move = "() => { RS.view.s *= 1.37; RS.view.ox -= 60; RS.view.oy += 35; rsDraw(); }"
    await rs_open_from_file_panel(pg); await pg.evaluate(move)
    want = await pg.evaluate(seen)
    await pg.locator('#rsDiscardBtn').click(); await pg.wait_for_timeout(200)
    got = await pg.evaluate(MAIN_VIEW)
    check('screen: discard leaves the canvas where it was on the resize screen', same_view(got, want), (got, want))
    await pg.evaluate("() => layoutAll()")
    check('screen: the view survives a later layout', same_view(await pg.evaluate(MAIN_VIEW), want))
    p = await grid_point(pg, 7.5, 9.5)
    await pg.evaluate("() => { selectedColor = '#123456'; }")
    await pg.mouse.click(*p); await pg.wait_for_timeout(150)
    check('screen: drawing lands on the right pixel at the kept zoom', await px(pg, 7, 9) == '#123456')
    await rs_open_from_file_panel(pg); await pg.evaluate(move)
    await pg.evaluate("() => { RS.rect = {x: -4, y: -6, w: 40, h: 42}; rsAfterRectChange(); }")
    want = await pg.evaluate(seen)
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(200)
    got = await pg.evaluate(MAIN_VIEW)
    check('screen: confirm shows no size toast', not await pg.evaluate("() => document.body.innerText.includes('Canvas is now')"))
    check('screen: confirm leaves the new canvas exactly on the rectangle', same_view(got, want) and await pg.evaluate("() => gridW === 40 && gridH === 42"), (got, want))

async def test_resize_screen_animations(pg):
    before = await pg.evaluate(MAIN_VIEW)
    s0 = await pg.evaluate("() => { enterResizeScreen('editor'); const v = rsViewOnScreen(); return {mode: RS.anim && RS.anim.mode, hs: RS.anim && RS.anim.hs, ap: RS.anim && RS.anim.ap, v: [v.s, v.x, v.y]}; }")
    check('rs anim: handles and outline start from nothing', s0['mode'] == 'in' and s0['hs'] == 0 and s0['ap'] == 0, s0)
    check('rs anim: opens at the zoom and position you were at', same_view(s0['v'], before), (s0['v'], before))
    peak = await pg.evaluate("() => new Promise(r => { let mx = 0; const t0 = performance.now(); (function w(){ if (RS.anim) mx = Math.max(mx, RS.anim.hs); if (performance.now() - t0 < 750) requestAnimationFrame(w); else r(mx); })(); })")
    check('rs anim: handles pop with a little overshoot, then the intro ends', peak > 1.02 and await pg.evaluate("() => RS.anim === null && RS.open"), peak)
    check('rs anim: bars slid into place', await pg.evaluate("() => ['rsHint', 'rsBar'].every(i => getComputedStyle(document.getElementById(i)).transform === 'none') && getComputedStyle(document.getElementById('rsStage')).opacity === '1'"))
    r = await pg.evaluate("""() => { const c = document.getElementById('rsCanvas'), x = c.getContext('2d'), d = window.devicePixelRatio || 1, v = RS.view, w = gridW * v.s, h = gridH * v.s;
      const at = (px, py) => { const p = x.getImageData(Math.round(px * d) - 3, Math.round(py * d) - 3, 6, 6).data; let t = 0; for (let i = 0; i < p.length; i += 4) t += p[i + 2] - p[i]; return t / 36; };
      const sides = () => [at(v.ox + w * .25, v.oy), at(v.ox + w, v.oy + h * .25), at(v.ox + w * .75, v.oy + h), at(v.ox, v.oy + h * .75), at(v.ox + w * .75, v.oy), at(v.ox + w * .25, v.oy + h)];
      const out = {}; for (const [k, a] of [['none', {mode: 'in', hs: 1, ap: 0}], ['half', {mode: 'in', hs: 1, ap: .5}], ['leaving', {mode: 'out', hs: 1, ap: .5}], ['full', null]]) { RS.anim = a; rsDraw(); out[k] = sides(); } return out; }""")
    check('rs anim: the blue outline fades all round at once, in and out', min(r['full']) > 60 and max(r['none']) < 5 and all(0.35 * f < x < 0.65 * f for k in ('half', 'leaving') for x, f in zip(r[k], r['full'])), r)
    await pg.evaluate("() => { RS.rect = {x: 0, y: 0, w: 40, h: 36}; rsAfterRectChange(); rsConfirm(); }")
    out = await pg.evaluate("() => ({open: RS.open, mode: RS.anim && RS.anim.mode, disp: document.getElementById('resizeScreen').style.display, w: gridW, pe: getComputedStyle(document.getElementById('resizeScreen')).pointerEvents})")
    check('rs anim: confirm resizes at once while the exit plays, without blocking taps', out == {'open': False, 'mode': 'out', 'disp': 'flex', 'w': 40, 'pe': 'none'}, out)
    await pg.wait_for_timeout(1000)
    check('rs anim: hidden and cleaned up after the exit', await pg.evaluate("() => document.getElementById('resizeScreen').style.display === 'none' && !RS.closing && !RS.anim && !RS.art"))
    await pg.evaluate("() => { enterResizeScreen('editor'); rsDiscard(); enterResizeScreen('editor'); }"); await pg.wait_for_timeout(900)
    check('rs anim: reopening during the exit stays open', await pg.evaluate("() => RS.open && document.getElementById('resizeScreen').style.display === 'flex' && !RS.closing && !!RS.art"))
    await pg.evaluate("() => rsDiscard()"); await pg.wait_for_timeout(900)
    await pg.emulate_media(reduced_motion='reduce')
    r = await pg.evaluate("() => { enterResizeScreen('editor'); const a = RS.anim; rsDiscard(); return [a, document.getElementById('resizeScreen').style.display]; }")
    check('rs anim: Reduce Motion skips it all', r == [None, 'none'], r)
    await pg.emulate_media(reduced_motion='no-preference')
    await pg.set_viewport_size({'width': 390, 'height': 700}); await pg.wait_for_timeout(200)
    await pg.evaluate("() => keepCanvasView({s: 14, x: -20, y: 90})")
    start = await pg.evaluate("() => { enterResizeScreen('editor'); return RS.view.s; }")
    await pg.wait_for_timeout(800)
    r = await pg.evaluate("() => { const v = RS.view, a = RS.rect; return [v.ox, v.oy, RS.cssW - v.ox - a.w * v.s, RS.cssH - v.oy - a.h * v.s, v.s]; }")
    check('rs anim: when the canvas does not fit, it glides out from your view until every handle is reachable', abs(start - 14) < 0.1 and min(r[:4]) > 43 and r[4] < 14, (start, r))

RS_GREY = "([x, y]) => { const d = window.devicePixelRatio || 1, v = RS.view; return document.getElementById('rsCanvas').getContext('2d').getImageData(Math.floor((v.ox + x * v.s) * d), Math.floor((v.oy + y * v.s) * d), 1, 1).data[0]; }"

async def test_checker_stays_put(pg):
    r = await pg.evaluate("() => [4, 1, 0.5, 0.49, 0.3, 0.2, 0.1, 0.01].map(z => [z, checkerSquare(z)])")
    check('checker: squares double when zoomed out, never under 4 screen px', all(q * z >= 4 - 1e-6 and q % 8 == 0 for z, q in r) and [q for z, q in r[:4]] == [8, 8, 8, 16], r)
    await pg.evaluate("() => { applyCanvasResizeOffset(1024, 1024, 0, 0); enterResizeScreen('editor'); }"); await pg.wait_for_timeout(900)
    out = []
    for z in (0.3, 0.33, 0.4, 0.45):
        await pg.evaluate("(z) => { RS.view = { s: z, ox: RS.cssW / 2 - 600 * z, oy: RS.cssH / 2 - 600 * z }; rsDraw(); }", z)
        out.append([await pg.evaluate(RS_GREY, [600 + dx, 600 + dy]) for dx, dy in ((0, 0), (16, 0), (0, 16), (16, 16))])
    check('checker: the resize screen zoomed out keeps every square on the same part of the canvas', all(o == out[0] for o in out) and out[0][0] != out[0][1] and out[0][0] == out[0][3], out)
    await pg.evaluate("() => exitResizeScreen(true)")
    await pg.evaluate("() => { applyCanvasResizeOffset(64, 64, 0, 0); setCamera({ x: 32, y: 32, zoom: 5, rot: 0 }); }"); await pg.wait_for_timeout(150)
    ca, cb = await checker_rgbs(pg)
    look = lambda c: [near_rgb(q, ca) for q in c]
    at = [(4, 4), (12, 4), (20, 12), (28, 28), (36, 20)]
    before = look(await screen_px(pg, [await grid_screen(pg, x, y) for x, y in at]))
    for dom in (False, True):
        await pg.evaluate("(d) => { stageForceDom = d; applyCanvasResizeOffset(67, 69, 3, 5); stageKick(); }", dom); await pg.wait_for_timeout(200)
        after = look(await screen_px(pg, [await grid_screen(pg, x + 3, y + 5) for x, y in at]))
        check('checker: growing the top-left leaves it on the same part of the drawing' + (' (DOM layers)' if dom else ''), after == before and True in before and False in before, [before, after])
        await pg.evaluate("() => { undo(); stageKick(); }"); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => [checkerAt.x, checkerAt.y]")
        check('checker: undoing the resize puts it back' + (' (DOM layers)' if dom else ''), r == [0, 0], r)
    await pg.evaluate("() => { stageForceDom = false; applyCanvasResizeOffset(67, 69, 3, 5); enterResizeScreen('editor'); }"); await pg.wait_for_timeout(900)
    r = await pg.evaluate("() => [RS.gridAt.x, RS.gridAt.y]")
    check('checker: the resize screen opens with the same pattern as the editor', r == [3, 5], r)
    await pg.evaluate("() => { exitResizeScreen(true); startNewProjectFromGallery(32, 32); }"); await pg.wait_for_timeout(200)
    check('checker: a new project starts it at the corner', await pg.evaluate("() => checkerAt.x === 0 && checkerAt.y === 0"))

async def test_resize_from_view_panel(pg):
    await pg.set_viewport_size({'width': 390, 'height': 700})
    await pg.evaluate("() => { window.__calls = []; const f = openResizeFor; openResizeFor = (...a) => { __calls.push(a.join()); return f(...a); }; }")
    await rs_open_from_file_panel(pg)
    check('view resize: the File button opens the screen', await pg.evaluate(SCREEN_OPEN))
    await pg.locator('#rsDiscardBtn').click(); await pg.wait_for_timeout(200)
    await pg.evaluate("() => openPanel('view')"); await pg.wait_for_timeout(250)
    note = await pg.evaluate("() => { const n = document.getElementById('viewResizeNote'); return [/MediBang/.test(n.textContent), n.getClientRects().length]; }")
    check('view resize: the MediBang note sits on one line beside Canvas Size', note == [True, 1], note)
    box = await pg.locator('#viewResizeBtn').bounding_box()
    await pg.locator('#viewResizeBtn').click(); await pg.wait_for_timeout(350)
    check('view resize: the View button opens the same screen, no toast', await pg.evaluate("() => RS.open && document.getElementById('appToast').style.display !== 'block'"))
    check('view resize: both buttons make the same call, and it is a 44 px target', await pg.evaluate("() => __calls.length === 2 && __calls[0] === __calls[1]") and box['height'] >= 43.9, box)
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(200)
    check('view resize: Confirm closes it', not await pg.evaluate(SCREEN_OPEN))
    await pg.evaluate("() => { resizePrefs.opens = 'sheet'; saveResizePrefs(); openResizeFromEditor(); }"); await pg.wait_for_timeout(250)
    check('view resize: follows the "opens" setting too', await pg.locator('#resize-canvas-modal').is_visible() and not await pg.evaluate(SCREEN_OPEN))
    await pg.evaluate("() => { closeResizeCanvasSheet(false); resizePrefs.opens = 'screen'; saveResizePrefs(); }")

async def test_transform_keeps_view(pg):
    await new_canvas(pg)
    await pg.evaluate(DRAW, [[[x, y] for x in range(4, 8) for y in range(4, 8)], '#AA0000'])
    before = await pg.evaluate(MAIN_VIEW)
    await pg.evaluate("() => xfOpen()"); await pg.wait_for_timeout(700)
    await pg.evaluate("() => xfCancel()"); await pg.wait_for_timeout(900)
    check('xf view: closing without moving the view changes nothing', await pg.evaluate(MAIN_VIEW) == before)
    for how in ('xfCancel()', 'xfNudge(1, 0); xfDone()'):
        await pg.evaluate("() => xfOpen()"); await pg.wait_for_timeout(700)
        b = await pg.locator('#xfCanvas').bounding_box()
        await pg.mouse.move(b['x'] + b['width'] * 0.4, b['y'] + b['height'] * 0.45)
        for _ in range(3): await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(40)
        want = await pg.evaluate("() => { const v = xfViewOnScreen(); return [v.s, v.x, v.y]; }")
        await pg.evaluate("() => { " + how + "; }"); await pg.wait_for_timeout(900)
        got = await pg.evaluate(MAIN_VIEW)
        check('xf view: ' + how.split(' ')[-1] + ' leaves the canvas where it was on the Transform screen', same_view(got, want) and want[0] > before[0] * 1.3, (got, want))
        before = got

STRAIGHT = "() => tView().rot === 0 && document.getElementById('rotationLabel').textContent === '0\u00B0' && getComputedStyle(document.getElementById('rotationResetFab')).display === 'none'"

async def test_resize_screen_resets_rotation(pg):
    for btn in ('#rsDiscardBtn', '#rsConfirmBtn'):
        await pg.evaluate("() => { tRot(37); }")
        await rs_open_from_file_panel(pg)
        if btn == '#rsConfirmBtn': await pg.evaluate("() => { RS.rect = {x: -4, y: -6, w: 40, h: 42}; rsAfterRectChange(); }")
        want = await pg.evaluate("() => { const v = rsViewOnScreen(); return [v.s, v.x + RS.rect.x * v.s, v.y + RS.rect.y * v.s]; }")
        await pg.locator(btn).click(); await pg.wait_for_timeout(200)
        got = await pg.evaluate(MAIN_VIEW)
        check('screen: ' + btn + ' straightens a rotated canvas and keeps the view', await pg.evaluate(STRAIGHT) and same_view(got, want), (got, want))

async def test_transform_resets_rotation(pg):
    await new_canvas(pg)
    await pg.evaluate(DRAW, [[[x, y] for x in range(4, 8) for y in range(4, 8)], '#AA0000'])
    for how in ('xfCancelBtn', 'xfDoneBtn'):
        for moved in (False, True):
            await pg.evaluate("() => { tRot(37); }")
            await pg.evaluate("() => xfOpen()"); await pg.wait_for_timeout(700)
            if moved:
                b = await pg.locator('#xfCanvas').bounding_box()
                await pg.mouse.move(b['x'] + b['width'] * 0.4, b['y'] + b['height'] * 0.45)
                for _ in range(3): await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(40)
            want = await pg.evaluate("() => { const v = xfViewOnScreen(); return [v.s, v.x, v.y]; }")
            await pg.locator('#' + how).click(); await pg.wait_for_timeout(900)
            got = await pg.evaluate(MAIN_VIEW)
            check('xf view: ' + how + (' after zooming' if moved else '') + ' straightens a rotated canvas and keeps the view', await pg.evaluate(STRAIGHT) and same_view(got, want), (got, want))

async def test_resize_hint_clear_of_debug(pg):
    for w, h in ((393, 760), (320, 568)):
        await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(100)
        for how in ('editor', 'new'):
            await pg.evaluate("h => enterResizeScreen(h)", how); await pg.wait_for_timeout(800)
            r = await pg.evaluate("() => { const g = document.createRange(); g.selectNodeContents(document.getElementById('rsHint')); const f = document.getElementById('debugFab').getBoundingClientRect(), t = [...g.getClientRects()], b = document.getElementById('rsHint').getBoundingClientRect(); return { hit: t.some(q => q.right > f.left && q.left < f.right && q.bottom > f.top && q.top < f.bottom), inside: t.every(q => q.left >= 0 && q.bottom <= b.bottom), lines: t.length, fab: f.width }; }")
            check('screen: hint text is clear of the debug button (' + how + ', ' + str(w) + ' px)', r['fab'] == 44 and not r['hit'] and r['inside'], r)
            await pg.evaluate("() => exitResizeScreen(true)")

async def test_resize_screen_lock_ratio(pg):
    await rs_open_from_file_panel(pg)
    await pg.locator('#rsLockBtn').click()
    await rs_drag(pg, (32, 16), (48.2, 16))
    check('screen: lock ratio, right edge to 48 makes 48 x 48', (await pg.evaluate(RECT))[2:] == [48, 48], await pg.evaluate(RECT))

async def test_resize_screen_snap(pg):
    await rs_open_from_file_panel(pg)
    await pg.locator('#rsSnapBtn').click()
    await rs_drag(pg, (32, 16), (46.8, 16))
    check('screen: snap pulls 47 to the common size 48', (await pg.evaluate(RECT))[2] == 48, await pg.evaluate(RECT))
    await pg.locator('#rsLockBtn').click()  # lock at 48:32 = 3:2
    await rs_drag(pg, (48, 16), (63.6, 16))
    r = await pg.evaluate(RECT)
    check('screen: snap + lock: width snaps to 64, height follows the ratio (43)', r[2:] == [64, 43], r)
    check('screen: info says the height is off a common size', 'height not a common size' in await pg.locator('#rsDetail').inner_text())

async def test_resize_screen_second_finger_guard(pg):
    await rs_open_from_file_panel(pg)
    x, y = await rs_point(pg, 32, 16)
    r = await pg.evaluate("""([x, y]) => { const c = document.getElementById('rsCanvas');
        const ev = (type, id, cx, cy) => c.dispatchEvent(new PointerEvent(type, {pointerId: id, clientX: cx, clientY: cy, bubbles: true, pointerType: 'touch', isPrimary: id === 1}));
        ev('pointerdown', 1, x, y); ev('pointermove', 1, x + 120, y);
        const mid = [RS.rect.w];
        ev('pointerdown', 2, x - 200, y + 80);
        const after = [RS.rect.x, RS.rect.y, RS.rect.w, RS.rect.h];
        ev('pointerup', 2, x - 200, y + 80); ev('pointerup', 1, x + 120, y);
        return {mid, after}; }""", [x, y])
    check('screen: one finger was mid-drag', r['mid'][0] > 32, r)
    check('screen: a second finger puts the rectangle back (stray touch guard)', r['after'] == [0, 0, 32, 32], r)

async def test_resize_screen_numbers_button(pg):
    await rs_open_from_file_panel(pg)
    await pg.locator('#rsNumbersBtn').click(); await pg.wait_for_timeout(150)
    check('numbers: opens the sheet on top of the screen', await pg.evaluate("() => document.getElementById('resize-canvas-modal').classList.contains('open')"))
    await pg.evaluate("() => { setResizeDimension('w', 48); setResizeDimension('h', 24); }")
    await pg.locator('.resize-anchor-btn[data-anchor="0,0"]').click()
    await pg.locator('#resize-apply-btn').click(); await pg.wait_for_timeout(150)
    check('numbers: apply moves the rectangle, not the canvas', await pg.evaluate(RECT) == [0, 0, 48, 24] and await pg.evaluate("() => gridW === 32"), await pg.evaluate(RECT))
    check('numbers: screen still open afterwards', await pg.evaluate(SCREEN_OPEN))

async def test_resize_portrait_sprite_use_sheet(pg):
    for prof in ('portrait', 'sprite'):
        r = await pg.evaluate(f"""() => {{ const keep = selectedProfile; selectedProfile = '{prof}';
            openResizeFor('auto', 'editor');
            const out = {{screen: RS.open,
                          sheet: document.getElementById('resize-canvas-modal').classList.contains('open')}};
            closeResizeCanvasSheet(false); selectedProfile = keep; return out; }}""")
        check(f'profiles: {prof} gets the number sheet, not the new screen', r == {'screen': False, 'sheet': True}, r)

async def test_resize_prefs(pg):
    await pg.evaluate("() => { resizePrefs.opens = 'sheet'; saveResizePrefs(); }")
    await pg.locator('#tab-file').click(); await pg.wait_for_timeout(250)
    await pg.locator('#fileResizeBtn').click(); await pg.wait_for_timeout(200)
    check('prefs: "opens: number sheet" makes the File button open the sheet', await pg.evaluate("() => document.getElementById('resize-canvas-modal').classList.contains('open')") and not await pg.evaluate(SCREEN_OPEN))
    await pg.evaluate("() => { closeResizeCanvasSheet(false); resizePrefs.opens = 'screen'; resizePrefs.both = true; saveResizePrefs(); }")
    check('prefs: "both items" shows the second File button', await pg.locator('#fileResizeNumbersBtn').is_visible())
    check('prefs: "both items" shows the second long-press item', await pg.evaluate("() => document.getElementById('ctx-resize-numbers').style.display !== 'none'"))
    await pg.evaluate("() => { resizePrefs.both = false; saveResizePrefs(); }")

async def test_gallery_example_project(pg):
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    n = await pg.evaluate("() => projectStore.length")
    await pg.locator('.example-card').first.click(); await pg.wait_for_timeout(900)
    check('example: opens with its three layers', await pg.evaluate("() => gridW === 32 && layers.map(l => l.name).join() === 'Sky,Hills,Mushroom' && layers[2].pixelData[14][11] === '#E0364C'"))
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    check('example: looking without drawing saves nothing', await pg.evaluate("() => projectStore.length") == n)
    await pg.locator('.example-card').first.click(); await pg.wait_for_timeout(900)
    await pg.evaluate(DRAW, [[[0, 0]], '#ABCDEF'])
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    check('example: drawing on it saves a project of its own', await pg.evaluate("() => projectStore.length") == n + 1)
    await pg.locator('.example-card').first.click(); await pg.wait_for_timeout(900)
    check('example: the example itself never changes', await pg.evaluate("() => layers[2].pixelData[0][0] !== '#ABCDEF' && currentProjectId === null"))

async def test_beta_own_storage(pg):
    ctx = await pg.context.browser.new_context()
    await ctx.add_init_script(CLASSIC_INIT)
    try:
        p = await ctx.new_page()
        count = "() => new Promise(r => { const q = indexedDB.open('pixelAppProjects'); q.onsuccess = () => { const a = q.result.transaction('meta').objectStore('meta').getAll(); a.onsuccess = () => { q.result.close(); r(a.result.map(m => m.name).sort()); }; }; })"
        await p.goto(BASE_URL + 'Pixel_Art_App.html'); await p.wait_for_timeout(1200)
        await p.evaluate("""() => new Promise(r => openProjectFromSaveData(JSON.parse(JSON.stringify(EXAMPLE_PROJECTS[0].data)), {}, () => {
            saveCurrentStateToStore(null, 'One'); saveCurrentStateToStore(null, 'Two');
            localStorage.setItem('pixelAppKrtDots', '0'); localStorage.setItem('pixelAppCloudToken', 'main-token'); setTimeout(r, 500); }))""")
        await p.goto(BASE_URL + APP_FILE); await p.wait_for_timeout(2000)
        check('own storage: main projects are copied on the first launch', await p.evaluate("() => projectStore.map(p => p.name).sort().join()") == 'One,Two')
        check('own storage: a copied project opens', await p.evaluate("() => new Promise(r => openProjectFromStore(projectStore[0].id, () => r(layers.length === 3 && layers[2].pixelData[14][11] === '#E0364C')))"))
        check('own storage: settings are copied, cloud sign-in is not', await p.evaluate("() => appStore.getItem('pixelAppKrtDots') === '0' && !cloud.token"))
        await p.evaluate("() => { projectStore.slice().forEach(q => deleteProjectRecord(q.id)); projectStore = []; saveCurrentStateToStore(null, 'Beta only'); }"); await p.wait_for_timeout(500)
        check('own storage: deleting and saving in the beta leaves the main app alone', await p.evaluate(count) == ['One', 'Two'])
        await p.reload(); await p.wait_for_timeout(2000)
        check('own storage: the copy happens only once', await p.evaluate("() => projectStore.map(p => p.name).join()") == 'Beta only')
        await p.goto(BASE_URL + 'Pixel_Art_App.html'); await p.wait_for_timeout(1500)
        check('own storage: the main app still has its own gallery and sign-in', await p.evaluate("() => projectStore.length === 2 && cloud.token === 'main-token'"))
    finally:
        await ctx.close()

async def test_tiled_previews_iphone(pg):
    r = await pg.evaluate("""async () => {
      const W = 2959, H = 1948, C = CanvasRenderingContext2D.prototype;
      gridW = W; gridH = H; layers.forEach(l => shiftLayerForCanvas(l, 0, 0)); syncLayersAfterCanvasSize(); layoutAll();
      const l = layers[0], blocks = [];
      for (let j = 0; j < 8; j++) for (let i = 0; i < 12; i++) blocks.push([i * 246 + 60, j * 243 + 60, '#' + ((40 + i * 17) * 65536 + (30 + j * 26) * 256 + 90).toString(16).padStart(6, '0')]);
      for (const [x, y, c] of blocks) for (let b = 0; b < 100; b++) for (let a = 0; a < 100; a++) l.setU32(x + a, y + b, packColor(c));
      l.redrawFromData();
      const rc = document.createElement('canvas'); rc.width = rc.height = 40; const rx = rc.getContext('2d'); rx.fillStyle = '#ff00ff'; rx.fillRect(0, 0, 40, 40);
      const im = new Image(); im.src = rc.toDataURL(); await im.decode();
      const ref = new ReferenceLayer('ref', im); ref.gx = 0; ref.gy = 0; ref.gw = 40; ref.gh = 40; addLayer(ref); reindexDom(); setActiveLayer(0);
      const od = C.drawImage, op = C.putImageData, og = C.getImageData, waiting = new Map(); let late = 0;
      C.drawImage = function (src, ...a) { if (src instanceof HTMLCanvasElement) waiting.set(src, this.canvas); return od.call(this, src, ...a); };
      C.putImageData = function (...a) { if (waiting.has(this.canvas)) late++; return op.apply(this, a); };
      C.getImageData = function (...a) { for (const [s, d] of waiting) if (d === this.canvas) waiting.delete(s); return og.apply(this, a); };
      const wrong = (cv, k, ox = 0, oy = 0) => { const g = cv.getContext('2d'); let n = 0; for (const [x, y, c] of blocks) { const X = Math.floor((x + 50 - ox) * k), Y = Math.floor((y + 50 - oy) * k); if (X < 1 || Y < 1 || X >= cv.width - 1 || Y >= cv.height - 1) continue; const p = og.call(g, X, Y, 1, 1).data, v = parseInt(c.slice(1), 16); if (Math.abs(p[0] - (v >> 16)) > 3 || Math.abs(p[1] - (v >> 8 & 255)) > 3 || p[3] !== 255) n++; } return n; };
      const out = {}, tree = frames[activeFrameIndex].layerTree;
      const run = (name, f) => { late = 0; waiting.clear(); const bad = f(); out[name] = [bad, late]; };
      run('layer thumbnail', () => { const c = pixelLayerPreview(l, 400); return wrong(c, 400 / W); });
      run('gallery thumbnail', () => { const c = treeThumbnailCanvas(tree, W, H, null, 400); return wrong(c, 400 / W); });
      run('export strip', () => wrong(flattenTreeRegion(tree, 0, 0, W, 256, 1, false, null, false, false, W, H), 1));
      run('transform', () => { xfOpen(); const c = xfLiveComposite({ x: 0, y: 0, w: W, h: H, k: .5 }); const n = wrong(c, .5); xfCancel(); return n; });
      run('resize screen', () => { enterResizeScreen('editor'); const n = wrong(RS.art, 1), p = og.call(RS.art.getContext('2d'), 20, 20, 1, 1).data; out.ref = [p[0], p[1], p[2]]; rsDiscard(); return n; });
      C.drawImage = od; C.putImageData = op; C.getImageData = og;
      return out; }""")
    for name in ('layer thumbnail', 'gallery thumbnail', 'export strip', 'transform', 'resize screen'):
        check('tiled previews: ' + name + ' is right at 2959 x 1948 and never reuses a canvas it has just drawn from', r[name] == [0, 0], r[name])
    check('tiled previews: the resize screen shows reference layers too', r['ref'] == [255, 0, 255], r['ref'])

async def test_save_retries(pg):
    read = "(id) => new Promise(r => { const q = projectDb.transaction('data').objectStore('data').get(id); q.onsuccess = () => r(q.result && q.result.data.name); })"
    toast = "() => { const t = document.getElementById('appToast'); return t.style.display === 'block' ? t.textContent : ''; }"
    await pg.evaluate("() => { hideAppToast(); const t = projectDb.transaction.bind(projectDb); let n = 0; projectDb.transaction = (...a) => { const x = t(...a); if (a[1] === 'readwrite' && !n++) queueMicrotask(() => x.abort()); return x; }; }")
    pid = await pg.evaluate("() => saveCurrentStateToStore(null, 'Retry me')"); await pg.wait_for_timeout(700)
    check('save retry: an interrupted save is written again, with no error', await pg.evaluate(read, pid) == 'Retry me' and "Couldn't" not in await pg.evaluate(toast) and await pg.evaluate("(id) => !projectDataMemory.has(id)", pid), await pg.evaluate(toast))
    pid = await pg.evaluate("() => { projectDb.close(); return saveCurrentStateToStore(null, 'After close'); }"); await pg.wait_for_timeout(700)
    check('save retry: storage closed by the phone is reopened', await pg.evaluate(read, pid) == 'After close')

async def test_resize_from_gallery(pg):
    await pg.evaluate(DRAW, [[[0, 0]], '#ABCDEF'])
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    pid = await pg.evaluate("() => projectStore[0] && projectStore[0].id")
    check('gallery: project saved to the hub', bool(pid))
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    await pg.locator('#ctx-resize').click(); await pg.wait_for_timeout(900)
    check('gallery: long-press Resize Canvas opens the new screen', await pg.evaluate(SCREEN_OPEN))
    await rs_drag(pg, (32, 32), (40.2, 40.2))
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(700)
    check('gallery: confirm goes back to the hub', await pg.evaluate("() => document.getElementById('gallery-screen').style.display === 'flex'") and not await pg.evaluate(SCREEN_OPEN))
    meta = await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); return [p.gridW, p.gridH]; }", pid)
    check('gallery: the saved project is now 40 x 40', meta == [40, 40], meta)
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    await pg.locator('#ctx-resize').click(); await pg.wait_for_timeout(900)
    await rs_drag(pg, (40, 40), (60.2, 60.2))
    await pg.locator('#rsDiscardBtn').click(); await pg.wait_for_timeout(500)
    meta = await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); return [p.gridW, p.gridH]; }", pid)
    check('gallery: discard goes back to the hub without saving', meta == [40, 40] and await pg.evaluate("() => document.getElementById('gallery-screen').style.display === 'flex'"), meta)

THUMB_ALPHA = """(id) => new Promise(res => { const p = projectStore.find(q => q.id === id); const img = new Image();
    img.onload = () => { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0); res(x.getImageData(img.width >> 1, img.height >> 1, 1, 1).data[3]); };
    img.onerror = () => res(-1); img.src = p.thumbnailDataURL; })"""

async def test_drawers_share_glass_and_motion(pg):
    await new_canvas(pg)
    check('drawers: glass slider is no longer in the layers drawer', await pg.evaluate("() => !document.querySelector('#panel-layers #drawerGlassSliderSlot') && !document.getElementById('layersGlassSliderSlot')"))
    await pg.locator('#tab-customisation').click() if await pg.locator('#tab-customisation').count() and await pg.locator('#tab-customisation').is_visible() else await pg.evaluate("() => openPanel('customisation')")
    await pg.wait_for_timeout(400)
    check('drawers: opacity slider shows in Customise', await pg.locator('#drawerGlassSliderSlot input, #drawerGlassSliderSlot [role=slider], #drawerGlassSliderSlot *').first.is_visible())
    await pg.evaluate("() => { layersDrawerPrefs.glass = 60; applyDrawerGlass(); }")
    bgs = await pg.evaluate("""() => ['panel-customisation','toolsDrawer','debugDrawer','panel-layers','panel-file'].map(id => getComputedStyle(document.getElementById(id)).backgroundColor)""")
    check('drawers: every drawer and panel uses the same see-through background', len(set(bgs)) == 1 and '0.6' in bgs[0], bgs)
    check('drawers: setting reaches the whole app', await pg.evaluate("() => document.documentElement.style.getPropertyValue('--drawer-glass') === '0.6'"))
    await pg.evaluate("() => closePanel()")
    mid = await pg.evaluate("() => new Promise(r => { const el = document.getElementById('panel-customisation'); requestAnimationFrame(() => r({vis: getComputedStyle(el).visibility, op: parseFloat(getComputedStyle(el).opacity)})); })")
    check('drawers: closing panel slides out (still visible mid-animation)', mid['vis'] == 'visible' and mid['op'] > 0, mid)
    await pg.wait_for_timeout(600)
    check('drawers: closed panel ends hidden', not await pg.locator('#panel-customisation').is_visible())
    await pg.evaluate("() => openDrawer('tools')"); await pg.wait_for_timeout(450)
    check('drawers: tools drawer opens fully visible', await pg.evaluate("() => { const s = getComputedStyle(document.getElementById('toolsDrawer')); return s.visibility === 'visible' && parseFloat(s.opacity) > 0.99; }"))
    await pg.evaluate("() => closeDrawer()"); await pg.wait_for_timeout(600)
    check('drawers: tools drawer ends hidden', not await pg.locator('#toolsDrawer').is_visible())

async def test_transform_intro_outro(pg):
    await new_canvas(pg)
    await pg.evaluate(DRAW, [[[x, y] for x in range(4, 8) for y in range(4, 8)], '#AA0000'])
    await pg.evaluate("() => xfOpen()")
    s0 = await pg.evaluate("() => XF.anim && {mode: XF.anim.mode, hs: XF.anim.hs, ap: XF.anim.ap}")
    check('xf anim: handles and ants start from nothing', s0 and s0['mode'] == 'in' and s0['hs'] < 0.2 and s0['ap'] == 0, s0)
    peak = await pg.evaluate("() => new Promise(r => { let mx = 0; const t0 = performance.now(); (function w(){ if (XF.anim) mx = Math.max(mx, XF.anim.hs); if (performance.now() - t0 < 700) requestAnimationFrame(w); else r(mx); })(); })")
    check('xf anim: handles pop with a little overshoot', peak > 1.02, peak)
    check('xf anim: intro finishes with full handles and ants', await pg.evaluate("() => XF.anim === null && XF.open"))
    check('xf anim: top bar and bottom panel slid into place', await pg.evaluate("() => !document.getElementById('xfScreen').classList.contains('xf-pre') && getComputedStyle(document.getElementById('xfTopBar')).transform === 'none'"))
    await pg.evaluate("() => xfCancel()")
    out = await pg.evaluate("() => ({open: XF.open, closing: XF.closing, mode: XF.anim && XF.anim.mode, disp: document.getElementById('xfScreen').style.display})")
    check('xf anim: exit plays in reverse before the screen hides', not out['open'] and out['closing'] and out['mode'] == 'out' and out['disp'] == 'flex', out)
    await pg.wait_for_timeout(250)
    check('xf anim: ants leave toward the next corner', await pg.evaluate("() => !XF.anim || XF.anim.ap > 0.3"))
    await pg.wait_for_timeout(700)
    check('xf anim: screen hidden after the exit', await pg.evaluate("() => document.getElementById('xfScreen').style.display === 'none' && !XF.closing && !XF.src"))
    await pg.evaluate("() => { xfOpen(); xfCancel(); xfOpen(); }")
    check('xf anim: reopening during the exit opens cleanly', await pg.evaluate("() => XF.open && !XF.closing && document.getElementById('xfScreen').style.display === 'flex'"))
    await pg.evaluate("() => xfCancel()"); await pg.wait_for_timeout(900)

async def test_gallery_canvas_flies_to_card(pg):
    await new_canvas(pg)
    await pg.evaluate(DRAW, [[[x, y] for x in range(32) for y in range(32)], '#00AA00'])
    await pg.evaluate("() => goToMainMenu()")
    g = await pg.evaluate("() => ({ghost: !!document.getElementById('galleryFxGhost'), black: !!document.getElementById('galleryFxBlack'), cardHidden: document.querySelector('.gallery-card[data-id] .thumb-wrap img').style.visibility === 'hidden'})")
    check('gallery anim: exit shows the canvas ghost over a black fade', g['ghost'] and g['black'] and g['cardHidden'], g)
    ar = await pg.evaluate("() => { const g = document.getElementById('galleryFxGhost'), i = g.querySelector('img'); return [g.offsetWidth / g.offsetHeight, getComputedStyle(i).objectFit]; }")
    check('gallery anim: ghost has the canvas shape and crops the square thumbnail padding', abs(ar[0] - 1) < 0.02 and ar[1] == 'cover', ar)
    await pg.wait_for_timeout(700)
    check('gallery anim: ghost lands and the card shows again', await pg.evaluate("() => !document.getElementById('galleryFxGhost') && !document.getElementById('galleryFxBlack') && document.querySelector('.gallery-card[data-id] .thumb-wrap img').style.visibility === ''"))
    for i in range(7):
        await pg.evaluate("(i) => { projectStore.push(Object.assign({}, projectStore[0], {id: 'fake' + i, name: 'Filler ' + i})); }", i)
    await pg.evaluate("() => { const p = projectStore.shift(); projectStore.push(p); renderGallery(); document.getElementById('gallery-grid').scrollTop = 0; }")
    pid = await pg.evaluate("() => projectStore[projectStore.length - 1].id")
    await pg.evaluate("(id) => new Promise(r => openProjectFromStore(id, r))", pid); await pg.wait_for_timeout(300)
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(50)
    vis = await pg.evaluate("(id) => { const c = document.querySelector('.gallery-card[data-id=\"' + id + '\"]'), g = document.getElementById('gallery-grid').getBoundingClientRect(), r = c.getBoundingClientRect(); return r.top >= g.top - 1 && r.bottom <= g.bottom + 1; }", pid)
    check('gallery anim: an off-screen card is scrolled into view first', vis)
    await pg.wait_for_timeout(700)
    await pg.locator('.gallery-card[data-id="%s"]' % pid).click()
    await pg.wait_for_timeout(30)
    check('gallery anim: opening starts the reverse (ghost from the card)', await pg.evaluate("() => !!document.getElementById('galleryFxGhost') && !!document.getElementById('galleryFxBlack')"))
    await pg.wait_for_timeout(1200)
    check('gallery anim: editor shown, overlays gone, canvas visible', await pg.evaluate("() => document.getElementById('pixel-canvas-screen').style.display !== 'none' && !document.getElementById('galleryFxGhost') && !document.getElementById('galleryFxBlack') && container.style.visibility === ''"))
    await pg.evaluate("() => { projectStore = projectStore.filter(p => !String(p.id).startsWith('fake')); }")

async def test_gallery_thumbnail_privacy(pg):
    await new_canvas(pg)
    await pg.evaluate(DRAW, [[[x, y] for x in range(32) for y in range(32)], '#FF0000'])
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    pid = await pg.evaluate("() => projectStore[0].id")
    check('thumb privacy: card thumbnail shows the art', await pg.evaluate(THUMB_ALPHA, pid) == 255)
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    await pg.locator('#ctx-thumb-privacy').click(); await pg.wait_for_timeout(800)
    check('thumb privacy: sheet lists the layers with sliders at 100%', await pg.evaluate("() => document.getElementById('thumb-privacy-modal').classList.contains('open') && document.querySelectorAll('#thumb-privacy-list input[type=range]').length === 1 && document.querySelector('#thumb-privacy-list input').value === '100'"))
    await pg.evaluate("() => { const r = document.querySelector('#thumb-privacy-list input'); r.value = '0'; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change')); }")
    await pg.locator('#thumb-privacy-done-btn').click(); await pg.wait_for_timeout(600)
    check('thumb privacy: card thumbnail now hides that layer', await pg.evaluate(THUMB_ALPHA, pid) == 0)
    await pg.evaluate("() => { document.getElementById('appToast').textContent = ''; }")
    await pg.evaluate("(id) => new Promise(r => openProjectFromStore(id, r))", pid); await pg.wait_for_timeout(600)
    check('thumb privacy: inside the project the layer keeps 100% opacity', await pg.evaluate("() => layers[0].opacity === 1 && layers[0].thumbOpacity === 0"))
    check('thumb privacy: opening it shows the reminder toast', 'Thumbnail opacity is different' in (await pg.locator('#appToast').text_content() or ''))
    await pg.evaluate("() => addPixelLayer()")
    check('thumb privacy: new layers start at 100% in the thumbnail', await pg.evaluate("() => layers[layers.length - 1].thumbOpacity === undefined"))
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    check('thumb privacy: saving the project keeps the thumbnail setting', await pg.evaluate(THUMB_ALPHA, pid) == 0)
    await pg.evaluate("() => { document.getElementById('appToast').textContent = ''; }")
    await pg.evaluate("(id) => new Promise(r => openProjectFromStore(id, r))", pid); await pg.wait_for_timeout(600)
    check('thumb privacy: the toast shows only once per page load', 'Thumbnail opacity' not in (await pg.locator('#appToast').text_content() or ''))
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    check('thumb privacy: menu offers Hide Thumbnail', 'Hide Thumbnail' in await pg.locator('#ctx-thumb-hide').text_content())
    await pg.evaluate("() => closeGalleryCtxMenu()")
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: window.innerHeight - 20})", pid)
    check('gallery menu: long-press near the bottom keeps the whole menu on screen', await pg.evaluate("() => { const r = document.getElementById('gallery-ctx-menu').getBoundingClientRect(); return r.top >= 0 && r.bottom <= window.innerHeight; }"))
    await pg.set_viewport_size({'width': 390, 'height': 300})
    await pg.evaluate("() => closeGalleryCtxMenu()")
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 250})", pid)
    check('gallery menu: on a short screen it fits and scrolls', await pg.evaluate("() => { const m = document.getElementById('gallery-ctx-menu'); const r = m.getBoundingClientRect(); return r.top >= 0 && r.bottom <= window.innerHeight && m.scrollHeight > m.clientHeight && getComputedStyle(m).overflowY === 'auto'; }"))
    await pg.set_viewport_size({'width': 1000, 'height': 800})
    await pg.evaluate("() => closeGalleryCtxMenu()")
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    await pg.locator('#ctx-thumb-hide').click(); await pg.wait_for_timeout(600)
    check('thumb privacy: hidden card is just the name strip (no thumbnail area, rounded card)', await pg.evaluate("(id) => { const c = document.querySelector('.gallery-card[data-id=\"' + id + '\"]'); return c.classList.contains('thumb-hidden-card') && !c.querySelector('.thumb-wrap') && !c.querySelector('img') && !!c.querySelector('.card-name') && getComputedStyle(c).borderTopLeftRadius === '12px'; }", pid))
    check('thumb privacy: the stored image is kept (screen privacy only)', await pg.evaluate("(id) => { const p = projectStore.find(q => q.id === id); return p.thumbHidden === true && p.thumbnailDataURL.length > 100; }", pid))
    await pg.evaluate("(id) => new Promise(r => openProjectFromStore(id, r))", pid); await pg.wait_for_timeout(600)
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(600)
    check('thumb privacy: still hidden after opening and saving', await pg.evaluate("(id) => projectStore.find(q => q.id === id).thumbHidden === true", pid))
    await pg.evaluate("(id) => openGalleryCtxMenu(id, {clientX: 100, clientY: 100})", pid)
    check('thumb privacy: menu now offers Show Thumbnail', 'Show Thumbnail' in await pg.locator('#ctx-thumb-hide').text_content())
    await pg.locator('#ctx-thumb-hide').click(); await pg.wait_for_timeout(600)
    check('thumb privacy: Show brings the image back', await pg.evaluate("(id) => !!document.querySelector('.gallery-card[data-id=\"' + id + '\"] img')", pid))

# ---------------------------------------------------------------- new canvas (V2_1)
async def open_new_canvas_sheet(pg):
    await pg.goto(BASE_URL + APP_FILE); await pg.wait_for_timeout(1200)
    await pg.get_by_text('NEW CANVAS').click(); await pg.wait_for_timeout(500)

async def test_new_canvas_size_on_screen(pg):
    await open_new_canvas_sheet(pg)
    check('new canvas: Pixel Art hides the size boxes', not await pg.locator('#newCanvasSizeBox').is_visible())
    await pg.locator('#newCanvasCreateBtn').click(); await pg.wait_for_timeout(400)
    check('new canvas: Create Canvas opens the resize screen at 32 x 32', await pg.evaluate(SCREEN_OPEN) and await pg.evaluate(RECT) == [0, 0, 32, 32])
    labels = await pg.evaluate("() => { const out=[]; const o=CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText=function(t,...a){ out.push(String(t)); return o.call(this,t,...a); }; RS.rect={x:0,y:0,w:40,h:24}; rsDraw(); CanvasRenderingContext2D.prototype.fillText=o; RS.rect={x:0,y:0,w:32,h:32}; rsDraw(); return out; }")
    check('new canvas: width and height drawn on the edges', '40' in labels and '24' in labels, labels)
    check('new canvas: info says "new canvas"', 'new canvas' in await pg.locator('#rsDetail').inner_text())
    await rs_drag(pg, (32, 32), (48.2, 24.2))
    check('new canvas: corner drag sets 48 x 24', await pg.evaluate(RECT) == [0, 0, 48, 24], await pg.evaluate(RECT))
    await pg.evaluate("() => { tZoom(64); const b=document.getElementById('rsCanvas').getBoundingClientRect(), r=RS.rect; window.__rsS = RS.view.s; window.__rsC = [b.left+RS.view.ox+(r.x+r.w/2)*RS.view.s, b.top+RS.view.oy+(r.y+r.h/2)*RS.view.s]; }")
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(60)
    check('new canvas: confirm makes a 48 x 24 canvas in one tap', await pg.evaluate("() => gridW === 48 && gridH === 24 && activeLayer().gridW === 48"))
    check('new canvas: no undo entry for choosing the size', await pg.evaluate("() => undoStack.length === 0"))
    k0 = await pg.evaluate("() => [viewCam.zoom, window.__rsS]")
    check('new canvas: confirm starts at the resize screen\'s zoom', abs(k0[0] / k0[1] - 1) < 0.15, k0)
    await pg.wait_for_timeout(900)
    check('new canvas: zoom matches the resize screen, not the last project', await pg.evaluate("() => { let b=0; ZOOM_STEPS.forEach((z,i)=>{ if(Math.abs(Math.log(z/window.__rsS))<Math.abs(Math.log(ZOOM_STEPS[b]/window.__rsS))) b=i; }); return ZOOM_STEPS[b] === (tCam() ? viewCam.zoom : scale); }"))
    await pg.wait_for_timeout(400)
    c = await pg.evaluate("() => { const b=container.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    w = await pg.evaluate("() => window.__rsC")
    check('new canvas: canvas stays where the rectangle was', abs(c[0]-w[0]) < 3 and abs(c[1]-w[1]) < 3, (c, w))
    check('new canvas: editor is showing', await pg.evaluate("() => document.getElementById('pixel-canvas-screen').style.display !== 'none'") and not await pg.evaluate(SCREEN_OPEN))

async def test_new_canvas_pinch_resizes(pg):
    await open_new_canvas_sheet(pg)
    await pg.locator('#newCanvasCreateBtn').click(); await pg.wait_for_timeout(400)
    await pg.evaluate("() => { RS.rect = {x:0, y:0, w:32, h:16}; rsAfterRectChange(); }")
    BOX = "() => { const v=RS.view, r=RS.rect; return [v.ox+r.x*v.s, v.oy+r.y*v.s, r.w*v.s, r.h*v.s]; }"
    box0 = await pg.evaluate(BOX)
    c = await pg.evaluate("() => { const b=document.getElementById('rsCanvas').getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    t = await touch_session(pg)
    await t('touchStart', [(c[0]-80, c[1]), (c[0]+80, c[1])]); await pg.wait_for_timeout(30)
    for i in range(1, 6):
        await t('touchMove', [(c[0]-80+8*i, c[1]), (c[0]+80-8*i, c[1])]); await pg.wait_for_timeout(20)
    mid = await pg.evaluate("() => [RS.rect.w, RS.rect.h, RS.view.s]")
    check('new canvas pinch: pinching in doubles the size, keeps 2:1', mid[0] == 64 and mid[1] == 32, mid)
    box1 = await pg.evaluate(BOX)
    check('new canvas pinch: the blue box stays put on screen', all(abs(x - y) < 1.5 for x, y in zip(box0, box1)), (box0, box1))
    await t('touchEnd', []); await pg.wait_for_timeout(80)
    check('new canvas pinch: size shown in the info bar', '64' in await pg.locator('#rsSize, #rsDetail').first.inner_text() or '64' in await pg.evaluate("() => document.getElementById('resizeScreen').innerText"))
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(500)
    check('new canvas pinch: confirm makes 64 x 32', await pg.evaluate("() => gridW === 64 && gridH === 32"))

DASHED = "() => { const p = CanvasRenderingContext2D.prototype, o = p.setLineDash; let n = 0; p.setLineDash = function(a){ if (a.length) n++; return o.call(this, a); }; rsDraw(); p.setLineDash = o; return n; }"
PINCH_GRID = """([x, y]) => { const c = document.getElementById('rsCanvas'), b = c.getBoundingClientRect(), v = RS.view, sq = rsGridSquare(v.s), d = window.devicePixelRatio || 1;
  const m = n => ((n % 2) + 2) % 2, u = m((x - b.left - v.ox - RS.gridAt.x * v.s) / sq), w = m((y - b.top - v.oy - RS.gridAt.y * v.s) / sq);
  return [u, w, c.getContext('2d').getImageData(Math.round((x - b.left) * d), Math.round((y - b.top) * d), 1, 1).data[0], v.s]; }"""

async def test_new_canvas_grid_follows_pinch(pg):
    await open_new_canvas_sheet(pg)
    await pg.locator('#newCanvasCreateBtn').click(); await pg.wait_for_timeout(1100)
    check('new canvas grid: no dotted outline of the old size', await pg.evaluate("() => { RS.rect = {x: -8, y: -8, w: 48, h: 48}; rsAfterRectChange(); return true; }") and await pg.evaluate(DASHED) == 0)
    c = await pg.evaluate("() => { const b = document.getElementById('rsCanvas').getBoundingClientRect(), v = RS.view; return [b.left + v.ox + 21 * v.s, b.top + v.oy + 11 * v.s]; }")
    t = await touch_session(pg)
    first = await pg.evaluate(PINCH_GRID, c)
    await t('touchStart', [(c[0]-70, c[1]), (c[0]+70, c[1])]); await pg.wait_for_timeout(30)
    seen = []
    for i in range(1, 6):
        await t('touchMove', [(c[0]-70+7*i, c[1]), (c[0]+70-7*i, c[1])]); await pg.wait_for_timeout(30)
        seen.append(await pg.evaluate(PINCH_GRID, c))
    await t('touchEnd', []); await pg.wait_for_timeout(80)
    check('new canvas grid: shrinks around the fingers, not the corner', seen[-1][3] < first[3] * 0.7 and all(abs(q[0]-first[0]) < 0.02 and abs(q[1]-first[1]) < 0.02 and q[2] == first[2] for q in seen), (first, seen))
    await pg.locator('#rsConfirmBtn').click(); await pg.wait_for_timeout(420)
    r = await pg.evaluate("() => [RS.gridAt.x - RS.rect.x, RS.gridAt.y - RS.rect.y, checkerAt.x, checkerAt.y]")
    check('new canvas grid: stays where it was when confirmed (nearest whole pixel)', abs(r[0]-r[2]) <= 0.5 and abs(r[1]-r[3]) <= 0.5 and r[2] % 1 == 0 and r[3] % 1 == 0, r)
    await pg.wait_for_timeout(800)
    await pg.evaluate("() => enterResizeScreen('editor')"); await pg.wait_for_timeout(800)
    check('resize: the dotted outline is still there for an existing canvas', await pg.evaluate(DASHED) == 1)

async def test_new_canvas_button_morphs(pg):
    await open_new_canvas_sheet(pg)
    r = await pg.evaluate("""() => { const b = document.getElementById('newCanvasCreateBtn'), q = b.getBoundingClientRect(); b.click();
      const el = document.getElementById('rsMorph'), an = el.getAnimations({subtree: true}), box = () => { const g = el.getBoundingClientRect(); return [g.left, g.top, g.width, g.height]; };
      an.forEach(a => { a.pause(); a.currentTime = 0; }); const start = box();
      an.forEach(a => { a.currentTime = 379.9; }); const end = box();
      const c = document.getElementById('rsCanvas').getBoundingClientRect(), v = RS.view;
      an.forEach(a => { a.currentTime = 0; a.play(); });
      return { btn: [q.left, q.top, q.width, q.height], start, end, want: [c.left + v.ox, c.top + v.oy, 32 * v.s, 32 * v.s] }; }""")
    near = lambda a, b: all(abs(x - y) < 1.5 for x, y in zip(a, b))
    check('new canvas morph: starts exactly on the Create Canvas button', near(r['start'], r['btn']), r)
    check('new canvas morph: ends exactly on the new canvas', near(r['end'], r['want']), r)
    await pg.wait_for_timeout(1100)
    check('new canvas morph: cleaned up, canvas drawn, handles in', await pg.evaluate("() => !document.getElementById('rsMorph') && !RS.morph && !RS.anim && RS.open"))
    await pg.locator('#rsDiscardBtn').click(); await pg.wait_for_timeout(900)
    await pg.evaluate("() => openNewCanvasModal()"); await pg.wait_for_timeout(300)
    r = await pg.evaluate("() => { document.getElementById('newCanvasCreateBtn').click(); const on = !!RS.morph; document.getElementById('rsDiscardBtn').click(); return [on, !!document.getElementById('rsMorph'), RS.open]; }")
    check('new canvas morph: discarding halfway leaves nothing behind', r == [True, False, False], r)
    await pg.wait_for_timeout(900)
    await pg.emulate_media(reduced_motion='reduce')
    await pg.evaluate("() => openNewCanvasModal()"); await pg.wait_for_timeout(200)
    r = await pg.evaluate("() => { document.getElementById('newCanvasCreateBtn').click(); return [RS.open, !!document.getElementById('rsMorph')]; }")
    check('new canvas morph: Reduce Motion skips it', r == [True, False], r)
    await pg.emulate_media(reduced_motion='no-preference')

async def test_new_canvas_card_shape(pg):
    await pg.set_viewport_size({'width': 393, 'height': 760})
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(900)
    r = await pg.evaluate("""() => { const size = c => { const b = c.getBoundingClientRect(); return [b.width, b.height]; };
      const card = document.querySelector('.new-canvas-card'), q = card.getBoundingClientRect(), g = ['icon', 'label', 'hint'].map(k => card.querySelector('.new-canvas-card-' + k)), b = g.map(e => e.getBoundingClientRect()); return { text: g.map(e => e.textContent), font: g.map(e => getComputedStyle(e).fontSize), off: [b[1].left + b[1].width / 2 - q.left - q.width / 2, (b[0].top + b[2].bottom) / 2 - q.top - q.height / 2], add: size(document.querySelector('.new-canvas-card')), proj: size(document.querySelector('.gallery-card[data-id]')) }; }""")
    check('gallery: the New Canvas card has the same shape as a project card', all(abs(x - y) < 0.6 for x, y in zip(r['add'], r['proj'])), r)
    check('gallery: its text is unchanged and centred', r['text'] == ['+', 'New Canvas', 'Long-press to import an image'] and r['font'] == ['32px', '13px', '9px'] and max(map(abs, r['off'])) < 1.5, r)
    await pg.locator('.new-canvas-card').click(); await pg.wait_for_timeout(300)
    check('gallery: tapping it still opens the New Canvas sheet', await pg.locator('#newCanvasCreateBtn').is_visible())

async def test_gallery_columns(pg):
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(700)
    got = {}
    for w, h in ((320, 568), (393, 760), (744, 1133), (1133, 744), (1440, 900)):
        await pg.set_viewport_size({'width': w, 'height': h}); await pg.wait_for_timeout(120)
        got[w] = await pg.evaluate("() => { const g = document.getElementById('gallery-grid'), c = g.querySelector('.gallery-card').getBoundingClientRect(); return [getComputedStyle(g).gridTemplateColumns.split(' ').length, Math.round(c.width), g.scrollWidth <= g.clientWidth]; }")
    check('gallery: two in a row on phones, three on an iPad mini, more on wider screens', got[320][0] == 2 and got[393][0] == 2 and got[744][0] == 3 and got[1133][0] >= 4 and got[1440][0] >= 5 and all(v[2] for v in got.values()), got)

async def test_gallery_pinch_zoom(pg):
    await pg.set_viewport_size({'width': 393, 'height': 760})
    await pg.evaluate("""() => { goToMainMenu(); const p = projectStore[0]; for (let i = 0; i < 24; i++) projectStore.push({...p, id: 'gz' + i, name: 'Card ' + i, thumbHidden: i === 5}); renderGallery(); document.getElementById('gallery-grid').scrollTop = 500; }""")
    await pg.wait_for_timeout(900)
    COLS = "() => getComputedStyle(document.getElementById('gallery-grid')).gridTemplateColumns.split(' ').length"
    CALM = "() => { const g = document.getElementById('gallery-grid'); return !GZ.on && !g.classList.contains('gz-live') && [...g.children].every(c => !c.style.transformOrigin && getComputedStyle(c).transform === 'none'); }"
    t = await touch_session(pg)
    x, y = 110, 480
    under = "([x, y]) => { const c = document.elementFromPoint(x, y).closest('.gallery-card'); return c && c.dataset.id; }"
    async def pinch(d0, d1, steps=8, extra=False, lift=True):
        await t('touchStart', [(x, y - d0)]); await pg.wait_for_timeout(20)
        await t('touchStart', [(x, y - d0), (x, y + d0)]); await pg.wait_for_timeout(20)
        for i in range(1, steps + 1):
            d = d0 + (d1 - d0) * i / steps
            await t('touchMove', [(x, y - d), (x, y + d)] + ([(330, 700)] if extra else [])); await pg.wait_for_timeout(25)
        if lift: await t('touchEnd', []); await pg.wait_for_timeout(700)
    check('gallery pinch: starts at two in a row', await pg.evaluate(COLS) == 2)
    who = await pg.evaluate(under, [x, y])
    await t('touchStart', [(x, y - 100)]); await t('touchStart', [(x, y - 100), (x, y + 100)])
    await t('touchMove', [(x, y - 92), (x, y + 92)]); await pg.wait_for_timeout(60)
    live = await pg.evaluate("() => [GZ.on, Number(getComputedStyle(document.getElementById('gallery-grid')).getPropertyValue('--gz'))]")
    check('gallery pinch: cards follow the fingers before the row count changes', live[0] and abs(live[1] - 0.92) < 0.02 and await pg.evaluate(COLS) == 2, live)
    await t('touchEnd', []); await pg.wait_for_timeout(500)
    check('gallery pinch: a small pinch springs back', await pg.evaluate(COLS) == 2 and await pg.evaluate(CALM))
    await pinch(120, 78, lift=False)
    during = await pg.evaluate("([x, y, id]) => { const b = document.querySelector('.gallery-card[data-id=\"' + id + '\"]').getBoundingClientRect(); return [b.top, b.bottom, y]; }", [x, y, who])
    check('gallery pinch: the card you pinched stays at your fingers', during[0] - 2 <= y <= during[1] + 2, during)
    await t('touchEnd', []); await pg.wait_for_timeout(700)
    c3 = await pg.evaluate(COLS)
    check('gallery pinch: pinching in shows three in a row and settles cleanly', c3 == 3 and await pg.evaluate(CALM), c3)
    check('gallery pinch: does not open a project or a menu', await pg.evaluate("() => isGalleryVisible() && !document.getElementById('gallery-ctx-menu').classList.contains('open') && !document.getElementById('new-canvas-modal').classList.contains('open')"))
    await pinch(150, 40, extra=True)
    c5 = await pg.evaluate(COLS)
    r = await pg.evaluate("() => { const g = document.getElementById('gallery-grid'), h = document.querySelector('.thumb-hidden-card'); return { size: g.dataset.size, wide: g.scrollWidth <= g.clientWidth, name: !!h.querySelector('.card-name').offsetHeight, a: document.querySelector('.new-canvas-card').offsetHeight, b: document.querySelector('.gallery-card[data-id=gz0]').offsetHeight }; }")
    check('gallery pinch: zooms out to small thumbnails, a third finger is ignored', c5 >= 5 and r['size'] == 'xs' and r['wide'] and abs(r['a'] - r['b']) <= 1, (c5, r))
    check('gallery pinch: hidden-thumbnail cards keep their name when small', r['name'], r)
    await pg.evaluate("() => renderGallery()")
    check('gallery pinch: size is kept when the gallery redraws', await pg.evaluate(COLS) == c5)
    await pinch(20, 200); await pinch(20, 200)
    c1 = await pg.evaluate(COLS)
    check('gallery pinch: spreading goes up to one big card', c1 == 1 and await pg.evaluate(CALM), c1)
    await pinch(200, 90)
    saved = await pg.evaluate(COLS)
    await pg.reload(); await pg.wait_for_timeout(1300)
    check('gallery pinch: size is remembered after a reload', saved == await pg.evaluate(COLS) and saved != 1, saved)
    await pg.mouse.move(150, 400); await pg.keyboard.down('Control')
    for _ in range(3): await pg.mouse.wheel(0, 30); await pg.wait_for_timeout(30)
    await pg.keyboard.up('Control'); await pg.wait_for_timeout(700)
    w = await pg.evaluate(COLS)
    check('gallery pinch: Ctrl + wheel and trackpad pinch work on a PC', w > saved and await pg.evaluate(CALM), (saved, w))
    await pg.locator('.new-canvas-card').click(); await pg.wait_for_timeout(300)
    check('gallery pinch: tapping still works afterwards', await pg.locator('#newCanvasCreateBtn').is_visible())

SEL = "() => selection && [selection.x0, selection.y0, selection.x1, selection.y1]"

async def sel_at(pg, x, y): return await pg.evaluate("([x, y]) => selBoxView().to(x, y)", [x, y])

async def sel_drag(pg, a, b, lift=True):
    await pg.mouse.move(*a); await pg.mouse.down()
    await pg.mouse.move((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); await pg.mouse.move(*b)
    if lift: await pg.mouse.up(); await pg.wait_for_timeout(60)

RINGS = "() => { const o = CanvasRenderingContext2D.prototype.arc; let n = 0; CanvasRenderingContext2D.prototype.arc = function(...a){ n++; return o.apply(this, a); }; selBoxKey = 'x'; selBoxDraw(0); CanvasRenderingContext2D.prototype.arc = o; return n; }"

async def test_select_box_draw(pg):
    await pg.evaluate("() => handleToolBtn('select')")
    await sel_drag(pg, await sel_at(pg, 6.5, 6.5), await sel_at(pg, 19.5, 15.5), lift=False)
    check('select: box and all 8 handles follow while you draw', await pg.evaluate(SEL) == [6, 6, 19, 15] and await pg.evaluate(RINGS) == 8)
    await pg.mouse.up(); await pg.wait_for_timeout(60)
    check('select: selects the pixels under the box', await pg.evaluate("() => wandSelectionCount") == 140 and await pg.evaluate(RINGS) == 8)
    r = await pg.evaluate("""() => { const c = document.getElementById('selBoxOverlay'), d = window.devicePixelRatio || 1, v = selBoxView(), x = c.getContext('2d');
      const row = t => { selBoxKey = 'x'; selBoxDraw(t); const [a, y] = v.to(8, 6); return [...x.getImageData(Math.round(a * d), Math.round(y * d), 24, 1).data].filter((_, i) => i % 4 === 0); };
      const a = row(0), b = row(280); return { mixed: Math.max(...a) - Math.min(...a) > 100, moved: a.some((p, i) => Math.abs(p - b[i]) > 60), old: getComputedStyle(document.getElementById('selectionBox')).visibility }; }""")
    check('select: marching ants, dashed and moving, replace the old blue box', r == {'mixed': True, 'moved': True, 'old': 'hidden'}, r)
    await pg.evaluate("() => handleToolBtn('pencil')")
    check('select: other tools keep the ants but hide the handles', await pg.evaluate(RINGS) == 0 and await pg.evaluate("() => selBoxShown()"))
    await pg.evaluate("() => { handleToolBtn('select'); deselect(); }"); await pg.wait_for_timeout(80)
    check('select: Deselect removes it all', await pg.evaluate("() => !selection && document.getElementById('selBoxOverlay').style.display === 'none' && !document.body.classList.contains('sel-box-on') && !selBoxRaf"))
    await pg.evaluate("() => { const l = activeLayer(); l.pixelData[2][2] = l.pixelData[3][2] = l.pixelData[2][3] = '#FF0000'; l.redrawFromData(); wandGlobal = false; performWandSelection(2, 2); }")
    check('select: an L-shaped wand selection keeps its own outline', await pg.evaluate("() => wandSelectionCount === 3 && !selBoxShown()"))

async def test_select_box_adjust(pg):
    await pg.evaluate("() => { const l = activeLayer(); l.pixelData[10][10] = '#FF0000'; l.redrawFromData(); handleToolBtn('select'); }")
    await sel_drag(pg, await sel_at(pg, 6.5, 6.5), await sel_at(pg, 19.5, 15.5))
    await sel_drag(pg, await sel_at(pg, 20, 16), await sel_at(pg, 24, 20))
    check('select: corner handle resizes the selection', await pg.evaluate(SEL) == [6, 6, 23, 19] and await pg.evaluate("() => wandSelectionCount") == 18 * 14, await pg.evaluate(SEL))
    await sel_drag(pg, await sel_at(pg, 6, 13), await sel_at(pg, 3, 25))
    check('select: side handle moves only its side', await pg.evaluate(SEL) == [3, 6, 23, 19], await pg.evaluate(SEL))
    await sel_drag(pg, await sel_at(pg, 13, 12), await sel_at(pg, 15, 10))
    check('select: dragging inside moves the box, not the pixels', await pg.evaluate(SEL) == [5, 4, 25, 17] and await px(pg, 10, 10) == '#FF0000', await pg.evaluate(SEL))
    n = await pg.evaluate("() => undoStack.length")
    await pg.mouse.click(*(await sel_at(pg, 13, 10))); await pg.wait_for_timeout(60)
    check('select: a tap inside changes nothing', await pg.evaluate(SEL) == [5, 4, 25, 17] and await pg.evaluate("() => undoStack.length") == n)
    await pg.evaluate("() => undo()")
    check('select: undo steps back one adjustment', await pg.evaluate(SEL) == [3, 6, 23, 19])
    await pg.evaluate("() => redo()")
    await sel_drag(pg, await sel_at(pg, 26, 18), await sel_at(pg, 1, 1))
    check('select: dragging a corner past the other side flips cleanly', await pg.evaluate(SEL) == [1, 1, 4, 3], await pg.evaluate(SEL))
    await sel_drag(pg, await sel_at(pg, 12.5, 12.5), await sel_at(pg, 31.5, 31.5))
    check('select: dragging outside the box draws a new one', await pg.evaluate(SEL) == [12, 12, 31, 31], await pg.evaluate(SEL))
    a = await sel_at(pg, 32, 32)
    await sel_drag(pg, (a[0] + 8, a[1] + 8), await sel_at(pg, 28.8, 28.8))
    check('select: handles work from just outside the canvas', await pg.evaluate(SEL) == [12, 12, 27, 27], await pg.evaluate(SEL))
    await pg.evaluate("() => { handleToolBtn('select'); toggleMoveSelection(); }")
    check('select: MOVE SEL hides the handles', await pg.evaluate(RINGS) == 0 and await pg.evaluate("() => movingSelection"))

async def test_select_box_rotated_small(pg):
    await pg.evaluate("() => { handleToolBtn('select'); tRot(30); }")
    await sel_drag(pg, await sel_at(pg, 8.5, 8.5), await sel_at(pg, 21.5, 19.5))
    await sel_drag(pg, await sel_at(pg, 22, 20), await sel_at(pg, 25, 22))
    check('select: handles line up on a rotated canvas', await pg.evaluate(SEL) == [8, 8, 24, 21], await pg.evaluate(SEL))
    await pg.evaluate("() => { tRot(0); deselect(); }")
    await pg.mouse.click(*(await sel_at(pg, 15.5, 15.5))); await pg.wait_for_timeout(60)
    r = await pg.evaluate("() => { const p = selBoxHandlePoints(selBoxView()).map(h => h.at); return [p.length, p[1][0] - p[0][0]]; }")
    check('select: a one-pixel selection spreads its corner handles apart', await pg.evaluate(SEL) == [15, 15, 15, 15] and r[0] == 4 and r[1] >= 47, r)
    c = await sel_at(pg, 15.5, 15.5); d = await sel_at(pg, 18.5, 17.5)
    await sel_drag(pg, c, d)
    check('select: and it can still be moved', await pg.evaluate(SEL) == [18, 17, 18, 17], await pg.evaluate(SEL))

async def test_select_box_second_finger(pg):
    await pg.evaluate("() => { handleToolBtn('select'); }")
    await sel_drag(pg, await sel_at(pg, 6.5, 6.5), await sel_at(pg, 19.5, 15.5))
    t = await touch_session(pg)
    a, b = await sel_at(pg, 20, 16), await sel_at(pg, 26, 24)
    await t('touchStart', [a]); await pg.wait_for_timeout(20); await t('touchMove', [b]); await pg.wait_for_timeout(20)
    mid = await pg.evaluate(SEL)
    check('select touch: handle follows the finger', mid == [6, 6, 25, 23], mid)
    await t('touchStart', [b, (b[0] - 90, b[1] - 90)]); await pg.wait_for_timeout(30)
    check('select touch: a second finger puts the box back', await pg.evaluate(SEL) == [6, 6, 19, 15] and await pg.evaluate("() => !selBoxLive"))
    await t('touchEnd', []); await pg.wait_for_timeout(700)
    a, b = await sel_at(pg, 26.5, 26.5), await sel_at(pg, 30.5, 30.5)
    await t('touchStart', [a]); await pg.wait_for_timeout(100); await t('touchMove', [b]); await pg.wait_for_timeout(30)
    drew = await pg.evaluate(SEL)
    await t('touchStart', [b, (b[0] - 120, b[1] - 60)]); await pg.wait_for_timeout(30); await t('touchEnd', []); await pg.wait_for_timeout(500)
    check('select touch: and drops a half-drawn new box', drew == [26, 26, 30, 30] and await pg.evaluate(SEL) == [6, 6, 19, 15] and await pg.evaluate("() => wandSelectionCount") == 140, drew)

async def test_version_label(pg):
    await pg.evaluate("() => goToMainMenu()"); await pg.wait_for_timeout(700)
    v = await pg.evaluate("() => { printBuildVersion(); return [BUILD_VERSION, document.getElementById('hubVersionLabel').textContent, document.getElementById('buildVersionLabel').textContent, document.getElementById('printVersionBtn').textContent]; }")
    want = v[0] + ' beta'
    check('gallery: version number says beta only in the beta', v[1] == want and v[2] == 'Build: ' + want and v[3].endswith(want), v)

async def test_new_canvas_discard(pg):
    await open_new_canvas_sheet(pg)
    await pg.locator('#newCanvasCreateBtn').click(); await pg.wait_for_timeout(400)
    await pg.locator('#rsDiscardBtn').click(); await pg.wait_for_timeout(400)
    check('new canvas: discard goes back to the hub', await pg.evaluate("() => document.getElementById('gallery-screen').style.display === 'flex'") and not await pg.evaluate(SCREEN_OPEN))
    check('new canvas: discard creates no project', await pg.evaluate("() => projectStore.length === 0"))

async def test_new_canvas_portrait_keeps_fields(pg):
    await open_new_canvas_sheet(pg)
    await pg.locator('#new-canvas-sheet .new-canvas-modal-profile-btn[data-profile="portrait"]').dispatch_event('pointerup')
    await pg.wait_for_timeout(150)
    check('new canvas: Portrait shows the size boxes', await pg.locator('#newCanvasSizeBox').is_visible())
    await pg.locator('#newCanvasCreateBtn').click(); await pg.wait_for_timeout(800)
    check('new canvas: Portrait creates directly (no resize screen), 40 x 40', not await pg.evaluate(SCREEN_OPEN) and await pg.evaluate("() => gridW === 40 && gridH === 40"))


async def mapart_canvas(pg, w=1, h=1):
    await open_new_canvas_sheet(pg)
    await pg.locator('#new-canvas-sheet .new-canvas-modal-profile-btn[data-profile="mapart"]').dispatch_event('pointerup')
    await pg.wait_for_timeout(150)
    await pg.locator('#newCanvasSizeBox input').nth(0).fill(str(w))
    await pg.locator('#newCanvasSizeBox input').nth(1).fill(str(h))
    await pg.locator('#newCanvasCreateBtn').click(); await pg.wait_for_timeout(800)

SWATCHES = "() => [...document.querySelectorAll('#palette .swatch-wrapper:not(#transparencyWrapper):not(#pickerContainer) .swatch')].map(e => rgbToHex(e.style.backgroundColor).toUpperCase())"

async def test_mapart_new_canvas_in_maps(pg):
    await open_new_canvas_sheet(pg)
    await pg.locator('#new-canvas-sheet .new-canvas-modal-profile-btn[data-profile="mapart"]').dispatch_event('pointerup')
    await pg.wait_for_timeout(150)
    check('mapart new canvas: size boxes shown, in maps', await pg.locator('#newCanvasSizeBox').is_visible() and 'maps' in (await pg.locator('#newCanvasSizeBox').inner_text()).lower())
    await pg.locator('#newCanvasSizeBox input').nth(0).fill('2')
    await pg.locator('#newCanvasSizeBox input').nth(1).fill('9')
    await pg.locator('#newCanvasCreateBtn').click(); await pg.wait_for_timeout(800)
    check('mapart new canvas: 2 x 9 maps clamps to 256 x 896 px, no resize screen', not await pg.evaluate(SCREEN_OPEN) and await pg.evaluate("() => gridW === 256 && gridH === 896 && selectedProfile === 'mapart'"), await pg.evaluate("() => [gridW, gridH]"))
    check('mapart new canvas: pixel layer (not image layer)', await pg.evaluate("() => activeLayer().type === 'pixel'"))

async def test_mapart_resize_sheet_in_maps(pg):
    await test_mapart_new_canvas_in_maps(pg)
    await pg.evaluate("() => openResizeCanvasSheet()")
    w = pg.locator('#resize-new-w'); h = pg.locator('#resize-new-h')
    check('mapart resize sheet: fields show maps', await w.input_value() == '2' and await h.input_value() == '7', [await w.input_value(), await h.input_value()])
    check('mapart resize sheet: current size in maps', 'maps' in await pg.locator('#resize-current-size').inner_text())
    await w.fill('3'); await h.fill('9'); await h.blur()
    check('mapart resize sheet: 9 maps clamps to 7', await h.input_value() == '7')
    await h.focus(); await pg.keyboard.type('4')
    check('mapart resize sheet: typing a digit replaces the number', await h.input_value() == '4', await h.input_value())
    await h.fill('7')
    check('mapart resize sheet: unchanged height greys out top and bottom anchors', await pg.evaluate("() => [...document.querySelectorAll('.resize-anchor-btn')].filter(b => b.disabled).map(b => b.dataset.anchor).sort().join(' ') === '.5,0 .5,1 0,0 0,1 1,0 1,1'"))
    await pg.locator('#resize-apply-btn').click(); await pg.wait_for_timeout(400)
    check('mapart resize sheet: 3 x 7 maps = 384 x 896 px', await pg.evaluate("() => gridW === 384 && gridH === 896"), await pg.evaluate("() => [gridW, gridH]"))

async def test_resize_sheet_no_autoselect_outside_mapart(pg):
    await pg.evaluate("() => openResizeCanvasSheet()")
    w = pg.locator('#resize-new-w')
    await w.focus(); await pg.wait_for_timeout(50); await pg.keyboard.type('4')
    check('resize sheet: outside Mapart, typing adds to the number (no auto-highlight)', await w.input_value() == '324', await w.input_value())

async def test_mapart_palette_locked(pg):
    await mapart_canvas(pg)
    sw = await pg.evaluate(SWATCHES)
    check('mapart palette: 61 flat map colours', len(sw) == 61 and len(set(sw)) == 61, len(sw))
    check('mapart palette: free colour picker hidden', await pg.evaluate("() => document.getElementById('pickerContainer').style.display === 'none'"))
    check('mapart palette: manage / swatch array hidden, staircase row shown', await pg.evaluate("() => document.getElementById('manageBtn').parentElement.style.display === 'none' && document.getElementById('mapartPaletteRow').style.display === ''"))
    await pg.evaluate("() => createSwatch('#123456')")
    check('mapart palette: adding an off-palette colour adds nothing', len(await pg.evaluate(SWATCHES)) == 61)
    await pg.evaluate("() => replaceVisiblePalette(['#000000'])")
    check('mapart palette: replacing the palette is refused', len(await pg.evaluate(SWATCHES)) == 61)
    await pg.evaluate(DRAW, [[[3, 3]], '#FF0001'])
    await pg.evaluate("() => { openPanel('colors'); handleManageClick(); }")
    check('mapart palette: Done button shows in rearrange mode', await pg.locator('#paletteDoneBtn').is_visible())
    await pg.evaluate("() => exitSwatchEditMode()")
    check('mapart palette: drawing an off-palette colour stores the nearest map colour', await px(pg, 3, 3) == '#DC0000', await px(pg, 3, 3))
    await pg.evaluate(DRAW, [[[4, 4]], 'rgba(10,10,10,0.3)'])
    check('mapart palette: mostly transparent paint becomes no block', await px(pg, 4, 4) is None)
    check('mapart palette: soft brush / colour to alpha hidden', await pg.evaluate("() => ['softBrushToolBtn','softEraserToolBtn','colorToAlphaToolBtn'].every(id => { const e = document.getElementById(id); return !e || e.style.display === 'none'; })"))

async def test_mapart_snap_matches_mapartcraft(pg):
    await mapart_canvas(pg)
    ref = [[[255,0,0],"#DC0000","#FF0000"],[[0,255,0],"#00BB32","#00D93A"],[[0,0,255],"#3737DC","#4040FF"],[[255,255,255],"#DCDCDC","#FFFFFF"],[[0,0,0],"#151515","#111111"],[[128,64,200],"#9941BA","#7F3FB2"],[[250,200,30],"#D7CD42","#D7CD42"],[[17,34,51],"#151515","#191919"]]
    got = await pg.evaluate("""(ref) => { const out = []; ref.forEach(([c]) => out.push(mapartSnapRGB(c[0], c[1], c[2])));
        mapartStaircase = true; mapartResetPaletteCache(); ref.forEach(([c]) => out.push(mapartSnapRGB(c[0], c[1], c[2])));
        mapartStaircase = false; mapartResetPaletteCache(); return out; }""", ref)
    want = [r[1] for r in ref] + [r[2] for r in ref]
    check('mapart snap: same picks as mapartcraft default (flat and staircase)', got == want, [got, want])

async def test_mapart_staircase_toggle(pg):
    await mapart_canvas(pg)
    await pg.evaluate("() => toggleMapartStaircase()")
    sw = await pg.evaluate(SWATCHES)
    check('mapart staircase: on shows 183 colours', len(sw) == 183, len(sw))
    check('mapart staircase: button and hint say so', await pg.evaluate("() => document.getElementById('mapartStaircaseBtn').textContent === 'STAIRCASE: ON' && document.getElementById('mapartPaletteHint').textContent.startsWith('183')"))
    await pg.evaluate(DRAW, [[[2, 2]], '#FF0000'])
    check('mapart staircase: light shade can be drawn', await px(pg, 2, 2) == '#FF0000')
    await pg.evaluate("() => toggleMapartStaircase()")
    check('mapart staircase: turning off with shaded pixels asks first', await pg.evaluate("() => document.getElementById('mapartStaircaseOffBox').style.display === '' && mapartStaircase === true"))
    await pg.evaluate("() => resolveMapartStaircaseOff('cancel')")
    check('mapart staircase: cancel keeps staircase on', await pg.evaluate("() => mapartStaircase === true") and len(await pg.evaluate(SWATCHES)) == 183)
    await pg.evaluate("() => { toggleMapartStaircase(); resolveMapartStaircaseOff('keep'); }")
    check('mapart staircase: keep leaves the pixel and flags it', await px(pg, 2, 2) == '#FF0000' and len(await pg.evaluate(SWATCHES)) == 61 and 'staircase shades' in await pg.locator('#mapartPaletteHint').text_content())

async def test_mapart_staircase_off_convert_undo(pg):
    await mapart_canvas(pg)
    await pg.evaluate("() => toggleMapartStaircase()")
    await pg.evaluate(DRAW, [[[1, 1]], '#FF0000'])
    await pg.evaluate(DRAW, [[[2, 1]], '#B40000'])
    await pg.evaluate(DRAW, [[[3, 1]], '#DC0000'])
    await pg.evaluate("() => { toggleMapartStaircase(); resolveMapartStaircaseOff('convert'); }")
    check('mapart staircase convert: light and dark become the normal shade', [await px(pg, 1, 1), await px(pg, 2, 1), await px(pg, 3, 1)] == ['#DC0000'] * 3, [await px(pg, 1, 1), await px(pg, 2, 1)])
    await pg.evaluate("() => undo()")
    check('mapart staircase convert: one undo restores both shades', await px(pg, 1, 1) == '#FF0000' and await px(pg, 2, 1) == '#B40000' and await px(pg, 3, 1) == '#DC0000')
    await pg.evaluate("() => redo()")
    check('mapart staircase convert: redo converts again', await px(pg, 1, 1) == '#DC0000' and await px(pg, 2, 1) == '#DC0000')

async def test_mapart_save_load_and_leave(pg):
    await mapart_canvas(pg, 2, 1)
    await pg.evaluate("() => toggleMapartStaircase()")
    await pg.evaluate(DRAW, [[[5, 5]], '#FF0000'])
    data = await pg.evaluate("() => JSON.parse(JSON.stringify(currentProjectSaveData('m')))")
    check('mapart save: profile and staircase saved', data['profile'] == 'mapart' and data['mapartStaircase'] is True)
    await pg.evaluate("() => { mapartStaircase = false; selectProfile('pixelArt'); }")
    check('mapart leave: Pixel Art gets its own palette back and the picker returns', await pg.evaluate("() => document.getElementById('pickerContainer').style.display === '' && !document.getElementById('palette').classList.contains('mapart-locked')") and len(await pg.evaluate(SWATCHES)) != 61)
    await pg.evaluate("(d) => new Promise(r => openProjectFromSaveData(d, {}, r))", data)
    await pg.wait_for_timeout(300)
    check('mapart load: reopens as mapart 256 x 128 with staircase on', await pg.evaluate("() => selectedProfile === 'mapart' && gridW === 256 && gridH === 128 && mapartStaircase === true") and len(await pg.evaluate(SWATCHES)) == 183)
    check('mapart load: pixel kept', await px(pg, 5, 5) == '#FF0000')

async def test_mapart_import_snaps(pg):
    await mapart_canvas(pg)
    ok = await pg.evaluate("""() => { const l = new PixelLayer('t', 128, 128); l.pixelData[0][0] = '#FF0001'; l.pixelData[1][0] = 'rgba(0,0,255,0.2)'; l.pixelData[2][0] = '#123456';
        mapartSnapLayerInPlace(l); return [l.pixelData[0][0], l.pixelData[1][0], l.pixelData[2][0]]; }""")
    check('mapart import: layer pixels snap to map colours, faint pixels become empty', ok[0] == '#DC0000' and ok[1] is None and ok[2] in await pg.evaluate("() => mapartAllowedHexes()"), ok)
    IMPORT = """([w, h]) => new Promise(res => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
        x.fillStyle = '#FF0102'; x.fillRect(0, 0, w, h); x.fillStyle = '#00FF00'; x.fillRect(0, 0, 1, 1);
        const img = new Image(); img.onload = () => { selectProfile('mapart'); importAsNewProjectFromImage(img, { name: 'pic.png' }); res(); }; img.src = c.toDataURL(); })"""
    await pg.evaluate(IMPORT, [256, 128]); await pg.wait_for_timeout(300)
    check('mapart import: 256 x 128 image opens as a 2 x 1 mapart, pixels snapped', await pg.evaluate("() => selectedProfile === 'mapart' && gridW === 256 && gridH === 128") and await px(pg, 0, 0) == '#00BB32' and await px(pg, 100, 100) == '#DC0000', [await px(pg, 0, 0), await px(pg, 100, 100)])
    await pg.evaluate(IMPORT, [200, 128]); await pg.wait_for_timeout(300)
    check('mapart import: 200 x 128 image falls back to Pixel Art, unsnapped', await pg.evaluate("() => selectedProfile === 'pixelArt' && gridW === 200") and await px(pg, 100, 100) == '#FF0102', await px(pg, 100, 100))
    check('mapart import: whole-map sizes accepted, others refused', await pg.evaluate("() => mapartDimensionsCompatible(256,128) && !mapartDimensionsCompatible(200,128) && !mapartDimensionsCompatible(1024,128)"))

async def test_mapart_resize_whole_maps(pg):
    await mapart_canvas(pg)
    await pg.evaluate("() => applyCanvasResizeOffset(300, 140, 0, 0)")
    check('mapart resize: snapped to whole maps (2 x 1)', await pg.evaluate("() => gridW === 256 && gridH === 128"), await pg.evaluate("() => [gridW, gridH]"))
    check('mapart resize: resize screen not offered', await pg.evaluate("() => !resizeScreenAllowed('mapart')"))

async def test_mapart_grid_lines(pg):
    await mapart_canvas(pg, 2, 2)
    LINES = "() => [document.querySelectorAll('#gridOverlay .grid-chunk-line').length, document.querySelectorAll('#gridOverlay .grid-map-line').length, getComputedStyle(document.getElementById('gridOverlay')).display]"
    check('grid: button lives in the View panel, off by default', await pg.evaluate("() => !!document.querySelector('#panel-view #gridToggleBtn') && !document.querySelector('#toolsDrawer #gridToggleBtn') && showGridLines === false"))
    await pg.evaluate("() => { toggleGridLines(); tZoom(4); }")
    # 256 x 256: chunk lines at 16..240 (15 per axis), map line at 128 (1 per axis)
    check('grid: mapart at 4x shows chunk (16px) and map (128px) lines', await pg.evaluate(LINES) == [30, 2, 'block'], await pg.evaluate(LINES))
    THICK = "() => { const c = document.querySelector('#gridOverlay .grid-chunk-line'), m = document.querySelector('#gridOverlay .grid-map-line'); return [c ? parseFloat(c.style.width) : null, m ? parseFloat(m.style.width) : null, m ? parseFloat(m.style.left) : null]; }"
    check('grid: map line is red at x = 128 * scale', await pg.evaluate("() => { const d = document.querySelector('#gridOverlay .grid-map-line'); return d.style.background.includes('229, 57, 53'); }"))
    check('grid: with pixel lines, chunk lines 2px and map lines 3px centred on 512', await pg.evaluate(THICK) == [2, 3, 511], await pg.evaluate(THICK))
    await pg.evaluate("() => { tZoom(3); }")
    check('grid: pixel lines hidden: chunk lines 1px (like the pixel lines), map lines 2px', await pg.evaluate(THICK) == [1, 2, 383] and (await pg.evaluate(LINES))[:2] == [30, 2], await pg.evaluate(THICK))
    await pg.evaluate("() => { tZoom(0.35); }")
    check('grid: at 0.35x chunk and pixel lines hide, map lines stay', await pg.evaluate(LINES) == [0, 2, 'block'] and await pg.evaluate("() => document.getElementById('gridOverlay').style.backgroundImage === 'none'"), await pg.evaluate(LINES))
    check('grid: chunk lines hidden: map lines 1px', (await pg.evaluate(THICK))[1] == 1, await pg.evaluate(THICK))
    data = await pg.evaluate("() => JSON.parse(JSON.stringify(currentProjectSaveData('g')))")
    check('grid: on/off saved with the project', data.get('gridLines') is True)
    await pg.evaluate("() => setGridLines(false)")
    await pg.evaluate("(d) => new Promise(r => openProjectFromSaveData(d, {}, r))", data)
    await pg.wait_for_timeout(300)
    check('grid: reopening the project turns it back on', await pg.evaluate("() => showGridLines === true && document.getElementById('gridToggleBtn').textContent.includes('ON')") and (await pg.evaluate(LINES))[1] == 2)
    await new_canvas(pg)
    check('grid: a new project starts with the grid off', await pg.evaluate("() => showGridLines === false") and (await pg.evaluate(LINES))[2] == 'none')
    await pg.evaluate("() => { toggleGridLines(); tZoom(8); }")
    check('grid: outside mapart only pixel lines, no chunk/map lines', (await pg.evaluate(LINES))[:2] == [0, 0] and await pg.evaluate("() => document.getElementById('gridOverlay').style.backgroundImage !== 'none'"))

SWATCH_CLICK = "(hex) => { const el = [...document.querySelectorAll('#palette .swatch-wrapper:not(#transparencyWrapper):not(#pickerContainer) .swatch')].find(e => rgbToHex(e.style.backgroundColor).toUpperCase() === hex); el.click(); return !!el; }"
BG_PX = "([x, y, bg]) => { const c = flattenLayersToCanvas(frames[activeFrameIndex].layerTree, bg ? backgroundColor : undefined); const d = c.getContext('2d').getImageData(x, y, 1, 1).data; return d[3] ? rgbToHexBytes(d[0], d[1], d[2]) : null; }"

async def test_background_fill(pg):
    await new_canvas(pg)
    check('bg: new Pixel Art project has no background', await pg.evaluate("() => backgroundColor === null && document.getElementById('bgSwatchColours').classList.contains('bg-none')"))
    pal = await pg.evaluate(SWATCHES)
    target, drawing = pal[1], pal[0]
    await pg.evaluate("(c) => handleSwatchClick(c)", drawing)
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(300)
    await pg.locator('#layersMoreMenuBtn').click(); await pg.locator('#layersBgBtn').click(); await pg.wait_for_timeout(150)
    check('bg: Layers Background button opens Colours in pick mode', await pg.evaluate("() => openPanelName === 'colors' && backgroundPickMode && document.getElementById('bgPickHint').style.display === ''"))
    await pg.evaluate(SWATCH_CLICK, target); await pg.wait_for_timeout(150)
    check('bg: tapping a swatch sets the background, drawing colour unchanged', await pg.evaluate("([t, d]) => backgroundColor === t && selectedColor === d && !backgroundPickMode", [target, drawing]))
    check('bg: goes back to the Layers drawer, both swatches show it', await pg.evaluate("(t) => openPanelName === 'layers' && rgbToHex(document.getElementById('layersBgSwatch').style.backgroundColor).toUpperCase() === t && rgbToHex(document.getElementById('bgSwatchColours').style.backgroundColor).toUpperCase() === t", target))
    check('bg: live fill sits under every layer', await pg.evaluate("() => { const el = document.getElementById('backgroundFill'); return container.firstChild === el && el.style.display === 'block' && parseFloat(el.style.width) === gridW * scale; }"))
    await pg.evaluate(DRAW, [[[1, 1]], '#FF0000'])
    check('bg: export flatten fills empty pixels, keeps drawn ones', await pg.evaluate(BG_PX, [0, 0, True]) == target and await pg.evaluate(BG_PX, [1, 1, True]) == '#FF0000')
    check('bg: tool flatten (bucket/eyedropper) still sees empty pixels', await pg.evaluate(BG_PX, [0, 0, False]) is None)
    data = await pg.evaluate("() => JSON.parse(JSON.stringify(currentProjectSaveData('b')))")
    check('bg: saved in the project', data.get('backgroundColor') == target)
    await pg.evaluate("() => undo()")
    check('bg: undo removes the background', await pg.evaluate("() => backgroundColor === null && document.getElementById('backgroundFill').style.display === 'none'"))
    await pg.evaluate("() => redo()")
    check('bg: redo brings it back', await pg.evaluate("(t) => backgroundColor === t", target))
    await pg.evaluate("() => { openPanel('colors'); }"); await pg.locator('#bgNoneBtn').click()
    check('bg: NONE clears it', await pg.evaluate("() => backgroundColor === null"))
    await pg.evaluate("(d) => new Promise(r => openProjectFromSaveData(d, {}, r))", data); await pg.wait_for_timeout(300)
    check('bg: reopening the project restores it', await pg.evaluate("(t) => backgroundColor === t && document.getElementById('backgroundFill').style.display === 'block'", target))
    await pg.locator('#bgPickBtn').click()
    await pg.evaluate("() => closePanel()")
    check('bg: closing the panel cancels pick mode', await pg.evaluate("() => !backgroundPickMode && !document.getElementById('palette').classList.contains('bg-picking')"))

async def test_background_mapart(pg):
    await mapart_canvas(pg)
    check('bg mapart: new mapart starts on white carpet, NONE hidden', await pg.evaluate("() => backgroundColor === '#DCDCDC' && document.getElementById('bgNoneBtn').style.display === 'none'"))
    await pg.evaluate("() => { openPanel('colors'); toggleBackgroundPickMode(); }")
    await pg.locator('#transparencyBtn').click()
    check('bg mapart: transparent swatch in pick mode cancels, never none', await pg.evaluate("() => backgroundColor === '#DCDCDC' && !backgroundPickMode"))
    check('bg mapart: setting a non-map colour snaps it', await pg.evaluate("() => { setBackgroundColor('#FF0001', true); return backgroundColor === '#DC0000'; }"))
    await pg.evaluate("() => toggleMapartStaircase()")
    await pg.evaluate("() => { toggleBackgroundPickMode(); }")
    await pg.evaluate(SWATCH_CLICK, '#FFFFFF')
    check('bg mapart: staircase on allows a light shade', await pg.evaluate("() => backgroundColor === '#FFFFFF'"))
    await pg.evaluate("() => toggleMapartStaircase()")
    check('bg mapart: staircase off moves it to the normal shade', await pg.evaluate("() => mapartStaircase === false && backgroundColor === '#DCDCDC'"))
    await pg.evaluate(DRAW, [[[3, 3]], '#DC0000'])
    check('bg mapart: PNG flatten has no transparent pixels', await pg.evaluate(BG_PX, [0, 0, True]) == '#DCDCDC' and await pg.evaluate(BG_PX, [3, 3, True]) == '#DC0000')
    data = await pg.evaluate("() => { const d = JSON.parse(JSON.stringify(currentProjectSaveData('m'))); delete d.backgroundColor; return d; }")
    await pg.evaluate("() => setBackgroundColor('#DC0000', false)")
    await pg.evaluate("(d) => new Promise(r => openProjectFromSaveData(d, {}, r))", data); await pg.wait_for_timeout(300)
    check('bg mapart: older mapart save without the field opens on white carpet', await pg.evaluate("() => backgroundColor === '#DCDCDC'"))

async def test_space_pan(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { tZoom(40); handleToolBtn('pencil'); selectedColor = '#FF0000'; }")
    await pg.wait_for_timeout(200)
    x, y = await grid_point(pg, 10, 10)
    before = await pg.evaluate("() => [-tView().cx, -tView().cy]")
    await pg.keyboard.down('Space')
    check('space pan: holding Space shows the grab cursor', await pg.evaluate("() => spacePanHeld && viewport.classList.contains('space-pan')"))
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x - 120, y - 90, steps=6); await pg.mouse.up()
    await pg.keyboard.up('Space')
    after = await pg.evaluate("() => [-tView().cx, -tView().cy]")
    check('space pan: Space + drag pans the view', after[0] > before[0] + 50 and after[1] > before[1] + 40, [before, after])
    check('space pan: nothing drawn while panning', await pg.evaluate("() => activeLayer().pixelData.every(c => c.every(v => v == null))"))
    check('space pan: releasing Space ends it', await pg.evaluate("() => !spacePanHeld && !viewport.classList.contains('space-pan')"))
    await tap(pg, 10, 10)
    check('space pan: the pencil draws again after release', await px(pg, 10, 10) == '#FF0000')
    await pg.evaluate("() => handleToolBtn('pan')")
    b2 = await pg.evaluate("() => -tView().cx")
    x, y = await grid_point(pg, 12, 12)
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + 100, y, steps=5); await pg.mouse.up()
    check('space pan: Pan tool mouse drag pans too (was broken)', await pg.evaluate("() => -tView().cx") < b2 - 50)
    ok = await pg.evaluate("""() => { const i = document.createElement('input'); document.body.appendChild(i); i.focus();
        i.dispatchEvent(new KeyboardEvent('keydown', { code: 'Space', key: ' ', bubbles: true })); const held = spacePanHeld; i.remove(); return held; }""")
    check('space pan: Space in a text field types instead of panning', ok is False)

REF_PNG = """() => { const c = document.createElement('canvas'); c.width = 64; c.height = 48; const x = c.getContext('2d');
    for (let by = 0; by < 6; by++) for (let bx = 0; bx < 8; bx++) { x.fillStyle = ((bx + by) % 2) ? '#123456' : '#ABCDEF'; x.fillRect(bx * 8, by * 8, 8, 8); }
    return c.toDataURL('image/png').split(',')[1]; }"""

MAKE_REF = """async (o) => { const c = document.createElement('canvas'); c.width = o.w; c.height = o.h; const g = c.getContext('2d');
    for (let y = 0; y < o.h; y += o.b) for (let x = 0; x < o.w; x += o.b) { g.fillStyle = ((x + y) / o.b) % 2 ? '#0000ff' : '#ff0000'; g.fillRect(x, y, o.b, o.b); }
    const img = new Image(); img.src = c.toDataURL(); await img.decode(); const l = new ReferenceLayer(o.name || 'Ref', img); addLayer(l); reindexDom(); setActiveLayer(layers.indexOf(l));
    Object.assign(l, o.at || {}); l.layoutCSS(); window.__ref = l; }"""
READ_PNG = """async (o) => { const b = await exportPngBlob(o.refs, o.k), img = new Image(); img.src = URL.createObjectURL(b); await img.decode(); const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d'); g.drawImage(img, 0, 0); return [img.width, img.height, ...o.at.map(p => [...g.getImageData(p[0], p[1], 1, 1).data])]; }"""

REF_AT = "(x, y) => { const d = __ref.sampleAt(x, y); return d && d[3]; }"

async def ref_mask_scene(pg, size=640, at=None):
    await pg.evaluate(MAKE_REF, {'w': size, 'h': size, 'b': size // 8, 'at': at or {'gx': 0, 'gy': 0, 'gw': 32, 'gh': 32}})
    await pg.evaluate("() => { addMaskLayer(); window.__m = activeLayer(); selectedColor = '#000000'; handleToolBtn('brush'); setTimeout(()=>0); }")
    await pg.evaluate("() => { window.pixelToolState.brushSize = 4; selectedColor = '#000000'; }"); await pg.wait_for_timeout(150)

async def drag_grid(pg, a, b):
    x0, y0 = await grid_point(pg, a[0] - .5, a[1] - .5); x1, y1 = await grid_point(pg, b[0] - .5, b[1] - .5)
    await pg.mouse.move(x0, y0); await pg.mouse.down(); await pg.mouse.move(x1, y1, steps=6); await pg.mouse.up(); await pg.wait_for_timeout(120)

async def test_refmask_paint(pg):
    await ref_mask_scene(pg)
    r = await pg.evaluate("() => [__m.type, __m.refSpace, __m.gridW, __m.gridH, maskTargetNode(findLayerNode(frames[0].layerTree, __m.id).node).layer === __ref, __ref.sampleAt(16, 16)[3]]")
    check('ref mask: starts blank at the picture size and hides nothing', r == ['mask', True, 640, 640, True, 255], r)
    await drag_grid(pg, (8, 16), (24, 16))
    r = await pg.evaluate("() => { const a = (x, y) => __ref.ctx.getImageData(x, y, 1, 1).data[3]; return [a(320, 320), a(320, 285), a(320, 275), a(320, 355), a(320, 365), a(10, 10), undoStack.length]; }")
    check('ref mask: a 4-pixel black stroke hides an 80 px band of the picture, sharply', r[:6] == [0, 0, 255, 0, 255, 255], r)
    img = await screen_px(pg, [await grid_screen(pg, 16, 16), await grid_screen(pg, 16, 4)])
    check('ref mask: the canvas shows the hole', img[0] != img[1] and max(img[0]) - min(img[0]) < 12, img)
    await pg.evaluate("() => { selectedColor = '#ffffff'; }"); await drag_grid(pg, (8, 16), (24, 16))
    check('ref mask: painting white brings it back', await pg.evaluate("() => __ref.ctx.getImageData(320, 320, 1, 1).data[3]") == 255)
    await pg.evaluate("() => { selectedColor = '#000000'; window.pixelToolState.brushSize = 8; handleToolBtn('softBrush'); }"); await drag_grid(pg, (16, 8), (16, 24))
    r = await pg.evaluate("() => [320, 300, 280, 260, 230].map(x => __ref.ctx.getImageData(x, 320, 1, 1).data[3])")
    check('ref mask: the soft brush fades out', r[0] < 60 and r == sorted(r) and r[-1] == 255 and 0 < r[2] < 255, r)
    await pg.evaluate("() => { clearLayerAt(layers.indexOf(__m)); }")
    check('ref mask: clearing it restores the untouched picture', await pg.evaluate("() => { const a = __ref.ctx.getImageData(0, 0, 640, 640).data, c = document.createElement('canvas'); c.width = c.height = 640; const g = c.getContext('2d'); g.drawImage(__ref.image, 0, 0); const b = g.getImageData(0, 0, 640, 640).data; return a.every((v, i) => v === b[i]); }"))

async def test_refmask_follows(pg):
    await ref_mask_scene(pg, at={'gx': 4, 'gy': 6, 'gw': 16, 'gh': 20})
    await pg.evaluate("() => { __ref.rotation = 30; __ref.flipH = true; __ref.layoutCSS(); }"); await pg.wait_for_timeout(100)
    await pg.evaluate("() => { window.pixelToolState.brushSize = 3; }")
    await tap(pg, 9, 14)
    r = await pg.evaluate(f"() => {{ const a = {REF_AT}; return [a(9, 14), a(14, 14), a(9, 19)]; }}")
    check('ref mask: paints under the finger on a moved, squashed, turned and flipped reference', r == [0, 255, 255], r)
    r = await pg.evaluate("() => { const [u, v] = (() => { const m = invertAffine(refToCanvasMatrix(refGeomOf(__ref), 640, 640)); return [m[0]*9.5+m[1]*14.5+m[2], m[3]*9.5+m[4]*14.5+m[5]]; })(); __ref.gx += 7; __ref.rotation = -50; __ref.flipH = false; __ref.gw = 24; __ref.layoutCSS(); const f = refToCanvasMatrix(refGeomOf(__ref), 640, 640); const x = Math.floor(f[0]*u+f[1]*v+f[2]), y = Math.floor(f[3]*u+f[4]*v+f[5]); return [__ref.sampleAt(x, y)[3], x !== 9 || y !== 14]; }")
    check('ref mask: the hole moves with the picture', r == [0, True], r)

async def test_refmask_history_and_save(pg):
    await ref_mask_scene(pg)
    await drag_grid(pg, (8, 16), (24, 16))
    a = "() => { syncNow(); const r = layers.find(l => l.type === 'reference'); return r.ctx.getImageData(320, 320, 1, 1).data[3]; }"
    await pg.evaluate("() => { window.syncNow = () => layers.forEach(l => l.type === 'reference' && l.syncMask(true)); }")
    seq = [await pg.evaluate(a)]
    for s in ('undo()', 'redo()', 'undo()', 'undo()', 'redo()', 'redo()'):
        await pg.evaluate(f"() => {{ {s}; }}"); seq.append(await pg.evaluate(a))
    check('ref mask: undo and redo, through adding the mask too', seq == [0, 255, 0, 255, 255, 255, 0], seq)
    r = await pg.evaluate("""() => new Promise(res => { const d = JSON.parse(JSON.stringify(currentProjectSaveData('r'))); openProjectFromSaveData(d, { name: 'r' }, () => { syncNow(); const m = layers.find(l => l.type === 'mask'), r = layers.find(l => l.type === 'reference');
        res([m.refSpace, m.gridW, m.hookedTo === r.id, r.ctx.getImageData(320, 320, 1, 1).data[3], r.ctx.getImageData(20, 20, 1, 1).data[3]]); }); })""")
    check('ref mask: saved and opened again', r == [True, 640, True, 0, 255], r)
    r = await pg.evaluate("() => { const r = layers.find(l => l.type === 'reference'); clearLayerTreeSelection(); layers.slice(-2).forEach(l => selectTreeNode(findLayerNode(frames[0].layerTree, l.id).node, true)); duplicateSelectedItems(); syncNow(); const q = layers.filter(l => l.type === 'reference'), m = layers.filter(l => l.type === 'mask'); return [q.length, m.length, m[1].hookedTo === q[1].id && q[1] !== q[0], q[1].ctx.getImageData(320, 320, 1, 1).data[3]]; }")
    check('ref mask: duplicating the pair keeps the copy masked by its own mask', r == [2, 2, True, 0], r)

async def test_refmask_attach_convert(pg):
    await ref_mask_scene(pg, at={'gx': 8, 'gy': 8, 'gw': 16, 'gh': 16})
    await pg.evaluate("() => { window.pixelToolState.brushSize = 6; }"); await tap(pg, 12, 12)
    r = await pg.evaluate("""() => { const t = frames[0].layerTree, n = l => findLayerNode(t, l.id).node; const base = layers[0]; bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=0;x<32;x++) base.setU32(x, y, packRGBA(0,255,0,255)); });
        performTreeDrop([n(__m)], n(base), 'after'); const px = flattenLayersToCanvas(frames[0].layerTree).getContext('2d'); const a = (x, y) => px.getImageData(x, y, 1, 1).data[3]; __ref.syncMask(true);
        return [__m.refSpace, __m.gridW, a(12, 12), a(20, 20), a(2, 2), __ref.sampleAt(12, 12)[3]]; }""")
    check('ref mask: dropped on a pixel layer it becomes a canvas mask in the same place', r == [False, 32, 0, 255, 255, 255], r)
    r = await pg.evaluate(f"() => {{ const t = frames[0].layerTree, n = l => findLayerNode(t, l.id).node; performTreeDrop([n(__m)], n(__ref), 'after'); const a = {REF_AT}; return [__m.refSpace, __m.gridW, a(12, 12), a(20, 20)]; }}")
    check('ref mask: and back onto the reference', r == [True, 640, 0, 255], r)
    r = await pg.evaluate("() => { const t = frames[0].layerTree; setActiveLayer(layers.indexOf(__ref)); copyReferencesAs([__ref], 'mask'); const c = activeLayer(); return [c.hookedTo, document.getElementById('appToast').textContent.includes('Not attached yet')]; }")
    check('ref mask: image as mask waits to be dragged somewhere', r == [None, True], r)

async def test_refmask_tools_and_resize(pg):
    await ref_mask_scene(pg)
    await drag_grid(pg, (8, 16), (24, 16))
    r = await pg.evaluate("() => { setActiveLayer(0); handleToolBtn('bucket'); setActiveLayer(layers.indexOf(__m)); return [REF_MASK_TOOLS.includes(currentTool), pnToolEnabled({ id: 'bucket' }), pnToolEnabled({ id: 'brush' }), pnToolEnabled({ id: 'eraser' })]; }")
    check('ref mask: only brushes, erasers, eyedropper and pan stay available', r == [True, False, True, True], r)
    await pg.evaluate("() => { __ref.opacity = 1; setActiveLayer(layers.indexOf(__ref)); handleToolBtn('eyedrop'); addMaskLayer(); window.__m = activeLayer(); }")
    check('ref mask: a new one is ready to paint on', await pg.evaluate("() => REF_MASK_PAINT_TOOLS.includes(currentTool)"))
    await pg.evaluate("() => { undo(); window.__ref = layers.find(l => l.type === 'reference'); window.__m = layers.find(l => l.type === 'mask'); setActiveLayer(layers.indexOf(__m)); }")
    r = await pg.evaluate("() => { applyCanvasResizeOffset(48, 40, 8, 4); const o = [__m.gridW, __ref.gx, __ref.sampleAt(24, 20)[3], __ref.sampleAt(24, 30)[3]]; undo(); return [...o, __m.gridW, __ref.gx, __ref.sampleAt(16, 16)[3]]; }")
    check('ref mask: resizing the canvas leaves it alone, undo too', r == [640, 8, 0, 255, 640, 0, 0], r)
    r = await pg.evaluate("() => { const i = layers.indexOf(__ref); const t = frames[0].layerTree; t.splice(t.findIndex(n => n.layer === __ref), 1); syncActiveLayersFromTree(); setActiveLayer(layers.indexOf(__m)); return [refMaskOwner(__m), maskTargetNode(t.find(n => n.layer === __m))]; }")
    check('ref mask: losing its reference leaves it not attached', r == [None, None], r)

async def test_refmask_mapart(pg):
    await pg.evaluate("() => { selectedProfile = 'mapart'; }")
    await ref_mask_scene(pg)
    await pg.evaluate("() => { __ref.setMapartMatch(true); __ref.mapartMatched(true); __ref.layoutCSS(); }")
    await drag_grid(pg, (8, 16), (24, 16)); await pg.wait_for_timeout(300)
    r = await pg.evaluate("() => { const d = (x, y) => __ref.mapartMatched(true).getContext('2d').getImageData(x, y, 1, 1).data[3]; return [d(16, 16), d(16, 4), __m.getU32(320, 320) >>> 0]; }")
    check('ref mask: map-colour references are masked, and mask greys are not snapped', r == [0, 255, 0xff000000], r)

async def test_refmask_3d(pg):
    await pg.evaluate("async () => { await m3LoadThree(); }")
    r = await pg.evaluate("""async () => { const l = new Model3DLayer('3D', 32, 32, null); l.m3Src = { demo: true }; addLayer(l); reindexDom(); setActiveLayer(layers.indexOf(l)); m3Kick(); for (let i = 0; i < 100 && !l.m3; i++) await new Promise(r => setTimeout(r, 100));
        await new Promise(r => setTimeout(r, 400)); addMaskLayer(); const m = activeLayer(); window.__ref = l; window.__m = m; const solid = () => { const d = l.ctx.getImageData(0, 0, l.el.width, l.el.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n; };
        const before = solid(), s = beginEdit(); for (const y of [0, 1, 2, 3]) for (const x of [0, 1, 2, 3]) m.tileForWrite(tileKey(x, y)).px.fill(0xff000000); commitEdit(s); m3Kick(); await new Promise(r => setTimeout(r, 400)); const masked = solid();
        const snap = m3Serialize(l).snap, im = new Image(); im.src = snap; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); g.drawImage(im, 0, 0); const q = g.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < q.length; i += 4) if (q[i]) n++;
        return [!!l.m3, m.gridW, before > 50, masked, n > 50, solid()]; }""")
    check('ref mask: works on 3D layers, and their saved view stays unmasked', r == [True, 1024, True, 0, True, 0], r)

async def test_refmask_speed(pg):
    await ref_mask_scene(pg, size=2048)
    await pg.wait_for_timeout(400)
    before = await pg.evaluate("() => stage.renderer.stats().patched")
    r = await pg.evaluate("""() => { const st = newRefStroke(__m, __ref); beginEdit(); refStrokeTo(st, 4, 4); __ref.syncMask(); let worst = 0; for (let i = 1; i <= 20; i++) { const t = performance.now(); refStrokeTo(st, 4 + i, 4 + i); __ref.syncMask(); __ref.ctx.getImageData(0, 0, 1, 1); worst = Math.max(worst, performance.now() - t); } return worst; }""")
    await pg.wait_for_timeout(200)
    after = await pg.evaluate("() => stage.renderer.stats().patched")
    print(f'      worst brush step on a 2048 px picture: {r:.1f} ms')
    check('ref mask: only the painted part goes to the graphics chip', after is None or after > before, [before, after])
    check('ref mask: brush steps on a 2048 px picture stay quick', r < 250, r)

async def test_refclip(pg):
    await pg.evaluate(MAKE_REF, {'w': 320, 'h': 320, 'b': 320, 'at': {'gx': 8, 'gy': 8, 'gw': 16, 'gh': 16}})
    await pg.evaluate("""() => { __ref.opacity = 0.8; addClipLayer(); const c = activeLayer(); window.__c = c; bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=0;x<20;x++) c.setU32(x, y, packRGBA(0,255,0,255)); }); c.redrawFromData(); stageKick(); }"""); await pg.wait_for_timeout(200)
    img = await screen_px(pg, [await grid_screen(pg, x, 12) for x in (4, 12, 22, 28)])
    check('ref clip: shows only inside the reference', await pg.evaluate("() => stage.on") and img[1][1] > 180 and img[2][0] > 180 and abs(img[0][1] - img[0][0]) < 12 and abs(img[3][1] - img[3][0]) < 12, img)
    r = await pg.evaluate(READ_PNG, {'refs': 'export', 'k': 10, 'at': [[40, 120], [120, 120], [220, 120], [79, 120], [80, 120]]})
    check('ref clip: exported the same way, with a sharp outline', r[2] == [0, 0, 0, 0] and r[3] == [0, 255, 0, 204] and r[4] == [255, 0, 0, 204] and r[5] == [0, 0, 0, 0] and r[6] == [0, 255, 0, 204], r)
    r = await pg.evaluate("() => new Promise(res => buildFramesFromSaveData(JSON.parse(JSON.stringify(currentProjectSaveData('r'))), b => { const l = b[0].layers; res(l[2].type === 'clip' && l[2].hookedTo === l[1].id); }))")
    check('ref clip: saved and opened again', r)

async def test_refmask_stack(pg):
    await ref_mask_scene(pg); await drag_grid(pg, (8, 8), (24, 8))
    await pg.evaluate("() => { addMaskLayer(); window.__m2 = activeLayer(); }"); await drag_grid(pg, (8, 24), (24, 24))
    r = await pg.evaluate("() => { __ref.syncMask(true); const a = y => __ref.ctx.getImageData(320, y, 1, 1).data[3]; const both = [a(160), a(480), a(320)]; __m.visible = false; __ref.syncMask(true); const one = [a(160), a(480)]; __m.visible = true; __ref.syncMask(true); return [__m2.refSpace, __m2.hookedTo === __ref.id, ...both, ...one]; }")
    check('ref stack: two masks both hide, and each can be switched off', r == [True, True, 0, 0, 255, 255, 0], r)
    await pg.evaluate("""() => { const paint = (c, x0) => { const l = activeLayer(); bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=x0;x<32;x++) l.setU32(x, y, c); }); l.redrawFromData(); }; addClipLayer(); paint(packRGBA(0,255,0,255), 10); addClipLayer(); paint(packRGBA(255,0,255,255), 20); stageKick(); }"""); await pg.wait_for_timeout(200)
    r = await pg.evaluate(READ_PNG, {'refs': 'export', 'k': 1, 'at': [[15, 16], [25, 16], [15, 8], [25, 24]]})
    img = await screen_px(pg, [await grid_screen(pg, 15, 16), await grid_screen(pg, 25, 16)])
    check('ref stack: two clips stack, cut by both masks', r[2:] == [[0, 255, 0, 255], [255, 0, 255, 255], r[4], r[5]] and img[0][1] > 200 and img[1][0] > 200 and img[1][1] < 60, [r, img])
    check('ref stack: no clip paint where a mask hides the picture', r[4][3] == 0, r)
    r = await pg.evaluate("() => { __ref.opacity = 1; reorderLayerTreeNode(findLayerNode(frames[0].layerTree, __m.id).node, 1); __ref.syncMask(true); return [refMaskOwner(__m) === __ref, refMaskOwner(__m2) === __ref, __m.gridW]; }")
    check('ref stack: reordering keeps both paintable', r == [True, True, 640], r)

async def test_refmask_renderers(pg):
    seen = {}
    base = pg.url.split('?')[0]
    for kind in ('webgl2', 'webgl1', 'canvas2d'):
        p2 = await pg.context.new_page()
        await p2.goto(base + '?renderer=' + kind); await p2.get_by_text('NEW CANVAS').click(); await p2.get_by_role('button', name='Create Canvas', exact=True).click()
        await p2.wait_for_function("() => RS.open"); await p2.locator('#rsConfirmBtn').click(); await p2.wait_for_function("() => !RS.open && layers.length === 1"); await p2.wait_for_timeout(900)
        await ref_mask_scene(p2, at={'gx': 2, 'gy': 2, 'gw': 28, 'gh': 28}); await p2.evaluate("() => { __ref.rotation = 20; __ref.layoutCSS(); tRot(0); }")
        await drag_grid(p2, (8, 16), (24, 16))
        await p2.evaluate(MAKE_REF, {'w': 64, 'h': 64, 'b': 64, 'name': 'C', 'at': {'gx': 20, 'gy': 20, 'gw': 10, 'gh': 10}})
        await p2.evaluate("() => { __ref.blendMode = 'screen'; __ref.opacity = 0.7; __ref.applyVisualState(); addClipLayer(); const c = activeLayer(); bulkPixelWrite(() => { for (let y=0;y<26;y++) for (let x=0;x<32;x++) c.setU32(x, y, packRGBA(0,200,90,200)); }); c.redrawFromData(); stageKick(); }"); await p2.wait_for_timeout(300)
        seen[kind] = [await p2.evaluate("() => stage.name + stage.on"), await screen_px(p2, [await grid_screen(p2, x, y) for x, y in STAGE_GRID])]
        await p2.close()
    d = {k: max(abs(p - q) for u, v in zip(seen['canvas2d'][1], seen[k][1]) for p, q in zip(u, v)) for k in ('webgl2', 'webgl1')}
    check('ref mask and clip: WebGL2, WebGL1 and Canvas2D agree', [seen[k][0] for k in seen] == ['WebGL2true', 'WebGL1true', 'Canvas2Dtrue'] and all(v <= 14 for v in d.values()), [d, [seen[k][0] for k in seen]])

async def test_reference_blend(pg):
    await pg.evaluate("() => { const l = activeLayer(); bulkPixelWrite(() => { for (let y=0;y<32;y++) for (let x=0;x<32;x++) l.setU32(x, y, packRGBA(x*8, 255-y*8, 128, 255)); }); l.redrawFromData(); }")
    await pg.evaluate(MAKE_REF, {'w': 64, 'h': 64, 'b': 8})
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(300)
    await pg.locator('#layerSettingsPane .layer-main-row select').select_option('multiply')
    check('ref blend: the blend menu sets it', await pg.evaluate("() => __ref.blendMode") == 'multiply')
    await pg.evaluate("() => closePanel()"); await pg.wait_for_timeout(300)
    on, d = await stage_vs_dom(pg)
    check('ref blend: multiply draws on the stage and matches', on and d <= 12, [on, d])
    r = await pg.evaluate("""() => new Promise(res => { const d = JSON.parse(JSON.stringify(currentProjectSaveData('r'))); buildFramesFromSaveData(d, b => res([b[0].layers[1].blendMode, cloneLayer(__ref).blendMode])); })""")
    check('ref blend: kept by save, load and copies', r == ['multiply', 'multiply'], r)

async def test_reference_export(pg):
    await pg.evaluate("() => { selectedColor = '#00ff00'; plot(0, 0); window.__clicks = 0; HTMLAnchorElement.prototype.click = function () { window.__clicks++; }; saveImage(); }")
    check('export: no references, no questions', await pg.evaluate("() => [__clicks, document.getElementById('export-modal').classList.contains('open')]") == [1, False])
    await pg.evaluate(MAKE_REF, {'w': 160, 'h': 160, 'b': 10, 'at': {'gx': 8, 'gy': 8, 'gw': 16, 'gh': 16}})
    await pg.evaluate("() => saveImage()")
    r = await pg.evaluate("() => [...document.querySelectorAll('.export-choice')].map(b => b.dataset.export)")
    check('export: with references it offers full detail, canvas size and without', r == ['full', 'canvas', 'none'], r)
    await pg.locator('.export-choice[data-export="full"]').click(); await pg.wait_for_function("() => __clicks === 2")
    check('export: choosing saves and closes', not await pg.evaluate("() => document.getElementById('export-modal').classList.contains('open')"))
    r = await pg.evaluate(READ_PNG, {'refs': True, 'k': 10, 'at': [[5, 5], [9, 9], [10, 10], [85, 85], [95, 85], [89, 89], [90, 89]]})
    check('export: full detail is 320 px, pixels are even blocks and the reference is sharp', r == [320, 320, [0, 255, 0, 255], [0, 255, 0, 255], [0, 0, 0, 0], [255, 0, 0, 255], [0, 0, 255, 255], [255, 0, 0, 255], [0, 0, 255, 255]], r)
    r = await pg.evaluate(READ_PNG, {'refs': True, 'k': 1, 'at': [[0, 0], [10, 10]]})
    check('export: canvas size includes the reference', r[:3] == [32, 32, [0, 255, 0, 255]] and r[3][3] == 255, r)
    r = await pg.evaluate(READ_PNG, {'refs': False, 'k': 1, 'at': [[0, 0], [10, 10]]})
    check('export: without references leaves it out', r == [32, 32, [0, 255, 0, 255], [0, 0, 0, 0]], r)
    r = await pg.evaluate("() => { const f = exportFullScale([{ sourceDensity: () => 9999 }]); return [f.k, gridW * f.k <= EXPORT_MAX_SIDE, f.ideal]; }")
    check('export: full detail is capped', r[1] and r[0] < r[2], r)
    await pg.evaluate("() => { __ref.visible = false; saveImage(); }")
    check('export: hidden references are ignored', await pg.evaluate("() => __clicks") == 3)

async def test_reference_layer(pg):
    import base64
    await new_canvas(pg)
    png = base64.b64decode(await pg.evaluate(REF_PNG))
    await pg.locator('#refInput').set_input_files({'name': 'ref.png', 'mimeType': 'image/png', 'buffer': png})
    await pg.wait_for_timeout(800)
    check('ref: reference layer added and fitted (64 x 48 into 32 x 32)', await pg.evaluate("() => activeLayer().type === 'reference' && activeLayer().gw === 32 && activeLayer().gh === 24"))
    await pg.evaluate("() => { tZoom(40); }")
    check('ref: canvas holds the image at its own size, not a zoom-sized buffer', await pg.evaluate("() => activeLayer().el.width === 64 && activeLayer().el.height === 48"))
    check('ref: auto shows sharp pixels when zoomed in', await pg.evaluate("() => activeLayer().el.style.imageRendering === 'pixelated'"))
    await pg.evaluate("() => { tZoom(0.25); }")
    check('ref: auto smooths when shrunk', await pg.evaluate("() => activeLayer().el.style.imageRendering === 'auto'"))
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(200)
    await pg.locator('#refSamplingRow button[data-sampling="pixel"]').click()
    check('ref: PIXEL forces sharp pixels at any zoom', await pg.evaluate("() => activeLayer().sampling === 'pixel' && activeLayer().el.style.imageRendering === 'pixelated'"))
    await pg.locator('#refSamplingRow button[data-sampling="smooth"]').click()
    await pg.evaluate("() => { tZoom(40); }")
    check('ref: SMOOTH forces smoothing even zoomed in', await pg.evaluate("() => activeLayer().el.style.imageRendering === 'auto'"))
    await pg.evaluate("() => { activeLayer().sampling = 'auto'; renderLayersPanel(); }"); await pg.wait_for_timeout(200)
    await pg.locator('#refActualSizeBtn').click()
    check('ref: 1:1 ACTUAL SIZE = 64 x 48 cells on whole-cell positions', await pg.evaluate("() => { const l = activeLayer(); return l.gw === 64 && l.gh === 48 && l.gx === -16 && l.gy === -8 && l.rotation === 0; }"))
    await pg.evaluate("() => { closePanel(); tZoom(8); }")
    # with the reference at 1:1 from (-16,-8), canvas cell (0,0) is image px (16,8) = block (2,1) -> odd -> #123456; cell (8,0) = block (3,1) -> even -> #ABCDEF
    await pg.evaluate("() => handleToolBtn('eyedrop')"); await tap(pg, 0, 0)
    check('ref: eyedropper on the selected reference picks its exact colour', await pg.evaluate("() => selectedColor") == '#123456', await pg.evaluate("() => selectedColor"))
    await pg.evaluate("() => setActiveLayer(0)")
    await pg.evaluate("() => handleToolBtn('eyedrop')"); await tap(pg, 8, 0)
    check('ref: eyedropper on a pixel layer still picks the reference shown underneath', await pg.evaluate("() => selectedColor") == '#ABCDEF', await pg.evaluate("() => selectedColor"))
    thumb_ok = await pg.evaluate("""() => new Promise(res => { const img = new Image(); img.onload = () => { const c = document.createElement('canvas'); c.width = 200; c.height = 200; const x = c.getContext('2d'); x.drawImage(img, 0, 0); res(x.getImageData(100, 100, 1, 1).data[3] > 0); }; img.src = generateThumbnailDataURL(frames, gridW, gridH, null); })""")
    check('ref: gallery card thumbnail shows the reference', thumb_ok)
    check('ref: PNG export still leaves it out (guide only)', await pg.evaluate("() => flattenLayersToCanvas(frames[activeFrameIndex].layerTree).getContext('2d').getImageData(5, 5, 1, 1).data[3] === 0"))
    th = await pg.evaluate("""() => new Promise(res => { const l = layers.find(l => l.type === 'reference'); const img = new Image(); img.onload = () => {
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0);
        const mid = x.getImageData(Math.floor(img.width / 2), Math.floor(img.height / 2), 1, 1).data;
        const big = new Image(); big.onload = () => { const c2 = document.createElement('canvas'); c2.width = big.width; c2.height = big.height; const y = c2.getContext('2d'); y.drawImage(big, 0, 0);
            res([img.width, Array.from(mid), Array.from(y.getImageData(Math.floor(big.width / 2), 0, 1, 1).data)]); }; big.src = makeThumbnail(l, 40); }; img.src = makeThumbnail(l, 6); })""")
    # 6 css px thumbnail of the 8px-block checker: blocks average out instead of nearest-neighbour picking one colour
    check('thumb: rendered at css size x devicePixelRatio', th[0] == 6 * await pg.evaluate("() => Math.min(3, window.devicePixelRatio || 1)"), th[0])
    check('thumb: shrinking averages colours (MediBang-style), not nearest-neighbour', th[1][0] not in (0x12, 0xAB) and 0x12 < th[1][0] < 0xAB, th[1])
    check('thumb: keeps the aspect ratio (64 x 48 letterboxed, top row is checker)', th[2][:3] in ([0x3A] * 3, [0x4A] * 3), th[2])
    data = await pg.evaluate("() => { layers.find(l => l.type === 'reference').sampling = 'pixel'; return JSON.parse(JSON.stringify(currentProjectSaveData('r'))); }")
    await pg.evaluate("(d) => new Promise(r => openProjectFromSaveData(d, {}, r))", data); await pg.wait_for_timeout(500)
    check('ref: display mode and 1:1 placement saved with the project', await pg.evaluate("() => { const l = layers.find(l => l.type === 'reference'); return l && l.sampling === 'pixel' && l.gw === 64 && l.gx === -16; }"))

async def test_mapart_reference_reopen(pg):
    await mapart_canvas(pg)
    big = """() => { const c = document.createElement('canvas'); c.width = 1200; c.height = 900; const x = c.getContext('2d');
        for (let i = 0; i < 400; i++) { x.fillStyle = 'hsl(' + (i * 37 % 360) + ',80%,50%)'; x.fillRect((i * 97) % 1200, (i * 53) % 900, 90, 70); }
        return c.toDataURL('image/png').split(',')[1]; }"""
    import base64
    png = base64.b64decode(await pg.evaluate(big))
    await pg.locator('#refInput').set_input_files({'name': 'big.png', 'mimeType': 'image/png', 'buffer': png})
    await pg.wait_for_timeout(1200)
    await pg.evaluate("() => { const l = layers.find(l => l.type === 'reference'); l.setMapartMatch(true); }")
    WAIT = "() => new Promise(r => { const t0 = performance.now(); (function w(){ if (!mapartMatchJobs.size || performance.now() - t0 > 15000) return r(); setTimeout(w, 50); })(); })"
    await pg.evaluate(WAIT)
    pid = await pg.evaluate("() => saveCurrentStateToStore(currentProjectId)")
    await pg.wait_for_timeout(500)
    await pg.reload(); await pg.wait_for_timeout(1500)
    await pg.evaluate("(id) => new Promise(r => openProjectFromStore(id || projectStore[0].id, r))", pid)
    await pg.evaluate(WAIT); await pg.wait_for_timeout(400)
    r = await pg.evaluate("() => { const l = layers.find(l => l.type === 'reference'); return [selectedProfile, l.mapartMatch, l.el.width, l.el.style.imageRendering, l.el.style.transform]; }")
    check('refmatch reopen: a big matched reference shows map colours on the canvas after reopening', r[1] and r[2] == gridW_js if False else (r[0] == 'mapart' and r[1] and r[2] == 128 and r[3] == 'pixelated' and r[4] == 'none'), r)

async def test_mapart_reference_match(pg):
    import base64
    await mapart_canvas(pg)
    png = base64.b64decode(await pg.evaluate(REF_PNG))
    await pg.locator('#refInput').set_input_files({'name': 'ref.png', 'mimeType': 'image/png', 'buffer': png})
    await pg.wait_for_timeout(800)
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(200)
    check('refmatch: MAPART COLOURS button shown on a reference in Mapart, off by default', await pg.locator('#refMapartMatchBtn').count() == 1 and not await pg.evaluate("() => activeLayer().mapartMatch"))
    await pg.locator('#refMapartMatchBtn').click(); await pg.wait_for_timeout(200)
    check('refmatch: on = canvas-sized, unrotated, sharp; default scaling pixel', await pg.evaluate("() => { const l = activeLayer(); return l.mapartMatch && l.mapartScaling === 'pixel' && l.el.width === 128 && l.el.height === 128 && l.el.style.transform === 'none' && l.el.style.imageRendering === 'pixelated'; }"))
    CHECK = """() => { const l = activeLayer(), d = l.el.getContext('2d').getImageData(0, 0, 128, 128).data, ok = new Set(mapartAllowedHexes()); let bad = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) { if (!d[i + 3]) continue; n++; if (d[i + 3] !== 255 || !ok.has(rgbToHexBytes(d[i], d[i + 1], d[i + 2]))) bad++; }
        const at = (x, y) => { const s = l.sampleAt(x, y); return s && s[3] ? rgbToHexBytes(s[0], s[1], s[2]) : null; };
        return { bad, n, a: at(32, 40), b: at(48, 48), out: at(5, 5), wa: mapartSnapColor('#ABCDEF'), wb: mapartSnapColor('#123456') }; }"""
    r = await pg.evaluate(CHECK)
    check('refmatch: every shown pixel is an allowed map colour, fully opaque, 64 x 48 of them', r['bad'] == 0 and r['n'] == 64 * 48, r)
    check('refmatch: pixel-perfect: each cell is its image pixel snapped', r['a'] == r['wa'] and r['b'] == r['wb'] and r['out'] is None, r)
    await pg.evaluate("() => toggleMapartStaircase()")
    r = await pg.evaluate(CHECK)
    check('refmatch: staircase on re-matches against the 3-shade palette', r['bad'] == 0 and r['a'] == r['wa'] and r['b'] == r['wb'], r)
    await pg.evaluate("() => setMapartColourMethod('euclidean')")
    r = await pg.evaluate(CHECK)
    check('refmatch: colour method change re-matches', r['a'] == r['wa'] and r['b'] == r['wb'], r)
    await pg.evaluate("() => setMapartColourMethod('mapartcraft')")
    await pg.evaluate("() => { const l = activeLayer(); l.gx = 0; l.gy = 0; l.gw = 32; l.gh = 24; l.layoutCSS(); renderLayersPanel(); }"); await pg.wait_for_timeout(150)
    px_mode = await pg.evaluate("() => { const s = activeLayer().sampleAt(0, 0); return rgbToHexBytes(s[0], s[1], s[2]); }")
    check('refmatch: PIXEL at half size picks one source pixel per cell (nearest)', px_mode in (await pg.evaluate("() => [mapartSnapColor('#ABCDEF'), mapartSnapColor('#123456')]")), px_mode)
    for mode in ('smooth', 'lanczos'):
        await pg.locator(f'#refMapartScalingRow button[data-scaling="{mode}"]').click(); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => { const l = activeLayer(), d = l.el.getContext('2d').getImageData(0, 0, 128, 128).data, ok = new Set(mapartAllowedHexes()); let bad = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] && !ok.has(rgbToHexBytes(d[i], d[i + 1], d[i + 2]))) bad++; return [l.mapartScaling, bad]; }")
        check(f'refmatch: {mode.upper()} scaling selected, still only map colours', r == [mode, 0], r)
    lz = await pg.evaluate("""() => { const c = document.createElement('canvas'); c.width = 8; c.height = 8; const x = c.getContext('2d'); x.fillStyle = '#336699'; x.fillRect(0, 0, 8, 8);
        const o = lanczosResizeImage(c, 4, 4).getContext('2d').getImageData(0, 0, 4, 4).data; return Array.from(o.slice(20, 24)); }""")
    check('refmatch: Lanczos keeps a flat colour flat', all(abs(a - b) <= 1 for a, b in zip(lz, [0x33, 0x66, 0x99, 255])), lz)
    await pg.evaluate("() => { closePanel(); tZoom(4); handleToolBtn('eyedrop'); }")
    await tap(pg, 3, 3)
    picked = await pg.evaluate("() => selectedColor")
    check('refmatch: eyedropper on it picks the matched map colour', picked == await pg.evaluate("() => { const s = activeLayer().sampleAt(3, 3); return rgbToHexBytes(s[0], s[1], s[2]); }"), picked)
    data = await pg.evaluate("() => JSON.parse(JSON.stringify(currentProjectSaveData('rm')))")
    await pg.evaluate("(d) => new Promise(r => openProjectFromSaveData(d, {}, r))", data); await pg.wait_for_timeout(500)
    check('refmatch: setting and scaling saved with the project', await pg.evaluate("() => { const l = layers.find(l => l.type === 'reference'); return l && l.mapartMatch && l.mapartScaling === 'lanczos' && l.el.width === 128; }"))
    # V2_8_10: per-layer colour matching method + progress toast
    await pg.evaluate("() => { const i = layers.findIndex(l => l.type === 'reference'); setActiveLayer(i); openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(200)
    check('refmethod: per-layer COLOUR MATCHING select shown, Default first', await pg.evaluate("() => { const s = document.getElementById('refMapartMethodSelect'); return !!s && s.value === '' && s.options[0].textContent.startsWith('Default'); }"))
    await pg.select_option('#refMapartMethodSelect', 'hct')
    check('refmethod: toast shows while matching, then hides', await pg.evaluate("() => new Promise(r => { const t = document.getElementById('mapartProgressToast'); const t0 = performance.now(); (function w(){ if (!mapartMatchJobs.size) return r(t.style.display === 'none'); if (performance.now() - t0 > 8000) return r(false); setTimeout(w, 50); })(); })"))
    r = await pg.evaluate("() => { const l = activeLayer(); const want = mapartSnapRGBWith('hct', 0x12, 0x34, 0x56); return [l.mapartMethod, l.mapartEffectiveMethod(), mapartColourMethod, want]; }")
    check('refmethod: layer uses HCT while the Customise default stays MapartCraft', r[:3] == ['hct', 'hct', 'mapartcraft'], r)
    check('refmethod: matched pixels use the layer method (synced read)', await pg.evaluate("() => { const l = activeLayer(), c = l.mapartMatched(), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, ok = new Set(mapartAllowedHexes()); for (let i = 0; i < d.length; i += 4) if (d[i + 3] && !ok.has(rgbToHexBytes(d[i], d[i+1], d[i+2]))) return false; return l._mmKey.split(',')[1] === 'hct'; }"))
    data = await pg.evaluate("() => JSON.parse(JSON.stringify(currentProjectSaveData('rm2')))")
    await pg.evaluate("(d) => new Promise(r => openProjectFromSaveData(d, {}, r))", data); await pg.wait_for_timeout(500)
    check('refmethod: per-layer method saved with the project', await pg.evaluate("() => layers.find(l => l.type === 'reference').mapartMethod === 'hct'"))
    await pg.evaluate("() => selectProfile('pixelArt')"); await pg.wait_for_timeout(200)
    check('refmatch: outside Mapart the reference shows the original image again', await pg.evaluate("() => { const l = layers.find(l => l.type === 'reference'); return l.el.width === 64 && l.el.height === 48 && l.el.style.transform !== 'none'; }"))

async def test_eyedrop_reopen_and_toast(pg):
    await new_canvas(pg)
    await pg.evaluate(DRAW, [[[3, 3]], '#123456'])
    await pg.evaluate("() => { tZoom(8); setEyedropReopen('tools', false); setEyedropReopen('colours', false); }")
    TOAST = "() => document.getElementById('eyedropToast').classList.contains('showing')"
    await pg.evaluate("() => openDrawer('tools')"); await pg.wait_for_timeout(400)
    check('eyedrop reopen: checkbox sits under the Tools eyedropper, unticked', await pg.evaluate("() => { const b = document.querySelector('#toolsDrawer .tool-btn[data-tool=eyedrop]'), c = document.getElementById('eyedropReopenTools'); return !!c && b.parentElement.nextElementSibling === c.closest('label') && document.querySelectorAll('#eyedropReopenTools').length === 1 && !c.checked && c.closest('label').textContent.includes('Open this menu after selecting a colour'); }"))
    await pg.locator('#toolsDrawer .tool-btn[data-tool=eyedrop]').click(); await pg.wait_for_timeout(450)
    check('eyedrop toast: shows when the eyedropper is active and drawers are closed', await pg.evaluate(TOAST) and await pg.locator('#eyedropToast').is_visible())
    check('eyedrop toast: says the eyedropper is active', 'eyedropper is active' in (await pg.locator('#eyedropToast').text_content()).lower())
    await tap(pg, 3, 3); await pg.wait_for_timeout(450)
    check('eyedrop reopen: unticked leaves the Tools drawer closed', await pg.evaluate("() => drawerOpenName === null && selectedColor === '#123456'"))
    check('eyedrop toast: gone once the tool is back to the pencil', not await pg.evaluate(TOAST))
    await pg.evaluate("() => openDrawer('tools')"); await pg.wait_for_timeout(400)
    await pg.locator('#eyedropReopenTools').click()
    await pg.locator('#toolsDrawer .tool-btn[data-tool=eyedrop]').click(); await pg.wait_for_timeout(450)
    await tap(pg, 3, 3); await pg.wait_for_timeout(450)
    check('eyedrop reopen: ticked reopens the Tools drawer after picking', await pg.evaluate("() => drawerOpenName === 'tools'"))
    await pg.evaluate("() => { closeDrawer(); openPanel('colors'); }")
    await pg.wait_for_timeout(400)
    check('eyedrop reopen: checkbox sits under the Colours eyedropper, unticked', await pg.evaluate("() => { const c = document.getElementById('eyedropReopenColours'); return !!c && !c.checked && document.getElementById('currentColourRow').nextElementSibling === c.closest('label'); }"))
    await pg.locator('#eyedropReopenColours').click()
    await pg.locator('#coloursEyedropBtn').click(); await pg.wait_for_timeout(450)
    check('eyedrop toast: shows after starting from Colours', await pg.evaluate(TOAST))
    await pg.evaluate("() => openPanel('layers')"); await pg.wait_for_timeout(300)
    await pg.evaluate("() => setLayersDrawerMode('full')"); await pg.wait_for_timeout(100)
    check('eyedrop toast: hidden while the full layers drawer is open', not await pg.evaluate(TOAST))
    await pg.evaluate("() => setLayersDrawerMode('strip')"); await pg.wait_for_timeout(100)
    check('eyedrop toast: shows with the layers drawer in compact view', await pg.evaluate(TOAST))
    await pg.evaluate("() => closePanel()"); await pg.wait_for_timeout(450)
    await tap(pg, 3, 3); await pg.wait_for_timeout(450)
    check('eyedrop reopen: ticked reopens the Colours panel after picking', await pg.evaluate("() => openPanelName === 'colors'"))
    check('eyedrop reopen: both choices saved', await pg.evaluate("() => { const v = JSON.parse(appStore.getItem('pixelart.eyedropReopen')); return v.tools === true && v.colours === true; }"))
    await pg.evaluate("() => { setEyedropReopen('tools', false); setEyedropReopen('colours', false); closePanel(); }")

async def test_eyedrop_faded_reference(pg):
    import base64
    await new_canvas(pg)
    png = base64.b64decode(await pg.evaluate(REF_PNG))
    await pg.locator('#refInput').set_input_files({'name': 'ref.png', 'mimeType': 'image/png', 'buffer': png})
    await pg.wait_for_timeout(800)
    await pg.evaluate("() => { const r = activeLayer(); r.setActualSize(); r.gx = 0; r.gy = 0; r.opacity = 0.3; r.applyVisualState(); const t = frames[activeFrameIndex].layerTree; t.unshift(...t.splice(t.findIndex(n => n.layer === r), 1)); syncActiveLayersFromTree(); setActiveLayer(layers.findIndex(l => l.type === 'pixel')); tZoom(8); closePanel(); }")
    for n in (1, 3):
        await pg.evaluate("(n) => { setEyedropSampleSize(n); handleToolBtn('eyedrop'); }", n)
        await tap(pg, 3, 3)
        c = await pg.evaluate("() => selectedColor")
        check(f'eyedrop: {n}x{n} on a pixel layer over a 30% reference picks its real colour', c == '#ABCDEF', c)
    await pg.evaluate("() => setEyedropSampleSize(1)")
    check('eyedrop: reference opacity left unchanged', await pg.evaluate("() => layers.find(l => l.type === 'reference').opacity === 0.3"))

async def test_mapart_pencil_after_empty_pick(pg):
    await mapart_canvas(pg)
    await pg.evaluate("() => handleSwatchClick('#DC0000')")
    await pg.evaluate("() => toggleMapartStaircase()")
    await pg.evaluate("() => { tZoom(4); closePanel(); handleToolBtn('eyedrop'); }")
    await tap(pg, 10, 10)
    check('mapart empty pick: eyedropper on an empty pixel picks transparent', await pg.evaluate("() => selectedColor") is None)
    await pg.evaluate("() => handleToolBtn('pencil')")
    c = await pg.evaluate("() => selectedColor")
    check('mapart empty pick: pencil goes back to the last real colour, not the last palette swatch', c == '#DC0000', c)

async def test_eyedrop_from_colours(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { handleToolBtn('pencil'); handleSwatchClick('#FF0000'); }")
    await pg.evaluate(DRAW, [[[4, 4]], '#FF0000'])
    await pg.evaluate("() => { handleSwatchClick('#00FF00'); setBackgroundColor('#0000FF', false); openPanel('colors'); }"); await pg.wait_for_timeout(200)
    chip = await pg.evaluate("() => getComputedStyle(document.getElementById('currentColourChip')).backgroundColor")
    check('colours: drawing colour chip shows the selected colour, not the background', chip == 'rgb(0, 255, 0)', chip)
    check('colours: background swatch is labelled BG', await pg.evaluate("() => getComputedStyle(document.getElementById('bgSwatchColours'), '::after').content") == '"BG"')
    await pg.locator('#coloursEyedropBtn').click(); await pg.wait_for_timeout(200)
    check('colours: EYEDROPPER closes the drawer and arms the eyedropper', await pg.evaluate("() => currentTool === 'eyedrop' && openPanelName === null"))
    await tap(pg, 4, 4)
    check('colours: pick sets the colour, returns to the pencil and leaves Colours closed', await pg.evaluate("() => selectedColor === '#FF0000' && currentTool === 'pencil' && openPanelName !== 'colors'"), await pg.evaluate("() => [selectedColor, currentTool, openPanelName]"))
    check('colours: chip updates to the picked colour', await pg.evaluate("() => getComputedStyle(document.getElementById('currentColourChip')).backgroundColor") == 'rgb(255, 0, 0)')
    await pg.evaluate("() => { closePanel(); openDrawer('tools'); }"); await pg.wait_for_timeout(200)
    await pg.locator('#toolsDrawer .tool-btn[data-tool="eyedrop"]').click(); await pg.wait_for_timeout(200)
    check('tools: Select a colour closes the Tools drawer at once', await pg.evaluate("() => currentTool === 'eyedrop' && drawerOpenName === null && !document.getElementById('toolsDrawer').classList.contains('open')"))
    await tap(pg, 4, 4)
    check('colours: eyedropper from the Tools drawer does not open Colours', await pg.evaluate("() => openPanelName === null"))
    await pg.evaluate("() => openDrawer('tools')"); await pg.wait_for_timeout(200)
    await pg.locator('#toolsDrawer .tool-btn[data-tool="pencil"]').click(); await pg.wait_for_timeout(100)
    check('tools: other tools still leave the drawer open', await pg.evaluate("() => drawerOpenName === 'tools'"))

async def test_mapart_colour_methods(pg):
    await mapart_canvas(pg)
    r = await pg.evaluate("""() => ({ red65: colourLab(255,0,0,false), red50: colourLab(255,0,0,true),
        de: [colourDeltaE2000([50,2.6772,-79.7751],[50,0,-82.7485]), colourDeltaE2000([50,0,0],[50,-1,2]), colourDeltaE2000([50,2.5,0],[73,25,-18]), colourDeltaE2000([60.2574,-34.0099,36.2677],[60.4626,-34.1751,39.4387])],
        hct: colourHct(255,0,0) })""")
    close = lambda a, b, t: all(abs(x - y) <= t for x, y in zip(a, b))
    check('colour: sRGB red in CIE Lab D65 / D50 matches published values', close(r['red65'], [53.2408, 80.0925, 67.2032], 0.01) and close(r['red50'], [54.2917, 80.8125, 69.8851], 0.01), r)
    check('colour: CIEDE2000 matches Sharma et al. 2005 test pairs 1, 7, 17, 25', close(r['de'], [2.0425, 2.3669, 27.1492, 1.2644], 0.0001), r['de'])
    check('colour: HCT of #FF0000 matches Material (hue 27.41, chroma 113.36, tone 53.24)', close(r['hct'], [27.408, 113.357, 53.24], 0.02), r['hct'])
    check('colour: Customise lists the 7 methods, default selected', await pg.evaluate("() => document.getElementById('mapartColourMethodSelect').options.length === 7 && mapartColourMethod === 'mapartcraft'"))
    # each method's snap must equal an independent brute-force nearest search in that method's space
    res = await pg.evaluate("""() => { const pal = mapartAllowedHexes().slice(); const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
        const sq = (p, q) => (p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2;
        const spaces = { euclidean: c => c, 'cie76-d65': c => colourLab(...c, false), 'cie76-d50': c => colourLab(...c, true), 'ciede2000-d65': c => colourLab(...c, false), 'ciede2000-d50': c => colourLab(...c, true), hct: c => colourHctPoint(...c) };
        const tests = [[74,144,217],[200,120,40],[30,200,180],[250,180,200],[90,60,140],[128,128,20],[10,10,60],[230,230,140]];
        const out = {}; let differs = false;
        const dflt = tests.map(t => { setMapartColourMethod('mapartcraft'); return mapartSnapColor(rgbToHexBytes(...t)); });
        for (const [m, f] of Object.entries(spaces)) {
            setMapartColourMethod(m);
            out[m] = tests.every((t, ti) => { const v = f(t); let best = null, bd = Infinity;
                for (const h of pal) { const q = f(rgb(h)); const d = m.startsWith('ciede') ? colourDeltaE2000(v, q) : sq(v, q); if (d < bd) { bd = d; best = h; } }
                const got = mapartSnapColor(rgbToHexBytes(...t)); if (got !== dflt[ti]) differs = true; return got === best; });
        }
        setMapartColourMethod('mapartcraft'); return [out, differs]; }""")
    check('colour: every method snaps to its true nearest map colour', all(res[0].values()), res[0])
    check('colour: switching method really changes some picks', res[1])
    await pg.evaluate("() => setMapartColourMethod('hct')")
    await pg.reload(); await pg.wait_for_timeout(1200)
    check('colour: method is remembered app-wide', await pg.evaluate("() => mapartColourMethod === 'hct' && document.getElementById('mapartColourMethodSelect').value === 'hct'"))
    await pg.evaluate("() => setMapartColourMethod('mapartcraft')")
    await mapart_canvas(pg)
    await pg.evaluate("() => { mapartSnapToasts = true; createSwatch('#4A90D9'); }")
    check('colour: debug snap toast names the map colour', '\u2192' in (await pg.locator('#appToast').text_content() or '') and await pg.evaluate("() => /^#[0-9A-F]{6}$/.test(selectedColor)"), await pg.locator('#appToast').text_content())
    await pg.evaluate("() => { mapartSnapToasts = false; saveMapartPrefs(); }")

async def test_eyedrop_sample_size(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { tZoom(10); }")
    # 3x3 around (5,5): 4 red, 5 blue -> average; one transparent pixel elsewhere doesn't darken a 3x3 at (20,20)
    await pg.evaluate(DRAW, [[[4,4],[5,4],[6,4],[4,5]], '#FF0000'])
    await pg.evaluate(DRAW, [[[5,5],[6,5],[4,6],[5,6],[6,6]], '#0000FF'])
    await pg.evaluate(DRAW, [[[19,19],[20,19],[21,19],[19,20],[20,20],[21,20],[19,21],[20,21]], '#00FF00'])
    await pg.evaluate("() => handleToolBtn('eyedrop')")
    check('eyedrop: sample size row shows while the eyedropper is on', await pg.evaluate("() => document.getElementById('eyedropControls').style.display === '' && document.querySelectorAll('#eyedropSampleRow button').length === 7"))
    await pg.evaluate("() => openDrawer('tools')"); await pg.wait_for_timeout(300)
    await pg.locator('#eyedropSampleRow button[data-size="3"]').click()
    await pg.evaluate("() => closeDrawer()"); await pg.wait_for_timeout(300)
    await tap(pg, 5, 5)
    check('eyedrop: 3 x 3 averages the square', await pg.evaluate("() => selectedColor") == '#71008E', await pg.evaluate("() => selectedColor"))
    await pg.evaluate("() => handleToolBtn('eyedrop')"); await tap(pg, 20, 20)
    check('eyedrop: transparent pixels in the square do not darken it', await pg.evaluate("() => selectedColor") == '#00FF00', await pg.evaluate("() => selectedColor"))
    await pg.evaluate("() => handleToolBtn('eyedrop')"); await tap(pg, 28, 28)
    check('eyedrop: an empty square picks transparent', await pg.evaluate("() => selectedColor") is None)
    check('eyedrop: sample size remembered', await pg.evaluate("() => appStore.getItem(EYEDROP_PREFS_KEY) === '3'"))
    await pg.evaluate("() => { handleToolBtn('eyedrop'); setEyedropSampleSize(1); }"); await tap(pg, 5, 5)
    check('eyedrop: POINT picks the single pixel', await pg.evaluate("() => selectedColor") == '#0000FF')

LAYER_GRID = "() => { const l = activeLayer(); const out = {}; for (let x = 0; x < gridW; x++) for (let y = 0; y < gridH; y++) { const v = l.pixelData[x][y]; if (v != null) out[x + ',' + y] = v; } return out; }"

async def test_transform_basics(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { appStore.removeItem(XF_PREFS_KEY); xfPrefs = { moveStep: 1, sizeStep: 1, rotStep: 15, interp: 'nearest', lock: true }; }")
    # 3 x 2 pattern at (4,4): row0 A B C, row1 D E F
    cols = {(4,4):'#AA0000',(5,4):'#00AA00',(6,4):'#0000AA',(4,5):'#AAAA00',(5,5):'#00AAAA',(6,5):'#AA00AA'}
    for (x, y), c in cols.items(): await pg.evaluate(DRAW, [[[x, y]], c])
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }"); await pg.wait_for_timeout(300)
    await pg.locator('#layerTransformOpenBtn').click(); await pg.wait_for_timeout(300)
    check('xf: TRANSFORM opens the full screen around the layer content', await pg.evaluate("() => XF.open && document.getElementById('xfScreen').style.display === 'flex' && XF.st.w === 3 && XF.st.h === 2 && XF.st.cx === 5.5 && XF.st.cy === 5"))
    check('xf: Perspective and Puppet are shown as planned, Default is active', await pg.evaluate("() => document.querySelector('.xf-tab.active').textContent.trim().endsWith('Default') && [...document.querySelectorAll('.xf-tab-later')].map(b => b.dataset.mode).join() === 'perspective,puppet' && document.querySelectorAll('.xf-tab-later').length === 2"))
    await pg.locator('#xfMoveStep').fill('10'); await pg.locator('#xfMoveStep').dispatch_event('change')
    await pg.locator('#xfRightBtn').click()
    check('xf: typed move step: one arrow press moves 10 px', await pg.evaluate("() => xfPrefs.moveStep === 10 && document.getElementById('xfX').value === '14'"))
    await pg.keyboard.press('ArrowDown')
    check('xf: keyboard arrows nudge by the step', await pg.evaluate("() => XF.st.cy === 15"))
    await pg.locator('#xfDoneBtn').click(); await pg.wait_for_timeout(200)
    g = await pg.evaluate(LAYER_GRID)
    check('xf: Done moves the pixels exactly (nearest)', g == {f'{x+10},{y+10}': c for (x, y), c in cols.items()}, g)
    check('xf: one undo step', await pg.evaluate("() => undoStack[undoStack.length - 1].type === 'layerTransform'"))
    await pg.evaluate("() => undo()")
    check('xf: undo puts them back', await pg.evaluate(LAYER_GRID) == {f'{x},{y}': c for (x, y), c in cols.items()})
    await pg.evaluate("() => redo()"); await pg.evaluate("() => undo()")
    # rotate 90 clockwise
    await pg.evaluate("() => { xfPrefs.rotStep = 90; xfOpen(); }")
    await pg.locator('#xfRotRightBtn').click(); await pg.evaluate("() => xfDone()")
    g = await pg.evaluate(LAYER_GRID)
    # box 3x2 centred (5.5,5) turns into 2 wide x 3 tall; edges snap to whole cells: x 5..6, y 4..6. Clockwise: left column = old bottom row.
    want = {'6,4':'#AA0000','6,5':'#00AA00','6,6':'#0000AA','5,4':'#AAAA00','5,5':'#00AAAA','5,6':'#AA00AA'}
    check('xf: rotate 90 with nearest keeps every pixel (columns become rows)', g == want, g)
    await pg.evaluate("() => undo()")
    await pg.evaluate("() => { xfOpen(); xfFlip('h'); xfDone(); }")
    g = await pg.evaluate(LAYER_GRID)
    check('xf: flip H mirrors in place', g == {'6,4':'#AA0000','5,4':'#00AA00','4,4':'#0000AA','6,5':'#AAAA00','5,5':'#00AAAA','4,5':'#AA00AA'}, g)
    await pg.evaluate("() => undo()")
    await pg.evaluate("() => { xfPrefs.sizeStep = 3; xfOpen(); }")
    await pg.locator('#xfGrowBtn').click()
    check('xf: + grows by the size step in px of width, height follows (ratio locked)', await pg.evaluate("() => XF.st.w === 6 && XF.st.h === 4"))
    await pg.evaluate("() => xfDone()")
    g = await pg.evaluate(LAYER_GRID)
    check('xf: 2x nearest resize doubles each pixel, centre anchored', len(g) == 24 and g.get('3,3') == '#AA0000' and g.get('4,4') == '#AA0000' and g.get('8,6') == '#AA00AA', sorted(g)[:4])
    await pg.evaluate("() => undo()")
    n_undo = await pg.evaluate("() => undoStack.length")
    await pg.evaluate("() => { xfOpen(); XF.st.cx += 4; }")
    await pg.locator('#xfCancelBtn').click()
    check('xf: cancel changes nothing and adds no undo step', await pg.evaluate("() => !XF.open && undoStack.length") == n_undo and await pg.evaluate(LAYER_GRID) == {f'{x},{y}': c for (x, y), c in cols.items()})
    # handle drag: right edge with ratio unlocked -> centre stays (V2_8_6: handles anchor at the centre)
    await pg.evaluate("() => { xfPrefs.lock = false; xfPrefs.centre = true; xfOpen(); }"); await pg.wait_for_timeout(200)
    p0 = await pg.evaluate("() => { const m = xfViewMetrics(); const [gx, gy] = (typeof boxPoint === 'function' ? boxPoint : xfBoxPoint)(XF.st, 1, 0); return [m.rect.left + m.ox + gx * m.sc, m.rect.top + m.oy + gy * m.sc, m.sc]; }")
    await pg.mouse.move(p0[0], p0[1]); await pg.mouse.down(); await pg.mouse.move(p0[0] + 3 * p0[2], p0[1], steps=4); await pg.mouse.up()
    check('xf: dragging the right handle widens both sides, centre stays put', await pg.evaluate("() => Math.abs(XF.st.w - 9) < 0.01 && Math.abs(XF.st.cx - 5.5) < 0.01 && XF.st.h === 2"), await pg.evaluate("() => XF.st"))
    await pg.keyboard.press('Escape')
    check('xf: Escape cancels', await pg.evaluate("() => !XF.open"))
    # off-canvas content is cut on Done
    await pg.evaluate("() => { xfOpen(); XF.st.cx -= 5; xfDone(); }")
    g = await pg.evaluate(LAYER_GRID)
    check('xf: content pushed off the canvas is cut off on Done', g == {'0,4':'#00AA00','0,5':'#00AAAA','1,4':'#0000AA','1,5':'#AA00AA'}, g)
    check('xf: step prefs remembered', await pg.evaluate("() => JSON.parse(appStore.getItem(XF_PREFS_KEY)).moveStep === 10"))

async def test_transform_selection_and_kinds(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { xfPrefs = { moveStep: 1, sizeStep: 1, rotStep: 15, interp: 'nearest', lock: true }; }")
    await pg.evaluate(DRAW, [[[x, 10] for x in range(2, 8)], '#123456'])
    # select only x 2..4 of the row
    await pg.evaluate("() => { const big = typeof SelMask === 'function', m = big ? new SelMask() : new Uint8Array(gridW * gridH); for (let x = 2; x <= 4; x++) { if (big) m.set(x, 10, 1); else m[10 * gridW + x] = 1; } window.selAt = (x, y) => (big ? wandSelection.get(x, y) : wandSelection[y * gridW + x]) === 1; setSelectionRaw(m, 3, selectionBoundsFromMask(m)); renderLayersPanel(); }")
    check('xf: with a selection the button says Transform selection', await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); return document.getElementById('layerTransformOpenBtn').dataset.label === 'Transform selection'; }"))
    await pg.evaluate("() => { xfOpen(); XF.st.cy += 5; xfDone(); }")
    g = await pg.evaluate(LAYER_GRID)
    check('xf: only the selected pixels move, the rest stays', g == {'2,15':'#123456','3,15':'#123456','4,15':'#123456','5,10':'#123456','6,10':'#123456','7,10':'#123456'}, g)
    check('xf: the selection moves with them', await pg.evaluate("() => selAt(3, 15) && !selAt(3, 10) && wandSelectionCount === 3"))
    await pg.evaluate("() => undo()")
    check('xf: undo restores pixels and selection together', await pg.evaluate("() => selAt(3, 10)") and len(await pg.evaluate(LAYER_GRID)) == 6 and (await pg.evaluate(LAYER_GRID)).get('3,10') == '#123456')
    await pg.evaluate("() => setSelectionRaw(null, 0, null)")
    # bicubic gives smooth in-between colours, no garbage
    await pg.evaluate("() => { xfPrefs.interp = 'bicubic'; xfOpen(); XF.st.rot = 30; XF.st.w *= 2; XF.st.h *= 2; xfDone(); }")
    g = await pg.evaluate(LAYER_GRID)
    check('xf: bicubic rotate/scale makes smooth edges (partial alpha), valid colours', any(v.startswith('rgba(') for v in g.values()) and all(v.startswith('#') or v.startswith('rgba(') for v in g.values()) and 'NaN' not in ''.join(g.values()), list(g.values())[:3])
    await pg.evaluate("() => undo()")
    # reference: lossless params
    import base64
    png = base64.b64decode(await pg.evaluate(REF_PNG))
    await pg.locator('#refInput').set_input_files({'name': 'ref.png', 'mimeType': 'image/png', 'buffer': png}); await pg.wait_for_timeout(700)
    r = await pg.evaluate("() => { const l = activeLayer(); xfOpen(); XF.st.rot = 45; XF.st.cx += 3; xfDone(); return [l.type, l.rotation, l.gx, undoStack[undoStack.length - 1].kind]; }")
    check('xf: reference layers just get new position/rotation (no resampling)', r[0] == 'reference' and r[1] == 45 and abs(r[2] - 3) < 0.01 and r[3] == 'reference', r)
    await pg.evaluate("() => undo()")
    check('xf: reference undo', await pg.evaluate("() => activeLayer().rotation === 0 && activeLayer().gx === 0"))
    # mapart: smooth resampling still ends on map colours
    await mapart_canvas(pg)
    await pg.evaluate(DRAW, [[[x, y] for x in range(10, 20) for y in range(10, 20)], '#DC0000'])
    await pg.evaluate(DRAW, [[[x, y] for x in range(14, 16) for y in range(10, 20)], '#3F6EDC'])
    ok = await pg.evaluate("() => { xfPrefs.interp = 'bilinear'; xfOpen(); XF.st.rot = 20; xfDone(); const allowed = new Set(mapartAllowedHexes()); let n = 0; for (let x = 0; x < gridW; x++) for (let y = 0; y < gridH; y++) { const v = activeLayer().pixelData[x][y]; if (v != null) { n++; if (!allowed.has(v)) return 'bad ' + v; } } return n; }")
    check('xf: mapart results snap to map colours', isinstance(ok, int) and ok > 50, ok)
    check('xf: Vector layers are not offered yet', await pg.evaluate("() => { addVectorLayer(); return xfOpen() === false && !XF.open; }"))

GRID_AT = "([x, y]) => { const r = container.getBoundingClientRect(); return [(x - r.left) / (r.width / gridW), (y - r.top) / (r.height / gridH)]; }"

async def test_wheel_zoom_anchor(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { tZoom(10); handleToolBtn('pencil'); }")
    await pg.wait_for_timeout(200)
    x, y = await grid_point(pg, 16, 16)
    await pg.keyboard.down('Space')
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x - 140, y - 100, steps=6); await pg.mouse.up()
    await pg.keyboard.up('Space')
    mx, my = await grid_point(pg, 6, 9)
    before = await pg.evaluate(GRID_AT, [mx, my])
    await pg.mouse.move(mx, my); await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(200)
    after = await pg.evaluate(GRID_AT, [mx, my])
    check('wheel zoom: after a Space pan, zooming in keeps the point under the mouse', await pg.evaluate("() => scale") == 12 and abs(before[0] - after[0]) < 0.3 and abs(before[1] - after[1]) < 0.3, [before, after])
    await pg.mouse.wheel(0, 100); await pg.wait_for_timeout(200)
    after2 = await pg.evaluate(GRID_AT, [mx, my])
    check('wheel zoom: zooming out is anchored too', await pg.evaluate("() => scale") == 10 and abs(before[0] - after2[0]) < 0.3 and abs(before[1] - after2[1]) < 0.3, [before, after2])

async def test_mouse_cursor_visibility(pg):
    await new_canvas(pg)
    await pg.evaluate("() => { tZoom(10); handleToolBtn('pencil'); }")
    x, y = await grid_point(pg, 10, 10)
    await pg.mouse.move(x, y); await pg.mouse.move(x + 3, y + 3)
    check('cursor: pencil on a pixel layer uses the pixel cursor (system pointer hidden)', await pg.evaluate("() => container.classList.contains('pixel-cursor-mode') && getComputedStyle(container).cursor === 'none'"))
    await pg.wait_for_timeout(800)
    check('cursor: with a mouse the pixel cursor stays while hovering', await pg.evaluate("() => pixelCursor.classList.contains('visible')"))
    import base64
    png = base64.b64decode(await pg.evaluate(REF_PNG))
    await pg.locator('#refInput').set_input_files({'name': 'ref.png', 'mimeType': 'image/png', 'buffer': png}); await pg.wait_for_timeout(700)
    await pg.mouse.move(x + 6, y + 6)
    check('cursor: over a reference layer the system pointer shows', await pg.evaluate("() => !container.classList.contains('pixel-cursor-mode') && getComputedStyle(container).cursor !== 'none'"))
    await pg.evaluate("() => { setActiveLayer(0); handleToolBtn('pan'); }")
    await pg.mouse.move(x + 9, y + 9)
    check('cursor: a tool without a pixel cursor shows the system pointer', await pg.evaluate("() => !container.classList.contains('pixel-cursor-mode')"))

async def test_transform_live_preview(pg):
    await new_canvas(pg)
    await pg.evaluate(DRAW, [[[x, y] for x in range(32) for y in range(32)], '#3D7BE5'])
    await pg.evaluate("() => { addPixelLayer(); selectedColor = '#E5533D'; for (let x = 8; x < 20; x++) for (let y = 8; y < 20; y++) plot(x, y); const l = activeLayer(); l.opacity = 0.5; l.blendMode = 'multiply'; l.applyVisualState(); reindexDom(); xfPrefs.interp = 'nearest'; }")
    for rot, interp in ((30, 'nearest'), (15, 'bilinear')):
        same = await pg.evaluate("""([rot, interp]) => { xfPrefs.interp = interp; xfOpen(); XF.st.rot = rot; XF.st.cx += 2;
            const live = xfLiveComposite().getContext('2d').getImageData(0, 0, gridW, gridH).data;
            xfDone(); const real = flattenToCanvas().getContext('2d').getImageData(0, 0, gridW, gridH).data;
            let diff = 0; for (let i = 0; i < live.length; i++) if (Math.abs(live[i] - real[i]) > 1) diff++;
            undo(); return diff; }""", [rot, interp])
        check(f'xf live: preview equals the result after Done, with opacity + blend mode ({interp}, {rot} deg)', same == 0, same)
    keep = await pg.evaluate("() => { xfOpen(); const d = xfLiveComposite().getContext('2d').getImageData(12, 12, 1, 1).data; xfCancel(); return Array.from(d); }")
    check('xf live: the layer keeps its opacity and blend mode in the preview (50% multiply, not plain red)', keep[0] < 120 and keep[2] > 60, keep)
    check('xf live: opacity and blend mode untouched after Done', await pg.evaluate("() => { xfOpen(); XF.st.cx += 1; xfDone(); const l = activeLayer(); return l.opacity === 0.5 && l.blendMode === 'multiply'; }"))

# ---------------------------------------------------------------- 3D layers, memory probe, .pxtiles (engine move phase 5)
MAKE_GLB = """async ([hex, anim]) => { const THREE = await import('three'); const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const scene = new THREE.Scene(); const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: hex })); m.name = 'box'; scene.add(m);
  const clips = anim ? [new THREE.AnimationClip('slide', 2, [new THREE.VectorKeyframeTrack('box.position', [0, 1, 2], [0, 0, 0, 0.6, 0, 0, 0, 0, 0])])] : [];
  const u = new Uint8Array(await new GLTFExporter().parseAsync(scene, { binary: true, animations: clips })); let s = ''; for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]); return btoa(s); }"""

async def add_box(pg, hex_=0x808080, anim=True):
    import base64
    glb = await pg.evaluate(MAKE_GLB, [hex_, anim])
    n = await pg.evaluate('() => layers.length')
    await pg.set_input_files('#model3dInput', files=[{'name': 'box.glb', 'mimeType': 'model/gltf-binary', 'buffer': base64.b64decode(glb)}])
    await pg.wait_for_function(f'() => layers.length > {n} && activeLayer().is3D && activeLayer()._m3key', timeout=8000)
    await pg.wait_for_timeout(100)
    return glb

async def open_layers_settings(pg):
    await pg.evaluate("() => { openPanel('layers'); setLayersDrawerMode('full'); renderLayersPanel(); }")
    await pg.wait_for_timeout(250)

M3_IDLE = '() => new Promise(r => { const t = () => (m3Raf ? requestAnimationFrame(t) : r(true)); requestAnimationFrame(t); })'

async def test_3d_import_and_render(pg):
    acc = await pg.evaluate("() => document.getElementById('model3dInput').getAttribute('accept')")
    check('3d: the 3D file picker has no type filter (iOS greys out .glb otherwise)', acc is None, acc)
    await add_box(pg)
    r = await pg.evaluate("() => { const l = activeLayer(); return [layers.length, l.type, l.is3D, !!l.m3, l.m3.clips.length, document.querySelector('.layer-row.active-layer .layer-type-badge').textContent, !!document.getElementById('m3Settings')]; }")
    check('3d: a GLB becomes the active 3D layer with its animation, labelled 3d, with its settings shown', r == [2, 'reference', True, True, 1, '3d', True], r)
    c = await screen_px(pg, [await grid_screen(pg, 16, 16), await grid_screen(pg, 1, 1)])
    ca, cb = await checker_rgbs(pg)
    check('3d: the unlit #808080 box shows as 128 grey in the middle (colour space handled)', near_rgb(c[0], [128, 128, 128], 6), c[0])
    check('3d: outside the model the layer is transparent (checkerboard shows)', near_rgb(c[1], ca, 4) or near_rgb(c[1], cb, 4), [c[1], ca, cb])
    check('3d: drawn through the stage like a reference layer', await pg.evaluate("() => stage.on && stage.why === ''"))
    await open_layers_settings(pg)
    await pg.locator('#layersAddMenuBtn').click()
    check('3d: the Layers drawer Add menu has a 3D model button', await pg.locator('#add3dLayerBtn').is_visible())
    await pg.evaluate("() => closeLayersMenu()")
    bad = await pg.evaluate("async () => { const inp = document.getElementById('model3dInput'); const dt = new DataTransfer(); dt.items.add(new File(['hello'], 'notes.txt')); inp.files = dt.files; inp.dispatchEvent(new Event('change')); await new Promise(r => setTimeout(r, 150)); return [document.getElementById('appToast') ? document.getElementById('appToast').textContent : document.body.innerText, layers.length]; }")
    check('3d: picking a non-3D file shows a message in the page instead of breaking', 'isn\u2019t a GLB' in bad[0] and bad[1] == 2, bad)

async def test_3d_offline_message(pg):
    ctx = await pg.context.browser.new_context(viewport={'width': 1000, 'height': 800})
    await ctx.add_init_script(CLASSIC_INIT)
    p2 = await ctx.new_page()
    errs = []; p2.on('pageerror', lambda e: errs.append(str(e)))
    await route_three(p2, offline=True)
    await new_canvas(p2)
    await p2.set_input_files('#model3dInput', files=[{'name': 'x.glb', 'mimeType': 'model/gltf-binary', 'buffer': b'glTF' + bytes(40)}])
    await p2.wait_for_timeout(600)
    r = await p2.evaluate("() => [document.body.innerText.includes('three.js'), layers.length]")
    await p2.evaluate("() => { selectedColor = '#ff0000'; plot(2, 2); }")
    ok = (await p2.evaluate("() => activeLayer().pixelData[2][2]") or '').lower()
    check('3d offline: adding a model shows an in-page \u201ccan\u2019t download three.js\u201d message and the app keeps working', r == [True, 1] and ok == '#ff0000' and not errs, (r, ok, errs))
    await ctx.close()

async def test_3d_animation_and_idle(pg):
    await add_box(pg)
    await open_layers_settings(pg)
    await pg.locator('#m3PlayBtn').click()
    await pg.wait_for_timeout(600)
    t = await pg.evaluate('() => [activeLayer().m3.action.time, !!m3Raf]')
    check('3d: Play advances the animation and keeps frames coming', t[0] > 0.2 and t[1], t)
    await pg.locator('#m3PlayBtn').click()
    await pg.evaluate(M3_IDLE)
    t2 = await pg.evaluate('() => [activeLayer().m3.action.time, m3Raf]')
    await pg.wait_for_timeout(300)
    t3 = await pg.evaluate('() => [activeLayer().m3.action.time, m3Raf, activeLayer()._m3key]')
    check('3d: Pause stops the clip and no more 3D frames are drawn (idle)', t2[1] == 0 and t3[0] == t2[0] and t3[1] == 0, (t2, t3))
    await pg.evaluate("() => { const s = document.getElementById('m3Scrub'); s.value = '1'; s.dispatchEvent(new Event('input')); }")
    check('3d: the Time slider scrubs the clip', abs(await pg.evaluate('() => activeLayer().m3.action.time') - 1) < 1e-6)

async def test_3d_pixel_look_and_map_colours(pg):
    await add_box(pg, 0x4a90d9, False)
    await open_layers_settings(pg)
    await pg.locator('#m3LookRow button[data-look="pixel"]').click()
    await pg.evaluate(M3_IDLE)
    r = await pg.evaluate('() => { const l = activeLayer(); return [l.el.width, l.el.height, Math.round(l.gw), Math.round(l.gh), l.isPixelated()]; }')
    check('3d: Pixel look renders one 3D pixel per canvas pixel', r[0] == r[2] and r[1] == r[3] and r[4], r)
    await pg.locator('#m3MapRow button[data-map="stair"]').click()
    await pg.wait_for_function("() => { const l = m3LayerLut(activeLayer()); return l && l.ready; }", timeout=60000)
    await pg.evaluate(M3_IDLE)
    r = await pg.evaluate("""() => { const l = activeLayer(), d = l.ctx.getImageData(0, 0, l.el.width, l.el.height).data, pal = new Set(m3MapPalette(true).map(c => c.join(',')));
        let n = 0, bad = 0, soft = 0; for (let i = 0; i < d.length; i += 4) { if (!d[i + 3]) continue; if (d[i + 3] !== 255) soft++; n++; if (!pal.has(d[i] + ',' + d[i + 1] + ',' + d[i + 2])) bad++; } return [n, bad, soft]; }""")
    check('3d: Staircase map colours snap every visible pixel to the 183 map colours (hard edges)', r[0] > 20 and r[1] == 0 and r[2] == 0, r)
    m = await pg.evaluate("""async () => { const lut = m3GetLut('mapartcraft', true), pal = m3MapPalette(true); let seed = 7, agree = 0; const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) >>> 16) & 255;
        for (let i = 0; i < 300; i++) { const r = rnd(), g = rnd(), b = rnd(), o = m3LutLookup(lut, r, g, b), e = m3ExactSnap('mapartcraft', true, r, g, b); if (lut.data[o] === e[0] && lut.data[o + 1] === e[1] && lut.data[o + 2] === e[2]) agree++; } return agree / 300; }""")
    check('3d: the live colour table agrees with exact matching for nearly all colours', m >= 0.9, m)
    await pg.evaluate("() => { const s = document.getElementById('m3MapMethodSelect'); s.value = 'euclidean'; s.dispatchEvent(new Event('change')); }")
    check('3d: the matching method can be set per layer', await pg.evaluate("() => m3LayerLut(activeLayer()).key === 'euclidean|s'"))
    await pg.evaluate("() => { const s = document.getElementById('m3MapMethodSelect'); s.value = 'main'; s.dispatchEvent(new Event('change')); mapartColourMethod = 'hct'; m3Kick(); }")
    check('3d: Default follows the Customise colour matching method', await pg.evaluate("() => m3LayerLut(activeLayer()).key === 'hct|s'"))

async def test_3d_orbit_and_light_orb(pg):
    await add_box(pg)
    await pg.evaluate("() => { const l = activeLayer(); l.gw = l.gh = 28; l.gx = l.gy = 2; l.layoutCSS(); }")
    base = await pg.evaluate("() => layers[0].tiles.size")
    await open_layers_settings(pg)
    await pg.locator('#m3OrbitBtn').click()
    check('3d: Orbit 3D shows the orbit pad and its bar (Done, Reset view, + Light)', await pg.locator('#orbitPad').is_visible() and await pg.locator('#orbitDoneBtn').is_visible() and await pg.locator('#orbitBar').bounding_box() is not None)
    h = await pg.evaluate("() => document.getElementById('orbitDoneBtn').getBoundingClientRect().height")
    check('3d: orbit bar buttons are at least 44 px tall', h >= 44, h)
    cam0 = await pg.evaluate('() => activeLayer().m3.camera.position.toArray()')
    x, y = await grid_screen(pg, 8, 8)
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + 70, y + 30, steps=6); await pg.mouse.up()
    cam1 = await pg.evaluate('() => activeLayer().m3.camera.position.toArray()')
    check('3d: a drag on the pad orbits the camera and paints nothing', cam0 != cam1 and await pg.evaluate("() => layers[0].tiles.size") == base, (cam0, cam1))
    pos = await pg.evaluate("""() => { const l = activeLayer(), s3 = l.m3, L = s3.lights[1], p = s3.target.clone(); p.x += s3.radius * 0.5; p.y += s3.radius * 0.6; p.z += s3.radius * 0.5; m3MoveLight(s3, L, p);
        const c = m3OrbClient(l, L); return c ? [c[0], c[1], L.obj.position.toArray()] : null; }""")
    if pos and 0 < pos[0] < 1000 and 0 < pos[1] < 800:
        await pg.mouse.move(pos[0], pos[1]); await pg.mouse.down(); await pg.mouse.move(pos[0] - 60, pos[1] + 40, steps=5); await pg.mouse.up()
        after = await pg.evaluate('() => [activeLayer().m3.lights[1].obj.position.toArray(), activeLayer().m3.camera.position.toArray()]')
        check('3d: dragging a light orb moves the light, not the camera', after[0] != pos[2] and after[1] == cam1, (pos, after))
    else:
        check('3d: the light orb is on screen to drag', False, pos)
    await pg.locator('#orbitLightBtn').click()
    check('3d: + Light adds a light', await pg.evaluate('() => activeLayer().m3.lights.length') == 3)
    await pg.locator('#orbitDoneBtn').click()
    check('3d: Done hides the pad and the bar', not await pg.locator('#orbitPad').is_visible() and not await pg.locator('#orbitBar').is_visible())
    await pg.evaluate("() => { const s = document.getElementById('m3Sky'); s.value = '2'; s.dispatchEvent(new Event('input')); }")
    r = await pg.evaluate("() => [activeLayer().m3.hemi.intensity, document.getElementById('m3Sky').closest('.m3sl').classList.contains('changed')]")
    await pg.locator('#m3Sky').locator('xpath=..').locator('.rs').click()
    r2 = await pg.evaluate("() => [activeLayer().m3.hemi.intensity, document.getElementById('m3Sky').closest('.m3sl').classList.contains('changed')]")
    check('3d: the sky light slider changes the light and its \u21ba button puts the default back', r == [2, True] and r2 == [0.9, False], (r, r2))

async def test_3d_bake(pg):
    await add_box(pg)
    await open_layers_settings(pg)
    await pg.evaluate("() => { const l = activeLayer(); l.gw = l.gh = 30; l.gx = l.gy = 1; l.layoutCSS(); }")
    n = await pg.evaluate('() => layers.length')
    await pg.locator('#m3BakeBtn').click()
    await pg.wait_for_function(f'() => layers.length === {n + 1}')
    r = await pg.evaluate("() => { const l = activeLayer(), c = l.pixelData; return [l.type, l.name, c[16][16], c[0][0]]; }")
    check('3d: Bake makes a new pixel layer above with the 3D view at canvas resolution', r[0] == 'pixel' and r[1].endswith('(baked)') and r[2] is not None and r[3] is None, r)
    g = await pg.evaluate("() => { const v = activeLayer().getU32(16, 16); return [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, v >>> 24]; }")
    check('3d: baked pixels keep the model colour (128 grey, opaque)', near_rgb(g[:3], [128, 128, 128], 6) and g[3] == 255, g)
    await pg.evaluate('() => undo()')
    check('3d: undo removes the baked layer', await pg.evaluate('() => layers.length') == n and await pg.evaluate('() => activeLayer().is3D || layers.some(l => l.is3D)'))

async def test_3d_save_and_reopen(pg):
    await add_box(pg)
    await open_layers_settings(pg)
    await pg.locator('#m3LookRow button[data-look="pixel"]').click()
    await pg.evaluate("() => { const l = activeLayer(); l.gx = 3; l.gy = 4; l.rotation = 30; l.m3.camera.position.set(2, 1, 3); m3AddLight(l); l.layoutCSS(); }")
    await pg.evaluate(M3_IDLE)
    data = await pg.evaluate("() => JSON.stringify(currentProjectSaveData('t'))")
    ld = await pg.evaluate("s => JSON.parse(s).frames[0].layers.find(l => l.model3d)", data)
    check('3d: saved as a reference layer with its model, view and last picture', ld and ld['model3d']['glb'] and ld['dataURL'].startswith('data:image/png') and ld['model3d']['state']['look'] == 'pixel' and len(ld['model3d']['state']['lights']) == 3, ld and {k: (v if k != 'model3d' else '...') for k, v in ld.items() if k != 'dataURL'})
    await pg.evaluate("s => new Promise(r => openProjectFromSaveData(JSON.parse(s), { name: 't' }, () => r()))", data)
    await pg.wait_for_function("() => layers.some(l => l.is3D && l.m3 && l._m3key)", timeout=8000)
    r = await pg.evaluate("() => { const l = layers.find(l => l.is3D); return [l.gx, l.gy, l.rotation, l.m3.look, l.m3.lights.length, l.m3.camera.position.toArray().map(v => Math.round(v * 100) / 100), l.m3.clips.length]; }")
    check('3d: reopening loads the model with its place, look, lights, camera and animation', r == [3, 4, 30, 'pixel', 3, [2, 1, 3], 1], r)
    ctx = await pg.context.browser.new_context(viewport={'width': 1000, 'height': 800})
    await ctx.add_init_script(CLASSIC_INIT)
    p2 = await ctx.new_page()
    errs = []; p2.on('pageerror', lambda e: errs.append(str(e)))
    await route_three(p2, offline=True)
    await new_canvas(p2)
    await p2.evaluate("s => new Promise(r => openProjectFromSaveData(JSON.parse(s), { name: 't' }, () => r()))", data)
    await p2.wait_for_timeout(800)
    r = await p2.evaluate("() => { const l = layers.find(l => l.is3D); return l ? [!!l.m3, l.el.width > 1, !!l.m3Failed, !!l.m3Src] : null; }")
    d2 = await p2.evaluate("() => JSON.stringify(currentProjectSaveData('t'))")
    keep = await p2.evaluate("s => { const l = JSON.parse(s).frames[0].layers.find(l => l.model3d); return l && l.model3d.glb && l.model3d.state.look; }", d2)
    check('3d offline: the layer keeps its last picture and its model, and saves them again unchanged', r == [False, True, True, True] and keep == 'pixel' and not errs, (r, keep, errs))
    await ctx.close()

async def test_3d_duplicate_and_undo(pg):
    await add_box(pg)
    await pg.evaluate("() => duplicateActiveLayer()")
    await pg.wait_for_function("() => layers.filter(l => l.is3D && l.m3).length === 2", timeout=8000)
    r = await pg.evaluate("() => { const ls = layers.filter(l => l.is3D); return [ls.length, ls[0].m3 !== ls[1].m3, ls[1].name]; }")
    check('3d: Duplicate makes an independent copy (its own scene)', r[0] == 2 and r[1] and r[2].endswith('copy'), r)
    await pg.evaluate("() => { const ls = layers.filter(l => l.is3D); ls[1].m3.camera.position.set(9, 9, 9); }")
    check('3d: moving the copy\u2019s camera leaves the original alone', await pg.evaluate("() => layers.filter(l => l.is3D)[0].m3.camera.position.x !== 9"))
    await pg.evaluate('() => undo()')
    await pg.evaluate('() => undo()')
    check('3d: undo removes the copy and then the 3D layer', await pg.evaluate('() => layers.filter(l => l.is3D).length') == 0)
    await pg.evaluate('() => redo()')
    await pg.wait_for_timeout(200)
    await pg.evaluate(M3_IDLE)
    r = await pg.evaluate("() => { const l = layers.find(l => l.is3D); return l ? [!!l.m3, !!l._m3key, l.el.width > 1] : null; }")
    check('3d: redo brings the 3D layer back and it draws again', r == [True, True, True], r)

async def test_3d_demo(pg):
    await pg.evaluate("() => toggleDrawer('debug')")
    await pg.locator('#m3DemoBtn').click()
    await pg.wait_for_function("() => activeLayer().is3D && activeLayer()._m3key", timeout=8000)
    r = await pg.evaluate("() => [activeLayer().m3.clips.map(c => c.name), JSON.parse(JSON.stringify(currentProjectSaveData('t'))).frames[0].layers.find(l => l.model3d).model3d.demo]")
    check('3d: the Debug drawer adds the demo model with its spin and bounce animations (saved as the demo)', r == [['spin', 'bounce'], True], r)

async def test_mem_probe(pg):
    await pg.evaluate("() => toggleDrawer('debug')")
    check('probe: shows the last result area', await pg.locator('#memProbeOut').is_visible())
    await pg.locator('#memProbeHold').fill('64')
    await pg.locator('#memProbeStartBtn').click()
    await pg.wait_for_function("() => /Holding 64 MB/.test(document.getElementById('memProbeOut').textContent)", timeout=5000)
    st = await pg.evaluate("() => JSON.parse(appStore.getItem('pixelAppMemProbe')).state")
    check('probe: grows to the hold size, says to switch apps, and records it is holding', st == 'holding', st)
    await pg.locator('#memProbeStopBtn').click()
    out = await pg.evaluate("() => document.getElementById('memProbeOut').textContent")
    check('probe: Stop frees the memory and records that it survived', 'Freed 64 MB' in out and 'Stopped by you' in out, out)
    await pg.evaluate("() => appStore.setItem('pixelAppMemProbe', JSON.stringify({ state: 'running', mb: 1408, other: 40, t: Date.now() }))")
    await pg.evaluate("() => { window.removeEventListener('pagehide', () => {}); }")
    await pg.reload(); await pg.wait_for_timeout(900)
    await pg.evaluate("() => toggleDrawer('debug')")
    out = await pg.evaluate("() => document.getElementById('memProbeOut').textContent")
    check('probe: after a crash the next load reports where it died with a suggested undo budget', 'died while the probe was growing' in out and '1408 MB' in out and 'Suggested undo budget' in out, out)

def make_pxtiles(project, tiles, blobs):
    import struct, json, zlib
    data, ents, bents, off = [], [], [], 0
    for lid, k, raw in tiles:
        c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(raw) + c.flush()
        ents.append({'lid': lid, 'k': k, 'z': 1, 'off': off, 'len': len(z)}); data.append(z); off += len(z)
    for lid, raw in blobs:
        bents.append({'lid': lid, 'off': off, 'len': len(raw)}); data.append(raw); off += len(raw)
    head = json.dumps({'v': 1, 'build': 'beta 9.1', 'project': project, 'tiles': ents, 'blobs': bents}).encode()
    return b'PXTILES1' + struct.pack('>I', len(head)) + head + b''.join(data)

async def test_pxtiles_open(pg):
    acc = await pg.evaluate("() => document.getElementById('pxtilesInput').getAttribute('accept')")
    check('pxtiles: the picker has no type filter (iOS greys out .pxtiles otherwise)', acc is None, acc)
    tile = bytearray(256 * 256 * 4)
    for x, y in ((10, 20), (11, 20)):
        i = (y * 256 + x) * 4; tile[i:i + 4] = bytes([255, 0, 0, 255])
    tile2 = bytearray(256 * 256 * 4); i = (5 * 256 + 7) * 4; tile2[i:i + 4] = bytes([0, 0, 255, 128])
    ref = bytearray(256 * 256 * 4)
    for j in range(0, len(ref), 4): ref[j:j + 4] = bytes([0, 200, 0, 255])
    proj = {'id': 1, 'name': 'Beta art', 'w': 300, 'h': 280, 'activeId': 2, 'layers': [
        {'id': 1, 'kind': 'paint', 'name': 'Base', 'visible': True, 'opacity': 1, 'blend': 'normal', 'w': 300, 'h': 280, 'tf': {'cx': 150, 'cy': 140, 's': 1, 'r': 0}},
        {'id': 2, 'kind': 'paint', 'name': 'Shade', 'visible': True, 'opacity': 0.5, 'blend': 'multiply', 'w': 300, 'h': 280, 'tf': {'cx': 150, 'cy': 140, 's': 1, 'r': 0}},
        {'id': 3, 'kind': 'ref', 'name': 'Photo', 'visible': True, 'opacity': 0.6, 'blend': 'normal', 'sampling': 'pixel', 'w': 64, 'h': 32, 'tf': {'cx': 100, 'cy': 50, 's': 2, 'r': 0}},
        {'id': 4, 'kind': '3d', 'name': 'Knot', 'visible': True, 'opacity': 1, 'blend': 'normal', 'demo': True, 'w': 120, 'h': 120, 'tf': {'cx': 150, 'cy': 140, 's': 1, 'r': 0}, 's3': {'look': 'pixel', 'map': 'flat', 'mapMethod': 'main', 'cam': [3, 2, 5], 'target': [0, 0, 0], 'lights': [{'type': 'sun', 'color': '#ffffff', 'intensity': 2, 'pos': [1, 2, 3]}], 'clip': 1, 'playing': False, 'loop': True, 'time': 0}}]}
    f = make_pxtiles(proj, [(1, 0, bytes(tile)), (2, 65536 + 1, bytes(tile2)), (3, 0, bytes(ref))], [])
    await pg.evaluate("() => togglePanel('file')")
    check('pxtiles: the File panel has an Open beta project button', await pg.locator('#openPxtilesBtn').is_visible())
    await pg.set_input_files('#pxtilesInput', files=[{'name': 'Beta art.pxtiles', 'mimeType': 'application/octet-stream', 'buffer': f}])
    await pg.wait_for_function("() => gridW === 300 && layers.length === 4", timeout=8000)
    r = await pg.evaluate("""() => [currentProjectName, gridW, gridH, layers.map(l => (l.is3D ? '3d' : l.type) + ':' + l.name),
        layers[0].pixelData[10][20], layers[0].pixelData[11][20], layers[0].pixelData[12][20], layers[1].blendMode, layers[1].opacity, (v => [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, v >>> 24])(layers[1].getU32(256 + 7, 256 + 5))]""")
    check('pxtiles: opens as a project with the same size, layers, pixels and blend modes', r[:4] == ['Beta art', 300, 280, ['pixel:Base', 'pixel:Shade', 'reference:Photo', '3d:Knot']] and (r[4] or '').lower() == '#ff0000' and (r[5] or '').lower() == '#ff0000' and r[6] is None and r[7] == 'multiply' and r[8] == 0.5, r)
    check('pxtiles: partial alpha survives', r[9][2] == 255 and abs(r[9][3] - 128) <= 1 if len(r[9]) == 4 else False, r[9])
    g = await pg.evaluate("() => { const l = layers[2]; return [l.gx, l.gy, l.gw, l.gh, l.sampling, l.opacity, [...l.sampleAt(100, 50)]]; }")
    check('pxtiles: the reference layer keeps its place, size, display mode and picture', g[:6] == [36, 18, 128, 64, 'pixel', 0.6] and g[6][:3] == [0, 200, 0], g)
    await pg.wait_for_function("() => layers[3].m3 && layers[3]._m3key", timeout=8000)
    t = await pg.evaluate("() => { const s3 = layers[3].m3; return [s3.look, s3.map, s3.clip, s3.lights.length, s3.camera.position.toArray()]; }")
    check('pxtiles: the 3D layer loads with its view settings', t == ['pixel', 'flat', 1, 1, [3, 2, 5]], t)
    await pg.set_input_files('#pxtilesInput', files=[{'name': 'x.pxtiles', 'mimeType': 'application/octet-stream', 'buffer': b'not a project'}])
    await pg.wait_for_timeout(300)
    check('pxtiles: a wrong file shows a message and leaves the project open', await pg.evaluate("() => document.body.innerText.includes('isn\u2019t a project file from the tiled-engine beta') && gridW === 300"))
    await pg.set_input_files('#projectInput', files=[{'name': 'Beta art.pxtiles', 'mimeType': 'application/octet-stream', 'buffer': f}])
    await pg.wait_for_timeout(1000)
    check('pxtiles: Load Project also recognises a .pxtiles file', await pg.evaluate("() => gridW === 300 && layers.length === 4"))

if __name__ == '__main__':
    run('pixel_beta.html', globals())
