"""Looks for things that pass through each other, and for skin weights that do not add up.  python3 check.py SEASON
A piece is measured against every other: how far its points sit inside the other's closed shape."""
import sys, numpy as np, bpy, mathutils
from mathutils.bvhtree import BVHTree
import kit, room
s = sys.argv[1]; kit.clear(); r, g, h, A = room.build(s); P = [q for q in r + g if q.m not in ('petal', 'leaf', 'bark', 'berry', 'liquid')]; L = []
def closed(q):
    _, w = np.unique(np.round(q.v, 6), axis=0, return_inverse=True); w = w.ravel(); E = {}
    for f in q.f:
        for a, b in zip(f, f[1:] + f[:1]): E[(w[a], w[b])] = E.get((w[a], w[b]), 0) + 1
    return all(E.get((b, a), 0) == n for (a, b), n in E.items() if a != b)
T = [(q, BVHTree.FromPolygons(q.v.tolist(), q.f), q.v.min(0), q.v.max(0), closed(q)) for q in P]
def inside(t, p):
    n = 0; o = mathutils.Vector(p); d = mathutils.Vector((.137, .911, .388)).normalized()
    while n < 60:
        x = t.ray_cast(o, d)
        if x[0] is None: break
        n += 1; o = x[0] + d * 1e-5
    return n % 2
name = lambda q: f"{q.node or q.m} at {np.round((q.v.min(0) + q.v.max(0)) / 2, 2).tolist()}"
for i, (a, ta, la, ha, ca) in enumerate(T):
    for j, (b, tb, lb, hb, cb) in enumerate(T):
        if i == j or not cb or (a.node and a.node == b.node) or (la > hb).any() or (lb > ha).any(): continue
        if not ta.overlap(tb) : continue
        v = a.v[((a.v > lb) & (a.v < hb)).all(1)]
        if len(v) > 1500: v = v[np.random.default_rng(0).choice(len(v), 1500, replace=False)]
        d = max((tb.find_nearest(mathutils.Vector(p))[3] for p in v if inside(tb, p)), default=0)
        if d > .002: L.append((d, name(a), name(b)))
for d, a, b in sorted(L, reverse=True): print(s, f'{d * 1000:.1f} mm', a, 'in', b)
if s == 'winter': c = next(q for q in r if q.node == 'cat'); print('cat weights: worst error', abs(c.w.sum(1) - 1).max())
# the curtains blowing in, at every step of the loop, against everything standing near them
d = np.load(room.SIM + '/curtain.npz'); worst = {}
for sg in (-1, 1):
    for f in d['loop']:
        c = (d['rest'] + (f - d['rest']) * 1.0) * [sg, 1, 1] + [sg * .915, 2.485, .2]
        for q, t, lo, hi, ok in T:
            if not ok or q.node.startswith('curt') or q.m == 'brass': continue
            v = c[((c > lo) & (c < hi)).all(1)]; k = max((t.find_nearest(mathutils.Vector(p))[3] for p in v if inside(t, p)), default=0)
            if k > .002: worst[name(q)] = max(worst.get(name(q), 0), k)
print(s, 'blown curtain:', {k: f'{v * 1000:.0f} mm' for k, v in worst.items()} or 'touches nothing')
