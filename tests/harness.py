"""Shared parts of the test suites: the runner, the checks on the file itself and the helpers most tests use.

Not run directly: use run_main_tests.py (Pixel_Art_App.html) or run_pixel_beta_tests.py (pixel_beta.html).
"""
import ast, asyncio, contextvars, functools, http.server, os, re, shutil, subprocess, sys, threading, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_FILE = APP = ''
GROUPS, SHARED_CODE, TESTS = {}, '', {}
results = []

def fmt(sec):
    """Seconds under 120 as '96.4s'; from 120 on as minutes too: '2m 05s (125.3s)'."""
    if sec < 120: return f'{sec:.2f}s'
    m, r = divmod(int(round(sec)), 60)
    return f'{m}m {r:02d}s ({sec:.1f}s)'

OUT = contextvars.ContextVar('out', default=None)

def say(line):
    """Prints, or keeps the line with its own test while tests run side by side."""
    out = OUT.get()
    if out is None: print(line, flush=True)
    else: out.append(line)

def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    say(('PASS  ' if ok else 'FAIL  ') + name + (('   -> ' + str(detail)) if (detail and not ok) else ''))

# ---------------------------------------------------------------- static
# getElementById targets that are looked up but intentionally missing
# (optional elements, guarded with `if (el)`). V1_47 docs list 9.
KNOWN_MISSING_IDS_MAX = 9
# Engine move: every place that builds a canvas or array the size of the whole
# picture fails on iPhone above 4096 px (the canvas can now be 11000). The budget only goes down.
FULL_SIZE_BUDGET = 21
FULL_SIZE_PATTERN = re.compile(r"(\.width\s*=\s*(gridW|gW|W|this\.gridW|w)\s*[;,]\s*[\w.]*\.?height\s*=\s*(gridH|gH|H|this\.gridH|h)\b)|(new (Uint8Array|Uint8ClampedArray|Uint32Array|Float32Array|Int32Array)\(\s*(N|W\s*\*\s*H|gridW\s*\*\s*gridH|W\*H|gW\s*\*\s*gH)\s*(\*\s*4)?\s*\))|createImageData\(\s*(gridW|W|gW)\s*,\s*(gridH|H|gH)\s*\)|getImageData\(0,\s*0,\s*(gridW|W|gW)\s*,\s*(gridH|H|gH)\)|\.toU32\(\)|\.toRGBA\(\)")

def static_checks():
    html = open(APP, encoding='utf-8').read()
    scripts = re.findall(r'<script(?![^>]*\b(?:src=|type="importmap"))[^>]*>([\s\S]*?)</script>', html)
    node = shutil.which('node')
    if node:
        for i, src in enumerate(scripts):
            with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
                f.write(src); path = f.name
            r = subprocess.run([node, '--check', path], capture_output=True, text=True)
            os.unlink(path)
            check(f'static: inline script {i+1} parses (node --check)', r.returncode == 0, r.stderr[:300])
    else:
        print('SKIP  static: node not installed, script parse check skipped')
    ids = re.findall(r'\sid="([^"]+)"', html)
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    check('static: no duplicate element ids', not dupes, dupes)
    looked_up = set(re.findall(r"getElementById\(\s*'([^']+)'\s*\)", html))
    created = set(re.findall(r"\.id\s*=\s*'([^']+)'", html))
    missing = sorted(looked_up - set(ids) - created)
    check(f'static: unresolved getElementById targets <= {KNOWN_MISSING_IDS_MAX}', len(missing) <= KNOWN_MISSING_IDS_MAX, missing)
    if 'function makeStage' in html:
        hits = [html.count('\n', 0, m.start()) + 1 for m in FULL_SIZE_PATTERN.finditer(html)]
        check(f'static: whole-picture canvases/arrays <= {FULL_SIZE_BUDGET} (lower the budget as they are removed; never raise it)', len(hits) <= FULL_SIZE_BUDGET, [len(hits), hits])
    check('static: declares <meta charset="utf-8"> (emoji/symbols break without it)', re.search(r'<meta charset="utf-8">', html[:400], re.I))
    m = re.search(r"const BUILD_VERSION = '([^']+)'", html)
    check('static: BUILD_VERSION present', bool(m), '')
    if m: print('      build ' + m.group(1))

# ---------------------------------------------------------------- browser helpers
# Move and read the view the same way on both builds: setCamera (V2_11_0) or the main app's older camera variables.
VIEW_INIT = """
window.tCam = () => typeof viewCam !== 'undefined';
window.tZoom = z => { if (tCam()) return setCamera({ zoom: z, x: gridW / 2, y: gridH / 2 }); zoomIndex = ZOOM_STEPS.indexOf(z); scale = z; resetCameraPanZoom(); layoutAll(); };
window.tRot = d => { if (tCam()) return setCamera({ rot: d }); cameraRotation = d; layoutAll(); };
window.tPan = (dx, dy) => { if (tCam()) { const { cx, cy } = camGeom(); return setCamera(camAnchored(viewCam, gridW / 2, gridH / 2, cx + dx, cy + dy), true); } viewport.scrollLeft -= dx; viewport.scrollTop -= dy; };
window.tView = () => { const r = container.getBoundingClientRect(); return { k: tCam() ? viewCam.zoom : scale * cameraScale, rot: tCam() ? viewCam.rot : cameraRotation, cx: r.left + r.width / 2, cy: r.top + r.height / 2 }; };
"""

CLASSIC_INIT = """try { ['', 'pixelBeta:'].forEach(p => { const k = p + 'pixelart.paintnetToolbar'; if (localStorage.getItem(k) == null) localStorage.setItem(k, JSON.stringify({ on: false })); }); } catch (_) {}""" + VIEW_INIT

async def new_canvas(pg):
    await pg.emulate_media(reduced_motion='reduce')
    await pg.goto(BASE_URL + APP_FILE)
    await pg.get_by_text('NEW CANVAS').click()
    await pg.get_by_role('button', name='Create Canvas', exact=True).click()
    await pg.wait_for_function("() => RS.open")
    await pg.locator('#rsConfirmBtn').click()
    await pg.wait_for_function("() => !RS.open && document.getElementById('resizeScreen').style.display === 'none' && layers.length === 1 && gridW === 32")
    await pg.emulate_media(reduced_motion='no-preference')
    await pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    await pg.wait_for_timeout(150)

async def grid_point(pg, gx, gy):
    r = await pg.evaluate("() => { const r = container.getBoundingClientRect(); return {l:r.left, t:r.top, w:r.width/gridW, h:r.height/gridH}; }")
    return r['l'] + (gx + .5) * r['w'], r['t'] + (gy + .5) * r['h']

async def tap(pg, gx, gy):
    x, y = await grid_point(pg, gx, gy)
    await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.up()
    await pg.wait_for_timeout(80)

async def px(pg, x, y):
    return await pg.evaluate(f"() => {{ const c = activeLayer().pixelData[{x}]; return c ? c[{y}] : null; }}")

DRAW = "([pts, col]) => { selectedColor = col; pts.forEach(([x,y]) => plot(x,y)); }"

THREE_VER = '0.187.0'
THREE_DIR = os.environ.get('THREE_DIR', os.path.join(ROOT, 'tests', 'node_modules', 'three'))

# Serves three.js from tests/node_modules/three when it's there (npm pack three@0.187.0), else the real CDN is used.
async def route_three(pg, offline=False):
    prefix = f'https://cdn.jsdelivr.net/npm/three@{THREE_VER}/'
    async def handle(route):
        if offline: return await route.abort()
        rel = route.request.url[len(prefix):].split('?')[0]
        path = os.path.join(THREE_DIR, rel)
        if os.path.isfile(path): await route.fulfill(path=path, content_type='text/javascript', headers={'Access-Control-Allow-Origin': '*'})
        else: await route.continue_()
    if offline or os.path.isdir(THREE_DIR): await pg.route(prefix + '**', handle)

# ---------------------------------------------------------------- runner
BASE_URL = ''
SELECTED_GROUPS = []
KINDS = ['no-render', 'render']
SELECTED_KINDS = list(KINDS)
JOBS = max(1, int(os.environ.get('JOBS') or min(6, 2 * (os.cpu_count() or 2))))
group_time, test_time, kind_time = {}, [], {}

# Anything here in a test, or in a helper it calls, means it looks at what was drawn.
RENDER_MARKS = re.compile(r"screenshot|getImageData|drawImage|toDataURL|readPixels|\bstage\b|stageKick|stageForceDom|requestAnimationFrame|getAnimations")
RENDER_GROUPS = {'stage'}
RENDER_TESTS = {'test_tb_handle_swipe', 'test_drawers_share_glass_and_motion', 'test_transform_intro_outro', 'test_gallery_canvas_flies_to_card'}

def render_tests():
    """Names of the tests that need the drawn picture. Worked out from the code, so a new test lands in the right half by itself."""
    src = open(TESTS['__file__'], encoding='utf-8').read()
    text = {}
    for n in ast.parse(src).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): text[n.name] = ast.get_source_segment(src, n)
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id not in ('GROUPS', 'SHARED_CODE'): text[n.targets[0].id] = ast.get_source_segment(src, n)
    names = {k: set(re.findall(r'\w+', v)) & set(text) - {k} for k, v in text.items()}
    def needs(k, seen):
        if k in seen: return False
        seen.add(k)
        return bool(RENDER_MARKS.search(text[k])) or any(needs(c, seen) for c in names[k])
    return {t for g, (_, ts) in GROUPS.items() for t in ts if t in text and (g in RENDER_GROUPS or t in RENDER_TESTS or needs(t, set()))}

def find_chrome():
    if os.environ.get('CHROME'): return os.environ['CHROME']
    for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              r'C:\Program Files\Google\Chrome\Application\chrome.exe'):
        if os.path.exists(p): return p
    return None  # fall back to Playwright's own Chromium

async def browser_checks():
    from playwright.async_api import async_playwright
    all_tests = {n: f for n, f in TESTS.items() if n.startswith('test_') and asyncio.iscoroutinefunction(f)}
    grouped = {t for _, (_, ts) in GROUPS.items() for t in ts}
    check('groups: every test belongs to a group', not (set(all_tests) - grouped), sorted(set(all_tests) - grouped))
    check('groups: every grouped test exists', not (grouped - set(all_tests)), sorted(grouped - set(all_tests)))
    tests = [(g, n, all_tests[n]) for g in SELECTED_GROUPS for n in GROUPS[g][1] if n in all_tests]
    only = os.environ.get('ONLY')  # e.g. ONLY=snap runs just the tests whose name contains it
    if only: tests = [(g, n, f) for g, n, f in tests if only in n]
    need = render_tests()
    parts = [(k, [t for t in tests if (t[1] in need) == (k == 'render')]) for k in SELECTED_KINDS]
    async with async_playwright() as p:
        exe = find_chrome()
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else await p.chromium.launch()
        alone = asyncio.Lock()

        async def run_one(grp, name, fn):
            lines = []; OUT.set(lines)
            ctx = await b.new_context(viewport={'width': 1000, 'height': 800})
            await ctx.add_init_script(CLASSIC_INIT)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            t0 = time.perf_counter()
            try:
                await route_three(pg)
                await new_canvas(pg)
                await fn(pg)
            except Exception as e:
                check(f'{name}: ran without crashing', False, repr(e)[:300])
            check(f'{name}: no page errors', not errors, errors[:3])
            took = time.perf_counter() - t0
            group_time[grp] = group_time.get(grp, 0) + took
            test_time.append((took, name))
            await ctx.close()
            print(f'-- {name} ({grp})\n' + '\n'.join(lines) + f'\n   {name} took {fmt(took)}', flush=True)

        for kind, todo in parts:
            if not todo: continue
            lanes = JOBS if kind == 'no-render' else 1
            print(f'== {kind}: {len(todo)} tests, {lanes} at a time')
            t0 = time.perf_counter()
            queue = list(todo)
            async def lane():
                while queue:
                    grp, name, fn = queue.pop(0)
                    if grp == 'clipboard':
                        async with alone: await asyncio.create_task(run_one(grp, name, fn))
                    else: await asyncio.create_task(run_one(grp, name, fn))
            await asyncio.gather(*(lane() for _ in range(lanes)))
            kind_time[kind] = (len(todo), time.perf_counter() - t0)
            print(f'== {kind} took {fmt(kind_time[kind][1])}')
        await b.close()

def run(app_file, tests):
    """Runs a suite. tests: the suite file's globals() (GROUPS, SHARED_CODE and the test functions)."""
    global APP_FILE, APP, GROUPS, SHARED_CODE, TESTS, BASE_URL, SELECTED_GROUPS, SELECTED_KINDS
    APP_FILE = os.environ.get('APP', app_file); APP = os.path.join(ROOT, APP_FILE)
    GROUPS, SHARED_CODE, TESTS = tests['GROUPS'], tests['SHARED_CODE'], tests
    SELECTED_GROUPS = list(GROUPS)
    me = 'python3 tests/' + os.path.basename(tests['__file__'])
    print(f'testing {APP_FILE}')
    args = sys.argv[1:]
    kinds = [k for k in KINDS if k in args]
    if kinds: SELECTED_KINDS = kinds; args = [a for a in args if a not in KINDS]
    if '--list' in args:
        print(f'Groups (run: {me} <group> [<group> ...])\n')
        need = render_tests()
        for g, (what, ts) in GROUPS.items(): print(f'  {g:14} {len(ts):2} tests ({sum(t in need for t in ts)} render)  {what}')
        print(f'\nHalves (add to any command): render {len(need)} tests, no-render {sum(len(ts) for _, ts in GROUPS.values()) - len(need)} tests')
        print('\nShared code -- run everything after editing: ' + SHARED_CODE)
        return
    unknown = [a for a in args if a not in GROUPS and a != 'all']
    if unknown:
        print('Unknown group(s): ' + ', '.join(unknown) + '. Use --list to see them.'); sys.exit(2)
    if args and 'all' not in args: SELECTED_GROUPS = [g for g in GROUPS if g in args]
    print('groups: ' + ', '.join(SELECTED_GROUPS))
    t_all = time.perf_counter()
    t0 = time.perf_counter()
    print('== static checks'); static_checks()
    print(f'== static checks took {fmt(time.perf_counter() - t0)}')
    # Serve over HTTP (IndexedDB is unreliable on file://).
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    handler = functools.partial(Quiet, directory=ROOT)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE_URL = f'http://127.0.0.1:{srv.server_address[1]}/'
    tests.update(BASE_URL=BASE_URL, APP_FILE=APP_FILE, APP=APP)
    t0 = time.perf_counter()
    print('== browser checks'); asyncio.run(browser_checks())
    print(f'== browser checks took {fmt(time.perf_counter() - t0)}')
    srv.shutdown()
    failed = [n for n, ok in results if not ok]
    print('\n== time per half: ' + ', '.join(f'{k} {fmt(t)} ({n} tests)' for k, (n, t) in kind_time.items()))
    print('== time per group (added up; side-by-side tests overlap): ' + ', '.join(f'{g} {fmt(group_time[g])}' for g in SELECTED_GROUPS if g in group_time))
    print('== slowest tests: ' + ', '.join(f'{n} {fmt(t)}' for t, n in sorted(test_time, reverse=True)[:3]))
    print(f'\n{len(results) - len(failed)} passed, {len(failed)} failed in {fmt(time.perf_counter() - t_all)}  ({" + ".join(SELECTED_KINDS)}; groups: {", ".join(SELECTED_GROUPS)})')
    sys.exit(1 if failed else 0)
