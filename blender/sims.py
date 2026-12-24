"""Cloth: curtains that hang and blow, cushions that are really stuffed, blankets that are really dropped."""
import sys, numpy as np, bpy
from kit import *
OUT = sys.argv[1]
def step(o, frames, grab):
    sc = bpy.context.scene; out = []
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f in grab:
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); out.append(UNB(v.reshape(-1, 3))); e.to_mesh_clear()
    return np.array(out)
def cloth(o, frames, mass=.25, stiff=12, bend=.4, damp=5, q=8, pin=None, self_c=True, press=None, air=1.0, shrink=0):
    m = o.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = q; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .5; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = damp; s.air_damping = air; s.shrink_min = shrink
    if pin is not None: g = o.vertex_groups.new(name='pin'); g.add([int(i) for i in pin], 1, 'REPLACE'); s.vertex_group_mass = 'pin'
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    k = m.collision_settings; k.use_collision = True; k.distance_min = .006; k.collision_quality = 4; k.use_self_collision = self_c; k.self_distance_min = .004
    m.point_cache.frame_end = frames; bpy.context.scene.frame_end = frames; return m
def hard(q, name, thick=.008, fric=12):
    o = give(q, name); o.modifiers.new('k', 'COLLISION'); o.collision.thickness_outer = thick; o.collision.cloth_friction = fric; return o

def curtain():
    clear(); nu, nv, H = 54, 46, 1.9
    def f(u, v): a = u * 9 * 2 * np.pi; return ((u - .5) * .56 + .012 * np.sin(a * 2), -v * H, .036 * np.sin(a) * (1 - .15 * np.sin(v * 5 + u * 9)))
    q = sheet(f, nu, nv, uvk=(1.15, H)); o = give(q, 'curtain'); top = [i * (nv + 1) for i in range(nu + 1)]
    hard(box(1.4, .05, .11, 0).move(.0, -1.76, -.115), 'sill')
    F = 60 + 128; cloth(o, F, mass=.14, stiff=9, bend=.12, damp=3, pin=top, air=.7, self_c=False)
    w = bpy.data.objects.new('wind', None); bpy.context.scene.collection.objects.link(w); bpy.ops.object.select_all(action='DESELECT'); w.location = (0, 1.2, -.9); w.rotation_euler = (np.pi / 2, 0, 0)
    bpy.context.view_layer.objects.active = w; w.select_set(True); bpy.ops.object.forcefield_toggle(); fd = w.field; fd.type = 'WIND'; fd.noise = 2.2; fd.flow = .4
    for fr, s in ((1, 0), (60, 0), (74, 130), (92, 60), (112, 170), (130, 45), (150, 150), (170, 70), (188, 120)): fd.strength = s; fd.keyframe_insert('strength', frame=fr)
    r = step(o, F, {60, *range(78, F + 1, 3)}); rest, a = r[0], r[1:]; n = len(a) - 6; w = np.linspace(1, 0, 8)[1:-1]
    loop = a[:n].copy()
    for i in range(6): loop[i] = a[n + i] * w[i] + a[i] * (1 - w[i])
    np.savez_compressed(f'{OUT}/curtain.npz', rest=rest, loop=loop, uv=q.uv, nu=nu, nv=nv); print('curtain', loop.shape, 'moves', np.abs(loop - rest).max(axis=(0, 1)), 'hang', rest[:, 1].min())

def pillow():
    clear(); n = 26; s = .42; P = []; F = []; UV = []
    g = lambda i, j: (i / n - .5, j / n - .5)
    idx = {}
    for side in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                x, y = g(i, j); rim = i in (0, n) or j in (0, n); key = (i, j, 0 if rim else side)
                if key not in idx: idx[key] = len(P); P.append((x * s, y * s, 0 if rim else side * .012)); UV.append((x * s, y * s))
        for i in range(n):
            for j in range(n):
                q = [idx.get((a, b, 0 if a in (0, n) or b in (0, n) else side)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; F.append(q if side > 0 else q[::-1])
    q = M(P, F, UV); q.v = q.v[:, [0, 1, 2]]; o = give(q, 'pillow'); bpy.context.scene.gravity = (0, 0, -.6); cloth(o, 60, mass=.3, stiff=16, bend=.6, damp=8, press=5.2, self_c=False, shrink=-.04)
    r = step(o, 60, {60})[0]; r -= r.mean(0); np.savez_compressed(f'{OUT}/pillow.npz', v=r, f=np.array(F), uv=np.array(UV)); print('pillow', np.ptp(r, axis=0))

def blanket(k):
    """k picks the size and how carelessly it was dropped."""
    clear(); R = np.random.default_rng(20 + k); w, d, dens = [(.62, .95, .22), (.6, .9, .16), (.64, 1.0, .3), (.62, .92, .45)][k]; nu, nv = 60, 88; ph = R.random(6) * 6.28
    def f(u, v):
        x = (u - .5) * w * .86; z = v * d; s = .02 * np.sin(u * 17 + ph[0] + v * 3) + .02 * np.sin(u * 9 - v * 6 + ph[1]) + .014 * np.sin(v * 21 + ph[2]) * np.sin(u * 4)
        fold = .62; t = v * d   # starts at the front edge, runs back over the seat, then folds forward on itself
        if t < fold: return (x, .562 + (s + .035) * (1 if t < .4 else max(0, 1 - (t - .4) / .06)), .80 - t)
        a = (t - fold); return (x + .05, .64 + s + .035 + min(a, .06), .80 - fold + max(0, a - .02) * .95)
    q = sheet(f, nu, nv, uvk=(w, d)); o = give(q, 'blanket')
    seat = box(2.6, .09, .60, .03, 4).move(0, .46, .33); hard(seat, 'seat', .006, 30); hard(box(2.6, .46, .6, .005).move(0, 0, .32), 'front', .006, 20)
    back = [i * (nv + 1) + j for i in range(0, nu + 1, 6) for j in range(nv + 1) if .47 < j / nv * d < .55]   # the part tucked under the cushions behind
    cloth(o, 70, mass=dens, stiff=[10, 7, 12, 12][k], bend=[.5, .12, .8, 2.6][k], damp=6, air=1.2, pin=back); r = step(o, 70, {70})[0]
    np.savez_compressed(f'{OUT}/blanket{k}.npz', v=r, uv=q.uv, nu=nu, nv=nv); print('blanket', k, r.min(0), r.max(0))
{'curtain': curtain, 'pillow': pillow, 'b0': lambda: blanket(0), 'b1': lambda: blanket(1), 'b2': lambda: blanket(2), 'b3': lambda: blanket(3)}[sys.argv[2]]()
