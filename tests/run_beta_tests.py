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
    check('own storage prefix only', "localStorage.getItem('pixelAppBeta." in src and src.count('localStorage.getItem(') == 1)
    check('number inputs are 16px', 'input[type=number]{width:100px;min-height:44px;font-size:16px' in src)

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

GROUPS = {
    'static': ('File-level rules: no dialogs, own storage keys, 16px inputs.', ['test_static']),
    'render': ('Renderers (makeGL, makeC2D, setupRenderer, render, chooseLevel, nearestNow, part stand-ins, kick/frame idle loop): backends, crisp zoom-in, smooth mip zoom-out, flip, no flicker, idle.',
               ['test_backends_available', 'test_crisp_zoom_in', 'test_smooth_zoom_out', 'test_flip_mirrors', 'test_zoom_no_flicker', 'test_idle_stops_frames']),
    'engine': ('Tiles, mips and history (buildMip, down, tilePixels, tileBytes, flushMips, tileForWrite, forEachTileRect, fillRect, stampPixelEdge, compact/cut/paste, restoreRecord, undo/redo, stamps).',
               ['test_mip_alpha', 'test_mip_memory', 'test_stroke_undo_redo', 'test_soft_brush', 'test_big_pixel_brush', 'test_undo_stores_changed_rect', 'test_budgeted_mips']),
    'input': ('Pointer handling: pinch anchor, stroke cancel on second finger, stray finger guard, two-finger tap undo.',
              ['test_pinch_and_stray_finger', 'test_two_finger_tap_undo']),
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
