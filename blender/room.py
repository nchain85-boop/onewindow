"""The window seat, and everything that changes on it through the year."""
import sys, json, numpy as np
from kit import *
import cat as catmod
import pathlib; SIM = str(pathlib.Path(__file__).parent / 'sim')
LOOK = {
 'spring': dict(bead='#c4476a', wall='#8f9a66', trim='#eceee2', seat='#8d9a78', curtain='#f1e3e2', p1='#d17f93', p2='#f3efe4', pat1=0, pat2=2, blanket='#e7b3bb', wood='#c49a68', rod='#b08d4e'),
 'summer': dict(bead='#e0482f', wall='#6896b2', trim='#f3f3ee', seat='#dcd3bb', curtain='#fbfaf5', p1='#f0bd36', p2='#f3f1ea', pat1=0, pat2=1, blanket='#f0eadb', wood='#cda877', rod='#b9b3a4'),
 'autumn': dict(bead='#a32f22', wall='#b87d38', trim='#2f4238', seat='#6b4a35', curtain='#c9a56a', p1='#8e2f2a', p2='#36525a', pat1=0, pat2=2, blanket='#7e2f26', wood='#a5723f', rod='#8a6a35'),
 'winter': dict(bead='#c02a2a', wall='#67394f', trim='#e6dfd9', seat='#8f99a6', curtain='#93313a', p1='#cfc3b2', p2='#8fa6bd', pat1=3, pat2=0, blanket='#a02a2d', wood='#b98a58', rod='#b08d4e')}
WX, WY0, WY1 = .8, .78, 2.4; SILL = .80; SEAT = .555
A = {}   # places the page needs to know about
def place(k, *p): A[k] = [round(float(q), 4) for q in p]

def wall_arch(c):
    R = (1.3 ** 2 + .32 ** 2) / .64; cy = 2.62 - R; a0 = np.arcsin(1.3 / R); pts, nor, out = [], [], []
    for y in np.linspace(0, 2.3, 12)[:-1]: pts.append((1.3, y)); nor.append((1, 0)); out.append((3.2, y))
    for a in np.linspace(a0, -a0, 41): pts.append((R * np.sin(a), cy + R * np.cos(a))); nor.append((np.sin(a), np.cos(a))); out.append((R * np.sin(a) / 1.3 * 3.2, 3.3))
    for y in np.linspace(2.3, 0, 12)[1:]: pts.append((-1.3, y)); nor.append((-1, 0)); out.append((-3.2, y))
    pts, nor, out = map(np.array, (pts, nor, out)); r = .016; prof = [(None, .62)] + [(r - r * np.sin(t), .62 - r + r * np.cos(t)) for t in np.linspace(0, np.pi / 2, 5)] + [(0, .31), (0, 0)]
    v, f = [], []; k = len(prof)
    for i in range(len(pts)):
        for o, z in prof: q = out[i] if o is None else pts[i] + nor[i] * o; v.append((q[0], q[1], z))
    for i in range(len(pts) - 1):
        for j in range(k - 1): a, b = i * k + j, (i + 1) * k + j; f.append((a, a + 1, b + 1, b))
    return M(v, f, None, c, 'plaster', smooth=40).map(1.2)
def quad(p, c='#ffffff', m='plaster', k=1.2, nu=1, nv=1):
    a, b, cc, d = map(np.array, p); return sheet(lambda u, v: (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + cc * u) * v, nu, nv, c, m).map(k)

def branch(base, tip_dir, length, r, R, depth, out, tips, zlim, bend=.35):
    """A twig that forks. Kept in a thin slab so it never meets the glass or the curtain."""
    n = 9; p = np.array(base, float); d = np.array(tip_dir, float); d /= np.linalg.norm(d); P = [p.copy()]
    for i in range(n):
        d = d + R.normal(0, bend / n * 2, 3) * [1, .6, .5]; mid = (zlim[0] + zlim[1]) / 2; d[2] += (mid - p[2]) * 2.5 * .3; d /= np.linalg.norm(d); p = p + d * length / n; p[2] = np.clip(p[2], *zlim); P.append(p.copy())
    P = np.array(P); out.append(tube(curve(P, 14), np.linspace(r, r * .45, 14), 6, c='#5b4636', m='bark', uvk=.08))
    for i in range(3, n + 1): tips.append((P[i], P[i] - P[i - 1], depth))
    if depth:
        for s in range(3 if depth > 1 else 2):
            i = int(R.integers(3, n)); side = (-1) ** s; e = P[i] - P[i - 1]; e /= np.linalg.norm(e); q = np.array([e[1] * side, -e[0] * side, R.normal(0, .2)]); branch(P[i], e * .75 + q * .65, length * R.uniform(.45, .62), r * .55, R, depth - 1, out, tips, zlim, bend)

def petal(L, W, cup, c, m='petal', nu=4, nv=3, notch=0):
    def f(u, v): a = v * 2 - 1; w = W * np.sin(np.pi * min(1, u * .86 + .1)) ** .8; return (a * w / 2, cup * (u * u * L * .9 + a * a * W * .25), u * L * (1 - notch * (1 - abs(a)) * u))
    return sheet(f, nu, nv, c, m)
def aim(q, d, spin=0):
    """Turn something built facing up so that it faces d."""
    d = np.array(d, float); d /= np.linalg.norm(d); q.rot(y=spin); q.rot(x=np.arccos(np.clip(d[1], -1, 1))); q.rot(y=np.arctan2(d[0], d[2])); return q
def flower(n, L, W, cup, c, eye, er, m='petal', notch=0, tint=None):
    ps = [petal(L, W, cup, c, m, notch=notch).rot(y=i / n * 6.283) for i in range(n)]
    if tint:
        for p in ps: t = np.clip(1 - np.hypot(p.v[:, 0], p.v[:, 2]) / (L * .6), 0, 1)[:, None]; p.c = p.c * (1 - t) + srgb(tint) * t
    e = lathe([(0, .0), (er, 0), (er * .8, er * .5), (0, er * .7)], 8, eye, m); return join([*ps, e])
def leaf(L, W, c, lob=0, fold=.25):
    def f(u, v): a = v * 2 - 1; w = W * np.sin(np.pi * u ** .8) ** .8 * (1 + lob * np.sin(u * 26)); return (a * w / 2, abs(a) * w * fold - u * u * L * .22, u * L)
    q = sheet(f, 8 if lob else 5, 2, c, 'leaf'); q.c = q.c * (1 + .3 * rng.normal(0, .4)); return q

def vase(s, R):
    """What is growing changes most of all."""
    o = []; x, z = -.47, .055
    prof = {'spring': [(0, 0), (.03, 0), (.045, .02), (.052, .06), (.04, .1), (.02, .135), (.018, .16), (.024, .175), (.02, .175), (.014, .158), (.014, .13), (0, .1)],
            'summer': [(0, 0), (.036, 0), (.04, .01), (.042, .09), (.036, .135), (.041, .15), (.037, .15), (.032, .13), (.036, .02), (0, .015)],
            'autumn': [(0, 0), (.032, 0), (.05, .03), (.05, .09), (.03, .13), (.03, .15), (.026, .15), (.024, .13), (0, .08)],
            'winter': [(0, 0), (.028, 0), (.034, .02), (.03, .1), (.022, .17), (.026, .2), (.022, .2), (.017, .17), (0, .12)]}[s]
    vc = {'spring': '#e9ece6', 'summer': '#cfe3e0', 'autumn': '#3c3a38', 'winter': '#7e9a86'}[s]; top = max(p[1] for p in prof)
    o.append(lathe(curve([(p[0], p[1], 0) for p in prof], 40)[:, :2].clip([0, -9]), 40, vc, 'glass' if s == 'summer' else 'ceramic').move(x, SILL, z)); zl = (-.055, .135); T = []; b = (x, SILL + top - .05, z)
    if s == 'summer':
        for i in range(11):
            a = R.uniform(-.55, .7); h = R.uniform(.2, .44); tip = np.array([x + a * h * .8, SILL + top + h, np.clip(z + R.uniform(-.05, .05), -.03, .1)]); P = curve([(x + R.uniform(-.012, .012), SILL + .03, z), (x + a * .02, SILL + top, z), (x + a * h * .5, SILL + top + h * .6, (z + tip[2]) / 2), tip], 14); o.append(tube(P, .0016, 5, '#6d8a4a', 'leaf'))
            d = P[-1] - P[-3] + np.array([0, .0, .022]); cc = ['#fbf7f0', '#f3a7b8', '#fbf7f0', '#e2607e'][i % 4]; q = aim(flower(8, .03, .02, .12, cc, '#e8b021', .0075, notch=.12), d, R.uniform(0, 6)).move(*P[-1]); q.v[:, 2] = np.clip(q.v[:, 2], -.07, .15); o.append(q)
            for t in (5, 8): o += [aim(leaf(.06, .006, '#7d9a55'), (k * .8, .7, .2)).move(*P[t]) for k in (-1, 1)]
    else:
        for d, L in {'spring': [((-.15, 1, 0), .62), ((.55, 1, 0), .5)], 'autumn': [((.15, 1, 0), .5), ((-.3, 1, 0), .42), ((.75, 1, 0), .38)], 'winter': [((.2, 1, 0), .6), ((-.28, 1, 0), .5), ((.7, 1, 0), .4)]}[s]: branch(b, d, L, .0052, R, 2, o, T, zl)
        lim = lambda q: (q.v.__setitem__((slice(None), 2), np.clip(q.v[:, 2], -.075, .148)), q)[1]
        for p, d, k in T:
            if s == 'spring' and R.random() < (.62 if k < 2 else .25):
                for _ in range(R.integers(1, 3)): n = R.normal(0, 1, 3) * [1, .7, .8] + [0, .35, .5]; q = flower(5, .0145, .0145, .28, '#fbe4e8', '#c8596f', .0028, notch=.16, tint='#ef9db2'); o.append(lim(aim(q, n, R.uniform(0, 6)).move(*(p + R.normal(0, .006, 3)))))
                if R.random() < .3: o.append(lim(aim(leaf(.026, .011, '#9bb05a'), R.normal(0, 1, 3) + [0, .6, 0]).move(*p)))
            if s == 'autumn' and R.random() < .75: c = ['#b8511f', '#d08a26', '#9c3420', '#c9a03a', '#7e3f22'][R.integers(5)]; o.append(lim(aim(leaf(.062, .034, c, .12), R.normal(0, 1, 3) * [1, .6, .6] + [0, -.2, .35], 0).move(*p)))
            if s == 'winter' and R.random() < .42: o.append(lim(lathe([(0, -.0062), (.0045, -.0045), (.0062, 0), (.0045, .0045), (0, .0062)], 10, '#c4201f', 'berry').move(*(p + R.normal(0, .005, 3)))))
    return o

def pillow(size, c, x, y, z, tilt, turn, thick=.8, m='cotton'):
    d = np.load(f'{SIM}/pillow.npz'); q = M(d['v'] / .41 * size, d['f'], d['uv'] / .41 * size, c, m, smooth=180); q.v[:, 2] *= thick; q.rot(x=-tilt); q.rot(y=turn); q.v[:, 1] -= q.v[:, 1].min(); q.v[:, 1] = np.maximum(q.v[:, 1], .012 + (q.v[:, 1] - .012) * .7); return q.move(x, y - .012 * .7 + .004, z)
def blob(k, pts, c, m, n=28):
    return lathe(curve([(a, b, 0) for a, b in pts], 30)[:, :2].clip([0, -9]), n, c, m).scale(k)

def cup(s):
    x, z, y = .565, .40, SEAT + .017; o = []
    if s == 'spring':
        o += [lathe([(0, 0), (.03, 0), (.052, .006), (.064, .014), (.062, .017), (.05, .01), (0, .008)], 48, '#e8eee6', 'ceramic').move(x, y, z), lathe(curve([(0, .012, 0), (.02, .012, 0), (.026, .016, 0), (.04, .04, 0), (.045, .072, 0), (.0425, .0725, 0), (.037, .042, 0), (.024, .021, 0), (0, .019, 0)], 40)[:, :2].clip([0, -9]), 56, '#f4f1ea', 'ceramic').move(x, y, z)]; L = (.025, .022, .0415, .066)
    if s == 'summer':
        o += [lathe([(0, 0), (.027, 0), (.029, .004), (.0345, .135), (.0325, .135), (.027, .01), (0, .009)], 56, '#e6f2f0', 'glass').move(x, y, z)]; L = (.0268, .0105, .0318, .118)
        R = np.random.default_rng(5)
        for i, (a, h) in enumerate([(0, .098), (2.1, .092), (4.2, .1), (1.1, .072)]): o.append(box(.019, .019, .019, .003, c='#f2fbfb', m='ice').rot(R.uniform(0, 3), R.uniform(0, 3), 0).move(x + np.cos(a) * .0145, y + h, z + np.sin(a) * .0145).tag('ice'))
        o.append(lathe([(0, 0), (.021, 0), (.0215, .002), (.021, .004), (0, .004)], 32, '#f0c63c', 'peel').rot(z=1.25, y=.5).move(x + .031, y + .128, z + .004)); o.append(tube([(x - .012, y + .02, z + .01), (x + .004, y + .12, z), (x + .016, y + .2, z - .012)], .0032, 10, '#d95b46', 'paint'))
    if s == 'autumn':
        o += [lathe(curve([(0, .0, 0), (.03, 0, 0), (.041, .012, 0), (.046, .045, 0), (.045, .082, 0), (.0425, .0825, 0), (.0425, .045, 0), (.035, .012, 0), (0, .009, 0)], 40)[:, :2].clip([0, -9]), 56, '#46606a', 'stone').move(x, y, z), tube(curve([(x + .042, y + .066, z), (x + .07, y + .066, z), (x + .074, y + .038, z), (x + .042, y + .02, z)], 18), .0058, 12, '#46606a', 'stone')]; L = (.036, .014, .0422, .073)
    if s == 'winter':
        o += [lathe([(0, 0), (.036, 0), (.04, .004), (.041, .09), (.0415, .092), (.0385, .092), (.038, .088), (.037, .008), (0, .007)], 56, '#ece5da', 'ceramic').move(x, y, z), tube(curve([(x + .038, y + .076, z), (x + .066, y + .078, z), (x + .068, y + .03, z), (x + .038, y + .018, z)], 18), .0056, 12, '#ece5da', 'ceramic')]
        o += [lathe([(.0412, .03), (.0416, .032), (.0416, .058), (.0412, .06)], 56, '#b2342f', 'ceramic').move(x, y, z)]; L = (.0372, .0095, .0378, .077)
        for i, a in enumerate((.3, 1.7, 2.9, 4.1, 5.3)): o.append(lathe(curve([(0, 0, 0), (.0085, .001, 0), (.0095, .006, 0), (.0085, .012, 0), (0, .013, 0)], 14)[:, :2].clip([0, -9]), 16, ['#fbf4ee', '#f3cfd0'][i % 2], 'marsh').rot(x=.4 * (i % 3 - 1)).move(x + .022 * np.cos(a), y + .073, z + .022 * np.sin(a)).tag('marsh'))
    r0, h0, r1, h1 = L; o.append(lathe([(0, 0), (.4, 0), (.93, 0), (1, .03)], 40, {'spring': '#b9b65a', 'summer': '#c8722a', 'autumn': '#7a3416', 'winter': '#4a2415'}[s], 'liquid').tag('liquid')); A['fill'] = [r0, h0, r1, h1]; place('cup', x, y, z)
    for q in o:
        if not q.node: q.tag('cup')
    return o

def pot(s):
    """Always poured with the spout to the right, toward the cup."""
    x, z, y = .375, .315, SEAT + .017; o = []; c = {'spring': '#dfe6dc', 'summer': '#e6f2f0', 'autumn': '#23302f', 'winter': '#b2342f'}[s]; m = {'spring': 'ceramic', 'summer': 'glass', 'autumn': 'iron', 'winter': 'enamel'}[s]
    if s in ('spring', 'autumn'):
        k = 1 if s == 'spring' else .94; o += [lathe(curve([(0, 0, 0), (.036, 0, 0), (.056, .02, 0), (.064, .05, 0), (.054, .082, 0), (.03, .096, 0), (0, .097, 0)], 44)[:, :2].clip([0, -9]) * k, 56, c, m).move(x, y, z), lathe(curve([(.031, .095, 0), (.029, .101, 0), (.012, .106, 0), (.006, .11, 0), (.011, .119, 0), (0, .125, 0)], 30)[:, :2].clip([0, -9]) * k, 40, c, m).move(x, y, z), tube(curve([(x + .052, y + .036, z), (x + .082, y + .056, z), (x + .097, y + .094, z)], 16), np.linspace(.014, .0062, 16), 16, c, m)]; place('spout', .099, .096, 0)
        if s == 'spring': o.append(tube(curve([(x - .052, y + .078, z), (x - .094, y + .082, z), (x - .096, y + .036, z), (x - .056, y + .026, z)], 20), .0056, 12, c, m))
        else: o.append(tube(curve([(x - .05, y + .078, z), (x - .044, y + .15, z), (x, y + .176, z), (x + .044, y + .15, z), (x + .05, y + .078, z)], 26), .0042, 10, '#8a6a35', 'brass'))
    if s == 'summer':
        o += [lathe(curve([(0, 0, 0), (.05, 0, 0), (.058, .02, 0), (.056, .09, 0), (.046, .15, 0), (.052, .186, 0), (.0495, .186, 0), (.043, .15, 0), (.053, .09, 0), (.054, .02, 0), (0, .008, 0)], 48)[:, :2].clip([0, -9]), 56, c, m).move(x, y, z), tube(curve([(x - .05, y + .16, z), (x - .098, y + .158, z), (x - .1, y + .06, z), (x - .056, y + .04, z)], 22), .0062, 12, c, m), lathe([(0, .0105), (.052, .012), (.0535, .03), (.052, .09), (.0465, .118), (0, .118)], 48, '#c8722a', 'liquid2').move(x, y, z)]; place('spout', .053, .184, 0)
        for i, (a, h) in enumerate([(0.4, .1), (2.6, .106)]): o.append(lathe([(0, 0), (.02, 0), (.021, .002), (.02, .004), (0, .004)], 28, '#f0a93c', 'peel').rot(x=.7, y=a).move(x + .018 * np.cos(a), y + h, z + .018 * np.sin(a)))
    if s == 'winter':
        o += [lathe(curve([(0, 0, 0), (.05, 0, 0), (.055, .01, 0), (.052, .08, 0), (.04, .145, 0), (.038, .158, 0), (0, .16, 0)], 44)[:, :2].clip([0, -9]), 56, c, m).move(x, y, z), lathe(curve([(.039, .158, 0), (.037, .166, 0), (.012, .176, 0), (.005, .182, 0), (.01, .192, 0), (0, .198, 0)], 30)[:, :2].clip([0, -9]), 40, c, m).move(x, y, z), tube(curve([(x + .044, y + .07, z), (x + .074, y + .1, z), (x + .09, y + .146, z)], 16), np.linspace(.015, .0066, 16), 16, c, m), tube(curve([(x - .042, y + .135, z), (x - .092, y + .138, z), (x - .096, y + .06, z), (x - .052, y + .04, z)], 22), .0056, 12, c, m)]; place('spout', .092, .148, 0)
    place('pot', x, y, z); return [q.tag('pot') for q in o]

def tin(s):
    x, z, y = .29, .07, SILL; h, r = {'spring': (.1, .036), 'summer': (.086, .04), 'autumn': (.118, .034), 'winter': (.104, .038)}[s]; c = {'spring': '#8d9f4e', 'summer': '#e8785a', 'autumn': '#27353a', 'winter': '#7c2230'}[s]; place('tin', x, y, z, r, h)
    lab = lathe([(r + .0006, .012), (r + .0006, h - .006)], 56, '#ffffff', 'label').move(x, y, z)
    return [q.tag('tin') for q in [lathe([(0, 0), (r - .001, 0), (r, .0015), (r, h), (r - .002, h)], 56, c, 'enamel').move(x, y, z), lathe([(r - .004, h - .002), (r + .0015, h), (r + .0018, h + .002), (r + .0018, h + .018), (r, h + .0205), (r * .82, h + .0215), (r * .8, h + .0195), (0, h + .0195)], 56, '#b39a62' if s in ('autumn', 'winter') else c, 'brass' if s in ('autumn', 'winter') else 'enamel').move(x, y, z), lab]]

def candle(s):
    x, z, y = .465, .072, SILL; o = []
    spec = {'spring': (.041, .066, '#b9cbb0', 'ceramic', '#f5efe0'), 'summer': (.04, .082, '#dfeee6', 'glass', '#f3ecd6'), 'autumn': (.043, .07, '#6a4630', 'stone', '#e9c98f'), 'winter': (.039, .078, '#ddd6cb', 'enamel', '#efe3cf')}[s]; r, h, c, m, w = spec; H = h - .016
    p = [(0, 0), (r * .86, 0), (r * .96, .004), (r, .014), (r, h - .002), (r - .0015, h), (r - .003, h - .0015), (r - .003, .008), (0, .006)]
    if s == 'winter': o.append(lathe([(r + .0004, h - .012), (r + .0012, h - .01), (r + .0012, h - .001), (r + .0003, h)], 56, '#2f4a7a', 'enamel'))
    if s == 'autumn': o.append(lathe([(r + .0004, .012), (r + .0006, .02), (r + .0006, .03), (r + .0004, .034)], 56, '#8a6244', 'stone'))
    o += [lathe(p, 56, c, m), lathe([(0, .0085), (r - .0042, .0085), (r - .0036, H - .002), (r - .005, H), (r * .45, H - .003), (0, H - .0035)], 48, w, 'wax'), tube([(0, H - .005, 0), (.0006, H + .004, 0), (.002, H + .0095, 0)], .0009, 6, '#2a211b', 'soot')]
    place('candle', x, y, z); place('flame', x + .002, y + H + .0085, z); A['wax'] = [round(H, 4)]; return [q.move(x, y, z).tag('candle') for q in o]

def blanket(s, cat=None):
    k = list(LOOK).index(s); d = np.load(f'{SIM}/blanket{k}.npz'); v = d['v'].copy(); x0 = -.47; v[:, 0] += x0; nu, nv = int(d['nu']), int(d['nv']); t = {'spring': .006, 'summer': .0035, 'autumn': .007, 'winter': .012}[s]
    hang = np.clip((.56 - v[:, 1]) / .05, 0, 1); v[:, 2] = np.maximum(v[:, 2], (.662 + t * .7) * hang + v[:, 2] * (1 - hang))   # clear of the seat board
    edge = (v[:, 2] > .6) & (v[:, 1] > .5); v[:, 1] = np.where(edge, np.maximum(v[:, 1], .553 + t * .6 - np.clip(v[:, 2] - .615, 0, .05) ** 2 * 30), v[:, 1])
    lo = v[:, 2].min(); v[:, 2] = np.where(v[:, 2] < .33, .33 - (.33 - v[:, 2]) * min(1, (.33 - .262) / (.33 - lo)), v[:, 2])   # and clear of the curtain
    q = sheet(lambda u, w: (u, w, 0), nu, nv, LOOK[s]['blanket'], 'wool'); q.v = v; q.uv = d['uv']; q.smooth = 180
    if cat is not None: # the cat has been asleep long enough to press a hollow in it
        from scipy.spatial import cKDTree
        lo = cat.v[cat.v[:, 1] < cat.v[:, 1].min() + .05]; T = cKDTree(lo[:, [0, 2]]); dd, ii = T.query(v[:, [0, 2]], k=6); near = dd[:, 0] < .02; j = np.arange(len(v)) % (nv + 1) / nv * .92 > .62; floor = np.where(j, SEAT + t * 1.7, SEAT + t * .6)
        cap = np.where(near, lo[ii, 1].min(1) - t * .75, 9) - (~j) * t * 1.05; q.v[:, 1] = np.minimum(q.v[:, 1], np.maximum(cap, floor - .004))
        from scipy.ndimage import gaussian_filter
        g = q.v[:, 1].reshape(nu + 1, nv + 1); sm = gaussian_filter(g, .8); q.v[:, 1] = np.minimum(sm, g + .002).ravel()
    q.v[:, 1] = np.where((q.v[:, 2] < .6) , np.maximum(q.v[:, 1], SEAT + t * .55), q.v[:, 1]); q = solid(q, t); q.tag('blanket'); o = [q]
    if s in ('spring', 'autumn'): # a fringe along the front edge
        e = v[np.arange(nu + 1) * (nv + 1)]; R = np.random.default_rng(2)
        for i in range(1, nu, 2): p = e[i]; o.append(tube([p + [0, .004, 0], p + [R.normal(0, .002), -.014, .003], p + [R.normal(0, .004), -.034, .002]], [.0022, .0024, .0012], 5, LOOK[s]['blanket'], 'wool').tag('blanket'))
    place('blanket', x0, .575, .6); return o

def sweets(s):
    y = SILL; o = []; x, z = -.02, .055
    if s == 'spring':
        o.append(lathe(curve([(0, 0, 0), (.026, 0, 0), (.05, .018, 0), (.06, .04, 0), (.057, .041, 0), (.046, .02, 0), (0, .01, 0)], 30)[:, :2].clip([0, -9]), 48, '#c9a27a', 'stone').move(x, y, z))
        for i, a in enumerate((.3, 2.4, 4.5)): q = blob(1, [(0, -.024), (.012, -.02), (.0185, -.004), (.014, .014), (0, .024)], ['#cfdcd6', '#e6d6c3', '#c4d3d8'][i], 'egg').rot(z=1.35, y=a + .6); o.append(q.move(x + .025 * np.cos(a), y + .036, z + .025 * np.sin(a)))
    if s == 'summer':
        for px, pz, a in ((-.05, .05, .3), (.035, .075, 2.0), (.0, .0, 4)): o.append(blob(1, [(0, -.031), (.012, -.03), (.03, -.01), (.032, .006), (.02, .027), (.004, .028), (0, .024)], '#eda05c', 'peach').rot(x=.2, y=a).move(x + px, y + .0315, z + pz - .02)); q = o[-1]; w = np.clip((np.sin(np.arctan2(q.v[:, 2] - z - pz + .02, q.v[:, 0] - x - px) + a) + .4), 0, 1)[:, None]; q.c = q.c * (1 - w * .75) + srgb('#c8453a') * w * .75
    if s == 'autumn':
        for k, px, pz, c in ((1, -.02, .03, '#c65f1e'), (.68, .085, .06, '#d9c79a')):
            q = blob(1, [(0, .012), (.02, .002), (.05, .008), (.064, .034), (.05, .058), (.018, .062), (0, .05)], c, 'squash', 60); a = np.arctan2(q.v[:, 2], q.v[:, 0]); r = 1 - .11 * np.abs(np.cos(a * 5)) ** 6 * np.clip(np.hypot(q.v[:, 0], q.v[:, 2]) / .03, 0, 1); q.v[:, 0] *= r; q.v[:, 2] *= r; o += [q.scale(k).move(x + px, y - .001 * k, z + pz - .02), tube(curve([(0, .05, 0), (.002, .068, 0), (.012, .082, .003)], 8), np.linspace(.0065, .0045, 8), 8, '#7a6a3f', 'bark').scale(k).move(x + px, y, z + pz - .02)]
    if s == 'winter':
        for px, pz, h in ((-.05, .02, 0), (.022, .035, 0), (-.018, .078, 0)): # oranges stuck with cloves
            q = blob(1, [(0, -.03), (.016, -.026), (.031, 0), (.018, .026), (0, .029)], '#dc7a22', 'peel').move(x + px, y + .0302 + h, z + pz - .03); o.append(q); n = 26
            for i in range(n): f = np.arccos(1 - 2 * (i + .5) / n); a = i * 2.39996; d = np.array([np.sin(f) * np.cos(a), np.cos(f), np.sin(f) * np.sin(a)]); o.append(lathe([(0, 0), (.0017, .001), (.0012, .0026), (0, .003)], 6, '#3a2014', 'bark').scale(1.2) if d[1] < -9 else aim(lathe([(0, -.001), (.0017, .001), (.0012, .0026), (0, .003)], 6, '#3a2014', 'bark'), d).move(*(np.array([x + px, y + .0302, z + pz - .03]) + d * .030)))
    return o

def build(s):
    """Everything in one season, sorted into: the room, the things for sale, and helpers only Blender sees."""
    A.clear(); L = LOOK[s]; R = np.random.default_rng({'spring': 4, 'summer': 11, 'autumn': 8, 'winter': 15}[s]); room, goods, helpers = [], [], []; W, T, O = L['wall'], L['trim'], L['wood']; add = lambda *q: room.extend(q)
    # ---- walls ----
    add(wall_arch(W)); fr = .045; add(*[quad(p, W) for p in [((-1.3, .3, 0), (-WX, .3, 0), (-WX, 2.75, 0), (-1.3, 2.75, 0)), ((WX, .3, 0), (1.3, .3, 0), (1.3, 2.75, 0), (WX, 2.75, 0)), ((-WX, .3, 0), (WX, .3, 0), (WX, WY0, 0), (-WX, WY0, 0)), ((-WX, WY1, 0), (WX, WY1, 0), (WX, 2.75, 0), (-WX, 2.75, 0))]])
    add(quad(((-WX, WY0, 0), (-WX, WY0, -.14), (-WX, WY1, -.14), (-WX, WY1, 0)), T, 'paint').flip(), quad(((WX, WY0, 0), (WX, WY0, -.14), (WX, WY1, -.14), (WX, WY1, 0)), T, 'paint'), quad(((-WX, WY1, 0), (WX, WY1, 0), (WX, WY1, -.14), (-WX, WY1, -.14)), T, 'paint'))
    # ---- window ----
    B = lambda w, h, d, x, y, z, c=T, m='paint', r=.004, k=1.0, al='x': box(w, h, d, r, 2, c, m, k, al).move(x, y, z)
    add(B(.045, 1.62, .07, -.7775, WY0, -.105), B(.045, 1.62, .07, .7775, WY0, -.105), B(1.51, .045, .07, 0, WY1 - .045, -.105), B(1.51, .04, .07, 0, WY0, -.105))
    y0, y1 = WY0 + .042, WY1 - .047; H = y1 - y0
    for n, sg in (('leafL', -1), ('leafR', 1)):
        q = [B(.052, H, .04, sg * .728, y0, -.105), B(.046, H, .04, sg * .0245, y0, -.105), B(.654, .062, .04, sg * .3745, y0, -.105), B(.654, .05, .04, sg * .3745, y1 - .05, -.105), B(.654, .02, .034, sg * .3745, 1.93, -.105)]
        if sg > 0: q += [B(.016, .12, .012, .0245, 1.36, -.079, L['rod'], 'brass', .003), B(.013, .1, .012, .0245, 1.30, -.066, L['rod'], 'brass', .005), B(.012, .03, .02, .0245, 1.385, -.076, L['rod'], 'brass', .003)]
        add(*[p.tag(n) for p in q])
    place('hingeL', -.755, 0, -.125); place('hingeR', .755, 0, -.125); A['glass'] = [-.105, .05, .702, y0 + .062, y1 - .05]
    add(B(1.72, .035, .215, 0, SILL - .035, .0425, O, 'wood', .008, .9)); add(B(1.64, .03, .02, 0, SILL - .064, .012, T))
    add(B(2.0, .05, .24, 0, .725, -.262, '#a9a69c', 'stonework', .008, .5))
    # ---- seat ----
    add(B(2.596, .42, .02, 0, 0, .61, T), B(2.596, .04, .655, 0, .42, .3285, O, 'wood', .006, .9))
    for x in (-.863, 0, .863): add(B(.8, .018, .012, x, .385, .624, T), B(.8, .018, .012, x, .205, .624, T), B(.018, .162, .012, x - .391, .223, .624, T), B(.018, .162, .012, x + .391, .223, .624, T))
    add(B(2.6, .12, .012, 0, 0, .625, T))
    cu = box(2.585, .094, .598, .032, 5, L['seat'], 'linen', .25).move(0, .461, .33); room.append(cu)
    for z, y in ((.622, .546), (.622, .47)): add(tube(curve([(-1.28, y, z), (0, y, z), (1.28, y, z)], 40), .0042, 8, L['seat'], 'linen'))
    add(tube([(-.66, .3, .652), (.66, .3, .652)], .0055, 14, L['rod'], 'brass'))
    add(B(1.4, .078, .004, 0, .194, .634, '#efeade'))   # an enamel strip for the names of the seasons
    for x in (-.66, .66): add(lathe([(0, 0), (.012, 0), (.012, .003), (.006, .006), (.006, .024), (0, .026)], 20, L['rod'], 'brass').rot(x=np.pi / 2).move(x, .3, .63))
    place('rail', .62, .3, .655)
    add(lathe(curve([(0, -.021, 0), (.012, -.019, 0), (.0215, -.004, 0), (.02, .009, 0), (.009, .019, 0), (0, .02, 0)], 26)[:, :2].clip([0, -9]), 32, L['bead'], 'enamel').scale(1.2).rot(z=np.pi / 2).move(0, .3, .664).tag('bead'))
    # ---- curtains, on their rail ----
    d = np.load(f'{SIM}/curtain.npz'); P0 = d['rest']; nu, nv = int(d['nu']), int(d['nv']); add(tube([(-1.27, 2.5, .2), (1.27, 2.5, .2)], .011, 16, L['rod'], 'brass'))
    for sg, n in ((-1, 'curtL'), (1, 'curtR')):
        q = sheet(lambda u, w: (u, w, 0), nu, nv, L['curtain'], 'sheer' if s in ('spring', 'summer') else 'drape'); q.v = P0 * [sg, 1, 1] + [sg * .915, 2.485, .2]; q.uv = d['uv']; q.vid = np.arange(len(q.v)); q.smooth = 180
        if sg > 0: q.flip()
        add(q.tag(n))
        for i in range(8): x = sg * .915 + (i / 7 - .5) * .52; a = np.linspace(0, 2 * np.pi, 17); add(tube(np.stack([np.full(17, x), 2.496 + .0175 * np.cos(a), .2 + .0175 * np.sin(a)], 1), .0021, 6, L['rod'], 'brass', cap=False))
    # ---- cushions, tray, book ----
    add(pillow(.42, L['p1'], -1.03, SEAT, .43, .3, .12, .72), pillow(.3, L['p2'], -1.0, SEAT, .592, .3, -.02, .58), pillow(.43, L['p2'] if s != 'winter' else L['p2'], 1.03, SEAT, .45, .3, -.14, .8))
    q = lathe([(0, 0), (.97, 0), (1.0, .004), (1.0, .02), (.985, .022), (.97, .02), (.965, .012), (0, .012)], 72, O, 'wood', 50); a = np.arctan2(q.v[:, 0], q.v[:, 2]); rr = np.hypot(q.v[:, 0], q.v[:, 2]); sq = (np.abs(np.cos(a)) ** 5 + np.abs(np.sin(a)) ** 5) ** (-1 / 5); q.v[:, 0] = np.sin(a) * rr * sq * .212; q.v[:, 2] = np.cos(a) * rr * sq * .125; q.v[:, 1] = q.v[:, 1]; add(q.map(.9).move(.462, SEAT + .003, .37))
    def page(sg):
        f = lambda u, v: (sg * (.004 + u * .118), .0085 + .0145 * np.sin(np.pi * min(1, u * 1.12)) ** .7 * (1 - u * .25) + .002, (v - .5) * .176); g = sheet(f, 18, 2, '#ece4d2', 'page' + ('R' if sg > 0 else 'L')); g.uv = np.array([((u if sg > 0 else 1 - u), 1 - v) for u in np.linspace(0, 1, 19) for v in np.linspace(0, 1, 3)])
        if sg > 0: g.flip()
        e = [(g.v[i * 3 + 2], g.v[i * 3 + 2] * [1, 0, 1] + [0, .004, 0]) for i in range(19)]; b = M([p for q in e for p in q], [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sg > 0 else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)) for i in range(18)], None, '#d9cfb8', 'paper').map(.02); k = g.v[-3:]; w = np.vstack([k, k * [1, 0, 1] + [0, .004, 0]]); ed = M(w, [(0, 1, 4, 3), (1, 2, 5, 4)] if sg < 0 else [(0, 3, 4, 1), (1, 4, 5, 2)], None, '#d9cfb8', 'paper').map(.02); return [g, b, ed]
    bk = [box(.256, .004, .186, .0015, 1, L['p1'] if s != 'winter' else '#2f4a56', 'linen', .12), *page(1), *page(-1), tube(curve([(.01, .0215, -.085), (.012, .024, 0), (.016, .02, .088), (.02, .001, .108), (.026, .0008, .13)], 20), .0014, 5, '#b2342f', 'cotton')]
    for q in bk: add(q.rot(y=.13).move(.055, SEAT + .003, .43).tag('book'))
    place('book', .055, SEAT + .02, .43)
    add(*vase(s, R), *sweets(s))
    # ---- cord ----
    add(lathe(curve([(0, -.034, 0), (.005, -.032, 0), (.015, -.016, 0), (.0165, 0, 0), (.0175, .002, 0), (.018, .01, 0), (.01, .02, 0), (.003, .024, 0), (0, .025, 0)], 40)[:, :2].clip([0, -9]), 28, O, 'wood').move(.565, 1.9, .175).tag('acorn')); place('cord', .565, 2.49, .175)
    # ---- reading lamp on the cheek of the nook ----
    lx, ly, lz = -1.12, 1.62, .42; add(lathe([(0, 0), (.034, 0), (.036, .006), (.03, .012), (0, .013)], 32, L['rod'], 'brass').rot(z=-np.pi / 2).move(-1.3, ly, lz), tube(curve([(-1.29, ly, lz), (-1.2, ly, lz), (lx, ly + .01, lz), (lx, ly + .07, lz)], 20), .005, 10, L['rod'], 'brass'), solid(lathe([(.094, 0), (.056, .13)], 48, '#eadcc0', 'shade'), .0015).move(lx, ly + .045, lz)); place('lamp', lx, ly + .1, lz)
    # ---- stove on its log store ----
    ik = '#25262a'; X, Z = 1.6, .83; add(B(.5, .03, .4, X, 0, Z, '#5b5a58', 'stonework', .004, .5), B(.02, .39, .34, X - .21, .03, Z, ik, 'iron'), B(.02, .39, .34, X + .21, .03, Z, ik, 'iron'), B(.42, .39, .012, X, .03, Z - .165, ik, 'iron'), B(.46, .02, .36, X, .42, Z, ik, 'iron'), B(.46, .022, .36, X, .94, Z, ik, 'iron'), B(.02, .5, .34, X - .21, .44, Z, ik, 'iron'), B(.02, .5, .34, X + .21, .44, Z, ik, 'iron'), B(.42, .5, .02, X, .44, Z - .16, ik, 'iron'))
    add(B(.4, .07, .02, X, .44, Z + .16, ik, 'iron'), B(.4, .06, .02, X, .88, Z + .16, ik, 'iron'), B(.055, .37, .02, X - .1725, .51, Z + .16, ik, 'iron'), B(.055, .37, .02, X + .1725, .51, Z + .16, ik, 'iron'), B(.012, .09, .02, X - .165, .64, Z + .185, L['rod'], 'brass'), B(.38, .012, .3, X, .5, Z, '#6b5142', 'stonework', .003, .3)); add(lathe([(.062, 0), (.062, .012), (.052, .014), (.052, 2.34)], 32, ik, 'iron').move(X, .962, Z - .02))
    for i, (px, py, r) in enumerate([(-.13, .085, .052), (-.02, .09, .058), (.1, .083, .051), (-.075, .187, .05), (.045, .19, .053), (-.14, .27, .042), (-.02, .285, .046), (.1, .28, .044)]): q = tube([(X + px, py, Z - .14), (X + px, py, Z + .13 + .012 * (i % 3))], r, 14, '#7a5a40', 'bark', uvk=.12); q.c[-14:] = srgb('#d2aa78'); room.append(q)
    for a, px in ((.3, -.06), (-.35, .05), (1.4, 0)): add(tube([(X + px - .11 * np.cos(a), .545 + .02 * abs(px) * 10, Z - .02 - .1 * np.sin(a)), (X + px + .11 * np.cos(a), .56, Z - .02 + .1 * np.sin(a))], .03, 10, '#33251d', 'bark'))
    place('fire', X, .53, Z + .02)
    # ---- floor, skirting ----
    F = np.random.default_rng(1)
    for i in range(12):
        z = .64 + i * .16
        for j in range(3): c = srgb(O) * F.uniform(.62, .8); q = box(2.19, .012, .157, .0015, 1, O, 'wood', .9).move(-2.2 + j * 2.195 - (.9 if i % 2 else 0) + .9, -.012, z + .08); q.c[:] = c; q.uv = q.uv + F.uniform(0, 5, 2); room.append(q)
    for x0, x1 in ((-3.2, -1.3), (1.3, 3.2)): add(B(x1 - x0, .14, .018, (x0 + x1) / 2, 0, .629, T))
    ct = None
    if s == 'winter':
        ct = catmod.build(); ct.rot(y=.35).move(-.45, SEAT + .026, .345); ct.tag('cat'); room.append(ct); place('cat', -.45, .62, .345); c, q = np.cos(.35), np.sin(.35); hd = catmod.HEAD; place('head', hd[0] * c + hd[2] * q - .45, hd[1] + SEAT + .026, -hd[0] * q + hd[2] * c + .345)
        Rn = np.random.default_rng(3); g = sheet(lambda u, v: ((u - .5) * 1.9, 0, -.37 + v * .225), 120, 16, '#eef2f6', 'snow'); x, z = g.v[:, 0], g.v[:, 2]; e = np.minimum(1, np.minimum((z + .372) / .05, (-.143 - z) / .02)).clip(0, 1) * np.minimum(1, (.952 - abs(x)) / .04).clip(0, 1); g.v[:, 1] = .776 + e ** .5 * (.135 + .014 * np.sin(x * 5 + 1) + .008 * np.sin(x * 13) + .03 * np.clip((abs(x) - .35) / .5, 0, 1) - .01 * ((z + .16) / .1) ** 2) ; add(g.flip().tag('snow'))
        for sg in (-1, 1): # drifts in the corners of the panes
            for yb, hh in ((y0 + .062, .15), (1.95, .075)):
                def dr(u, v): xx = u * .65; h = hh * (.3 * np.exp(-xx / .2) + .75 * np.exp(-(.65 - xx) / .13) + .1) * (1 + .1 * np.sin(xx * 31)); return (sg * (.05 + xx), yb + h * np.sin(v * np.pi / 2), -.112 - .022 * np.cos(v * np.pi / 2))
                g = sheet(dr, 40, 5, '#eef2f6', 'snow'); add((g.flip() if sg > 0 else g).tag('drift' + ('L' if sg < 0 else 'R')))
    goods += [*candle(s), *cup(s), *pot(s), *tin(s), *blanket(s, ct)]
    helpers += [quad(((-3.2, 0, 4.2), (3.2, 0, 4.2), (3.2, 3.3, 4.2), (-3.2, 3.3, 4.2)), W), quad(((-3.2, 0, .6), (-3.2, 0, 4.2), (-3.2, 3.3, 4.2), (-3.2, 3.3, .6)), W), quad(((3.2, 0, .6), (3.2, 0, 4.2), (3.2, 3.3, 4.2), (3.2, 3.3, .6)), W), quad(((-3.2, 3.3, .6), (3.2, 3.3, .6), (3.2, 3.3, 4.2), (-3.2, 3.3, 4.2)), '#e8e6df'), quad(((-3.2, -.02, 2.4), (3.2, -.02, 2.4), (3.2, -.02, 4.2), (-3.2, -.02, 4.2)), '#8a6a4a')]
    return room, goods, helpers, dict(A)
