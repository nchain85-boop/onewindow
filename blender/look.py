"""A quick look at one season, straight from Blender: python look.py winter night out.png [w h] """
import sys, numpy as np, bpy, mathutils
from kit import *; import room
s, when, out = sys.argv[1:4]; w, h = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (960, 540); cam = sys.argv[6] if len(sys.argv) > 6 else ''
clear(); r, g, hp, A = room.build(s); n = 0
for q in r + g + hp:
    if q.node == 'liquid': f = A['fill']; q.v = q.v * [f[2], 1, f[2]] + np.array(A['cup']) + [0, f[3], 0]
    if q.m.startswith('page'): q.m = 'paper'
    give(q, f'm{n}'); n += 1
print('verts', sum(len(q.v) for q in r + g), 'pieces', len(r + g))
sc = bpy.context.scene; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; day = when == 'day'
bg.inputs[0].default_value = (.75, .87, 1, 1) if day else (.03, .05, .12, 1); bg.inputs[1].default_value = 2.2 if day else .5
def light(kind, loc, e, col, size=.05, rot=None):
    d = bpy.data.lights.new('l', kind); d.energy = e; d.color = col; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = (loc[0], -loc[2], loc[1])
    if kind == 'SUN': d.angle = .02; o.rotation_euler = mathutils.Vector((-loc[0], loc[2], -loc[1])).to_track_quat('-Z', 'Y').to_euler()
    else: d.shadow_soft_size = size
if day: light('SUN', (-.5, .75, -.8), 5, (1, .85, .65))
else: light('POINT', A['lamp'], 40, (1, .72, .42), .03); light('POINT', np.array(A['flame']) + [0, .02, 0], 3, (1, .6, .28), .008); light('POINT', np.array(A['fire']) + [0, .12, .05], 40, (1, .45, .15), .06)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; e = np.array([-.1, 1.42, 3.6]); t = np.array([-.1, 1.38, .3]); c.lens_unit = 'FOV'; c.angle = 2 * np.arctan(2.05 / 3.0)
if w < h: e[0] = t[0] = 0; t[1] = e[1] = 1.55; c.angle = 2 * np.arctan(1.52 / 3.3)
if cam: v = [float(q) for q in cam.split(',')]; e, t = np.array(v[:3]), np.array(v[3:6]); c.angle = v[6]
co.location = (e[0], -e[2], e[1]); d = t - e; co.rotation_euler = mathutils.Vector((d[0], -d[2], d[1])).to_track_quat('-Z', 'Y').to_euler(); c.clip_start = .01
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .6 if day else 1.2; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
