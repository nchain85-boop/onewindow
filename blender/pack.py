"""Turn renders and bakes into the small files the page loads: python pack.py VIEWS BAKES SITE [season...]"""
import sys, json, shutil, os, numpy as np, OpenEXR
from PIL import Image
V, K, S = sys.argv[1:4]; seasons = sys.argv[4:] or ['spring', 'summer', 'autumn', 'winter']
def exr(p):
    c = OpenEXR.File(p).channels(); return c['RGBA'].pixels.astype('f4') if 'RGBA' in c else np.stack([c[k].pixels for k in 'RGBA'], -1).astype('f4')
def put(a, p, q=86, size=None): im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')); im = im.resize((size, size), Image.LANCZOS) if size else im; im.save(p, quality=q, method=6, exact=True, alpha_quality=92)
for s in seasons:
    if os.path.exists(f'{V}/{s}-near-pm.exr'):
        k = {}; L = {}
        for l in ('far', 'near'):
            sky = exr(f'{V}/{s}-{l}-sky.exr'); a = sky[..., 3:]; un = lambda q: np.where(a > .02, q[..., :3] / np.maximum(a, .02), 0) if l == 'near' else q[..., :3]
            for st, im in (('sky', sky), ('am', exr(f'{V}/{s}-{l}-am.exr')), ('pm', exr(f'{V}/{s}-{l}-pm.exr'))):
                c = un(im); m = max(.05, float(np.percentile(c, 99.7))); k[f'{l}-{st}'] = round(m, 4); e = np.sqrt(np.clip(c / m, 0, 1))
                if l == 'near' and st == 'sky': e = np.concatenate([e, a], -1)
                put(e, f'{S}/view/{s}-{l}-{st}.webp', 84)
            if l == 'far': cov = a[..., 0]
        lit = exr(f'{V}/{s}-far-lit.exr')[..., :3].max(-1); m = float(np.percentile(lit, 99.9)); k['lit'] = round(m, 4)
        z = exr(f'{V}/{s}-far-z.exr')[..., 0]; fog = 1 - np.exp(-np.clip(z, 0, 600) / 60.); fog = np.where(cov < .5, 1, fog)
        put(np.stack([np.sqrt(np.clip(lit / m, 0, 1)), fog, cov], -1), f'{S}/view/{s}-aux.webp', 88); json.dump(k, open(f'{S}/view/{s}.json', 'w'), separators=(',', ':'))
    if os.path.exists(f'{K}/{s}.bin.gz') and f'{K}' != '':
        for g, small in (('set', 512), ('goods', 256)):
            for st in ('sky', 'am', 'pm', 'lamp', 'candle', 'fire'):
                im = Image.open(f'{K}/{s}-{g}-{st}.png'); im.save(f'{S}/light/{s}-{g}-{st}.webp', quality=84 if g == 'set' else 88, method=6); 
        for r in ('rest1', 'rest2'): Image.open(f'{K}/{s}-{r}.png').save(f'{S}/light/{s}-{r}.webp', quality=82, method=6)
        shutil.copy(f'{K}/{s}.bin.gz', f'{S}/data/{s}.bin.gz'); shutil.copy(f'{K}/{s}.json', f'{S}/data/{s}.json')
d = np.load(str(__import__('pathlib').Path(__file__).parent / 'sim/curtain.npz')); a = d['loop']; r = d['rest']; import gzip; k = float(np.abs(a - r).max()); gzip.open(f'{S}/data/breeze.bin.gz', 'wb', 9).write(np.concatenate([r, np.zeros((len(r), 1))], -1).astype('f4').tobytes() + (np.concatenate([a - r, np.zeros((*a.shape[:2], 1))], -1) / k * 32767).round().astype('i2').tobytes()); json.dump(dict(k=round(k, 5), frames=len(a), nu=int(d['nu']) + 1, nv=int(d['nv']) + 1), open(f'{S}/data/breeze.json', 'w'))
