"""The view: a garden with one tree, a wall, fields going down to a lake, a village and hills. Rendered in layers and in separate lights, so the page can mix any hour."""
import sys, numpy as np, bpy, mathutils
from kit import *
s, OUT = sys.argv[1], sys.argv[2]; SZ = int(sys.argv[3]) if len(sys.argv) > 3 else 1024; ONLY = sys.argv[4].split(',') if len(sys.argv) > 4 else None
clear(); sc = bpy.context.scene; R = np.random.default_rng(12); far = bpy.data.collections.new('far'); near = bpy.data.collections.new('near'); [sc.collection.children.link(c) for c in (far, near)]
P = {'spring': dict(g1='#7d9b3f', g2='#a3b254', field='#8fa84c', field2='#c9c05a', leaf=['#f7c9d3', '#f3a9ba', '#fbe3e6'], n=26000, ls=.075, tree='#8aa648', hill='#6f8a62', hedge='#6b8a3a'),
     'summer': dict(g1='#5f8432', g2='#87993f', field='#b9a94e', field2='#d8bd62', leaf=['#4d7a2c', '#6a9438', '#38632a'], n=30000, ls=.1, tree='#4a7030', hill='#5b7f5c', hedge='#44692c'),
     'autumn': dict(g1='#8a8038', g2='#a5863c', field='#a98a48', field2='#7f6a3a', leaf=['#c85a1c', '#d98c22', '#9e3a1a'], n=13000, ls=.105, tree='#b4702a', hill='#7d6f4e', hedge='#6a6a34'),
     'winter': dict(g1='#e6ecf2', g2='#dde5ee', field='#e4eaf1', field2='#d5dfe9', leaf=[], n=0, ls=.1, tree='#8d949a', hill='#c3cedb', hedge='#6e7a70')}[s]; W = s == 'winter'
def mat(name, c, c2=None, scale=3., snow=False, rough=.95, trans=0, bump=.0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2; L = nt.links; N = lambda t: nt.nodes.new(t); col = None; rgba = lambda h: (*srgb(h), 1)
    no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 7; geo = N('ShaderNodeNewGeometry'); L.new(geo.outputs['Position'], no.inputs['Vector']); r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .64; r.color_ramp.elements[0].color = rgba(c); r.color_ramp.elements[1].color = rgba(c2 or c); L.new(no.outputs['Fac'], r.inputs[0]); col = r.outputs[0]
    if snow:
        sp = N('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sp.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .25; mr.inputs[2].default_value = .6; L.new(sp.outputs[2], mr.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (.86, .9, .95, 1); L.new(mr.outputs[0], x.inputs[0]); L.new(col, x.inputs[6]); col = x.outputs[2]
    L.new(col, b.inputs['Base Color'])
    if bump: bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .1; L.new(no.outputs['Fac'], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    if trans: d = N('ShaderNodeBsdfDiffuse'); t = N('ShaderNodeBsdfTranslucent'); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = trans; [L.new(col, q.inputs[0]) for q in (d, t)]; L.new(d.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], nt.nodes['Material Output'].inputs[0])
    if emit: b.inputs['Emission Color'].default_value = (1, .62, .28, 1); b.inputs['Emission Strength'].default_value = 0; m['emit'] = emit
    return m
def put(q, m, coll=far): o = give(q, 'o', coll); o.data.materials.clear(); o.data.materials.append(m); return o
def inst(o, x, y, z, k=1, ry=0, coll=far): q = bpy.data.objects.new('i', o.data); coll.objects.link(q); q.location = (x, -z, y); q.scale = (k,) * 3 if np.isscalar(k) else (k[0], k[2], k[1]); q.rotation_euler = (0, 0, ry); return q
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def height(x, z):
    d = -z; h = -1.7 - .35 * sm(9, 16, d) - 5.4 * sm(16, 62, d) + .35 * np.sin(x * .13 + d * .07) * sm(16, 40, d) + .1 * np.sin(x * .7 + 2) * sm(5, 12, d) * (1 - sm(30, 60, d)); return h - 1.6 * sm(58, 66, d) + 12 * sm(150, 190, d)
# ground, finer near the window
nx, nd = 150, 190; xs = np.linspace(-1, 1, nx); ds = 3 * (190 / 3) ** np.linspace(0, 1, nd); v = [(x * (6 + d * .75), 0, -d) for d in ds for x in xs]; v = np.array(v); v[:, 1] = height(v[:, 0], v[:, 2]); f = [(i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j) for i in range(nd - 1) for j in range(nx - 1)]
d = -v[:, 2]; path = np.abs(v[:, 0] - (.9 + 1.3 * np.sin(d * .22))) < .42; gm = mat('lawn', P['g1'], P['g2'], .9, bump=.6)
g = M(v, f, None, '#ffffff', 'g'); cx = v[np.array(f)].mean(1); dd = -cx[:, 2]; pth = (np.abs(cx[:, 0] - (.9 + 1.3 * np.sin(dd * .22))) < .45) & (dd < 14.2); o = put(g, gm)
for n, a, b, k in (('f1', P['field'], P['field2'], .16), ('f2', P['field2'], P['field'], .3), ('path', '#b9a88a' if not W else '#cfd6de', '#9c8c72' if not W else '#e6ecf2', 5)): o.data.materials.append(mat(n, a, b, k, bump=.5))
idx = np.where(pth, 3, np.where(dd < 14.6, 0, np.where(np.sin(cx[:, 0] * .11 + dd * .06) + .4 * np.sin(cx[:, 0] * .05) > .1, 1, 2))); o.data.polygons.foreach_set('material_index', idx.astype('i4'))
# lake
lk = M([(-200, -8.0, -60), (200, -8.0, -60), (200, -8.0, -185), (-200, -8.0, -185)], [(0, 1, 2, 3)], None, '#ffffff', 'g'); wm = mat('lake', '#3e5b66' if not W else '#7f95a5', None, 1, rough=.12 if not W else .3); wm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .8; nt = wm.node_tree; no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .5; bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .12; tc = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.4, 2.2, 1); nt.links.new(tc.outputs['Position'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs['Vector']); nt.links.new(no.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal']); LK = put(lk, wm)
# hills
for i, (z, hgt, c, c2, sc0) in enumerate(((-205, 17, P['hill'], P['tree'], .05), (-300, 36, P['hill'], P['field'], .03), (-460, 74, '#8b9aa6' if not W else '#dfe7f0', '#76868f' if not W else '#b4c2d2', .015))):
    x = np.linspace(-420, 420, 220); prof = lambda x: hgt * (.55 + .3 * np.sin(x * .009 + i * 2.1) + .17 * np.sin(x * .023 + i) + .07 * np.sin(x * .061 + i * 3) + .03 * np.sin(x * .17)); n = 26; vv = [(a, -12 + (prof(a) + 12) * np.sin(t * np.pi / 2) + (np.sin(a * .11 + t * 9) * .03 * hgt * np.sin(t * np.pi)), z + 70 * (1 - t) - 40 * t) for a in x for t in np.linspace(0, 1, n)]; ff = [(a * n + b, (a + 1) * n + b, (a + 1) * n + b + 1, a * n + b + 1) for a in range(219) for b in range(n - 1)]; put(M(vv, ff, None, '#ffffff', 'g', smooth=180), mat(f'hill{i}', c, c2, sc0 * 3, bump=.8, snow=False))
# trees made of leaves
def leaves(pts, size, up=.3):
    n = len(pts); a = R.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, R.normal(0, 1, (n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; k = size * R.uniform(.6, 1.3, (n, 1)); v = np.stack([pts - a * k, pts + b * k * .55, pts + a * k, pts - b * k * .55], 1).reshape(-1, 3); return M(v, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], None, '#ffffff', 'g')
bark = mat('bark', '#4a3a2e', '#6b5644', 9, snow=W, bump=.7)
def grow(p, d, L, r, k, out, ends, wig=.35):
    n = 6; Q = [p]; d = d / np.linalg.norm(d)
    for i in range(n): d = d + R.normal(0, wig / n * 2.4, 3) + np.array([0, .05, 0]); d /= np.linalg.norm(d); p = p + d * L / n; Q.append(p)
    out.append(tube(curve(Q, 12), np.linspace(r, r * .62, 12), 8 if k > 2 else 5, m='g')); ends += [(Q[-1], k), *(((Q[j], k) for j in (2, 4)) if k < 3 else ())]
    if k: 
        for i in range(3 if k > 1 else 4):
            j = 6 if i == 0 else int(R.integers(3, 7)); a = R.normal(0, 1, 3); a -= d * (a @ d); a /= np.linalg.norm(a); grow(Q[j], d * (.8 if i == 0 else .5) + a * (.45 if i == 0 else .85) + np.array([0, .12, 0]), L * R.uniform(.62, .8), r * (.62 if i == 0 else .48), k - 1, out, ends, wig)
o, E = [], []; base = np.array([-2.35, -1.95, -8.6]); grow(base, np.array([.14, 1, .02]), 1.9, .17, 0, o, []); fork = o[0].v[-8:].mean(0) if False else base + np.array([.2, 1.8, 0])
for a in ((-.75, 1, .1), (.35, 1.1, -.35), (.95, .95, .15), (-.1, 1.2, .4)): grow(fork, np.array(a, float), 1.75, .1, 4, o, E, .4)
put(join(o), bark, near); E = np.array([e for e, k in E if k < 3])
if P['n']:
    per = P['n'] // 3
    for i, c in enumerate(P['leaf']): pts = E[R.integers(0, len(E), per)] + R.normal(0, .17 if s != 'autumn' else .2, (per, 3)) * [1, .8, 1]; put(leaves(pts, P['ls'] * (.62 if s == 'spring' else .8)), mat(f'lf{i}', c, None, 2, trans=.45), near)
    fall = 2600 if s != 'summer' else 0
    if fall: a = R.uniform(0, 6.28, fall); r = 3.4 * np.sqrt(R.random(fall)); x, z = base[0] + np.cos(a) * r, base[2] + np.sin(a) * r; L = leaves(np.stack([x, height(x, z) + .03, z], 1), .055); L.v[:, 1] = height(L.v[:, 0], L.v[:, 2]) + .03 + R.random(len(L.v)) * .03; put(L, mat('fallen', P['leaf'][0], P['leaf'][1], 3), far)
# grass blades, bed flowers and shrubs in the garden
def blades(n, x0, x1, d0, d1, h, w=.012): x = R.uniform(x0, x1, n); dd = R.uniform(d0, d1, n); k = np.abs(x - (.9 + 1.3 * np.sin(dd * .22))) > .5; x, dd = x[k], dd[k]; n = len(x); y = height(x, -dd); a = R.uniform(0, 6.28, n); hh = h * R.uniform(.5, 1.3, n); q = np.stack([np.stack([x - w * np.cos(a), y, -dd - w * np.sin(a)], 1), np.stack([x + w * np.cos(a), y, -dd + w * np.sin(a)], 1), np.stack([x + R.normal(0, h * .4, n), y + hh, -dd + R.normal(0, h * .3, n)], 1)], 1).reshape(-1, 3); return M(q, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(n)], None, '#ffffff', 'g')
if not W: put(blades(90000, -6, 6, 3.5, 14.4, .075), mat('blade', P['g1'], P['g2'], .9, trans=.35)); put(blades(26000, -16, 16, 14.8, 30, .3, .02), mat('blade2', P['field'], P['field2'], .16, trans=.35))
else: put(blades(1500, -6, 6, 5, 14.4, .22), mat('stalk', '#8a7a5a', '#b7a684', 3))
def bush(x, z, r, cs, n=2600, coll=near, ls=.06, flower=None):
    y = height(x, z); u = R.normal(0, 1, (n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; pts = u * r * R.uniform(.72, 1.05, (n, 1)) * [1.15, .85, 1]; pts = pts[pts[:, 1] > -.3 * r] + [x, y + r * .45, z]; put(leaves(pts, ls), mat('bush', cs, None, 4, trans=.3, snow=W), coll)
    if flower: k = pts[R.integers(0, len(pts), 130)]; put(leaves(k + (k - [x, y + r * .45, z]) * .08, .05), mat('fl', flower, None, 1, trans=.3), coll)
for x, z, r, fl in ((2.35, -6.4, .62, {'spring': '#f4e06a', 'summer': '#7f6fc4', 'autumn': '#c9572a'}.get(s)), (3.0, -7.2, .75, None), (1.75, -6.0, .36, {'spring': '#f7f3ea', 'summer': '#f0eef6', 'autumn': '#dba236'}.get(s)), (-3.7, -7.4, .7, {'spring': '#d984a8', 'summer': '#ef9db4'}.get(s))): bush(x, z, r, P['hedge'], 2600, near, .055, fl)
# dry stone wall and gate
st = mat('stone', '#8f8a7e', '#b3ac9c', 2.5, snow=W, bump=.8); q = []
for row in range(5):
    x = -13.
    while x < 13:
        w = R.uniform(.22, .55)
        if not (1.0 < x + w / 2 < 2.35): z = -14.6; q.append(box(w * .97, .155, .34, .03, 1, m='g').rot(z=R.normal(0, .02)).move(x + w / 2, float(height(np.array(x), np.array(z))) - .1 + row * .15, z + R.normal(0, .015)))
        x += w
put(join(q), st); wood = mat('gate', '#e8e4da' if not W else '#7d8a86', None, 4, snow=W); yb = float(height(np.array(1.7), np.array(-14.6))); q = [box(.07, .95, .06, .01, 1, m='g').move(x, yb, -14.6) for x in (1.06, 2.3)] + [box(1.2, .07, .03, .008, 1, m='g').move(1.68, yb + y, -14.6) for y in (.12, .34, .56, .8)] + [box(1.32, .06, .025, .008, 1, m='g').rot(z=.5).move(1.68, yb + .42, -14.57)]; put(join(q), wood)
# round trees and hedgerows in the fields
def round_tree(c, c2, n=2600): u = R.normal(0, 1, (n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; pts = u * R.uniform(.6, 1.05, (n, 1)) * (1 + .18 * np.sin(u[:, :1] * 5) * np.cos(u[:, 1:2] * 6)); pts[:, 1] = pts[:, 1] * .95 + 1.25; q = put(leaves(pts, .11), mat('rt', c, c2, 1.2, trans=.25)); put_t = tube([(0, -.3, 0), (0, .9, 0)], .07, 6, m='g'); return q
def bare_tree(): o = []; grow(np.array([0, 0, 0.]), np.array([0, 1, 0.]), .75, .05, 4, o, [], .4); return put(join(o), bark)
T = [bare_tree() for _ in range(3)] if W else [round_tree(P['tree'], c) for c in (P['hedge'], P['hill'], P['leaf'][0] if s == 'autumn' else P['tree'])]
for t in T: t.location = (0, 0, -60)
for i in range(120):
    d = R.uniform(24, 57); x = R.uniform(-.75, .75) * d
    if d < 44 and abs(x) < d * .3 or d > 50 and x > 2: continue
    k = R.uniform(.5, 1.05); inst(T[i % 3], x, float(height(np.array(x), np.array(-d))) - .15, -d, k, R.uniform(0, 6))
for i in range(260): x = R.uniform(-150, 150); inst(T[i % 3], x, -7.7 + R.uniform(0, 3.5), -R.uniform(184, 194), R.uniform(2.2, 4.6), R.uniform(0, 6))
con = mat('fir', '#2f4634', '#3d5a3f', 3, snow=W); F = put(lathe([(0, 0), (.1, .1), (.42, .25), (.2, .7), (.34, .75), (.13, 1.2), (.24, 1.25), (0, 2)], 14, m='g'), con); F.location = (0, 0, -60)
for i in range(26): d = R.uniform(34, 57); x = (-1) ** i * R.uniform(.12, .5) * d; inst(F, x, float(height(np.array(x), np.array(-d))) - .1, -d, R.uniform(1.2, 2.6), 0)
# village by the water
wall = [mat(f'w{i}', c) for i, c in enumerate(('#efe9dc', '#e3c9a8', '#d9d4cc', '#e6b9a0'))]; roof = [mat(f'r{i}', c, None, 5, snow=W) for i, c in enumerate(('#5a5e68', '#8a4a38', '#6b5a4c'))]; glow = mat('glow', '#2c3138', emit=1)
for i, (x, d, k) in enumerate(((9, 55, 1.1), (13.5, 57, 1.25), (17.5, 54, 1), (21, 57.5, 1.3), (5.6, 58.5, .95), (-12, 57, 1.1), (-16, 55, 1.2), (24.5, 55, 1.1), (15.4, 60.5, 1.1), (10.8, 60, 1), (-9, 60, .9))):
    y = float(height(np.array(x), np.array(-d))); w, h, l = 2.6 * k, 1.9 * k, 2.0 * k; rot = (i % 3 - 1) * .25; mk = lambda q: q.rot(y=rot).move(x, y - .3, -d); put(mk(box(w, h + .3, l, 0, m='g')), wall[i % 4]); e = .2; hh = 1.25 * k; rf = M([(-w / 2 - e, h, l / 2 + e), (w / 2 + e, h, l / 2 + e), (w / 2 + e, h, -l / 2 - e), (-w / 2 - e, h, -l / 2 - e), (-w / 2 - e, h + hh, 0), (w / 2 + e, h + hh, 0)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], m='g').move(0, .3); put(mk(rf), roof[i % 3]); put(mk(box(.35, .9, .35, 0, m='g').move(w * .3, h + hh * .6 + .3, 0)), roof[2])
    for wx in (-.3, .08, .34): put(mk(box(.36 * k, .5 * k, .04, 0, m='g').move(wx * w, .3 + h * .42, l / 2 + .01)), glow)
bell = 13.; put(box(1.3, 6.2, 1.3, 0, m='g').move(-13.6, float(height(np.array(-13.6), np.array(-59))) - .2, -59), wall[2]); put(lathe([(1.0, 0), (0, 3.2)], 4, m='g').rot(y=np.pi / 4).move(-13.6, float(height(np.array(-13.6), np.array(-59))) + 6, -59), roof[0])
lan = np.array([1.0, yb + 1.05, -14.55]); put(box(.13, .2, .13, .01, 1, m='g').move(*lan), glow)
# ---- camera: a fixed eye in the room, looking out through the glass ----
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; co.location = (0, -3.6, 1.4); co.rotation_euler = (np.pi / 2, 0, 0); c.sensor_width = 36; c.lens = 36 / (2.5 / 3.7); c.shift_y = (1.6 - 1.4) / 2.5; c.clip_end = 2000
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); sun = bpy.data.lights.new('s', 'SUN'); so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so); sun.angle = .03
sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.resolution_x = sc.render.resolution_y = SZ; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
LAY = {l.name: l for l in sc.view_layers[0].layer_collection.children}
def shot(layer, state, spp):
    if ONLY and f'{layer}-{state}' not in ONLY: return
    for n in ('far', 'near'): LAY[n].holdout = False; LAY[n].exclude = False
    for ob in near.objects: ob.visible_camera = layer == 'near'
    LAY['far'].exclude = False
    for ob in far.objects: ob.visible_camera = layer == 'far'
    bg.inputs[1].default_value = 1 if state == 'sky' else 0; sun.energy = np.pi if state in ('am', 'pm') else 0; d = {'am': (-.8, .52, -.5), 'pm': (.85, .42, -.5)}.get(state, (0, 1, 0)); so.rotation_euler = mathutils.Vector((-d[0], d[2], -d[1])).to_track_quat('-Z', 'Y').to_euler()
    for m in bpy.data.materials:
        if m.get('emit'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3 if state == 'lit' else 0
    sc.cycles.samples = spp; sc.render.filepath = f'{OUT}/{s}-{layer}-{state}.exr'; bpy.ops.render.render(write_still=True)
shot('far', 'sky', 40); shot('far', 'am', 32); shot('far', 'pm', 32); shot('far', 'lit', 48); shot('near', 'sky', 48); shot('near', 'am', 40); shot('near', 'pm', 40); 
if not ONLY or 'far-z' in ONLY:   # how far away everything is, so mist can sit between things
    for m in bpy.data.materials:
        nt = m.node_tree; c = nt.nodes.new('ShaderNodeCameraData'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(c.outputs['View Distance'], e.inputs['Strength']); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    sc.cycles.use_denoising = False; ONLY = None; shot('far', 'z', 4)
print('DONE', s)
