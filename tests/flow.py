"""Uses the real page the way a visitor would. Needs Python Playwright and Chrome.
  python3 tests/flow.py            everything, a few parts at a time
  python3 tests/flow.py layout-0   one part only"""
import sys, pathlib, threading, functools, http.server, subprocess, time
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).parent.parent; CH = '/usr/bin/google-chrome'; SIZES = [(412, 840), (360, 640), (844, 390), (768, 1024), (1280, 720), (1920, 1080)]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
AUDIT = """(where) => { const bad = [], seen = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width && r.height && s.visibility !== 'hidden' && +s.opacity > .05 && !e.closest('[hidden]') && !e.closest('.sr') && !e.closest('#spots'); }, name = (e) => (e.id ? '#' + e.id : e.tagName) + ' ' + (e.textContent || '').trim().slice(0, 24);
  if (document.documentElement.scrollWidth > innerWidth + 1) bad.push('page wider than the screen');
  const lum = (c) => { const v = c.match(/[\\d.]+/g).slice(0, 3).map((x) => { x /= c.startsWith('color(') ? 1 : 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  for (const e of document.querySelectorAll('button, a, input, p, h1, h2, h3, small, label, legend, td, th, span, output')) { if (!seen(e)) continue; const r = e.getBoundingClientRect(), leaf = e.closest('#leaf'), top = e.closest('#top');
    if (r.left < -1 || r.right > innerWidth + 1) bad.push('off the side: ' + name(e)); if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).display !== 'inline' && e.tagName !== 'INPUT') bad.push('cut off: ' + name(e));
    if ((e.tagName === 'BUTTON' || e.tagName === 'A') && !e.closest('.prose') && (r.height < 32 || r.width < 24)) bad.push(`small to touch ${r.width | 0}x${r.height | 0}: ` + name(e));
    if (!top && [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) { let b = e, bg; while (b && (bg = getComputedStyle(b).backgroundColor, bg === 'rgba(0, 0, 0, 0)')) b = b.parentElement; if (b && b.id !== 'scene' && b !== document.body && !e.closest('#scene')) { const x = lum(getComputedStyle(e).color), y = lum(bg), k = (Math.max(x, y) + .05) / (Math.min(x, y) + .05); if (k < 4.45) bad.push(`faint ${k.toFixed(1)}: ` + name(e)); } } }
  const box = (q) => [...document.querySelectorAll(q)].filter(seen).map((e) => [e, e.getBoundingClientRect()]); for (const q of ['#top button', '.acts button, .note a']) { const l = box(q); l.forEach(([a, r], i) => l.slice(i + 1).forEach(([b, s]) => { if (r.left < s.right - 1 && s.left < r.right - 1 && r.top < s.bottom - 1 && s.top < r.bottom - 1) bad.push('on top of each other: ' + name(a) + ' / ' + name(b)); })); }
  return bad.map((b) => where + ': ' + b); }"""
class Run:
    def __init__(s, p):
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT))); threading.Thread(target=srv.serve_forever, daemon=True).start(); s.base = f'http://127.0.0.1:{srv.server_port}/'
        s.b = p.chromium.launch(executable_path=CH if pathlib.Path(CH).exists() else None, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); s.bad = []; s.n = 0
    def open(s, q, w=412, h=840, page='index.html'):
        c = s.b.new_context(viewport={'width': w, 'height': h}, has_touch=w < 900, accept_downloads=True); g = c.new_page(); g.on('pageerror', lambda e: s.bad.append(f'error: {e}')); g.on('console', lambda m: s.bad.append(f'console: {m.text[:200]}') if m.type == 'error' else None); g.goto(s.base + page + '?' + q)
        if page == 'index.html': g.wait_for_function('window.oneWindowReady', timeout=110000)
        return g
    def ok(s, t, what):
        s.n += 1
        if not t: s.bad.append(what)
    def audit(s, g, where): r = g.evaluate(AUDIT, where); s.n += 1; s.bad += r
def layout(r, i):
    w, h = SIZES[i]; g = r.open('hold&quiet&y=2.5&h=20&w=rain', w, h)
    for zh in (0, 1):
        if zh: g.click('#lang')
        L = f"{w}x{h} {'zh' if zh else 'en'}"; r.audit(g, L)
        for what, open_ in (('book', '#brand'), ('stay', '#stay'), ('postcard', '#card'), ('basket', '#basket')):
            g.evaluate('q => document.querySelector(q).click()', open_); g.wait_for_timeout(700 if what != 'postcard' else 5000); r.audit(g, f'{L} {what}'); g.click('#leaf .shut'); g.wait_for_timeout(80)
        for k in ('candle', 'tea', 'cup', 'blanket'):
            g.evaluate('k => document.querySelector(`[data-spot=${k}]`).click()', k); g.wait_for_timeout(500); r.audit(g, f'{L} {k}'); g.click('#leaf [data-add]'); r.audit(g, f'{L} {k} added'); g.click('#leaf .shut')
        g.click('#basket'); g.wait_for_timeout(500); r.audit(g, f'{L} full basket'); g.click('#leaf .shut')
def shoppage(r, _):
    for w, h in SIZES:
        for lang in ('en', 'zh'): g = r.open(f'lang={lang}', w, h, 'shop.html'); g.wait_for_timeout(500); r.audit(g, f'shop {w}x{h} {lang}'); g.context.close()
    g = r.open('lang=en', 1280, 800, 'shop.html'); g.uncheck('[data-id=autumn-candle] [data-show]'); g.fill('[data-id=autumn-tea] [data-stock]', '0'); g.dispatch_event('[data-id=autumn-tea] [data-stock]', 'change'); r.ok('Sold out' in g.inner_text('[data-id=autumn-tea]'), 'shop: sold out is not shown')
    c = g.context; v = c.new_page(); v.goto(r.base + 'index.html?hold&quiet&small&y=2.5&h=14'); v.wait_for_function('window.oneWindowReady', timeout=110000); r.ok(v.locator('[data-spot=candle]').count() == 0, 'plan: the hidden candle can still be tapped'); r.ok(v.evaluate('() => { let k = 0; oneWindow.tick(.05); oneWindow.room.each("candle", (o) => { if (o.visible) k++; }); return k; }') == 0, 'plan: the hidden candle is still drawn'); v.evaluate("document.querySelector('[data-spot=tea]').click()"); r.ok(v.is_disabled('#leaf [data-add]') and 'Sold out' in v.inner_text('#leaf'), 'plan: sold out tea can be bought')
    g.bring_to_front(); g.on('dialog', lambda d: d.accept()); g.click('#reset'); r.ok(g.is_checked('[data-id=autumn-candle] [data-show]'), 'shop: start again did not')
def touch(r, part):
    g = r.open('hold&quiet&y=2.5&h=14&w=rain&small', 340, 520); T = lambda n, d=.1: g.evaluate('([n, d]) => { for (let i = 0; i < n; i++) oneWindow.tick(d); }', [n, d]); S = lambda e: g.evaluate(e)
    if part == 0:
        r.ok(S('oneWindow.glass.drops.length') > 100, 'rain: no drops'); n0 = S('oneWindow.glass.runs.length'); T(12); r.ok(n0 > 0 or S('oneWindow.glass.runs.length') > 0, 'rain: nothing runs')
        b = g.locator('#win').bounding_box(); X, Y = S('(() => { const p = oneWindow.project(-.35, 1.5, -.1); return p; })()'); g.mouse.move(X, Y); g.mouse.down(); g.mouse.move(X + 40, Y + 60, steps=8); T(2, .02); g.mouse.up(); T(3); r.ok(S('(() => { const G = oneWindow.glass, r = oneWindow.r, b = new Uint8Array(4), W = G.mist.width, H = G.mist.height; let lo = 255; for (let i = 0; i < W; i += 3) { r.readRenderTargetPixels(G.mist, i, H * .5 | 0, 1, 1, b); lo = Math.min(lo, b[0]); } return lo; })()') < 120, 'glass: a finger leaves no mark')
        g.focus('#year'); g.keyboard.press('ArrowRight'); r.ok('autumn' in g.get_attribute('#year', 'aria-valuetext'), 'year: arrow key')
        g.focus('#hour'); [g.keyboard.press('ArrowRight') for _ in range(16)]; T(25); r.ok(S('oneWindow.on.lamp') > .9 and S('oneWindow.on.candle') > .9 and S('oneWindow.on.fire') > .9, 'evening: lamp, candle and fire did not come on'); g.evaluate("document.querySelector('[data-spot=lamp]').click()"); T(25); r.ok(S('oneWindow.on.lamp') < .1, 'lamp: did not go off')
        g.evaluate("document.querySelector('[data-spot=candle]').click()"); g.click('[data-do=light]'); T(20); r.ok(S('oneWindow.on.candle') < .1, 'candle: did not blow out'); g.click('[data-do=light]'); T(20); r.ok(S('oneWindow.on.candle') > .9, 'candle: did not light'); g.click('#leaf .shut')
    else:
        f0 = S('oneWindow.s.fill'); g.evaluate("document.querySelector('[data-spot=pot]').click()"); T(56); r.ok(S('oneWindow.s.fill') > f0 + .2 and S('oneWindow.pourT') < 0, 'tea: the cup did not fill'); g.click('#window'); T(40); r.ok(S('oneWindow.s.open') > .95, 'window: did not open'); g.click('#window'); T(40); r.ok(S('oneWindow.s.open') < .05, 'window: did not close')
        for k, name in ((18, 'winter'),): S('(async () => { document.querySelector("#year").focus(); })()'); [g.keyboard.press('ArrowRight') for _ in range(9)]; g.wait_for_function('oneWindow.season === "winter"', timeout=60000); T(5); r.ok(g.locator('[data-spot=cat]').count() == 1, 'winter: no cat'); S('oneWindow.s.openTo = 1'); T(40); r.ok(S('(() => { const m = (n) => oneWindow.room.nodes[n].children[0].matrix.elements.join(); return m("driftL") === m("leafL") && m("driftR") === m("leafR") && oneWindow.shed > .99; })()'), 'winter: snow stays behind when the window opens'); S('oneWindow.s.openTo = 0'); T(40); r.ok(S('oneWindow.rooms.size') <= 2, 'phone: too many seasons kept')
        ids = ('winter-candle', 'winter-tea'); [(g.evaluate('k => document.querySelector(`[data-spot=${k}]`).click()', i.split('-')[1]), g.click('#leaf [data-add]'), g.click('#leaf .shut')) for i in ids]; r.ok(g.inner_text('#basket').endswith('2'), 'basket: count'); g.click('#basket'); r.ok('£40' in g.inner_text('#leaf'), 'basket: total'); g.click('[data-less=winter-tea]'); r.ok('£26' in g.inner_text('#leaf'), 'basket: take one out'); g.click('[data-do=order]'); r.ok(not g.inner_text('#basket').endswith('1'), 'basket: not emptied'); g.click('#leaf .shut')
def stay(r, _):
    g = r.open('hold&quiet&y=3.5&h=20&w=snow&small'); g.clock.install(); g.click('#stay'); g.check('[value="10"]'); g.click('[data-do=stay]'); g.wait_for_timeout(300); g.evaluate('oneWindow.tick(.1)'); r.ok('10 minutes left' in g.get_attribute('#scene', 'data-story'), 'stay: no countdown'); r.ok(g.evaluate("document.querySelector('#scene').clientHeight >= innerHeight - 1"), 'stay: not full height'); g.clock.fast_forward(5 * 60000 + 2000); g.evaluate('oneWindow.tick(.1)'); r.ok('5 minutes left' in g.get_attribute('#scene', 'data-story'), 'stay: clock wrong: ' + g.get_attribute('#scene', 'data-story')); r.ok(.45 < g.evaluate('oneWindow.s.burn') < .56, 'stay: candle does not burn down'); g.clock.fast_forward(5 * 60000 + 2000); g.wait_for_timeout(300); r.ok('That is your time' in g.inner_text('#leaf'), 'stay: no ending'); r.ok(not g.evaluate("document.body.classList.contains('staying')"), 'stay: did not leave'); g.click('#leaf .shut')
    g.click('#stay'); g.check('[value="0"]'); g.click('[data-do=stay]'); g.keyboard.press('Escape'); g.wait_for_timeout(200); r.ok(not g.evaluate("document.body.classList.contains('staying')"), 'stay: Escape does not leave')
def card(r, _):
    from PIL import Image
    g = r.open('hold&quiet&y=0.6&h=18.8&lang=zh&small'); g.click('#card'); g.wait_for_function("document.querySelector('#proof').src.length > 5000", timeout=60000); g.fill('#note', '想你了'); g.wait_for_timeout(900)
    with g.expect_download() as d: g.click('[data-do=save]')
    p = d.value.path(); im = Image.open(p).convert('RGB'); r.ok(im.size == (1620, 1200), 'postcard: size'); r.ok(len(im.resize((40, 30)).getcolors(9999)) > 300, 'postcard: looks empty'); r.ok(d.value.suggested_filename.endswith('spring.png'), 'postcard: name')
def lost(r, _):
    g = r.open('hold&quiet&small&y=1.4&h=21.5'); g.evaluate('() => { oneWindow.wake(); oneWindow.tick(.05); }'); r.ok(g.evaluate('oneWindow.r.getContext().getError()') == 0, 'coming back: graphics error')
    g.evaluate("() => { window.X = oneWindow.r.getContext().getExtension('WEBGL_lose_context'); X.loseContext(); }"); g.wait_for_timeout(400); r.ok(g.evaluate('oneWindow.lost === true'), 'lost picture: not noticed'); g.evaluate('window.oneWindowReady = false; X.restoreContext()'); g.wait_for_url('**y=1.4*', timeout=20000); g.wait_for_function('window.oneWindowReady && oneWindow.season === "summer"', timeout=60000); r.ok('h=21.5' in g.url, 'lost picture: hour not kept')
def flat(r, _):
    for w, h in SIZES:
        g = r.open('still&y=1.4&h=12', w, h)
        for zh in (0, 1):
            if zh: g.click('#lang')
            g.wait_for_timeout(300); r.audit(g, f'still {w}x{h} {zh}'); r.ok(g.evaluate("(() => { const i = document.querySelector('#still'); return i.complete && i.naturalWidth > 300; })()"), f'still {w}x{h}: no picture')
        g.fill('#ph', '23') if False else g.evaluate("() => { const e = document.querySelector('#ph'); e.value = 23; e.dispatchEvent(new Event('input')); }"); g.wait_for_timeout(200); r.ok('night' in g.get_attribute('#still', 'src'), 'still: night picture'); g.locator('#plain [data-show]').first.click(); g.wait_for_timeout(500); r.audit(g, f'still {w}x{h} leaf'); g.click('#leaf [data-add]'); g.context.close()
PARTS = {**{f'layout-{i}': (layout, i) for i in range(len(SIZES))}, 'shop': (shoppage, 0), 'touch-0': (touch, 0), 'touch-1': (touch, 1), 'stay': (stay, 0), 'card': (card, 0), 'lost': (lost, 0), 'flat': (flat, 0)}
if __name__ == '__main__':
    if len(sys.argv) == 2:
        f, a = PARTS[sys.argv[1]]
        with sync_playwright() as p:
            r = Run(p)
            try: f(r, a)
            except Exception as e: r.bad.append('stopped: ' + str(e)[:500])
            r.b.close()
        print(f'{sys.argv[1]}: {r.n} checks, {len(r.bad)} problems'); print('\n'.join('  ' + b for b in dict.fromkeys(r.bad))) if r.bad else None; sys.exit(bool(r.bad))
    todo = sys.argv[1:] or list(PARTS); on = []; code = 0
    while todo or on:
        while todo and len(on) < 3: on.append(subprocess.Popen([sys.executable, __file__, todo.pop(0)]))
        time.sleep(.2); [(on.remove(q), globals().__setitem__('code', code | q.returncode)) for q in on[:] if q.poll() is not None]
    sys.exit(code)
