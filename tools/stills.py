"""Takes the still pictures: one day and one night for each season, wide and tall, plus share.jpg and touch.png.
They stand in when a device cannot show the moving window. Needs Python Playwright and Pillow:  python3 tools/stills.py [season...]"""
import sys, base64, io, pathlib, threading, functools, http.server
from PIL import Image
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).parent.parent; Q = type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}); srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(root))); threading.Thread(target=srv.serve_forever, daemon=True).start()
WHEN = {'spring': (.5, 10.5, 20.6, 'clear'), 'summer': (1.45, 11, 21.9, 'clear'), 'autumn': (2.5, 14, 18.6, 'rain'), 'winter': (3.55, 11.5, 17.8, 'snow')}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if pathlib.Path('/usr/bin/google-chrome').exists() else None, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for s in sys.argv[1:] or WHEN:
        y, d, n, w = WHEN[s]
        for shape, W, H in (('wide', 1440, 860), ('tall', 640, 1280)):
            for k, h in (('day', d), ('night', n)):
                g = b.new_page(viewport={'width': W, 'height': H}); g.goto(f'http://127.0.0.1:{srv.server_port}/index.html?hold&quiet&y={y}&h={h}&w={w}'); g.wait_for_function('window.oneWindowReady', timeout=90000)
                g.evaluate("oneWindow.lettering(' ',' ',[-.5,2.7,1,.2],false)"); g.wait_for_timeout(400); u = g.evaluate("()=>{const o=oneWindow; for(let i=0;i<26;i++) o.tick(.1); o.tick(.001); return o.c.toDataURL('image/png')}"); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); im.save(root / f'img/{s}-{k}-{shape}.webp', quality=80, method=6); print(s, k, shape, im.size, flush=True)
                if s == 'winter' and k == 'night' and shape == 'wide': c = im.crop((60, 40, 1380, 733)).resize((1200, 630), Image.LANCZOS); c.save(root / 'share.jpg', quality=86); im.crop((560, 60, 1000, 500)).resize((180, 180), Image.LANCZOS).save(root / 'touch.png')
                g.close()
