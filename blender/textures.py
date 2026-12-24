"""Seamless close-up textures, made from maths. Red and green hold the bumps, blue holds how light or dark the material is there."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
OUT = sys.argv[1]; N = 512; R = np.random.default_rng(5); y, x = np.mgrid[0:N, 0:N] / N; T = 2 * np.pi
blur = lambda a, s: gaussian_filter(a, s, mode='wrap')
def noise(sx, sy=None): a = blur(R.normal(0, 1, (N, N)), (sy or sx, sx)); return (a - a.mean()) / a.std()
def save(name, h, tone, k): # h in pixels of height
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * k; L = np.sqrt(gx ** 2 + gy ** 2 + 1); im = np.stack([-gx / L * .5 + .5, gy / L * .5 + .5, np.clip(tone, 0, 1)], -1); Image.fromarray((im * 255 + .5).astype('u1')).save(f'{OUT}/{name}.webp', quality=88, method=6, exact=True)
# timber: long grain, a few darker rings and pores that follow them
g = noise(40, 1.2) * .5 + noise(90, 5) * .7; warp = noise(120, 30) * .035; rings = .5 + .5 * np.sin(T * (y * 9 + warp * 6 + .12 * np.sin(T * x))); pores = np.clip(noise(9, .7) - 1.5, 0, 2); save('wood', g * .3 - pores * 1.1 + rings * .4, .72 + g * .05 - rings ** 3 * .16 - pores * .12, .9)
# linen: threads over and under, some thicker than others
def weave(n, slub):
    u, v = x * n, y * n; a = .5 + .5 * np.cos(T * u); b = .5 + .5 * np.cos(T * v); over = np.sign(np.sin(np.pi * u) * np.sin(np.pi * v)); wu, wv = 1 + slub * noise(.8, 60) * .5, 1 + slub * noise(60, .8) * .5; warp, weft = (1 - a) ** .6 * wu, (1 - b) ** .6 * wv; return np.where(over > 0, warp * (.7 + .3 * b), weft * (.7 + .3 * a)), wu * .5 + wv * .5
h, w = weave(64, .3); save('linen', h * 2.2 + noise(1) * .12, .66 + h * .2 + (w - 1) * .5 + noise(30) * .025, .75)
h, w = weave(96, .12); save('cotton', h * 1.3, .74 + h * .13 + noise(40) * .02, .7)
# wool: a felted twill with loose hairs
tw = .5 + .5 * np.sin(T * (x * 34 + y * 34)); th = .5 + .5 * np.cos(T * y * 68); hairs = blur((R.random((N, N)) > .992) * 1., (.6, 7)) * 9 + blur((R.random((N, N)) > .992) * 1., (7, .6)) * 9; save('wool', tw * 1.5 + th * .5 + noise(1.6) * .35 + hairs * 1.6, .62 + tw * .14 + hairs * .16 + noise(12) * .03, .8)
# chunky knit: rows of little plaited v shapes
n = 12; u, v = (x * n) % 1, y * n * 1.2 * 10 / 10; v = y * 14; s = np.where(u < .5, -1, 1); t = np.abs(u - .5) * 2; ph = (v + t * .55) % 1; loop = np.clip(1 - ((t - .5) / .46) ** 2, 0, 1) ** .5 * np.clip(1 - ((ph - .5) / .5) ** 2, 0, 1) ** .4; ply = .5 + .5 * np.sin(T * (ph * 1.0 + t * 2.0) * 2); h = blur(loop * 9 + ply * loop * 1.1, .8); save('knit', h + noise(1.2) * .15, .42 + loop * .36 + ply * loop * .06 + noise(1.5) * .015, .55)
# lime plaster: trowel marks and cloudy paint
h = noise(26) * .9 + noise(9, 5) * .35 + noise(1.6) * .07; save('plaster', h, .8 + noise(60) * .035 + noise(16, 11) * .02, .8)
# brushed paint on timber, stoneware glaze and rough stone
save('brush', noise(46, .9) * .16 + noise(20) * .15, .86 + noise(50, 1.2) * .012, .9); sp = np.clip(noise(1.3) - 2.1, 0, 1); save('speckle', noise(14) * .3 - sp * .4, .82 - sp * .55 + noise(20) * .03, .6); h = noise(3) * .5 + noise(10) * 1.2; save('stone', h, .74 + noise(3) * .06 + noise(20) * .05, .7)
