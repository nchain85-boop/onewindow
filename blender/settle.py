"""Keeps the blowing curtains out of the cushions and the blanket. Run once after sims.py:  python3 settle.py"""
import numpy as np, bpy, mathutils
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter
import kit, room
F = room.SIM + '/curtain.npz'; d = dict(np.load(F)); d.setdefault('free', d['loop']); L = d['free'].copy(); nu, nv = int(d['nu']) + 1, int(d['nv']) + 1; kit.clear(); r, g, h, A = room.build('winter')
T = [BVHTree.FromPolygons(q.v.tolist(), q.f) for q in r + g if q.m in ('cotton', 'wool') and np.ptp(q.v[:, 0]) > .1]; back = mathutils.Vector((0, 0, -1))
def need(p):
    """How far back this point must go to be clear of what it is inside."""
    m = 0
    for t in T:
        o = mathutils.Vector(p); n = 0; k = 0
        while n < 20:
            x = t.ray_cast(o, back)
            if x[0] is None: break
            n += 1; k = p[2] - x[0].z; o = x[0] + back * 1e-5
        if n % 2: m = max(m, k + .004)
    return m
for i, f in enumerate(L):
    push = np.zeros(len(f)); near = np.where((f[:, 1] + 2.485 < 1.02) & (f[:, 2] + .2 > .2))[0]
    for j in near:
        for sg in (-1, 1): push[j] = max(push[j], need(f[j] * [sg, 1, 1] + [sg * .915, 2.485, .2]))
    if push.any(): a = push.reshape(nu, nv); f[:, 2] -= np.maximum(a, gaussian_filter(a, 1.4)).ravel()
    print(i, round(push.max() * 1000, 1), 'mm', end='  ')
d['loop'] = L; np.savez_compressed(F, **d)
