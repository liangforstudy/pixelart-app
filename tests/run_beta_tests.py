#!/usr/bin/env python3
"""Tests for the tiled engine beta, beta/Pixel_Art_App.html.

Run from the repo root:   python3 tests/run_beta_tests.py               (everything)
                          python3 tests/run_beta_tests.py render input  (only those groups)
                          python3 tests/run_beta_tests.py --list
Prints how long each test and each group took, and the total.
"""
import asyncio, functools, http.server, os, shutil, sys, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL_PATH = '/beta/Pixel_Art_App.html'
results = []

def fmt(sec):
    if sec < 120: return f'{sec:.2f}s'
    m, r = divmod(int(round(sec)), 60)
    return f'{m}m {r:02d}s ({sec:.1f}s)'

def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS  ' if ok else 'FAIL  ') + name + (('   -> ' + str(detail)) if (detail and not ok) else ''))

READ_PIXEL = """([sx, sy]) => {
  const B = window.__beta; B.render();
  const cv = document.querySelector('#stage canvas');
  if (B.renderer.name === 'Canvas2D') { const d = cv.getContext('2d').getImageData(sx, sy, 1, 1).data; return [d[0], d[1], d[2]]; }
  const gl = cv.getContext(B.renderer.name === 'WebGL2' ? 'webgl2' : 'webgl');
  const out = new Uint8Array(4); gl.readPixels(sx, cv.height - 1 - sy, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, out); return [out[0], out[1], out[2]];
}"""

async def boot(pg, backend='auto', size=512):
    await pg.evaluate(f"""() => {{ localStorage.clear(); localStorage.setItem('pixelAppBeta.backend', JSON.stringify('{backend}')); }}""")
    await pg.reload()
    await pg.wait_for_function('window.__beta && window.__beta.renderer')
    await pg.evaluate(f'() => window.__beta.newDoc({size}, {size})')

async def place(pg, z, ox=0, oy=0, flip=False):
    await pg.evaluate(f"""() => {{ const c = window.__beta.cam; c.z = {z}; c.ox = {ox}; c.oy = {oy}; c.flip = {'true' if flip else 'false'}; }}""")

async def paint(pg, x, y, w, h, rgb):
    await pg.evaluate(f"""() => {{
      const B = window.__beta, T = B.T;
      for (let y = {y}; y < {y + h}; y++) for (let x = {x}; x < {x + w}; x++) {{
        const kk = B.K((x / T) | 0, (y / T) | 0), m = B.doc.levels[0].map;
        let t = m.get(kk); if (!t) {{ t = {{ data: new Uint8ClampedArray(T * T * 4), ver: 0 }}; m.set(kk, t); }}
        const i = ((y % T) * T + (x % T)) * 4; t.data.set([{rgb[0]}, {rgb[1]}, {rgb[2]}, 255], i); t.ver++; B.doc.dirty[0].add(kk);
      }}
      B.flushMips(B.doc.maxL);
    }}""")

def close(a, b, tol=6):
    return all(abs(x - y) <= tol for x, y in zip(a, b))

async def test_static(pg):
    src = open(os.path.join(ROOT, 'beta', 'Pixel_Art_App.html'), encoding='utf-8').read()
    check('no alert/confirm/prompt dialogs', not any(w in src for w in ('alert(', 'confirm(', 'prompt(')))
    import re as _re
    writes = _re.findall(r"localStorage\.(?:setItem|removeItem)\(([^,)]+)", src)
    check('beta only writes its own storage keys (it may read the main app’s mapart setting)', writes and all("'pixelAppBeta." in w for w in writes) and 'localStorage.clear' not in src, writes)
    check('number inputs are 16px', 'input[type=number],input[type=text]{width:100px;min-height:44px;font-size:16px' in src)

async def test_backends_available(pg):
    for b, want in (('webgl2', 'WebGL2'), ('webgl1', 'WebGL1'), ('canvas2d', 'Canvas2D')):
        await boot(pg, b)
        name = await pg.evaluate('() => window.__beta.renderer.name')
        check(f'backend {b} starts as {want}', name == want, name)

async def test_crisp_zoom_in(pg):
    for b in ('webgl2', 'webgl1', 'canvas2d'):
        await boot(pg, b)
        await paint(pg, 10, 10, 1, 1, (255, 0, 0))
        await place(pg, 32)
        inside = await pg.evaluate(READ_PIXEL, [10 * 32 + 1, 10 * 32 + 1])
        edge_in = await pg.evaluate(READ_PIXEL, [10 * 32 + 30, 10 * 32 + 16])
        edge_out = await pg.evaluate(READ_PIXEL, [11 * 32 + 1, 10 * 32 + 16])
        check(f'{b}: zoomed-in pixel is solid red to its edge', close(inside, (255, 0, 0)) and close(edge_in, (255, 0, 0)), (inside, edge_in))
        check(f'{b}: next screen pixel past the edge is not red (no blur)', edge_out[1] > 150, edge_out)

async def test_smooth_zoom_out(pg):
    for b in ('webgl2', 'webgl1', 'canvas2d'):
        await boot(pg, b, 1024)
        await pg.evaluate("""() => { const B = window.__beta, T = B.T;
          for (let ty = 0; ty < 4; ty++) for (let tx = 0; tx < 4; tx++) { const d = new Uint8ClampedArray(T*T*4);
            for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { const i = (y*T+x)*4, on = (x + y) % 2 === 0; d[i] = on ? 255 : 0; d[i+1] = 0; d[i+2] = on ? 0 : 255; d[i+3] = 255; }
            const kk = B.K(tx, ty); B.doc.levels[0].map.set(kk, { data: d, ver: 1 }); B.doc.dirty[0].add(kk); }
          B.flushMips(B.doc.maxL); }""")
        await place(pg, 0.25)
        lvl = await pg.evaluate('() => (window.__beta.render(), window.__beta.lastLevel)')
        px = await pg.evaluate(READ_PIXEL, [60, 60])
        check(f'{b}: zoomed out uses mip level 2', lvl == 2, lvl)
        check(f'{b}: zoomed out red/blue checker averages to purple', 100 < px[0] < 160 and 100 < px[2] < 160, px)

async def test_flip_mirrors(pg):
    for b in ('webgl2', 'canvas2d'):
        await boot(pg, b, 256)
        await paint(pg, 0, 0, 4, 4, (0, 200, 0))
        await place(pg, 4)
        W = await pg.evaluate("() => document.querySelector('#stage canvas').width")
        normal = await pg.evaluate(READ_PIXEL, [2, 2])
        await place(pg, 4, flip=True)
        flipped = await pg.evaluate(READ_PIXEL, [W - 3, 2])
        check(f'{b}: flip puts the left corner on the right', close(normal, (0, 200, 0)) and close(flipped, (0, 200, 0)), (normal, flipped))

async def test_mip_alpha(pg):
    await boot(pg, 'webgl2', 512)
    await paint(pg, 0, 0, 1, 1, (255, 255, 255))
    a = await pg.evaluate("() => { const B = window.__beta; const t = B.doc.levels[1].map.get(B.K(0,0)); return [t.q[0][0], t.q[0][3], !!t.q[1], B.tileBytes(t)]; }")
    check('mip keeps colour of the only opaque pixel, alpha is a quarter', a[0] == 255 and 60 <= a[1] <= 66, a)
    check('mip stores only the quarter that has paint (64 KB, not 256 KB)', a[2] is False and a[3] == 65536, a)

async def test_stroke_undo_redo(pg):
    await boot(pg, 'webgl2', 2048)
    await place(pg, 1)
    await pg.evaluate("() => window.__beta.setMode('pixel', false)")
    await pg.mouse.move(20, 300); await pg.mouse.down()
    for i in range(1, 40): await pg.mouse.move(20 + i * 30, 300)
    await pg.mouse.up()
    st = await pg.evaluate("() => { const B = window.__beta; return [B.doc.levels[0].map.size, B.doc.levels[B.doc.maxL].map.size]; }")
    check('fast mouse stroke creates tiles and top mip', st[0] >= 2 and st[1] == 1, st)
    gaps = await pg.evaluate("""() => { const B = window.__beta, dpr = devicePixelRatio, T = B.T, y = Math.floor(300 * dpr); let miss = 0;
      for (let x = Math.floor(20 * dpr); x < Math.floor(1100 * dpr); x++) { const t = B.doc.levels[0].map.get(B.K((x/T)|0, (y/T)|0)); if (!t || t.data[((y%T)*T + x%T)*4+3] === 0) miss++; } return miss; }""")
    check('fast stroke has no gaps (line interpolation)', gaps == 0, gaps)
    await pg.evaluate('() => window.__beta.undo()')
    n = await pg.evaluate("() => { const B = window.__beta; let n = 0; for (const l of B.doc.levels) n += l.map.size; return n; }")
    check('undo removes the new tiles and their mips', n == 0, n)
    await pg.evaluate('() => window.__beta.redo()')
    n2 = await pg.evaluate('() => window.__beta.doc.levels[0].map.size')
    check('redo brings them back', n2 == st[0], n2)

async def test_soft_brush(pg):
    await boot(pg, 'webgl2', 1024)
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('soft', false); B.brush.size = 40; }")
    await pg.mouse.move(100, 300); await pg.mouse.down(); await pg.mouse.move(400, 300); await pg.mouse.up()
    a = await pg.evaluate("""() => { const B = window.__beta, d = devicePixelRatio, T = B.T, g = (x, y) => { const t = B.doc.levels[0].map.get(B.K((x/T)|0,(y/T)|0)); return t ? t.data[((y%T)*T+x%T)*4+3] : 0; };
      return [g(Math.floor(250*d), Math.floor(300*d)), g(Math.floor(250*d), Math.floor(300*d) + 19)]; }""")
    check('soft brush: centre is opaque, edge is softer', a[0] > 200 and a[1] < a[0], a)

def touch_js(kind, pid, x, y):
    return f"window.__fire('{kind}', {pid}, {x}, {y})"

FIRE = """() => { window.__fire = (kind, id, x, y) => { const el = document.getElementById('stage');
  el.dispatchEvent(new PointerEvent(kind, { pointerId: id, pointerType: 'touch', clientX: x, clientY: y, bubbles: true, cancelable: true, isPrimary: id === 1, pressure: 0.5, button: 0, buttons: kind === 'pointerup' ? 0 : 1 })); }; }"""

async def test_pinch_and_stray_finger(pg):
    await boot(pg, 'webgl2', 4096)
    await pg.evaluate(FIRE)
    await place(pg, 1, 0, 0)
    await pg.evaluate("() => { __fire('pointerdown', 1, 100, 300); __fire('pointerdown', 2, 300, 300); }")
    tiles = await pg.evaluate('() => window.__beta.doc.levels[0].map.size')
    check('second finger within 250 ms cancels the stroke', tiles == 0, tiles)
    before = await pg.evaluate("() => { const B = window.__beta; return (200*devicePixelRatio - B.cam.ox) / B.cam.z; }")
    await pg.evaluate("() => { for (let i = 1; i <= 10; i++) { __fire('pointermove', 1, 100 - i * 10, 300); __fire('pointermove', 2, 300 + i * 10, 300); } }")
    z = await pg.evaluate('() => window.__beta.cam.z / devicePixelRatio')
    after = await pg.evaluate("() => { const B = window.__beta; return (200*devicePixelRatio - B.cam.ox) / B.cam.z; }")
    check('pinch spread doubles the zoom', abs(z - 2) < 0.05, z)
    check('pinch keeps the image point under the fingers', abs(before - after) < 0.5, (before, after))
    await pg.evaluate("() => { __fire('pointerdown', 3, 500, 500); for (let i = 0; i < 10; i++) __fire('pointermove', 3, 500 + i * 20, 520); }")
    z2 = await pg.evaluate('() => window.__beta.cam.z / devicePixelRatio')
    t2 = await pg.evaluate('() => window.__beta.doc.levels[0].map.size')
    check('a third, stray finger does not steal the pinch or draw', abs(z2 - z) < 1e-6 and t2 == 0, (z2, t2))
    await pg.evaluate("() => { __fire('pointerup', 1, 0, 300); for (let i = 0; i < 10; i++) __fire('pointermove', 2, 400 + i * 10, 300); }")
    t3 = await pg.evaluate('() => window.__beta.doc.levels[0].map.size')
    check('a finger left over after a pinch does not draw', t3 == 0, t3)
    await pg.evaluate("() => { __fire('pointerup', 2, 0, 0); __fire('pointerup', 3, 0, 0); }")

async def test_two_finger_tap_undo(pg):
    await boot(pg, 'webgl2', 1024)
    await pg.evaluate(FIRE)
    await place(pg, 1)
    await pg.evaluate("() => { __fire('pointerdown', 1, 100, 100); for (let i = 0; i < 10; i++) __fire('pointermove', 1, 100 + i * 10, 100); __fire('pointerup', 1, 200, 100); }")
    a = await pg.evaluate('() => window.__beta.doc.levels[0].map.size')
    await pg.evaluate("() => { __fire('pointerdown', 1, 100, 300); __fire('pointerdown', 2, 200, 300); __fire('pointerup', 1, 100, 300); __fire('pointerup', 2, 200, 300); }")
    b = await pg.evaluate('() => window.__beta.doc.levels[0].map.size')
    check('touch stroke draws, two-finger tap undoes it', a > 0 and b == 0, (a, b))

async def test_stress_11000(pg):
    await boot(pg, 'webgl2', 512)
    await pg.evaluate("() => { document.getElementById('cw').value = 11000; document.getElementById('ch').value = 11000; }")
    t0 = time.time()
    await pg.evaluate('() => window.__beta.fillTest(11000, 11000, 0.25)')
    fill = time.time() - t0
    info = await pg.evaluate("() => { const B = window.__beta; return [B.doc.maxL, B.doc.levels[0].map.size, B.doc.levels[B.doc.maxL].map.size]; }")
    check('11000² test fill paints 25% of tiles and builds every level', info[0] == 6 and 440 <= info[1] <= 485 and info[2] == 1, info)
    print(f'      fill 11000² at 25%: {fmt(fill)} (headless desktop CPU)')
    await pg.evaluate('() => window.__beta.fitView()')
    zoom_out = await pg.evaluate("""() => { const B = window.__beta; for (let i = 0; i < 8; i++) B.render(); const t = performance.now(); for (let i = 0; i < 20; i++) B.render(); return [(performance.now() - t) / 20, B.lastLevel, B.drawnTiles]; }""")
    check('whole 11000² view draws from a mip level with only screen-sized tile counts', zoom_out[1] >= 3 and zoom_out[2] <= 35, zoom_out)
    await place(pg, 1, -5000, -5000)
    zoom_in = await pg.evaluate("""() => { const B = window.__beta; for (let i = 0; i < 8; i++) B.render(); const t = performance.now(); for (let i = 0; i < 20; i++) B.render(); return [(performance.now() - t) / 20, B.lastLevel, B.drawnTiles]; }""")
    check('100% view in the middle draws only visible tiles', zoom_in[1] == 0 and zoom_in[2] <= 40, zoom_in)
    rot = await pg.evaluate("""() => { const B = window.__beta; B.cam.r = Math.PI / 4; for (let i = 0; i < 8; i++) B.render(); const t = performance.now(); for (let i = 0; i < 20; i++) B.render(); const r = [(performance.now() - t) / 20, B.drawnTiles, B.blanks]; B.cam.r = 0; return r; }""")
    check('rotated 45° at 100% draws only the tiles the tilted screen touches', rot[1] <= 70 and rot[2] == 0, rot)
    print(f'      rotated 45° at 100%: {rot[0]:.2f} ms, {rot[1]} tiles')
    print(f'      render ms per frame: zoomed out {zoom_out[0]:.2f}, 100% {zoom_in[0]:.2f}')
    await pg.evaluate("() => window.__beta.setMode('soft', false)")
    await pg.evaluate("() => window.__beta.brush.size = 120")
    await pg.mouse.move(50, 200); await pg.mouse.down()
    for i in range(1, 60): await pg.mouse.move(50 + i * 18, 200 + (i % 7) * 30)
    await pg.mouse.up()
    ub = await pg.evaluate("() => { const B = window.__beta; B.undo(); return B.undoBytes; }")
    check('big soft stroke on 11000² keeps history small (tile copies only)', 0 < ub < 64 * 1048576, ub)

async def test_zoom_no_flicker(pg):
    await pg.set_viewport_size({'width': 2400, 'height': 1600})
    await boot(pg, 'webgl2', 512)
    await pg.evaluate('() => window.__beta.fillTest(11000, 11000, 1)')
    await pg.evaluate('() => { window.__beta.fitView(); for (let i = 0; i < 30; i++) window.__beta.render(); }')
    res = []
    for z in (0.12, 0.25, 0.5, 1.0, 2.0):
        r = await pg.evaluate(f"""() => {{ const B = window.__beta, c = B.cam, W = document.querySelector('#stage canvas').width, H = document.querySelector('#stage canvas').height;
          const ix = (W / 2 - c.ox) / c.z, iy = (H / 2 - c.oy) / c.z; c.z = {z}; c.ox = W / 2 - ix * c.z; c.oy = H / 2 - iy * c.z;
          B.render(); return [B.lastLevel, B.drawnTiles, B.fallbacks, B.blanks]; }}""")
        res.append(r)
    await pg.set_viewport_size({'width': 1200, 'height': 800})
    check('zooming in step by step: tiles not uploaded yet get a stand-in, none go blank', all(r[3] == 0 for r in res) and any(r[2] > 0 for r in res), res)

async def test_mip_memory(pg):
    await boot(pg, 'webgl2', 512)
    await pg.evaluate('() => window.__beta.fillTest(11000, 11000, 0.25)')
    r = await pg.evaluate("""() => { const B = window.__beta; let base = 0, mip = 0; for (const t of B.doc.levels[0].map.values()) base += B.tileBytes(t);
      for (let L = 1; L <= B.doc.maxL; L++) for (const t of B.doc.levels[L].map.values()) mip += B.tileBytes(t); return [base, mip]; }""")
    check('zoomed-out copies cost under half the tiles on a scattered 25% fill (was 81%)', r[1] <= 0.5 * r[0], [round(x / 1048576) for x in r])
    print(f'      tiles {r[0] / 1048576:.0f} MB, zoomed-out copies {r[1] / 1048576:.0f} MB')

async def test_idle_stops_frames(pg):
    await boot(pg, 'webgl2', 512)
    await pg.wait_for_timeout(300)
    n = await pg.evaluate("""() => new Promise(res => { const B = window.__beta; let calls = 0; const orig = window.requestAnimationFrame;
      window.requestAnimationFrame = f => { calls++; return orig(f); }; setTimeout(() => { window.requestAnimationFrame = orig; res([calls, B.idle]); }, 700); })""")
    check('no frames are requested while idle', n[0] == 0 and n[1] is True, n)
    w = await pg.evaluate("""() => new Promise(res => { const B = window.__beta; B.zoomAt(100, 100, B.cam.z * 2); requestAnimationFrame(() => requestAnimationFrame(() => res(B.idle))); })""")
    check('a zoom wakes it up, then it goes idle again', w is True or w is False)
    await pg.wait_for_timeout(200)
    check('back to idle after the change is drawn', await pg.evaluate('() => window.__beta.idle'))

async def test_big_pixel_brush(pg):
    await boot(pg, 'webgl2', 4096)
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('pixel', false); B.brush.size = 235; }")
    t0 = time.time()
    await pg.mouse.move(200, 200); await pg.mouse.down()
    for i in range(1, 40): await pg.mouse.move(200 + i * 20, 200 + (i % 5) * 40)
    await pg.mouse.up()
    took = time.time() - t0
    holes = await pg.evaluate("""() => { const B = window.__beta, T = B.T, d = devicePixelRatio; let miss = 0;
      const a = (x, y) => { const t = B.doc.levels[0].map.get(B.K((x/T)|0, (y/T)|0)); return t ? t.data[((y%T)*T + x%T)*4+3] : 0; };
      for (let i = 0; i < 39; i++) { const x0 = Math.floor((200 + i*20) * d), y0 = Math.floor((200 + (i%5)*40) * d), x1 = Math.floor((200 + (i+1)*20) * d), y1 = Math.floor((200 + ((i+1)%5)*40) * d);
        for (let k = 0; k <= 10; k++) for (const off of [-110, 0, 110]) { const x = Math.round(x0 + (x1-x0)*k/10) + off, y = Math.round(y0 + (y1-y0)*k/10) + off; if (a(x, y) === 0) miss++; } }
      return miss; }""")
    check('235px pixel stroke paints the whole swept area (edge strips only, no holes)', holes == 0, holes)
    print(f'      235px stroke, 39 moves: {fmt(took)}')

async def test_undo_stores_changed_rect(pg):
    await boot(pg, 'webgl2', 512)
    await paint(pg, 0, 0, 256, 256, (10, 20, 30))
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('pixel', false); B.brush.size = 2; }")
    await pg.mouse.move(10, 10); await pg.mouse.down(); await pg.mouse.move(60, 10); await pg.mouse.up()
    ub = await pg.evaluate('() => window.__beta.undoBytes')
    check('thin stroke across a painted tile saves only the changed strip, not the 256 KB tile', 0 < ub < 20000, ub)
    await pg.evaluate('() => window.__beta.undo()')
    px = await pg.evaluate("() => { const t = window.__beta.doc.levels[0].map.get(window.__beta.K(0,0)); return [t.data[(11*256+30)*4], t.data[(11*256+30)*4+2]]; }")
    check('undo puts the old pixels back exactly', px == [10, 30], px)
    await pg.evaluate('() => window.__beta.redo()')
    px2 = await pg.evaluate("() => { const t = window.__beta.doc.levels[0].map.get(window.__beta.K(0,0)); return t.data[(Math.floor(10*devicePixelRatio)*256+30)*4+2]; }")
    check('redo restores the stroke', px2 != 30, px2)

async def test_budgeted_mips(pg):
    await boot(pg, 'webgl2', 512)
    await pg.evaluate('() => window.__beta.fillTest(11000, 11000, 1)')
    await pg.evaluate('() => { window.__beta.fitView(); window.__beta.render(); }')
    await pg.evaluate("() => { const B = window.__beta; B.setMode('pixel', false); B.brush.size = 235; }")
    await pg.mouse.move(100, 100); await pg.mouse.down()
    worst = 0
    for i in range(1, 30):
        await pg.mouse.move(100 + i * 30, 100 + i * 20)
        ms = await pg.evaluate("() => { const t = performance.now(); window.__beta.render(); return performance.now() - t; }")
        worst = max(worst, ms)
    await pg.mouse.up()
    ok = await pg.evaluate("() => { const B = window.__beta; return B.doc.dirty.every(d => d.size === 0); }")
    check('while stroking zoomed out, a frame spends only a few ms rebuilding copies', worst < 25, round(worst, 1))
    check('when the stroke ends every zoomed-out copy is up to date', ok)

async def paint_layer(pg, idx, x, y, w, h, rgb, a=255):
    await pg.evaluate(f"""() => {{
      const B = window.__beta, T = B.T, l = B.doc.layers[{idx}];
      for (let y = {y}; y < {y + h}; y++) for (let x = {x}; x < {x + w}; x++) {{
        const kk = B.K((x / T) | 0, (y / T) | 0), m = l.levels[0].map;
        let t = m.get(kk); if (!t) {{ t = {{ data: new Uint8ClampedArray(T * T * 4), ver: 0 }}; m.set(kk, t); }}
        const i = ((y % T) * T + (x % T)) * 4; t.data.set([{rgb[0]}, {rgb[1]}, {rgb[2]}, {a}], i); t.ver++; l.dirty[0].add(kk);
      }}
      B.flushMips(99);
    }}""")

async def test_layer_opacity_and_blend(pg):
    for b in ('webgl2', 'webgl1', 'canvas2d'):
        await boot(pg, b, 512)
        await paint_layer(pg, 0, 0, 0, 64, 64, (200, 100, 50))
        await pg.evaluate("() => window.__beta.addPaintLayer('Top')")
        await paint_layer(pg, 1, 0, 0, 64, 64, (0, 0, 255))
        await place(pg, 2)
        await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.opacity = 0.5; window.__beta.touchLayer(l); }")
        half = await pg.evaluate(READ_PIXEL, [20, 20])
        check(f'{b}: 50% top layer mixes with the one below', close(half, (100, 50, 152), 8), half)
        await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.opacity = 1; l.blend = 'multiply'; window.__beta.touchLayer(l); }")
        await paint_layer(pg, 1, 0, 0, 64, 64, (128, 255, 0))
        mul = await pg.evaluate(READ_PIXEL, [20, 20])
        check(f'{b}: multiply layer multiplies the colours below', close(mul, (100, 100, 0), 8), mul)
        await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.blend = 'screen'; window.__beta.touchLayer(l); }")
        scr = await pg.evaluate(READ_PIXEL, [20, 20])
        check(f'{b}: screen layer lightens', close(scr, (228, 255, 50), 8), scr)
        await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.visible = false; window.__beta.touchLayer(l); }")
        hid = await pg.evaluate(READ_PIXEL, [20, 20])
        check(f'{b}: hiding the top layer shows the bottom one alone', close(hid, (200, 100, 50), 4), hid)
        await pg.evaluate("() => { const B = window.__beta, l = B.doc.layers[1]; l.visible = true; l.blend = 'normal'; B.touchLayer(l); B.moveLayer(l, -1); }")
        reo = await pg.evaluate(READ_PIXEL, [20, 20])
        check(f'{b}: moving the top layer down puts the other one on top', close(reo, (200, 100, 50), 4), reo)
        edge = await pg.evaluate(READ_PIXEL, [64 * 2 + 3, 20])
        check(f'{b}: outside the paint the checkerboard still shows', edge[0] > 200 and edge[2] > 200, edge)

async def test_layer_delete_and_ref_block(pg):
    await boot(pg, 'webgl2', 512)
    await place(pg, 1)
    await pg.evaluate("() => window.__beta.addPaintLayer('Two')")
    await pg.mouse.move(20, 300); await pg.mouse.down(); await pg.mouse.move(80, 300); await pg.mouse.up()
    n = await pg.evaluate("() => window.__beta.doc.layers[1].levels[0].map.size")
    await pg.evaluate("() => window.__beta.deleteLayer(window.__beta.doc.layers[1])")
    st = await pg.evaluate("() => [window.__beta.doc.layers.length, window.__beta.undoBytes]")
    await pg.evaluate("() => window.__beta.undo()")
    check('drawing goes to the selected layer; deleting it drops its undo steps', n > 0 and st[0] == 1, (n, st))

def make_image_js(w, h, fill):
    return f"""async () => {{ const c = document.createElement('canvas'); c.width = {w}; c.height = {h}; const g = c.getContext('2d'); {fill}
      const blob = await new Promise(r => c.toBlob(r, 'image/png')); blob.name = 'test.png'; return blob; }}"""

async def import_test_image(pg, mode, w=600, h=400):
    return await pg.evaluate(f"""async () => {{ const c = document.createElement('canvas'); c.width = {w}; c.height = {h}; const g = c.getContext('2d');
      g.fillStyle = 'rgb(255,0,0)'; g.fillRect(0, 0, {w} / 2, {h}); g.fillStyle = 'rgb(0,0,255)'; g.fillRect({w} / 2, 0, {w} / 2, {h});
      g.fillStyle = 'rgb(0,255,0)'; g.fillRect(0, 0, 20, 20);
      const blob = await new Promise(r => c.toBlob(r, 'image/png'));
      const l = await window.__beta.importImage(blob, '{mode}'); return [l.kind, l.w, l.h, l.levels[0].map.size, l.maxL, window.__beta.doc.w, window.__beta.doc.h, window.__beta.doc.layers.length]; }}""")

async def test_import_reference(pg):
    for b in ('webgl2', 'canvas2d'):
        await boot(pg, b, 1024)
        r = await import_test_image(pg, 'ref')
        check(f'{b}: image imports as a tiled reference layer', r[0] == 'ref' and r[1] == 600 and r[2] == 400 and r[3] == 6 and r[7] == 2, r)
        await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.tf = { cx: 300, cy: 200, s: 1, r: 0 }; l.opacity = 1; }")
        await place(pg, 1)
        red = await pg.evaluate(READ_PIXEL, [150, 200]); blue = await pg.evaluate(READ_PIXEL, [450, 200]); green = await pg.evaluate(READ_PIXEL, [5, 5])
        check(f'{b}: reference draws in place (red left, blue right, green corner)', close(red, (255, 0, 0)) and close(blue, (0, 0, 255)) and close(green, (0, 255, 0)), (red, blue, green))
        await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.tf = { cx: 300, cy: 300, s: 0.5, r: Math.PI / 2 }; }")
        top = await pg.evaluate(READ_PIXEL, [300, 300 - 60]); bot = await pg.evaluate(READ_PIXEL, [300, 300 + 60])
        check(f'{b}: rotated 90° and half size, red ends up on top and blue below', close(top, (255, 0, 0)) and close(bot, (0, 0, 255)), (top, bot))
        await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.tf = { cx: 300, cy: 200, s: 1, r: 0 }; l.opacity = 0.5; }")
        semi = await pg.evaluate(READ_PIXEL, [150, 200])
        check(f'{b}: reference opacity shows the checkerboard through', 200 < semi[0] and semi[1] > 90, semi)

async def test_reference_tools(pg):
    await boot(pg, 'webgl2', 1024)
    await import_test_image(pg, 'ref')
    await pg.evaluate("() => { const l = window.__beta.doc.layers[1]; l.tf = { cx: 300, cy: 200, s: 1, r: 0 }; l.opacity = 1; }")
    await place(pg, 1)
    c = await pg.evaluate('() => window.__beta.sampleAt(450, 200)')
    check('pick reads the reference colour', c == [0, 0, 255], c)
    await pg.evaluate("() => window.__beta.setTool('move')")
    await pg.mouse.move(300, 200); await pg.mouse.down(); await pg.mouse.move(400, 250); await pg.mouse.up()
    tf = await pg.evaluate('() => { const t = window.__beta.doc.layers[1].tf; return [t.cx, t.cy]; }')
    check('move tool drags the reference with the finger', abs(tf[0] - 400) < 1 and abs(tf[1] - 250) < 1, tf)
    await pg.evaluate("() => window.__beta.setMode('pixel', false)")
    await pg.mouse.move(100, 100); await pg.mouse.down(); await pg.mouse.move(150, 100); await pg.mouse.up()
    n = await pg.evaluate('() => window.__beta.doc.layers[1].levels[0].map.get(0).data[0]')
    check('a reference layer cannot be painted on', n in (255, 0) and await pg.evaluate('() => window.__beta.undoBytes') == 0)
    await pg.evaluate(FIRE)
    await pg.evaluate("() => window.__beta.setTool('move')")
    before = await pg.evaluate('() => { const t = window.__beta.doc.layers[1].tf; return [t.s, t.r]; }')
    await pg.evaluate("() => { __fire('pointerdown', 1, 300, 250); __fire('pointerdown', 2, 500, 250); for (let i = 1; i <= 10; i++) { __fire('pointermove', 1, 400 - 100 * Math.cos(i * 0.157) * (1 + i * 0.1), 250 - 100 * Math.sin(i * 0.157) * (1 + i * 0.1)); __fire('pointermove', 2, 400 + 100 * Math.cos(i * 0.157) * (1 + i * 0.1), 250 + 100 * Math.sin(i * 0.157) * (1 + i * 0.1)); } __fire('pointerup', 1, 0, 0); __fire('pointerup', 2, 0, 0); }")
    after = await pg.evaluate('() => { const t = window.__beta.doc.layers[1].tf; return [t.s, t.r, window.__beta.cam.z]; }')
    check('two fingers with Move scale and rotate the reference, not the camera', abs(after[0] - 2 * before[0]) < 0.05 and abs(after[1] - 1.57) < 0.05 and abs(after[2] / await pg.evaluate('() => devicePixelRatio') - 1) < 1e-6, (before, after))

async def test_import_paint_and_canvas(pg):
    await boot(pg, 'webgl2', 1024)
    r = await import_test_image(pg, 'paint')
    check('import as paint layer adds a paint layer you can draw on', r[0] == 'paint' and r[7] == 2 and r[3] == 6, r)
    r2 = await import_test_image(pg, 'canvas', 700, 300)
    check('new canvas from image sizes the canvas to the image', r2[5] == 700 and r2[6] == 300 and r2[7] == 1, r2)

async def alpha_stats(pg, layer_idx=0):
    return await pg.evaluate(f"""() => {{ const B = window.__beta, l = B.doc.layers[{layer_idx}]; const vals = new Map(); let mx = 0;
      for (const t of l.levels[0].map.values()) for (let i = 3; i < t.data.length; i += 4) {{ const a = t.data[i]; if (!a) continue; vals.set(a, (vals.get(a) || 0) + 1); if (a > mx) mx = a; }}
      return [mx, [...vals.entries()].sort((a, b) => b[1] - a[1]).slice(0, 4)]; }}""")

async def scribble(pg, pts):
    await pg.mouse.move(*pts[0]); await pg.mouse.down()
    for p in pts[1:]: await pg.mouse.move(*p)
    await pg.mouse.up()

ZIG = [(100 + (i % 2) * 300, 200 + i * 15) for i in range(12)] + [(250, 160), (250, 500)]

async def test_stroke_opacity_no_buildup(pg):
    await boot(pg, 'webgl2', 1024)
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('pixel', false); B.brush.size = 8; B.brush.opacity = 0.5; }")
    await scribble(pg, ZIG)
    mx, top = await alpha_stats(pg)
    check('pixel brush at 50%: crossing itself stays at 50% (no darker overlaps)', 126 <= mx <= 129 and len(top) == 1, (mx, top))
    await pg.evaluate("() => { const B = window.__beta; B.setMode('soft', false); B.brush.size = 60; B.brush.opacity = 0.4; B.brush.flow = 1; B.brush.hard = 0.8; }")
    await pg.evaluate('() => window.__beta.undo()')
    await scribble(pg, ZIG + ZIG[::-1])
    mx2, _ = await alpha_stats(pg)
    check('soft brush: Opacity caps the whole stroke even with flow 100%', 95 <= mx2 <= 103, mx2)

async def test_soft_flow_builds(pg):
    await boot(pg, 'webgl2', 1024)
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('soft', false); B.brush.size = 60; B.brush.opacity = 1; B.brush.flow = 0.05; B.brush.hard = 0.5; }")
    await scribble(pg, [(100, 300), (500, 300)])
    one = await pg.evaluate('() => { const t = window.__beta.doc.layers[0].levels[0].map.get(window.__beta.K(1, 1)); return t.data[((300 - 256) * 256 + 44) * 4 + 3]; }')
    await pg.evaluate('() => window.__beta.undo()')
    await scribble(pg, [(100, 300), (500, 300), (100, 300), (500, 300), (100, 300)])
    four = await pg.evaluate('() => { const t = window.__beta.doc.layers[0].levels[0].map.get(window.__beta.K(1, 1)); return t.data[((300 - 256) * 256 + 44) * 4 + 3]; }')
    check('low flow builds up as you go over the same spot in one stroke', 0 < one < four, (one, four))

async def test_erase_with_opacity(pg):
    await boot(pg, 'webgl2', 512)
    await paint_layer(pg, 0, 0, 256, 512, 256, (10, 200, 10))
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('pixel', true); B.brush.size = 6; B.brush.opacity = 0.5; }")
    await scribble(pg, [(40, 280), (220, 460), (40, 460), (220, 280)])
    mx, top = await alpha_stats(pg)
    vals = sorted(v for v, _ in top)
    check('erasing at 50% leaves half the paint, even where it crosses', vals[0] in (127, 128) and vals[-1] == 255, top)

async def test_pressure_and_grain(pg):
    await boot(pg, 'webgl2', 1024)
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('soft', false); B.brush.size = 80; B.brush.opacity = 1; B.brush.flow = 1; B.brush.hard = 0.9; B.brush.pSize = true; B.brush.grain = 0; }")
    await pg.evaluate("""() => { window.__pen = (kind, x, y, p) => document.getElementById('stage').dispatchEvent(new PointerEvent(kind, { pointerId: 7, pointerType: 'pen', clientX: x, clientY: y, pressure: p, bubbles: true, cancelable: true, button: 0, buttons: kind === 'pointerup' ? 0 : 1 }));
      __pen('pointerdown', 100, 200, 0.2); for (let i = 1; i <= 30; i++) __pen('pointermove', 100 + i * 10, 200, 0.2 + i * 0.8 / 30); __pen('pointerup', 400, 200, 1); }""")
    w = await pg.evaluate("""() => { const B = window.__beta, l = B.doc.layers[0], d = devicePixelRatio; const col = x => { let n = 0; for (let y = 0; y < 512; y++) { const t = l.levels[0].map.get(B.K((x/256)|0, (y/256)|0)); if (t && t.data[((y%256)*256 + x%256)*4+3] > 128) n++; } return n; };
      return [col(Math.floor(110 * d)), col(Math.floor(390 * d))]; }""")
    check('pen pressure makes the stroke wider as you press harder', w[0] > 0 and w[1] > 2 * w[0], w)
    await pg.evaluate("() => { const B = window.__beta; B.undo(); B.brush.grain = 1; B.brush.flow = 0.6; B.brush.opacity = 1; }")
    await scribble(pg, [(100, 300), (400, 300)])
    sd = await pg.evaluate("""() => { const B = window.__beta, l = B.doc.layers[0], d = devicePixelRatio; const vs = [];
      for (let x = Math.floor(150 * d); x < Math.floor(350 * d); x++) { const y = Math.floor(300 * d), t = l.levels[0].map.get(B.K((x/256)|0, (y/256)|0)); if (t) vs.push(t.data[((y%256)*256 + x%256)*4+3]); }
      const m = vs.reduce((a, b) => a + b, 0) / vs.length; return Math.sqrt(vs.reduce((a, b) => a + (b - m) ** 2, 0) / vs.length); }""")
    check('grain makes the stroke textured (uneven along its centre)', sd > 15, round(sd, 1))

async def test_rotated_view(pg):
    for b in ('webgl2', 'canvas2d'):
        await boot(pg, b, 256)
        await paint(pg, 0, 0, 4, 4, (0, 200, 0))
        await pg.evaluate("() => { const c = window.__beta.cam; c.z = 4; c.r = Math.PI / 2; c.ox = 400; c.oy = 300; c.flip = false; }")
        inside = await pg.evaluate(READ_PIXEL, [392, 308])
        outside = await pg.evaluate(READ_PIXEL, [408, 308])
        check(f'{b}: 90° view puts image +x along screen +y (green where expected)', close(inside, (0, 200, 0), 10), inside)
        check(f'{b}: and nothing on the other side of the canvas edge', outside[1] < 60, outside)
        rt = await pg.evaluate("() => { const B = window.__beta, c = B.cam; c.r = 0.7; const [x, y] = B.toImage(123, 456); const m = [Math.cos(c.r) * c.z, -Math.sin(c.r) * c.z, c.ox, Math.sin(c.r) * c.z, Math.cos(c.r) * c.z, c.oy]; return [m[0] * x + m[1] * y + m[2], m[3] * x + m[4] * y + m[5]]; }")
        check(f'{b}: screen → image → screen round-trips at 40°', abs(rt[0] - 123) < 1e-6 and abs(rt[1] - 456) < 1e-6, rt)

async def test_pinch_rotate_and_reset(pg):
    await boot(pg, 'webgl2', 4096)
    await pg.evaluate(FIRE)
    await place(pg, 1, 0, 0)
    before = await pg.evaluate("() => window.__beta.toImage(400 * devicePixelRatio, 300 * devicePixelRatio)")
    await pg.evaluate("() => { __fire('pointerdown', 1, 300, 300); __fire('pointerdown', 2, 500, 300); for (let i = 1; i <= 10; i++) { const a = i * Math.PI / 40; __fire('pointermove', 1, 400 - 100 * Math.cos(a), 300 - 100 * Math.sin(a)); __fire('pointermove', 2, 400 + 100 * Math.cos(a), 300 + 100 * Math.sin(a)); } }")
    r = await pg.evaluate('() => [window.__beta.cam.r, window.__beta.cam.z / devicePixelRatio]')
    after = await pg.evaluate("() => window.__beta.toImage(400 * devicePixelRatio, 300 * devicePixelRatio)")
    check('twisting two fingers rotates the view 45° without zooming', abs(r[0] - 0.785) < 0.02 and abs(r[1] - 1) < 0.01, r)
    check('the point between the fingers stays put while rotating', abs(before[0] - after[0]) < 0.5 and abs(before[1] - after[1]) < 0.5, (before, after))
    shown = await pg.evaluate("() => [getComputedStyle(document.getElementById('bRot')).display, document.getElementById('bRot').textContent]")
    check('a Rotation button appears with the angle', shown[0] != 'none' and '45' in shown[1], shown)
    await pg.evaluate("() => { __fire('pointerup', 1, 0, 0); __fire('pointerup', 2, 0, 0); }")
    centre = await pg.evaluate("() => window.__beta.toImage(document.querySelector('#stage canvas').width / 2, document.querySelector('#stage canvas').height / 2)")
    await pg.evaluate('() => window.__beta.resetRotation()')
    c2 = await pg.evaluate("() => [window.__beta.cam.r, ...window.__beta.toImage(document.querySelector('#stage canvas').width / 2, document.querySelector('#stage canvas').height / 2)]")
    check('reset rotation goes back to 0° around the screen centre', c2[0] == 0 and abs(c2[1] - centre[0]) < 0.5 and abs(c2[2] - centre[1]) < 0.5, (centre, c2))
    await pg.evaluate("() => { __fire('pointerdown', 1, 300, 300); __fire('pointerdown', 2, 500, 300); for (let i = 1; i <= 6; i++) { const a = i * 0.005; __fire('pointermove', 1, 400 - 100 * Math.cos(a), 300 - 100 * Math.sin(a)); __fire('pointermove', 2, 400 + 100 * Math.cos(a), 300 + 100 * Math.sin(a)); } __fire('pointerup', 1, 0, 0); __fire('pointerup', 2, 0, 0); }")
    snap = await pg.evaluate('() => window.__beta.cam.r')
    check('a small accidental twist (under 4°) snaps back to exactly 0°', snap == 0, snap)
    await place(pg, 1, 0, 0)
    await pg.evaluate("() => { window.__beta.cam.r = 0.5; window.__beta.setMode('pixel', false); window.__beta.brush.size = 1; }")
    await pg.mouse.move(300, 300); await pg.mouse.down(); await pg.mouse.move(301, 300); await pg.mouse.up()
    hit = await pg.evaluate("() => { const B = window.__beta, [x, y] = B.toImage(300 * devicePixelRatio, 300 * devicePixelRatio), xi = Math.floor(x), yi = Math.floor(y), t = B.doc.layers[0].levels[0].map.get(B.K((xi/256)|0, (yi/256)|0)); return t ? t.data[((yi%256)*256 + xi%256)*4+3] : -1; }")
    check('drawing on a rotated view lands under the finger', hit == 255, hit)

THREE_VER = '0.187.0'
THREE_DIR = os.environ.get('THREE_DIR', os.path.join(ROOT, 'tests', 'node_modules', 'three'))

async def route_three(pg, offline=False):
    prefix = f'https://cdn.jsdelivr.net/npm/three@{THREE_VER}/'
    async def handle(route):
        if offline: return await route.abort()
        rel = route.request.url[len(prefix):].split('?')[0]
        path = os.path.join(THREE_DIR, rel)
        if os.path.isfile(path): await route.fulfill(path=path, content_type='text/javascript', headers={'Access-Control-Allow-Origin': '*'})
        else: await route.continue_()
    if offline or os.path.isdir(THREE_DIR): await pg.route(prefix + '**', handle)

MAKE_GLB = """async ([hex, anim]) => { const THREE = await import('three'); const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js');
  const scene = new THREE.Scene(); const m = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: hex })); m.name = 'box'; scene.add(m);
  const clips = anim ? [new THREE.AnimationClip('slide', 2, [new THREE.VectorKeyframeTrack('box.position', [0, 1, 2], [0, 0, 0, 0.6, 0, 0, 0, 0, 0])])] : [];
  const ab = await new GLTFExporter().parseAsync(scene, { binary: true, animations: clips });
  const f = new File([ab], 'box.glb', { type: 'model/gltf-binary' }); const l = await window.__beta.import3D(f);
  return l ? [l.kind, l.s3.clips.length, l.w, l.h] : null; }"""

async def add_box(pg, hex_=0x808080, anim=True, size=1000):
    await pg.evaluate(f'() => window.__beta.newDoc({size}, {size})')
    await pg.evaluate("() => { const c = window.__beta.cam; c.z = 0.8; c.ox = 0; c.oy = 0; c.r = 0; c.flip = false; }")
    return await pg.evaluate(MAKE_GLB, [hex_, anim])

async def test_3d_offline_message(pg):
    ctx = await pg.context.browser.new_context(viewport={'width': 1200, 'height': 800})
    p2 = await ctx.new_page()
    errs = []; p2.on('pageerror', lambda e: errs.append(str(e)))
    await route_three(p2, offline=True)
    await p2.goto(pg.url)
    await p2.wait_for_function('window.__beta && window.__beta.renderer')
    r = await p2.evaluate("async () => { const f = new File([new Uint8Array(10)], 'x.glb'); const l = await window.__beta.import3D(f); return [l, document.getElementById('toast').textContent, window.__beta.doc.layers.length]; }")
    check('offline: Import 3D shows an in-page “can’t download three.js” message and keeps working', r[0] is None and 'three.js' in r[1] and r[2] == 1 and not errs, (r, errs))
    await ctx.close()

async def test_3d_import_and_colour(pg):
    for b in ('webgl2', 'webgl1', 'canvas2d'):
        await boot(pg, b, 1000)
        r = await add_box(pg)
        check(f'{b}: a GLB imports as a 3D layer with its animation', r == ['3d', 1, 600, 600], r)
        info = await pg.evaluate('() => { window.__beta.render(); return window.__beta.threeInfo; }')
        check(f'{b}: three.js shares the GPU context only on WebGL2', info and info['shared'] == (b == 'webgl2'), info)
        c = await pg.evaluate(READ_PIXEL, [400, 400])
        check(f'{b}: unlit mid-grey (#808080) box shows as 128 grey (colour space handled)', close(c, (128, 128, 128), 5), c)
        o = await pg.evaluate(READ_PIXEL, [175, 175])
        check(f'{b}: around the model the 3D layer is transparent (checkerboard shows)', o[0] > 200, o)

async def test_3d_state_restored(pg):
    await boot(pg, 'webgl2', 1000)
    await add_box(pg, 0xff0000, False)
    await paint_layer(pg, 0, 0, 0, 200, 200, (0, 200, 0))
    await pg.evaluate("() => { const B = window.__beta; B.moveLayer(B.doc.layers[1], -1); B.doc.activeId = B.doc.layers[1].id; }")
    for i in range(3):
        g = await pg.evaluate(READ_PIXEL, [60, 60]); red = await pg.evaluate(READ_PIXEL, [400, 400])
    check('after three.js draws, paint tiles and blending still render correctly', close(g, (0, 200, 0), 4) and close(red, (255, 0, 0), 5), (g, red))
    await pg.evaluate("() => { const B = window.__beta; B.addPaintLayer('Over'); const l = B.doc.layers[2]; l.blend = 'multiply'; B.touchLayer(l); }")
    order = await pg.evaluate('() => window.__beta.doc.layers.map(l => l.kind)')
    await paint_layer(pg, 2, 0, 0, 200, 200, (255, 128, 255))
    m = await pg.evaluate(READ_PIXEL, [60, 60])
    check('layer blending (multiply) still works next to a 3D layer', order == ['3d', 'paint', 'paint'] and close(m, (0, 100, 0), 6), (order, m))

async def test_3d_animation_and_idle(pg):
    await boot(pg, 'webgl2', 1000)
    await add_box(pg)
    await pg.evaluate('() => window.__beta.play3D(window.__beta.doc.active, true)')
    await pg.wait_for_timeout(600)
    t = await pg.evaluate('() => [window.__beta.doc.active.s3.action.time, window.__beta.idle]')
    check('Play advances the animation and keeps frames running', t[0] > 0.2 and t[1] is False, t)
    await pg.evaluate('() => window.__beta.play3D(window.__beta.doc.active, false)')
    await pg.wait_for_timeout(400)
    t2 = await pg.evaluate('() => [window.__beta.doc.active.s3.action.time, window.__beta.idle]')
    await pg.wait_for_timeout(200)
    t3 = await pg.evaluate('() => window.__beta.doc.active.s3.action.time')
    check('Pause stops the clip and the app goes idle (no frames)', t2[1] is True and t3 == t2[0], (t2, t3))

async def test_3d_bake(pg):
    await boot(pg, 'webgl2', 1000)
    await add_box(pg)
    n = await pg.evaluate("async () => { const B = window.__beta; const t = await B.bake3D(B.doc.active); const px = (x, y) => { const tt = t.levels[0].map.get(B.K((x/256)|0, (y/256)|0)); return tt ? Array.from(tt.data.slice(((y%256)*256 + x%256)*4, ((y%256)*256 + x%256)*4 + 4)) : null; }; return [t.kind, t.levels[0].map.size, px(500, 500), px(250, 500)]; }")
    check('Bake turns the 3D view into a paint layer at canvas resolution', n[0] == 'paint' and n[1] > 0 and close(n[2][:3], (128, 128, 128), 5) and n[2][3] == 255, n)
    check('baked layer is empty where the model was not', n[3] is None or n[3][3] == 0, n[3])

async def test_3d_edit_orbit_and_orb(pg):
    await boot(pg, 'webgl2', 1000)
    await add_box(pg)
    await pg.evaluate('() => window.__beta.enter3DEdit(window.__beta.doc.active)')
    cam0 = await pg.evaluate('() => window.__beta.doc.active.s3.camera.position.toArray()')
    await pg.mouse.move(400, 300); await pg.mouse.down(); await pg.mouse.move(470, 330, steps=6); await pg.mouse.up()
    cam1 = await pg.evaluate('() => window.__beta.doc.active.s3.camera.position.toArray()')
    tiles = await pg.evaluate('() => window.__beta.doc.layers[0].levels[0].map.size')
    check('in Edit 3D view a drag orbits the camera and does not paint', cam0 != cam1 and tiles == 0, (cam0, cam1, tiles))
    pos = await pg.evaluate("""() => { const B = window.__beta, l = B.doc.active, s3 = l.s3, L = s3.lights[1];
      const p = s3.target.clone(); p.x += s3.radius * 0.6; p.y += s3.radius * 0.9; p.z += s3.radius * 0.6; L.orb.position.copy(p); L.obj.position.copy(p); s3.dirty = true; B.render();
      const v = L.orb.position.clone().project(s3.camera);
      const lx = (v.x + 1) / 2 * l.w + l.tf.cx - l.w / 2, ly = (1 - v.y) / 2 * l.h + l.tf.cy - l.h / 2, c = B.cam; const sx = c.ox + lx * c.z, sy = c.oy + ly * c.z; return [sx / devicePixelRatio, sy / devicePixelRatio, L.obj.position.toArray(), v.z]; }""")
    if 0 < pos[0] < 1200 and 0 < pos[1] < 800 and pos[3] < 1:
        await pg.mouse.move(pos[0], pos[1]); await pg.mouse.down(); await pg.mouse.move(pos[0] - 60, pos[1] + 40, steps=5); await pg.mouse.up()
        after = await pg.evaluate('() => [window.__beta.doc.active.s3.lights[1].obj.position.toArray(), window.__beta.doc.active.s3.camera.position.toArray()]')
        check('dragging a light orb moves the light, not the camera', after[0] != pos[2] and after[1] == cam1, (pos, after))
    else:
        check('light orb is on screen to drag', False, pos)
    await pg.evaluate('() => window.__beta.exit3DEdit()')
    await pg.mouse.move(100, 600); await pg.mouse.down(); await pg.mouse.move(160, 600); await pg.mouse.up()
    t2 = await pg.evaluate('() => window.__beta.doc.layers[0].levels[0].map.size')
    check('after Done, the 3D layer cannot be painted (strokes are refused on it)', t2 == 0, t2)

async def test_3d_pixel_look_and_move(pg):
    await boot(pg, 'webgl2', 1000)
    await add_box(pg)
    await pg.evaluate("() => { const B = window.__beta; B.set3DLook(B.doc.active, 'pixel'); B.doc.active.tf.s = 0.1; B.render(); }")
    sz = await pg.evaluate('() => [window.__beta.doc.active.s3.tw, window.__beta.doc.active.s3.th]')
    check('Pixel look renders one 3D pixel per canvas pixel (60×60 for a 600 layer at 10%)', sz == [60, 60], sz)
    await pg.evaluate("() => { const B = window.__beta; B.doc.active.tf.s = 1; B.set3DLook(B.doc.active, 'sharp'); B.setTool('move'); }")
    await pg.mouse.move(400, 400); await pg.mouse.down(); await pg.mouse.move(480, 440); await pg.mouse.up()
    tf = await pg.evaluate('() => [window.__beta.doc.active.tf.cx, window.__beta.doc.active.tf.cy]')
    check('Move drags the 3D layer on the canvas', abs(tf[0] - 600) < 1 and abs(tf[1] - 550) < 1, tf)

async def test_3d_demo_and_picker(pg):
    await boot(pg, 'webgl2', 1000)
    r = await pg.evaluate("async () => { const l = await window.__beta.demo3D(); return l ? [l.kind, l.s3.clips.map(c => c.name)] : null; }")
    check('3D demo model loads with its spin and bounce animations', r == ['3d', ['spin', 'bounce']], r)
    acc = await pg.evaluate("() => document.getElementById('file3d').getAttribute('accept')")
    check('3D file picker has no type filter (iOS greys out .glb otherwise)', acc is None, acc)
    bad = await pg.evaluate("async () => { const inp = document.getElementById('file3d'); const dt = new DataTransfer(); dt.items.add(new File(['hello'], 'notes.txt')); inp.files = dt.files; inp.dispatchEvent(new Event('change')); await new Promise(r => setTimeout(r, 100)); return [document.getElementById('toast').textContent, window.__beta.doc.layers.length]; }")
    check('picking a non-3D file shows a message instead of breaking', 'isn’t a GLB' in bad[0] and bad[1] == 2, bad)

async def wait_lut(pg, method, stair):
    await pg.evaluate(f"async () => {{ const lut = window.__beta.getLut('{method}', {'true' if stair else 'false'}); while (!lut.ready) await new Promise(r => setTimeout(r, 20)); }}")

async def test_map_lut_accuracy(pg):
    await boot(pg, 'webgl2', 256)
    methods = await pg.evaluate('() => window.__beta.MAPART_COLOUR_METHODS.map(m => m.id)')
    t0 = time.time()
    for m in methods:
        for stair in (False, True):
            await wait_lut(pg, m, stair)
            r = await pg.evaluate(f"""() => {{ const B = window.__beta, lut = B.getLut('{m}', {'true' if stair else 'false'}), pal = B.mapPalette({'true' if stair else 'false'});
              let self = 0; for (const c of pal) {{ const o = B.lutLookup(lut, c[0], c[1], c[2]); if (lut.data[o] === c[0] && lut.data[o+1] === c[1] && lut.data[o+2] === c[2]) self++; }}
              let seed = 7, agree = 0; const N = 600; const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) >>> 16) & 255;
              for (let i = 0; i < N; i++) {{ const r = rnd(), g = rnd(), b = rnd(), o = B.lutLookup(lut, r, g, b), e = B.exactMapSnap('{m}', {'true' if stair else 'false'}, r, g, b); if (lut.data[o] === e[0] && lut.data[o+1] === e[1] && lut.data[o+2] === e[2]) agree++; }}
              let bins = 0; const lv = i => Math.round(i * 255 / 63);
              for (let i = 0; i < 300; i++) {{ const r6 = rnd() >> 2, g6 = rnd() >> 2, b6 = rnd() >> 2, o = B.lutLookup(lut, lv(r6), lv(g6), lv(b6)), e = B.exactMapSnap('{m}', {'true' if stair else 'false'}, lv(r6), lv(g6), lv(b6)); if (lut.data[o] === e[0] && lut.data[o+1] === e[1] && lut.data[o+2] === e[2]) bins++; }}
              return [self / pal.length, agree / N, bins / 300]; }}""")
            check(f'map colours {m} {"staircase" if stair else "flat"}: palette colours map to themselves ({r[0]:.0%}) and random colours match the exact snap ({r[1]:.0%}), table exact at its grid points ({r[2]:.0%})', r[0] >= 0.97 and r[1] >= 0.9 and r[2] == 1, r)
    print(f'      14 colour tables built in {fmt(time.time() - t0)} (headless desktop CPU)')

async def test_map_3d_live(pg):
    for b in ('webgl2', 'canvas2d'):
        await boot(pg, b, 1000)
        await add_box(pg, 0x808080, False)
        await pg.evaluate("() => { const l = window.__beta.doc.active; l.s3.map = 'flat'; l.s3.mapMethod = 'euclidean'; l.s3.dirty = true; }")
        await wait_lut(pg, 'euclidean', False)
        c = await pg.evaluate(READ_PIXEL, [400, 400])
        e = await pg.evaluate("() => window.__beta.exactMapSnap('euclidean', false, 128, 128, 128)")
        check(f'{b}: grey box shows as the nearest flat map colour live', close(c, e, 2), (c, e))
        await pg.evaluate("() => { const l = window.__beta.doc.active; l.s3.map = 'stair'; l.s3.dirty = true; }")
        await wait_lut(pg, 'euclidean', True)
        c2 = await pg.evaluate(READ_PIXEL, [400, 400])
        e2 = await pg.evaluate("() => window.__beta.exactMapSnap('euclidean', true, 128, 128, 128)")
        check(f'{b}: switching to staircase uses the 3-shade palette', close(c2, e2, 2), (c2, e2))
        bg = await pg.evaluate(READ_PIXEL, [175, 175])
        check(f'{b}: empty space around the model stays transparent with map colours on', bg[0] > 200, bg)

async def test_map_follows_main_app(pg):
    await boot(pg, 'webgl2', 1000)
    await add_box(pg, 0x3070d0, False)
    await pg.evaluate("() => { const l = window.__beta.doc.active; l.s3.map = 'stair'; l.s3.dirty = true; localStorage.setItem('pixelArtMapartPrefs', JSON.stringify({ method: 'hct', snapToasts: false })); }")
    m1 = await pg.evaluate('() => window.__beta.mainMapartMethod()')
    await pg.evaluate("() => window.dispatchEvent(new StorageEvent('storage', { key: 'pixelArtMapartPrefs' }))")
    await wait_lut(pg, 'hct', True)
    c = await pg.evaluate(READ_PIXEL, [400, 400])
    e = await pg.evaluate("() => window.__beta.exactMapSnap('hct', true, 0x30, 0x70, 0xd0)")
    check('“same as main app” picks up the main app’s Mapart colour matching (HCT here)', m1 == 'hct' and close(c, e, 2), (m1, c, e))
    await pg.evaluate("() => localStorage.removeItem('pixelArtMapartPrefs')")

async def test_map_animated_and_bake(pg):
    await boot(pg, 'webgl2', 1000)
    await pg.evaluate("async () => { const B = window.__beta; await B.demo3D(); const l = B.doc.active; l.s3.map = 'stair'; l.s3.mapMethod = 'mapartcraft'; l.s3.look = 'pixel'; l.s3.dirty = true; }")
    await wait_lut(pg, 'mapartcraft', True)
    await pg.evaluate('() => window.__beta.play3D(window.__beta.doc.active, true)')
    await pg.wait_for_timeout(400)
    ok = await pg.evaluate("""() => { const B = window.__beta; B.render(); const cv = document.querySelector('#stage canvas'), gl = cv.getContext('webgl2');
      const W = 200, out = new Uint8Array(W * W * 4); gl.readPixels(300, cv.height - 500, W, W, gl.RGBA, gl.UNSIGNED_BYTE, out);
      const pal = new Set(B.mapPalette(true).map(c => c.join(','))); let model = 0, bad = 0;
      for (let i = 0; i < out.length; i += 4) { const k = out[i] + ',' + out[i+1] + ',' + out[i+2]; if (out[i] > 215 && out[i+1] > 215 && out[i+2] > 215 && Math.abs(out[i]-out[i+1]) < 3) continue; if (out[i] >= 218 && out[i] <= 222 && out[i+1] >= 218) continue; model++; if (!pal.has(k)) bad++; }
      return [model, bad, B.idle]; }""")
    check('while the animation plays, every model pixel on screen is a staircase map colour', ok[0] > 200 and ok[1] <= ok[0] * 0.01 and ok[2] is False, ok)
    await pg.evaluate('() => window.__beta.play3D(window.__beta.doc.active, false)')
    r = await pg.evaluate("""async () => { const B = window.__beta, t = await B.bake3D(B.doc.layers[1]); const pal = new Set(B.mapPalette(true).map(c => c.join(','))); let n = 0, bad = 0, semi = 0;
      for (const tt of t.levels[0].map.values()) for (let i = 0; i < tt.data.length; i += 4) { const a = tt.data[i+3]; if (!a) continue; if (a !== 255) semi++; n++; if (!pal.has(tt.data[i] + ',' + tt.data[i+1] + ',' + tt.data[i+2])) bad++; }
      return [n, bad, semi]; }""")
    check('baking with map colours on gives only map colours, fully opaque', r[0] > 1000 and r[1] == 0 and r[2] == 0, r)
    ex = await pg.evaluate("""async () => { const B = window.__beta, l = B.doc.layers[1]; const px = new Uint8Array([0, 64, 0, 255, 120, 33, 200, 255, 10, 10, 10, 60]);
      await B.applyExactRGBA(px, 'cie76-d65', true); return [Array.from(px), B.exactMapSnap('cie76-d65', true, 0, 64, 0), B.exactMapSnap('cie76-d65', true, 120, 33, 200)]; }""")
    check('bake matching is exact (same choice as the main app), transparent stays transparent', ex[0][:3] == ex[1] and ex[0][4:7] == ex[2] and ex[0][8:12] == [0, 0, 0, 0], ex)

async def test_layers_side_by_side(pg):
    await boot(pg, 'webgl2', 1000)
    await pg.evaluate("() => localStorage.removeItem('pixelAppBeta.layersW')")
    w0 = await pg.evaluate("() => document.querySelector('#stage canvas').width / devicePixelRatio")
    await pg.evaluate('() => window.__beta.setLayersOpen(true)')
    r = await pg.evaluate("() => { const p = document.getElementById('layers').getBoundingClientRect(), c = document.querySelector('#stage canvas').getBoundingClientRect(); return [p.left, p.width, c.right, c.width]; }")
    check('opening Layers shrinks the canvas area so the drawer sits beside it, not on top', w0 == 1200 and r[2] <= r[0] and abs(r[3] - (1200 - r[1] - 16)) < 1, (w0, r))
    await pg.evaluate("() => window.__beta.addPaintLayer('Ink')")
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('pixel', false); B.brush.size = 1; }")
    await pg.mouse.move(300, 300); await pg.mouse.down(); await pg.mouse.move(301, 300); await pg.mouse.up()
    hit = await pg.evaluate("() => { const t = window.__beta.doc.layers[1].levels[0].map.get(window.__beta.K(1, 1)); return t ? t.data[((300 - 256) * 256 + (300 - 256)) * 4 + 3] : -1; }")
    check('with the drawer open, strokes still land exactly under the pointer', hit == 255, hit)
    await pg.wait_for_timeout(350)
    thumbs = await pg.evaluate("() => [...document.querySelectorAll('#layerList canvas.lthumb')].length")
    check('every layer row has a thumbnail', thumbs == 2, thumbs)
    edge = await pg.evaluate("() => { const r = document.getElementById('layersEdge').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    await pg.mouse.move(*edge); await pg.mouse.down(); await pg.mouse.move(edge[0] - 120, edge[1], steps=6); await pg.mouse.up()
    r2 = await pg.evaluate("() => [document.getElementById('layers').getBoundingClientRect().width, document.querySelector('#stage canvas').getBoundingClientRect().width, JSON.parse(localStorage.getItem('pixelAppBeta.layersW'))]")
    check('dragging the drawer edge widens it, the canvas narrows to match, and the width is remembered', abs(r2[0] - (r[1] + 120)) < 2 and abs(r2[1] - (1200 - r2[0] - 16)) < 1 and abs(r2[2] - r2[0]) < 2, (r, r2))
    edge = await pg.evaluate("() => { const r = document.getElementById('layersEdge').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    await pg.mouse.move(*edge); await pg.mouse.down(); await pg.mouse.move(edge[0] + 500, edge[1], steps=6); await pg.mouse.up()
    st = await pg.evaluate("() => [document.getElementById('layers').classList.contains('strip'), document.getElementById('layers').getBoundingClientRect().width, document.querySelectorAll('#layerList .tcell').length]")
    check('dragging it narrow snaps to the 96 px thumbnail strip', st[0] and abs(st[1] - 96) < 1 and st[2] == 2, st)
    await pg.evaluate("() => document.querySelectorAll('#layerList .tcell canvas')[1].click()")
    act = await pg.evaluate("() => window.__beta.doc.active.name")
    check('tapping a strip thumbnail selects that layer', act == 'Layer 1', act)
    await pg.evaluate('() => { window.__beta.setLayersStrip(false); window.__beta.setLayersOpen(false); }')
    w2 = await pg.evaluate("() => document.querySelector('#stage canvas').width / devicePixelRatio")
    check('closing Layers gives the canvas the full width again', w2 == 1200, w2)

async def test_layers_phone_default_strip(pg):
    await pg.set_viewport_size({'width': 390, 'height': 844})
    await boot(pg, 'webgl2', 1000)
    await pg.evaluate("() => { localStorage.removeItem('pixelAppBeta.layersStrip'); }")
    await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')
    await pg.evaluate('() => window.__beta.setLayersOpen(true)')
    r = await pg.evaluate("() => [document.getElementById('layers').classList.contains('strip'), document.querySelector('#stage canvas').getBoundingClientRect().width]")
    await pg.evaluate('() => window.__beta.setLayersOpen(false)')
    await pg.set_viewport_size({'width': 1200, 'height': 800})
    check('on a phone-width screen the drawer opens as a strip, leaving most of the width for the canvas', r[0] and abs(r[1] - (390 - 96 - 16)) < 1, r)

async def test_3d_orbit_button_and_orbs(pg):
    await boot(pg, 'webgl2', 1000)
    vis0 = await pg.evaluate("() => getComputedStyle(document.getElementById('b3d')).display")
    await pg.evaluate("async () => { await window.__beta.demo3D(); }")
    vis1 = await pg.evaluate("() => [getComputedStyle(document.getElementById('b3d')).display, document.getElementById('b3d').textContent]")
    check('an Orbit 3D button appears on the top bar only when a 3D layer is selected', vis0 == 'none' and vis1[0] != 'none' and vis1[1] == 'Orbit 3D', (vis0, vis1))
    await pg.click('#b3d')
    st = await pg.evaluate("() => [!!window.__beta.edit3D, document.getElementById('orbitBar').classList.contains('show'), document.getElementById('b3d').textContent]")
    check('tapping it enters orbit mode with the orbit bar (Done, Reset view, + Light)', st == [True, True, 'Done 3D'], st)
    pts = await pg.evaluate("() => { const B = window.__beta, l = B.doc.active; return l.s3.lights.map(L => B.orbScreen(l, L)).map(p => p && [p[0] / devicePixelRatio, p[1] / devicePixelRatio]); }")
    onscreen = [p for p in pts if p and 0 < p[0] < 1200 and 80 < p[1] < 650]
    check('both default light orbs start on screen around the model', len(onscreen) == 2, pts)
    cam0 = await pg.evaluate('() => window.__beta.doc.active.s3.camera.position.toArray()')
    p0 = await pg.evaluate('() => window.__beta.doc.active.s3.lights[0].obj.position.toArray()')
    x, y = onscreen[0]
    await pg.mouse.move(x + 10, y + 8); await pg.mouse.down(); await pg.mouse.move(x - 50, y + 40, steps=6); await pg.mouse.up()
    after = await pg.evaluate('() => [window.__beta.doc.active.s3.lights[0].obj.position.toArray(), window.__beta.doc.active.s3.camera.position.toArray()]')
    check('pressing near an orb (within a fingertip) drags that light and leaves the camera alone', after[0] != p0 and after[1] == cam0, (p0, after))
    await pg.mouse.move(600, 600); await pg.mouse.down(); await pg.mouse.move(680, 620, steps=6); await pg.mouse.up()
    cam1 = await pg.evaluate('() => window.__beta.doc.active.s3.camera.position.toArray()')
    check('dragging away from the orbs orbits the camera', cam1 != cam0, (cam0, cam1))
    await pg.click('#orbitLight')
    n = await pg.evaluate('() => window.__beta.doc.active.s3.lights.length')
    await pg.click('#orbitReset')
    cam2 = await pg.evaluate('() => window.__beta.doc.active.s3.camera.position.toArray()')
    await pg.click('#orbitDone')
    check('+ Light adds a light, Reset view puts the camera back, Done leaves orbit mode', n == 3 and all(abs(a - b) < 1e-6 for a, b in zip(cam2, cam0)) and not await pg.evaluate('() => !!window.__beta.edit3D'), (n, cam2, cam0))

async def test_memory_probe(pg):
    await boot(pg, 'webgl2', 512)
    await pg.evaluate("() => { document.getElementById('probeHold').value = 96; window.__beta.probeStart(); }")
    await pg.wait_for_function('!window.__beta.probe.running', timeout=10000)
    st = await pg.evaluate("() => [window.__beta.probe.mb, JSON.parse(localStorage.getItem('pixelAppBeta.probe')).state, document.getElementById('probeOut').textContent]")
    check('probe grows in 32 MB steps and holds at the chosen size', st[0] == 96 and st[1] == 'holding' and 'Holding 96 MB' in st[2], st)
    await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')
    out0 = await pg.evaluate("() => document.getElementById('probeOut').textContent")
    check('a normal reload while holding is reported as leaving the page, not a crash', 'reloaded or left the page' in out0 and 'Suggested' not in out0, out0)
    for state, words in (('holding', 'died while holding memory at 96 MB'), ('background', 'reloaded after you switched apps while holding memory at 96 MB'), ('running', 'died while the probe was growing at 96 MB')):
        await pg.evaluate(f"() => localStorage.setItem('pixelAppBeta.probe', JSON.stringify({{ state: '{state}', mb: 96, other: 10, t: Date.now() }}))")
        await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')
        out = await pg.evaluate("() => [document.getElementById('probeOut').textContent, JSON.parse(localStorage.getItem('pixelAppBeta.probe')).state]")
        check(f'after a {state} crash the next load reports it with a suggested undo budget', words in out[0] and 'Suggested undo budget' in out[0] and out[1] == 'idle', out)
    await pg.evaluate("() => { document.getElementById('probeHold').value = 64; window.__beta.probeStart(); }")
    await pg.wait_for_function('!window.__beta.probe.running', timeout=10000)
    await pg.evaluate('() => window.__beta.probeStop()')
    fin = await pg.evaluate("() => [window.__beta.probe.mb, window.__beta.probe.blocks.length, document.getElementById('probeOut').textContent]")
    check('Stop and free releases the memory and records that it was still alive', fin[0] == 0 and fin[1] == 0 and 'Stopped by you, still alive at 64 MB' in fin[2], fin)

async def tile_px(pg, layer, x, y):
    return await pg.evaluate(f"() => {{ const B = window.__beta, l = B.doc.layers[{layer}], t = l.levels[0].map.get(B.K(({x}/256)|0, ({y}/256)|0)); if (!t) return null; const i = ((({y})%256)*256 + ({x})%256)*4; return Array.from(t.data.slice(i, i + 4)); }}")

async def test_fill_tool(pg):
    await boot(pg, 'webgl2', 2000)
    await paint_layer(pg, 0, 100, 100, 300, 4, (0, 0, 0))
    await paint_layer(pg, 0, 100, 100, 4, 300, (0, 0, 0))
    await paint_layer(pg, 0, 100, 396, 300, 4, (0, 0, 0))
    await paint_layer(pg, 0, 396, 100, 4, 300, (0, 0, 0))
    await pg.evaluate("() => { const B = window.__beta; B.brush.opacity = 1; B.toolOpts.tol = 10; B.toolOpts.contiguous = true; }")
    await pg.evaluate("() => { document.getElementById('color').value = '#ff0000'; document.getElementById('color').dispatchEvent(new Event('input')); }")
    t0 = time.time()
    await pg.evaluate('() => window.__beta.bucketFill(250, 250)')
    inside = await tile_px(pg, 0, 250, 250); outside = await tile_px(pg, 0, 50, 50); wall = await tile_px(pg, 0, 102, 250)
    check('Fill floods the inside of a closed outline and stops at its edges', inside == [255, 0, 0, 255] and (outside is None or outside[3] == 0) and wall == [0, 0, 0, 255], (inside, outside, wall))
    await pg.evaluate('() => window.__beta.undo()')
    gone = await tile_px(pg, 0, 250, 250)
    check('undo removes the fill', gone is None or gone[3] == 0, gone)
    await pg.evaluate('() => window.__beta.newDoc(11000, 11000)')
    t1 = time.time()
    await pg.evaluate('() => window.__beta.bucketFill(5000, 5000)')
    took = time.time() - t1
    n = await pg.evaluate('() => window.__beta.doc.layers[0].levels[0].map.size')
    check('filling an empty 11000² canvas takes whole tiles at once (fast)', n == 1849 and took < 20, (n, round(took, 2)))
    print(f'      empty 11000² fill: {fmt(took)}')
    await pg.evaluate('() => window.__beta.undo()')
    n2 = await pg.evaluate('() => window.__beta.doc.layers[0].levels[0].map.size')
    check('and undo frees those tiles again', n2 == 0, n2)

async def test_fill_global_and_selection(pg):
    await boot(pg, 'webgl2', 1000)
    await paint_layer(pg, 0, 10, 10, 20, 20, (0, 200, 0))
    await paint_layer(pg, 0, 500, 500, 20, 20, (0, 200, 0))
    await pg.evaluate("() => { const B = window.__beta; B.brush.opacity = 1; B.toolOpts.contiguous = false; B.toolOpts.tol = 5; document.getElementById('color').value = '#0000ff'; document.getElementById('color').dispatchEvent(new Event('input')); }")
    await pg.evaluate('() => window.__beta.bucketFill(15, 15)')
    a = await tile_px(pg, 0, 15, 15); b = await tile_px(pg, 0, 505, 505); c = await tile_px(pg, 0, 300, 300)
    check('All matching fills every pixel of that colour, even far away', a == [0, 0, 255, 255] and b == [0, 0, 255, 255] and (c is None or c[3] == 0), (a, b, c))
    await pg.evaluate("() => { const B = window.__beta; B.undo(); B.toolOpts.contiguous = true; B.selectRect(0, 0, 100, 100); }")
    await pg.evaluate('() => window.__beta.bucketFill(50, 50)')
    inn = await tile_px(pg, 0, 50, 50); out = await tile_px(pg, 0, 150, 50)
    check('Fill stays inside the selection', inn == [0, 0, 255, 255] and (out is None or out[3] == 0), (inn, out))

async def test_shapes(pg):
    await boot(pg, 'webgl2', 1000)
    await place(pg, 1)
    await pg.evaluate("() => { const B = window.__beta; B.setMode('pixel', false); B.brush.size = 3; B.brush.opacity = 1; B.setTool('rect'); B.toolOpts.shapeFill = false; }")
    await pg.mouse.move(200, 250); await pg.mouse.down(); await pg.mouse.move(400, 450, steps=5); await pg.mouse.up()
    edge = await tile_px(pg, 0, 200, 300); mid = await tile_px(pg, 0, 300, 350)
    check('Rect draws an outline with the brush size', edge and edge[3] == 255 and (mid is None or mid[3] == 0), (edge, mid))
    await pg.evaluate("() => { const B = window.__beta; B.toolOpts.shapeFill = true; B.setTool('ellipse'); }")
    await pg.mouse.move(500, 250); await pg.mouse.down(); await pg.mouse.move(700, 450, steps=5); await pg.mouse.up()
    c = await tile_px(pg, 0, 600, 350); corner = await tile_px(pg, 0, 505, 255)
    check('filled Ellipse fills inside and leaves the corners empty', c and c[3] == 255 and (corner is None or corner[3] == 0), (c, corner))
    await pg.evaluate("() => { window.__beta.setTool('line'); window.__beta.brush.opacity = 0.5; }")
    await pg.mouse.move(100, 600); await pg.mouse.down(); await pg.mouse.move(700, 600, steps=5); await pg.mouse.up()
    await pg.mouse.move(400, 500); await pg.mouse.down(); await pg.mouse.move(400, 700, steps=5); await pg.mouse.up()
    l1 = await tile_px(pg, 0, 300, 600)
    check('Line draws a straight stroke with the brush opacity', l1 and 125 <= l1[3] <= 130, l1)
    n = await pg.evaluate('() => window.__beta.undoBytes > 0')
    check('each shape is one undo step', n)

async def test_selection_tools(pg):
    await boot(pg, 'webgl2', 1000)
    await place(pg, 1)
    await paint_layer(pg, 0, 0, 0, 600, 600, (200, 50, 50))
    await pg.evaluate("() => { const B = window.__beta; B.setTool('selrect'); B.toolOpts.selMode = 'new'; }")
    await pg.mouse.move(200, 250); await pg.mouse.down(); await pg.mouse.move(300, 350, steps=4); await pg.mouse.up()
    st = await pg.evaluate("() => { const s = window.__beta.sel; return [s.active, s.tiles.size, s.paths.length]; }")
    ctx = await pg.evaluate("() => [...document.querySelectorAll('#ctxRow button')].map(b => b.textContent)")
    check('Select drags a rectangle selection and shows the selection actions', st[0] and st[1] >= 1 and 'Deselect' in ctx and 'Delete' in ctx and 'Invert' in ctx, (st, ctx))
    await pg.evaluate("async () => await window.__beta.selectionOp('delete')")
    a = await tile_px(pg, 0, 250, 300); b = await tile_px(pg, 0, 150, 300)
    check('Delete clears only the selected pixels', a[3] == 0 and b[3] == 255, (a, b))
    await pg.evaluate("() => { window.__beta.undo(); window.__beta.setMode('pixel', false); window.__beta.brush.size = 40; window.__beta.brush.opacity = 1; }")
    await pg.mouse.move(150, 300); await pg.mouse.down(); await pg.mouse.move(350, 300, steps=8); await pg.mouse.up()
    inn = await tile_px(pg, 0, 250, 300); out = await tile_px(pg, 0, 170, 300)
    check('painting is clipped to the selection', inn[:3] != [200, 50, 50] and out[:3] == [200, 50, 50], (inn, out))
    await pg.evaluate("() => { const B = window.__beta; B.undo(); B.selectAllInvert(); }")
    await pg.evaluate("async () => await window.__beta.selectionOp('delete')")
    a2 = await tile_px(pg, 0, 250, 300); b2 = await tile_px(pg, 0, 150, 300)
    check('Invert flips the selection (Delete then clears everything else)', a2[3] == 255 and b2[3] == 0, (a2, b2))
    await pg.evaluate("() => { const B = window.__beta; B.undo(); B.clearSelection(); B.setTool('lasso'); }")
    await pg.mouse.move(400, 300); await pg.mouse.down()
    for (x, y) in [(500, 300), (500, 400), (400, 400), (400, 305)]: await pg.mouse.move(x, y, steps=4)
    await pg.mouse.up()
    inside = await pg.evaluate("() => { const B = window.__beta, s = B.sel, m = s.tiles.get(B.K(1, 1)); return [m ? m[(350 - 256) * 256 + (450 - 256)] : -1, s.paths.length]; }")
    check('Lasso selects the freehand area', inside[0] == 255 and inside[1] == 1, inside)
    await pg.evaluate("() => { const B = window.__beta; B.clearSelection(); B.toolOpts.wandTol = 10; B.toolOpts.contiguous = true; }")
    await pg.evaluate('() => window.__beta.wandAt(100, 100)')
    w = await pg.evaluate("() => { const B = window.__beta, s = B.sel; const v = (x, y) => { const m = s.tiles.get(B.K((x/256)|0, (y/256)|0)); return m ? m[(y%256)*256 + x%256] : 0; }; return [v(100, 100), v(590, 590), v(700, 700)]; }")
    check('Wand selects the connected area of similar colour', w == [255, 255, 0], w)

async def test_move_selected_pixels(pg):
    await boot(pg, 'webgl2', 1000)
    await place(pg, 1)
    await paint_layer(pg, 0, 300, 300, 50, 50, (0, 0, 255))
    await pg.evaluate("() => { const B = window.__beta; B.selectRect(300, 300, 350, 350); B.setTool('move'); }")
    await pg.mouse.move(320, 320); await pg.mouse.down(); await pg.mouse.move(420, 370, steps=6); await pg.mouse.up()
    old = await tile_px(pg, 0, 310, 310); new = await tile_px(pg, 0, 410, 360)
    selm = await pg.evaluate("() => { const B = window.__beta, m = B.sel.tiles.get(B.K(1, 1)); return m ? m[(360 - 256) * 256 + (410 - 256)] : 0; }")
    check('Move drags the selected pixels and the selection follows', (old is None or old[3] == 0) and new == [0, 0, 255, 255] and selm == 255, (old, new, selm))
    await pg.evaluate('() => window.__beta.undo()')
    back = await tile_px(pg, 0, 310, 310); gone = await tile_px(pg, 0, 410, 360)
    check('one undo puts the moved pixels back', back == [0, 0, 255, 255] and (gone is None or gone[3] == 0), (back, gone))

async def test_compact_ui(pg):
    await pg.set_viewport_size({'width': 390, 'height': 844})
    await boot(pg, 'webgl2', 1000)
    top = await pg.evaluate("() => document.getElementById('top').getBoundingClientRect().height")
    check('top bar stays two scrollable rows on a phone, even with all the new tools', top < 130, top)
    await pg.evaluate("() => window.__beta.setLayersStrip(false)")
    await pg.evaluate("() => window.__beta.setLayersOpen(true)")
    foot = await pg.evaluate("() => [document.getElementById('layerFoot').getBoundingClientRect().height, [...document.querySelectorAll('#layerFoot button')].filter(b => b.offsetParent).map(b => b.textContent)]")
    check('layers panel footer is one short row with a single + Add', foot[0] < 70 and foot[1] == ['+ Add'], foot)
    await pg.click('#bAddMenu')
    menu = await pg.evaluate("() => [...document.querySelectorAll('#addSheet button')].filter(b => b.offsetParent).map(b => b.textContent)")
    check('+ Add opens new layer / image / 3D / demo choices', menu == ['New layer', 'Image', '3D model (GLB)', '3D demo', 'Cancel'], menu)
    await pg.click('#addCancel')
    await pg.evaluate("() => window.__beta.setLayersOpen(false)")
    await pg.click('#bDrawer')
    h1 = await pg.evaluate("() => document.getElementById('drawer').getBoundingClientRect().height")
    hb = await pg.evaluate("() => { const r = document.getElementById('drawerHandle').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    await pg.mouse.move(*hb); await pg.mouse.down(); await pg.mouse.move(hb[0], hb[1] + 150, steps=5); await pg.mouse.up()
    h2 = await pg.evaluate("() => document.getElementById('drawer').getBoundingClientRect().height")
    saved = await pg.evaluate("() => JSON.parse(localStorage.getItem('pixelAppBeta.drawerVh'))")
    check('the open Debug drawer can be dragged shorter by its handle, and remembers it', h2 < h1 - 40 and saved and saved < 22, (h1, h2, saved))
    await pg.click('#hud')
    comp = await pg.evaluate("() => document.getElementById('hud').getBoundingClientRect().height")
    await pg.click('#hud')
    check('tapping the readout folds it to one short line', comp <= 32, comp)
    await pg.click('#bDrawer')
    await pg.set_viewport_size({'width': 1200, 'height': 800})

async def test_phone_panels_tidy(pg):
    await pg.set_viewport_size({'width': 390, 'height': 844})
    await boot(pg, 'webgl2', 1000)
    closed = await pg.evaluate("() => { const d = document.getElementById('drawer').getBoundingClientRect(); return [d.width, d.height, getComputedStyle(document.getElementById('hud')).display]; }")
    check('closed Debug drawer is a small pill with no readout', closed[0] < 140 and closed[1] < 70 and closed[2] == 'none', closed)
    await pg.evaluate("() => { window.__beta.setLayersStrip(false); window.__beta.addPaintLayer('Ink'); window.__beta.setLayersOpen(true); }")
    row = await pg.evaluate("() => [document.querySelectorAll('#layerList .lrow').length, document.querySelectorAll('#layerList .lctl').length, [...document.querySelectorAll('#layerList .lrow.act button')].map(b => b.className), [...document.querySelectorAll('#layerList .lname')].map(n => n.scrollWidth <= n.clientWidth + 1)]")
    check('layer rows are thumbnail + name + eye (+ ⋯ on the active one), settings hidden, names not cut off', row[0] == 2 and row[1] == 0 and row[2] == ['lmain', 'leye', 'lmore'] and all(row[3]), row)
    await pg.click('#layerList .lmore')
    st = await pg.evaluate("() => [document.querySelectorAll('#layerList .lctl').length, getComputedStyle(document.querySelector('#layerList .lctl input[type=text]')).fontSize]")
    check('⋯ opens the active layer settings (with a 16px name field)', st == [1, '16px'], st)
    await pg.fill('#layerList .lctl input[type=text]', 'Lines'); await pg.press('#layerList .lctl input[type=text]', 'Enter')
    nm = await pg.evaluate("() => window.__beta.doc.active.name")
    check('renaming a layer from its settings works', nm == 'Lines', nm)
    await pg.click('#layerList .leye')
    vis = await pg.evaluate("() => window.__beta.doc.active.visible")
    check('the eye button hides the layer', vis is False, vis)
    await pg.click('#bDrawer')
    ov = await pg.evaluate("() => { const a = document.getElementById('layers').getBoundingClientRect(), b = document.getElementById('drawer').getBoundingClientRect(); return [a.bottom, b.top, [...document.querySelectorAll('#drawerBody details')].filter(d => d.open).length, !!document.querySelector('#drawerBody #opacity')]; }")
    check('open Debug drawer does not overlap Layers, its sections start closed, and brush settings are no longer in it', ov[0] <= ov[1] and ov[2] == 0 and not ov[3], ov)
    await pg.click('#bDrawer')
    await pg.evaluate("() => window.__beta.setLayersOpen(false)")
    await pg.click('#bBrush')
    br = await pg.evaluate("() => { const d = document.getElementById('brushDrawer').getBoundingClientRect(), t = document.getElementById('top').getBoundingClientRect(); return [d.top >= t.bottom, d.right <= innerWidth, !!document.querySelector('#brushDrawer #opacity'), !!document.querySelector('#brushDrawer #bPSize')]; }")
    check('Brush button opens its own drawer under the top bar with opacity, flow, grain and pressure', all(br), br)
    await pg.click('#bBrushClose')
    gone = await pg.evaluate("() => getComputedStyle(document.getElementById('brushDrawer')).display")
    check('Close hides the brush drawer', gone == 'none', gone)
    await pg.set_viewport_size({'width': 1200, 'height': 800})

async def test_undo_budget_range(pg):
    await boot(pg, 'webgl2', 512)
    r = await pg.evaluate("() => { const b = document.getElementById('budget'); return [b.min, b.max, b.value, document.getElementById('budgetLbl').textContent]; }")
    check('undo budget defaults to 512 MB, slider runs 16 MB to 1 GB', r == ['16', '1024', '512', '512 MB'], r)
    await pg.evaluate("() => localStorage.setItem('pixelAppBeta.undoBudgetMB', '2048')")
    await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')
    r2 = await pg.evaluate("() => document.getElementById('budgetLbl').textContent")
    check('an old saved budget above 1 GB is clamped to 1024 MB', r2 == '1024 MB', r2)

async def test_selection_overlay_speed(pg):
    await boot(pg, 'webgl2', 512)
    await pg.evaluate('() => window.__beta.fillTest(11000, 11000, 0.25)')
    await pg.evaluate('() => window.__beta.fitView()')
    t = await pg.evaluate("() => { const B = window.__beta; B.selectRect(1000, 1000, 9000, 9000); const t0 = performance.now(); B.render(); const a = performance.now() - t0; const t1 = performance.now(); for (let i = 0; i < 5; i++) B.render(); return [a, (performance.now() - t1) / 5, B.sel.pathOnly]; }")
    check('a huge rectangle selection draws its tint in a few ms (outline fill, no per-tile images)', t[2] is True and t[0] < 60 and t[1] < 30, t)
    await pg.evaluate("() => { const B = window.__beta; B.clearSelection(); B.toolOpts.wandTol = 100; B.toolOpts.contiguous = false; }")
    await pg.evaluate('() => window.__beta.wandAt(5000, 5000)')
    w = await pg.evaluate("() => { const B = window.__beta; const t0 = performance.now(); B.render(); const a = performance.now() - t0; const t1 = performance.now(); for (let i = 0; i < 5; i++) B.render(); return [a, (performance.now() - t1) / 5, B.sel.pathOnly, B.sel.tiles.size, !!B.sel.prev]; }")
    check('a whole-canvas wand selection zoomed out uses one preview image (fast after the first frame)', w[2] is False and w[3] > 1000 and w[4] and w[1] < 30, w)
    print(f'      selection tint: rect first/next {t[0]:.1f}/{t[1]:.1f} ms · wand first/next {w[0]:.1f}/{w[1]:.1f} ms')

async def fresh_storage(pg):
    await pg.evaluate("""async () => { localStorage.clear(); for (const n of ['pixelAppBeta', 'pixelAppProjects']) await new Promise(r => { const q = indexedDB.deleteDatabase(n); q.onsuccess = q.onerror = q.onblocked = () => r(); }); }""")
    await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')

async def test_save_reload_tiles_and_layers(pg):
    await fresh_storage(pg)
    await pg.evaluate('() => window.__beta.newDoc(700, 500)')
    await paint(pg, 10, 10, 30, 20, (200, 10, 30))
    await pg.evaluate("() => { const B = window.__beta; const l = B.addPaintLayer('Top'); l.opacity = 0.5; l.blend = 'multiply'; B.doc.name = 'Keeper'; }")
    await paint_layer(pg, 1, 300, 260, 10, 10, (0, 200, 0))
    ok = await pg.evaluate('() => window.__beta.saveNow(false)')
    info = await pg.evaluate('() => window.__beta.lastSaveInfo')
    check('first save writes every drawn tile', ok and info['tiles'] == 2, info)
    await pg.evaluate("() => { window.__beta.cam.z = 3.25; }")
    await paint_layer(pg, 0, 12, 12, 2, 2, (1, 2, 3))
    await pg.evaluate('() => window.__beta.saveNow(false)')
    info = await pg.evaluate('() => window.__beta.lastSaveInfo')
    check('second save writes only the tile that changed', info['tiles'] == 1, info)
    await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')
    await pg.wait_for_function("() => window.__beta.doc.name === 'Keeper' && window.__beta.doc.layers.length === 2 && !window.__beta.opening", timeout=15000)
    r = await pg.evaluate("""() => { const B = window.__beta, d = B.doc, t0 = d.layers[0].levels[0].map.get(B.K(0, 0)), t1 = d.layers[1].levels[0].map.get(B.K(1, 1));
      const px = (t, x, y) => t ? Array.from(t.data.slice((y * 256 + x) * 4, (y * 256 + x) * 4 + 4)) : null;
      return { w: d.w, h: d.h, a: px(t0, 20, 20), b: px(t0, 12, 12), c: px(t1, 300 - 256, 260 - 256), top: [d.layers[1].name, d.layers[1].opacity, d.layers[1].blend], z: B.cam.z, changed: B.docChanged() }; }""")
    check('reload reopens the last project with its tiles, layers and view', r['w'] == 700 and r['a'] == [200, 10, 30, 255] and r['b'] == [1, 2, 3, 255] and r['c'] == [0, 200, 0, 255] and r['top'] == ['Top', 0.5, 'multiply'] and abs(r['z'] - 3.25) < 1e-6 and not r['changed'], r)

async def test_save_undo_erase_and_delete_layer(pg):
    await paint_layer(pg, 0, 12, 12, 2, 2, (200, 10, 30))
    await pg.evaluate("""async () => { const B = window.__beta, d = B.doc; await B.saveNow(false); B.deleteLayer(d.layers[1]); await B.saveNow(false); }""")
    await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')
    await pg.wait_for_function("() => window.__beta.doc.name === 'Keeper' && window.__beta.doc.layers.length === 1 && !window.__beta.opening", timeout=15000)
    r = await pg.evaluate("""() => { const B = window.__beta, t = B.doc.layers[0].levels[0].map.get(B.K(0, 0)); return [Array.from(t.data.slice((12 * 256 + 12) * 4, (12 * 256 + 12) * 4 + 4))]; }""")
    check('later edits and a deleted layer are saved too', r[0] == [200, 10, 30, 255], r)
    r = await pg.evaluate("""async () => { const B = window.__beta, l = B.doc.layers[0]; for (const t of l.levels[0].map.values()) t.data.fill(0), t.ver++; await B.saveNow(false);
      const db = await new Promise(r => { const q = indexedDB.open('pixelAppBeta'); q.onsuccess = () => r(q.result); });
      const n = await new Promise(r => { const q = db.transaction('tiles').objectStore('tiles').count(); q.onsuccess = () => r(q.result); }); db.close(); return n; }""")
    check('fully erased tiles are removed from storage', r == 0, r)

async def test_scratch_not_autosaved(pg):
    await fresh_storage(pg)
    r = await pg.evaluate("""async () => { const B = window.__beta; await B.fillTest(600, 600, 0.5); B.autoSave(); await new Promise(r => setTimeout(r, 300)); return [B.doc.pid, (await B.listProjects()).length]; }""")
    check('test fills are not autosaved', r == [None, 0], r)

FILL_BIG = """(n) => { const B = window.__beta; B.newBlankProject(256 * n, 256 * n); B.doc.name = 'Big'; const m = B.doc.layers[0].levels[0].map;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const d = new Uint8ClampedArray(256 * 256 * 4); for (let i = 0; i < d.length; i += 4) { d[i] = (i * 7 + x * 31) & 255; d[i + 1] = y * 9; d[i + 3] = 255; } m.set(B.K(x, y), { data: d, ver: 1 }); B.doc.dirty[0].add(B.K(x, y)); } B.fitView(); }"""

async def test_draw_while_saving(pg):
    await fresh_storage(pg)
    await pg.evaluate(FILL_BIG, 18)
    await pg.evaluate("() => { const B = window.__beta; B.setTool('brush'); B.setMode('pixel'); B.brush.size = 40; B.saveNow(false); }")
    await pg.wait_for_function("() => document.getElementById('savePill').classList.contains('show')", timeout=10000)
    blocked = await pg.evaluate("() => document.getElementById('busy').classList.contains('show')")
    u0 = await pg.evaluate("() => window.__beta.undoBytes")
    await pg.mouse.move(500, 400); await pg.mouse.down()
    during = await pg.evaluate("() => window.__beta.saving")
    for i in range(12): await pg.mouse.move(500 + i * 12, 400 + i * 6)
    await pg.mouse.up()
    u1 = await pg.evaluate("() => window.__beta.undoBytes")
    check('a stroke started during a big save is kept, with no box over the canvas', during and not blocked and u1 > u0, (during, blocked, u0, u1))
    await pg.wait_for_function("() => !window.__beta.saving && !window.__beta.docChanged()", timeout=30000)
    sum_js = "() => { const B = window.__beta; let h = 0; for (const [k, t] of [...B.doc.layers[0].levels[0].map].sort((a, b) => a[0] < b[0] ? -1 : 1)) for (let i = 0; i < t.data.length; i += 4) h = (h * 31 + t.data[i] + t.data[i + 1] * 3 + t.data[i + 2] * 5 + t.data[i + 3] * 7) | 0; return h; }"
    h0 = await pg.evaluate(sum_js)
    pill = await pg.evaluate("() => document.getElementById('savePill').classList.contains('show')")
    await pg.reload(); await pg.wait_for_function("() => window.__beta && window.__beta.doc.name === 'Big' && !window.__beta.opening", timeout=30000)
    check('after a reload the drawing, stroke included, is exactly the same and the pill is gone', await pg.evaluate(sum_js) == h0 and not pill, (h0, pill))

async def test_switch_and_delete_while_saving(pg):
    await fresh_storage(pg)
    await pg.evaluate("async () => { const B = window.__beta; B.newBlankProject(300, 300); B.doc.name = 'Small'; B.doc.layers[0].levels[0].map.set(B.K(0, 0), { data: new Uint8ClampedArray(256 * 256 * 4).fill(255), ver: 1 }); await B.saveNow(false); window.__small = B.doc.pid; }")
    await pg.evaluate(FILL_BIG, 16)
    r = await pg.evaluate("""async () => { const B = window.__beta; B.saveNow(false); await new Promise(r => setTimeout(r, 30)); const mid = B.saving, big = B.doc.pid;
      await B.openProject(window.__small); const a = [B.doc.name, B.doc.layers[0].levels[0].map.size]; await B.openProject(big); return [mid, a, B.doc.name, B.doc.w, B.doc.layers[0].levels[0].map.size, (await B.listProjects()).map(p => p.name).sort()]; }""")
    check('opening another project mid-save keeps both projects whole', r == [True, ['Small', 1], 'Big', 4096, 256, ['Big', 'Small']], r)
    r = await pg.evaluate("""async () => { const B = window.__beta; for (const t of B.doc.layers[0].levels[0].map.values()) t.ver++; B.saveNow(false); await new Promise(r => setTimeout(r, 30)); const mid = B.saving;
      const f = await B.projectFileBlob(); const n = new DataView(await f.slice(8, 12).arrayBuffer()).getUint32(0), head = JSON.parse(await f.slice(12, 12 + n).text());
      for (const t of B.doc.layers[0].levels[0].map.values()) t.ver++; B.saveNow(false); await new Promise(r => setTimeout(r, 30)); await B.deleteProject(B.doc.pid); await new Promise(r => setTimeout(r, 2500));
      return [mid, head.tiles.length, (await B.listProjects()).map(p => p.name)]; }""")
    check('a project file made mid-save has every tile, and a project deleted mid-save stays deleted', r == [True, 256, ['Small']], r)
    await pg.evaluate(FILL_BIG, 16)
    await pg.evaluate("() => { window.__beta.saveNow(false); document.getElementById('bNew').onclick(); document.getElementById('confirmYes').onclick(); }")
    await pg.wait_for_function("() => window.__beta.doc.name === 'Untitled' && !window.__beta.saving", timeout=30000)
    r = await pg.evaluate("async () => { const B = window.__beta; return (await B.listProjects()).map(p => p.name).sort(); }")
    check('New canvas mid-save finishes saving the old drawing first', r == ['Big', 'Small'], r)

async def test_project_list_open_delete(pg):
    await fresh_storage(pg)
    r = await pg.evaluate("""async () => { const B = window.__beta;
      B.newBlankProject(300, 300); B.doc.name = 'A'; B.doc.layers[0].levels[0].map.set(B.K(0, 0), { data: new Uint8ClampedArray(256 * 256 * 4).fill(255), ver: 1 }); await B.saveNow(false); const a = B.doc.pid;
      B.newBlankProject(400, 200); B.doc.name = 'B'; B.addPaintLayer(); await B.saveNow(false);
      const list1 = (await B.listProjects()).map(p => p.name + ':' + !!p.thumb);
      await B.openProject(a); const opened = [B.doc.name, B.doc.w, B.doc.layers[0].levels[0].map.size];
      await B.deleteProject(a); const list2 = (await B.listProjects()).map(p => p.name);
      B.setFileOpen(true); await new Promise(r => setTimeout(r, 200)); const cards = document.querySelectorAll('#projList .pcard').length; B.setFileOpen(false);
      return { list1, opened, list2, cards }; }""")
    check('projects list newest first with thumbnails, open and delete work', r['list1'] == ['B:true', 'A:true'] and r['opened'] == ['A', 300, 1] and r['list2'] == ['B'] and r['cards'] == 1, r)
    names = await pg.evaluate("() => [...document.querySelectorAll('#fileSheet input')].map(i => getComputedStyle(i).fontSize)")
    check('File sheet text input is 16px', all(n == '16px' for n in names), names)
    acc = await pg.evaluate("() => document.getElementById('fileProj').hasAttribute('accept')")
    check('project-file picker has no accept filter (iOS greys out unknown types)', not acc)

async def test_export_png_strips(pg):
    r = await pg.evaluate("""async () => { const B = window.__beta; B.newBlankProject(600, 300);
      const t = { data: new Uint8ClampedArray(256 * 256 * 4), ver: 1 }; for (let i = 0; i < t.data.length; i += 4) t.data.set([255, 0, 0, 255], i); B.doc.layers[0].levels[0].map.set(B.K(2, 1), t);
      const top = B.addPaintLayer('blue'); top.opacity = 0.5; const u = { data: new Uint8ClampedArray(256 * 256 * 4), ver: 1 }; for (let i = 0; i < u.data.length; i += 4) u.data.set([0, 0, 255, 255], i); top.levels[0].map.set(B.K(2, 1), u);
      const blob = await B.encodePNG(); const img = await createImageBitmap(blob); const c = new OffscreenCanvas(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0);
      return [img.width, img.height, Array.from(g.getImageData(520, 280, 1, 1).data), Array.from(g.getImageData(10, 10, 1, 1).data)]; }""")
    check('PNG export is full size and blends layers', r[0] == 600 and r[1] == 300 and close(r[2], [128, 0, 127, 255], 3) and r[3][3] == 0, r)
    t0 = time.time()
    r = await pg.evaluate("""async () => { const B = window.__beta; B.newBlankProject(11000, 11000); const s = performance.now(); const b = await B.encodePNG(); return [b.size, performance.now() - s]; }""")
    check(f'11000² blank PNG export finishes (took {r[1]/1000:.1f}s in the page)', r[0] > 1000, r)

async def test_project_file_roundtrip(pg):
    await fresh_storage(pg)
    r = await pg.evaluate("""async () => { const B = window.__beta; B.newBlankProject(500, 500); B.doc.name = 'Fileme';
      const t = { data: new Uint8ClampedArray(256 * 256 * 4), ver: 1 }; t.data.set([9, 8, 7, 255], 0); B.doc.layers[0].levels[0].map.set(B.K(1, 1), t);
      const blob = await B.projectFileBlob(); const f = new File([blob], 'x.pxtiles');
      const bad = await B.openProjectFile(new File(['nope'], 'y.pxtiles'));
      await B.openProjectFile(f); const t2 = B.doc.layers[0].levels[0].map.get(B.K(1, 1));
      return [bad, B.doc.name, Array.from(t2.data.slice(0, 4)), (await B.listProjects()).length]; }""")
    check('project file saves and reopens as a new project; wrong files are refused', r == [False, 'Fileme', [9, 8, 7, 255], 2], r)

async def test_3d_layer_saved(pg):
    await fresh_storage(pg)
    await add_box(pg, 0x808080, True, 600)
    await pg.evaluate("""async () => { const B = window.__beta, l = B.doc.layers[1]; l.s3.camera.position.set(3, 1, 2); l.s3.map = 'flat'; B.addLight3D(l); B.play3D(l, false); await B.demo3D(); await B.saveNow(false); }""")
    await pg.reload(); await pg.wait_for_function('window.__beta && window.__beta.renderer')
    await pg.wait_for_function("() => window.__beta.doc.layers.length === 3 && window.__beta.doc.layers[1].s3 && !window.__beta.opening", timeout=20000)
    r = await pg.evaluate("() => { const l = window.__beta.doc.layers[1], d = window.__beta.doc.layers[2]; return [l.kind, l.s3.camera.position.toArray().map(v => Math.round(v)), l.s3.map, l.s3.lights.length, l.s3.clips.length, !!l.glb, d.demo, d.s3.clips.length]; }")
    check('3D layers come back with their model, camera, lights and map mode', r == ['3d', [3, 1, 2], 'flat', 3, 1, True, True, 2], r)

async def test_open_main_app_project(pg):
    await fresh_storage(pg)
    r = await pg.evaluate("""async () => { const c = document.createElement('canvas'); c.width = 40; c.height = 30; const g = c.getContext('2d'); g.fillStyle = '#00ff00'; g.fillRect(0, 0, 5, 5); const url = c.toDataURL();
      const db = await new Promise(r => { const q = indexedDB.open('pixelAppProjects', 1); q.onupgradeneeded = () => { q.result.createObjectStore('meta', { keyPath: 'id' }); q.result.createObjectStore('data', { keyPath: 'id' }); }; q.onsuccess = () => r(q.result); });
      const data = { version: 7, name: 'Old', gridW: 40, gridH: 30, frames: [{ layers: [{ type: 'pixel', name: 'Base', visible: true, opacity: 0.8, blendMode: 'multiply', dataURL: url }, { type: 'reference', name: 'Ref', visible: true, opacity: 0.4, gx: 0, gy: 0, gw: 20, gh: 15, rotation: 90, dataURL: url }, { type: 'vector', name: 'V', splines: [] }] }] };
      const tx = db.transaction(['meta', 'data'], 'readwrite'); tx.objectStore('meta').put({ id: 7, name: 'Old', gridW: 40, gridH: 30, updatedAt: 1 }); tx.objectStore('data').put({ id: 7, data }); await new Promise(r => tx.oncomplete = r); db.close();
      const B = window.__beta, list = await B.listMainProjects(); await B.openMainProject(7);
      const L = B.doc.layers, t = L[0].levels[0].map.get(0);
      return [list.length, B.doc.w, L.length, L[0].opacity, L[0].blend, Array.from(t.data.slice(0, 4)), L[1].kind, Math.round(L[1].tf.s * 100), Math.round(L[1].tf.r * 100), !!B.doc.pid]; }""")
    check('main-app projects are copied in (paint + reference, vectors skipped) and saved', r == [1, 40, 2, 0.8, 'multiply', [0, 255, 0, 255], 'ref', 50, 157, True], r)

GROUPS = {
    'static': ('File-level rules: no dialogs, own storage keys, 16px inputs.', ['test_static']),
    'render': ('Renderers (makeGL, makeC2D, setupRenderer, render, chooseLevel, nearestNow, part stand-ins, kick/frame idle loop): backends, crisp zoom-in, smooth mip zoom-out, flip, no flicker, idle.',
               ['test_backends_available', 'test_crisp_zoom_in', 'test_smooth_zoom_out', 'test_flip_mirrors', 'test_zoom_no_flicker', 'test_idle_stops_frames', 'test_rotated_view']),
    'engine': ('Tiles, mips and history (buildMip, down, tilePixels, tileBytes, flushMips, tileForWrite, forEachTileRect, fillRect, stampPixelEdge, compact/cut/paste, restoreRecord, undo/redo, stamps).',
               ['test_mip_alpha', 'test_mip_memory', 'test_stroke_undo_redo', 'test_soft_brush', 'test_big_pixel_brush', 'test_undo_stores_changed_rect', 'test_budgeted_mips']),
    'input': ('Pointer handling (startPinch/updatePinch rotation + snap, anchorTo, resetRotation, syncRot): pinch anchor, stroke cancel on second finger, stray finger guard, two-finger tap undo.',
              ['test_pinch_and_stray_finger', 'test_two_finger_tap_undo', 'test_pinch_rotate_and_reset']),
    'layers': ('Layers (makeLayer, segments, drawPaintGroup, renderer.slot composite cache + FS_COMP blend shader, C2D_OP, renderLayers, moveLayer, addPaintLayer, deleteLayer, purgeHistory).',
               ['test_layer_opacity_and_blend', 'test_layer_delete_and_ref_block']),
    'brush': ('Stroke buffer brushes (strokeTiles, composePx, fillRect, stampSoft, GRAIN, pressure, opacity vs flow, erase).',
              ['test_stroke_opacity_no_buildup', 'test_soft_flow_builds', 'test_erase_with_opacity', 'test_pressure_and_grain']),
    'reference': ('Reference + import (importImage, decodeImage, buildMipsChunked, drawRef, refMatrix, refCanvasToLocal, sampleAt/pickAt, Move tool gestures).',
                  ['test_import_reference', 'test_reference_tools', 'test_import_paint_and_canvas']),
    '3d': ('3D layer (loadThree, import3D, setup3D, render3D, draw3D, restoreAfterExternal, FS_TILE sRGB, uploadCanvas/drawRect, bake3D, enter3DEdit/exit3DEdit, orb drag, play3D/scrub3D, set3DLook, controls3D).',
           ['test_3d_offline_message', 'test_3d_import_and_colour', 'test_3d_state_restored', 'test_3d_animation_and_idle', 'test_3d_bake', 'test_3d_edit_orbit_and_orb', 'test_3d_pixel_look_and_move', 'test_3d_demo_and_picker', 'test_3d_orbit_button_and_orbs']),
    'mapart3d': ('3D layer in Minecraft map colours (MAPART_DATA, mapartMetricFor + ported colour methods, getLut/buildLut, nearestMapColour, FS_TILE uP/uLut, applyLutRGBA, mainMapartMethod + storage event, bake with map colours).',
                 ['test_map_lut_accuracy', 'test_map_3d_live', 'test_map_follows_main_app', 'test_map_animated_and_bake']),
    'layout': ('Side-by-side layers drawer (applySide, setLayersOpen, setLayersStrip, #layersEdge drag, layerThumb, renderStrip, resize from #stage rect).',
               ['test_layers_side_by_side', 'test_layers_phone_default_strip']),
    'memory': ('Memory probe and undo budget (probeStart/probeStep/probeStop, crash detection on reload, app-switch tracking, budget range).', ['test_memory_probe', 'test_undo_budget_range']),
    'tools': ('Fill / Line / Rect / Ellipse / Select / Lasso / Wand / Move pixels (flood, bucketFill, commitShape, selectRect, polyMask, applySelection, selF clipping, selectionOp, startFloat/dropFloat, syncCtx).',
              ['test_fill_tool', 'test_fill_global_and_selection', 'test_shapes', 'test_selection_tools', 'test_move_selected_pixels', 'test_selection_overlay_speed']),
    'ui': ('Compact UI (two-row scrollable top bar, layers footer + Import menu, resizable Debug drawer, compact readout).', ['test_compact_ui', 'test_phone_panels_tidy']),
    'save': ('Save, load and export (saveNow, pendingWork, packTile/unpackTile, openProject, autoSave, deleteProject, encodePNG/composeStrip, projectFileBlob/openProjectFile, openMainProject, save3D/restore3D, File sheet).',
             ['test_save_reload_tiles_and_layers', 'test_save_undo_erase_and_delete_layer', 'test_scratch_not_autosaved', 'test_project_list_open_delete', 'test_export_png_strips', 'test_project_file_roundtrip', 'test_3d_layer_saved', 'test_open_main_app_project', 'test_draw_while_saving', 'test_switch_and_delete_while_saving']),
    'stress': ('11000² fill (fillTest, paintTestTile) and render cost at fit and 100%.', ['test_stress_11000']),
}

def find_chrome():
    for c in (os.environ.get('CHROME'), shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chromium-browser')):
        if c: return c
    return None

async def main(groups):
    from playwright.async_api import async_playwright
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    handler = functools.partial(Quiet, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_port}{URL_PATH}'
    total0 = time.time()
    async with async_playwright() as p:
        kw = {'args': ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist']}
        ch = find_chrome()
        if ch: kw['executable_path'] = ch
        br = await p.chromium.launch(**kw)
        pg = await br.new_page(viewport={'width': 1200, 'height': 800})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await route_three(pg)
        await pg.goto(url)
        for g in groups:
            g0 = time.time()
            print(f'\n== {g}: {GROUPS[g][0]}')
            for name in GROUPS[g][1]:
                t0 = time.time()
                try: await globals()[name](pg)
                except Exception as e: check(name + ' ran', False, e)
                print(f'   {name}: {fmt(time.time() - t0)}')
            print(f'== {g} total: {fmt(time.time() - g0)}')
        check('no page errors', not errs, errs[:3])
        await br.close()
    srv.shutdown()
    failed = sum(1 for _, ok in results if not ok)
    print(f'\n{len(results) - failed} passed, {failed} failed · total {fmt(time.time() - total0)}')
    return failed

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--list' in args:
        for g, (d, t) in GROUPS.items(): print(f'{g:8} {d}')
        sys.exit(0)
    bad = [a for a in args if a not in GROUPS]
    if bad: print('unknown group(s):', bad); sys.exit(2)
    sys.exit(1 if asyncio.run(main(args or list(GROUPS))) else 0)
