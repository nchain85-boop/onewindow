"""Bake one season: python bake.py winter OUT [size]. Writes the meshes, and the light that has bounced, one map for each source of light."""
import sys, json, gzip, time, numpy as np, bpy, mathutils
from collections import defaultdict
from kit import *; import room
s, OUT = sys.argv[1:3]; SZ = int(sys.argv[3]) if len(sys.argv) > 3 else 1024; t0 = time.time(); clear()
PLANT = {'petal', 'leaf', 'bark', 'berry'}; report = []
r, g, hp, A = room.build(s)
def normals(q):
    """Smooth across gentle edges only, measured on welded points so texture seams stay invisible."""
    tri = [(f, np.array(f)) for f in q.f]; _, weld = np.unique(np.round(q.v, 6), axis=0, return_inverse=True); weld = weld.ravel(); fn = []
    for f, a in tri:
        p = q.v[a]; n = np.zeros(3)
        for i in range(1, len(a) - 1): n += np.cross(p[i] - p[0], p[i + 1] - p[0])
        fn.append(n)
    fn = np.array(fn); un = fn / (np.linalg.norm(fn, axis=1)[:, None] + 1e-20); at = defaultdict(list)
    for i, (f, a) in enumerate(tri):
        for k in a: at[weld[k]].append(i)
    c = np.cos(np.radians(q.smooth)); out = []
    for i, (f, a) in enumerate(tri):
        o = []
        for k in a: j = np.array(at[weld[k]]); j = j[un[j] @ un[i] >= c - 1e-6] if q.smooth < 180 else j; n = fn[j].sum(0); L = np.linalg.norm(n); o.append(n / L if L > 1e-20 else un[i])
        out.append(np.array(o))
    return out
def righted(q):
    """Nothing may be inside out: closed shapes must hold positive volume, one connected piece at a time."""
    _, w = np.unique(np.round(q.v, 6), axis=0, return_inverse=True); w = w.ravel(); par = np.arange(w.max() + 1)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for f in q.f:
        a = find(w[f[0]])
        for k in f[1:]: par[find(w[k])] = a
    comp = defaultdict(list); [comp[find(w[f[0]])].append(i) for i, f in enumerate(q.f)]
    for ids in comp.values():
        E = defaultdict(int); vol = 0; c = q.v[list(q.f[ids[0]])].mean(0)
        for i in ids:
            f = q.f[i]; p = q.v[list(f)] - c
            for a, b in zip(f, f[1:] + f[:1]):
                if w[a] != w[b]: E[(w[a], w[b])] += 1
            for k in range(1, len(f) - 1): vol += p[0] @ np.cross(p[k], p[k + 1])
        if all(E.get((b, a), 0) == n for (a, b), n in E.items()):
            if vol < 0:
                report.append((q.node or q.m, len(ids)))
                for i in ids: q.f[i] = q.f[i][::-1]
        elif q.m == 'plaster' or (q.m == 'paint' and len(q.f) == 1):
            f = q.f[ids[0]]; p = q.v[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]); eye = np.array([0, 1.5, 2.2]) if abs(p[:, 0]).max() > 1.2 else np.array([0, 1.5, .5])
            if n @ (eye - p.mean(0)) < 0:
                report.append(('wall', len(ids)))
                for i in ids: q.f[i] = q.f[i][::-1]
for q in r + g: righted(q)
print('turned the right way out:', report)
# ---- probes: small white balls that measure the light where moving or fiddly things are ----
balls = []
for n, p in (('vase', (-.42, 1.25, .045)), ('air', (.45, .95, .3)), ('cord', (.565, 1.6, .2))): b = lathe([(0, -.012), (.006, -.0104), (.0104, -.006), (.012, 0), (.0104, .006), (.006, .0104), (0, .012)], 12, '#ffffff', 'probe').move(*p); b.node = 'probe-' + n; balls.append(b)
W = lambda q: {'plaster': .55, 'iron': .45, 'bark': .5, 'stonework': .4, 'wool': 1.25, 'fur': 1.6, 'cotton': 1.2, 'linen': 1.0, 'sheer': .7, 'drape': .7, 'probe': 2, 'snow': .5, 'page' + 'L': 1.2, 'pageR': 1.2}.get(q.m, .8) * (.45 if q.m == 'wood' and q.v[:, 1].max() < .1 else 1) * (1.5 if q.m == 'wood' and .5 < q.v[:, 1].mean() < .9 else 1) * (.6 if q.m == 'paint' and q.v[:, 1].mean() < .5 else 1)
def simple(name, thru): m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; d = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(a.outputs[0], d.inputs[0]); o = d.outputs[0]; \
    [None for _ in [0] if thru]; return m, nt, a, o
def bmat(kind):
    m, nt, a, o = simple(kind, 0)
    if kind == 'thru': t = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(a.outputs[0], t.inputs[0]); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .5; nt.links.new(o, x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); o = x.outputs[0]
    nt.links.new(o, nt.nodes['Material Output'].inputs[0]); return m
BM = {k: bmat(k) for k in ('solid', 'thru')}
def group(ms, name):
    obs = []
    for i, q in enumerate(ms):
        p = q.copy()
        if q.node == 'liquid': f = A['fill']; k = .8; p.v = p.v * [f[0] + (f[2] - f[0]) * k, 1, f[0] + (f[2] - f[0]) * k] + np.array(A['cup']) + [0, f[1] + (f[3] - f[1]) * k, 0]
        if q.node == 'bead': p.v = p.v + [0, 0, .3]   # it slides, so its shadow must not be baked into one place
        o = give(p, name); me = o.data; q.nm = getattr(q, 'nm', None) or normals(q); n = np.vstack(q.nm); me.normals_split_custom_set(B(n).tolist()); me.materials.clear(); me.materials.append(BM['thru' if q.m in ('sheer', 'shade', 'petal', 'leaf') else 'solid']); u = me.uv_layers.new(name='light'); me.uv_layers.active = u; obs.append(o); q.nl = len(me.loops)
    big = [o for o, q in zip(obs, ms) if q.m not in PLANT]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in big]; bpy.context.view_layer.objects.active = big[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(72), island_margin=0, area_weight=.4); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o, q in zip(obs, ms):
        if q.m in PLANT: continue
        u = o.data.uv_layers['light'].data; a = np.empty(len(u) * 2, 'f4'); u.foreach_get('uv', a); u.foreach_set('uv', a * W(q))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0028 if name == 'set' else .004); bpy.ops.object.mode_set(mode='OBJECT')
    for o, q in zip(obs, ms):
        u = o.data.uv_layers['light'].data; a = np.empty(len(u) * 2, 'f4'); u.foreach_get('uv', a); q.ul = a.reshape(-1, 2) if q.m not in PLANT else np.zeros((len(u), 2)); assert len(q.ul) == sum(map(len, q.f)), (q.m, len(q.ul))
    plants = [o for o, q in zip(obs, ms) if q.m in PLANT]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in big]; bpy.context.view_layer.objects.active = big[0]; bpy.ops.object.join(); return bpy.context.view_layer.objects.active, plants
# ---- leave out what can never be seen from the room (it still blocks light in Blender) ----
from mathutils.bvhtree import BVHTree
V, F, n = [], [], 0
for q in r:
    if q.m in PLANT or q.node: continue
    V += q.v.tolist(); F += [tuple(i + n for i in f) for f in q.f]; n += len(q.v)
tree = BVHTree.FromPolygons(V, F); EYES = [mathutils.Vector(e) for e in [(x, y, z) for x in (-1.2, -.35, .35, 1.2) for y in (.75, 1.4, 1.95) for z in (1.6, 3.6)] + [(0, 1.0, 1.1), (.5, .95, .9), (-.5, .95, .9), (0, 3.0, 1.3)]]; hidden = []; cut = 0
for q in r + g:
    q.nm = normals(q)
    if q.m in PLANT or q.node or q.m in ('page', 'snow', 'cotton', 'wool', 'brass'): continue
    keep = []
    for f, nn in zip(q.f, q.nm):
        p = q.v[list(f)]; c = p.mean(0); fnm = nn.mean(0); pts = [c, *(c + (p - c) * .95), *(c + (p - c) * .5)]; ok = False
        if np.ptp(p, axis=0).max() > .12: w = np.random.default_rng(1).dirichlet(np.full(len(p), .6), 40); pts += list(w @ p * .998 + c * .002)
        for e in EYES:
            if (np.array(e) - c) @ fnm < -1e-3: continue
            for a in pts:
                a = mathutils.Vector(a + fnm * 5e-4); d = a - e; L = d.length; h = tree.ray_cast(e, d / L, L - 2e-3)
                if h[0] is None: ok = True; break
            if ok: break
        keep.append(ok)
    if not all(keep): cut += keep.count(False); h = q.copy(); h.f = [f for f, k in zip(q.f, keep) if not k]; hidden.append(h); q.f = [f for f, k in zip(q.f, keep) if k]; q.nm = [f for f, k in zip(q.nm, keep) if k]
r = [q for q in r if q.f]; hp += hidden; print('never seen:', cut, 'faces left out', round(time.time() - t0), 's')
S, SP = group(r + balls, 'set'); parts = {}
gset = {}; [gset.setdefault(q.node if q.node in ('blanket', 'candle', 'tin', 'pot') else 'cup', []).append(q) for q in g]
G, GP = group(g, 'goods')
shade = {k: [give(q, 'sh-' + k) for q in v if q.node != 'liquid'] for k, v in gset.items()}   # copies used only to find where each thing rests
for v in shade.values():
    for o in v: o.hide_render = True
for q in hp: o = give(q, 'help'); o.data.materials.clear(); o.data.materials.append(BM['solid'])
print('laid out', round(time.time() - t0), 's')
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.max_bounces = 7; cy.diffuse_bounces = 7; cy.sample_clamp_indirect = 6; cy.use_adaptive_sampling = False
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -.25; mp.inputs[2].default_value = .25; nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); lo = srgb({'spring': '#9aa86a', 'summer': '#a3a45e', 'autumn': '#9d8450', 'winter': '#e4eaf0'}[s]) * .8; rp.color_ramp.elements[0].color = (*lo, 1); rp.color_ramp.elements[1].color = (1, 1, 1, 1)
def lamp(kind, p, col=(1, 1, 1), size=.03): d = bpy.data.lights.new('l', kind); d.color = col; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = (p[0], -p[2], p[1]); d.energy = 0; (setattr(d, 'shadow_soft_size', size) if kind == 'POINT' else None); return o
look = lambda o, d: setattr(o, 'rotation_euler', mathutils.Vector((d[0], -d[2], d[1])).to_track_quat('-Z', 'Y').to_euler())
fill = lamp('AREA', (.3, 1.9, 4.1)); fill.data.shape = 'RECTANGLE'; fill.data.size = 2.4; fill.data.size_y = 1.7; look(fill, (0, -.12, -1)); sun = lamp('SUN', (0, 3, 0)); sun.data.angle = .02
L1 = lamp('POINT', A['lamp'], size=.022); L2 = lamp('POINT', (-1.5, 2.0, 3.0), size=.2); C1 = lamp('POINT', np.array(A['flame']) + [0, .016, 0], size=.006); F1 = lamp('POINT', np.array(A['fire']) + [0, .1, .03], size=.06); F2 = lamp('POINT', np.array(A['fire']) + [0, .12, .24], size=.06)
SUN = {'am': (-.8, .52, -.5), 'pm': (.85, .42, -.5)}
def setup(st):
    bg.inputs[1].default_value = 1 if st == 'sky' else 0; fill.data.energy = 48 if st == 'sky' else 0; sun.data.energy = np.pi if st in SUN else 0
    if st in SUN: look(sun, -np.array(SUN[st]))
    L1.data.energy = 12 if st == 'lamp' else 0; L2.data.energy = 26 if st == 'lamp' else 0; C1.data.energy = 1.2 if st == 'candle' else 0; F1.data.energy = 5 if st == 'fire' else 0; F2.data.energy = 7 if st == 'fire' else 0
def target(o, size):
    im = bpy.data.images.new('b', size, size, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'
    for m in BM.values():
        n = m.node_tree.nodes.get('T') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'T'; n.image = im; m.node_tree.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active = o.data.uv_layers['light']; return im
import oidn
def clean(a):
    """Take the grain out. The denoiser expects ordinary pictures, so the light is squeezed first and let out after."""
    k = max(1e-5, float(np.percentile(a, 99.9)) * 1.6); q = np.ascontiguousarray(np.sqrt(np.clip(a / k, 0, 1)), 'f4'); out = np.zeros_like(q); h, w = q.shape[:2]
    d = oidn.NewDevice(); oidn.CommitDevice(d); f = oidn.NewFilter(d, 'RT'); oidn.SetSharedFilterImage(f, 'color', q, oidn.FORMAT_FLOAT3, w, h); oidn.SetSharedFilterImage(f, 'output', out, oidn.FORMAT_FLOAT3, w, h); oidn.CommitFilter(f); oidn.ExecuteFilter(f); assert out.any() or not a.any(), oidn.GetDeviceError(d); oidn.ReleaseFilter(f); oidn.ReleaseDevice(d); return out ** 2 * k
def bake(o, size, kind, spp, passes=None):
    im = target(o, size); cy.samples = spp; sc.render.bake.margin = 6
    if kind == 'AO': bpy.ops.object.bake(type='AO')
    else: bpy.ops.object.bake(type='DIFFUSE', pass_filter=passes)
    a = np.empty(size * size * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(size, size, 4)[::-1, :, :3].copy()
from PIL import Image
meta = {'season': s, 'places': A, 'light': {}, 'probes': {}, 'meshes': []}
for o in SP + GP: o.visible_shadow = True
for gp, o, size in (('set', S, SZ), ('goods', G, SZ // 2)):
    G.hide_render = gp == 'set'
    for st in ('sky', 'am', 'pm', 'lamp', 'candle', 'fire'):
        t = time.time(); setup(st); a = bake(o, size, 'DIFFUSE', 64 if st in ('sky', 'lamp') else 48, {'INDIRECT'} if st in SUN else {'DIRECT', 'INDIRECT'}); raw = a; a = clean(a); k = max(1e-4, float(np.percentile(a.max(-1)[a.max(-1) > 0], 99.6))); k = min(k, 1.4); meta['light'][f'{gp}-{st}'] = round(k, 5)
        Image.fromarray((np.sqrt(np.clip(a / k, 0, 1)) * 255 + .5).astype('u1')).save(f'{OUT}/{s}-{gp}-{st}.png'); print(gp, st, round(k, 3), round(time.time() - t, 1), 's', flush=True)
        if gp == 'set':
            for b in balls:
                acc = np.zeros((6, 3)); wt = np.zeros(6); nn = np.vstack(b.nm); px = np.clip((b.ul * [size, size]).astype(int), 0, size - 1); col = raw[size - 1 - px[:, 1], px[:, 0]]
                for i, d in enumerate(np.vstack([np.eye(3), -np.eye(3)])[[0, 3, 1, 4, 2, 5]]): w = np.clip(nn @ d, 0, 1) ** 3; acc[i] = (col * w[:, None]).sum(0) / w.sum()
                meta['probes'].setdefault(b.node[6:], {})[st] = np.round(acc, 4).tolist()
# ---- where each thing rests ----
G.hide_render = True; setup('none'); wd.light_settings.distance = .22; base = clean(bake(S, SZ // 2, 'AO', 48)); ch = {}
for k, v in shade.items():
    for o in v: o.hide_render = False
    ch[k] = np.where(base[..., 0] < .06, 1, np.clip(clean(bake(S, SZ // 2, 'AO', 48))[..., 0] / np.maximum(base[..., 0], .03), 0, 1))
    for o in v: o.hide_render = True
enc = lambda *q: Image.fromarray((np.stack([np.clip(1 - (1 - c) * 1.0, 0, 1) for c in q], -1) * 255).astype('u1'))
enc(ch['candle'], ch['cup'], ch['blanket']).save(f'{OUT}/{s}-rest1.png'); enc(ch['pot'], ch['tin'], np.ones_like(ch['tin'])).save(f'{OUT}/{s}-rest2.png')
# ---- pack the meshes ----
bag = defaultdict(list); [bag[(gp, q.node, q.m)].append(q) for gp, l in (('set', r), ('goods', g)) for q in l]; blob = bytearray()
def add(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(np.ascontiguousarray(a).tobytes()); return o
for (gp, node, m), qs in bag.items():
    rows, tris, seen, sk = [], [], {}, []
    for qi, q in enumerate(qs):
        at = 0; bone = getattr(q, 'w', None)
        for f, n in zip(q.f, q.nm):
            c = []
            for k, i in enumerate(f):
                u = q.uv[i] if q.uv is not None else (0, 0); key = (qi, i, *np.round(n[k], 3), *np.round(q.ul[at + k], 5))
                if key not in seen: seen[key] = len(rows); rows.append((*q.v[i], *n[k], *u, *q.ul[at + k], *q.c[i], q.vid[i] if q.vid is not None else -1)); bone is not None and sk.append((q.fur[i], *bone[i]))
                c.append(seen[key])
            at += len(f)
            for k in range(1, len(c) - 1):
                if len({c[0], c[k], c[k + 1]}) == 3: tris.append((c[0], c[k], c[k + 1]))
    a = np.array(rows, 'f8'); T = np.array(tris, 'u4'); lo, hi = a[:, :3].min(0), a[:, :3].max(0); sp = np.maximum(hi - lo, 1e-6); w = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
    uvlo = a[:, 6:8].min(0); uvs = np.maximum(a[:, 6:8].max(0) - uvlo, 1e-6)
    e = dict(g=gp, node=node, m=m, n=len(a), i=T.size, lo=lo.round(5).tolist(), sp=sp.round(6).tolist(), ulo=uvlo.round(5).tolist(), us=uvs.round(5).tolist())
    e['p'] = add(np.c_[((a[:, :3] - lo) / sp * 65535 + .5), np.zeros(len(a))].astype('u2')); e['q'] = add(np.c_[np.round(a[:, 3:6] * 127), np.zeros(len(a))].astype('i1')); e['u'] = add(((a[:, 6:8] - uvlo) / uvs * 65535 + .5).astype('u2')); e['b'] = add((np.clip(a[:, 8:10], 0, 1) * 65535 + .5).astype('u2')); e['c'] = add(np.c_[w(a[:, 10:13]) * 255 + .5, np.full(len(a), 255)].clip(0, 255).astype('u1'))
    if a[0, 13] >= 0: e['v'] = add(a[:, 13].astype('f4'))
    if sk:
        k = np.array(sk); wq = np.round(k[:, 1:] * 255); wq[np.arange(len(wq)), wq.argmax(1)] += 255 - wq.sum(1); assert (wq.sum(1) == 255).all() and wq.min() >= 0; e['w'] = add(np.c_[wq[:, :4]].astype('u1')); e['w2'] = add(np.c_[wq[:, 4:6], k[:, 0] * 255, np.zeros(len(k))].astype('u1'))
    e['x'] = add(T.astype('u2' if len(a) < 65536 else 'u4').ravel()); e['xw'] = 2 if len(a) < 65536 else 4; meta['meshes'].append(e)
gzip.open(f'{OUT}/{s}.bin.gz', 'wb', 9).write(bytes(blob)); json.dump(meta, open(f'{OUT}/{s}.json', 'w'), separators=(',', ':')); print('DONE', s, len(blob) >> 10, 'KB', sum(e['n'] for e in meta['meshes']), 'verts', sum(e['i'] for e in meta['meshes']) // 3, 'tris', round(time.time() - t0), 's')
