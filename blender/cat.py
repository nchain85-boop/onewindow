"""A cat asleep in a circle. Built as one soft solid, then skinned to five small bones so it can breathe and dream."""
import numpy as np
from skimage.measure import marching_cubes
from kit import M, srgb
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ell(P, c, r, yaw=0, pit=0):
    q = P - np.array(c); cy, sy = np.cos(yaw), np.sin(yaw); x, z = q[..., 0] * cy - q[..., 2] * sy, q[..., 0] * sy + q[..., 2] * cy; y = q[..., 1]
    cp, sp = np.cos(pit), np.sin(pit); y, z = y * cp - z * sp, y * sp + z * cp
    k = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); return (k - 1) * min(r)
def cap(P, a, b, ra, rb):
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
arc = lambda a, r, y: (np.cos(a) * r, y, np.sin(a) * r * .86)
HEAD = np.array([-.012, .078, .118]); YAW = -.22
def build():
    h = .0054; ax = [np.arange(-.225, .226, h), np.arange(-.01, .2, h), np.arange(-.19, .216, h)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); parts = {}
    # the spine runs round from the hips on the right, over the back, to the shoulders on the left
    A = np.radians(np.linspace(20, -200, 13)); body = None
    for i in range(12):
        t = (i + .5) / 12; r = .066 + .02 * np.sin(min(1, t * 1.35) * np.pi) - .014 * t; d = cap(P, arc(A[i], .115, r * .9), arc(A[i + 1], .115, r * .9), r, r); body = d if body is None else smin(body, d, .025)
    body = smin(body, ell(P, (.0, .045, -.01), (.1, .05, .08)), .03)
    body = smin(body, cap(P, (-.1, .05, .02), (-.05, .056, .078), .05, .04), .03)            # neck and shoulder
    haunch = ell(P, (.105, .06, .035), (.066, .062, .07), .3); body = smin(body, haunch, .012)
    paw = np.minimum(cap(P, (-.085, .022, .125), (.03, .021, .158), .021, .0185), cap(P, (.125, .02, .085), (.075, .018, .142), .021, .018))
    H = HEAD; head = ell(P, H, (.057, .046, .05), YAW, .22); head = smin(head, ell(P, H + (-.030, -.012, .012), (.024, .024, .024)), .014); head = smin(head, ell(P, H + (.034, -.012, .022), (.024, .024, .024)), .014); m = H + np.array([.010, -.016, .046])
    for s in (-1, 1): head = smin(head, ell(P, m + (s * .0125, 0, -s * .003), (.0165, .013, .014)), .006)
    ears = []
    for s in (-1, 1):
        b = H + np.array([s * .034, .026, -.006 + s * .008]); tip = b + np.array([s * .016, .042, -.004]); e = cap(P, b, tip, .021, .0035)
        c = b + np.array([s * .005 + .003, .018, .0185]); e = np.maximum(e, -(np.linalg.norm((P - c) * [1, .66, 1], axis=-1) - .0135)); ears.append(e)
    ta = np.radians(np.linspace(8, 78, 9)); tail = None                                       # the tail wraps the front of the haunch
    for i in range(8): t = i / 8; q = lambda k: (np.cos(ta[k]) * .187, .024 + .002 * k, np.sin(ta[k]) * .178); d = cap(P, q(i), q(i + 1), .0235 - .005 * t, .0235 - .005 * (t + .12)); tail = d if tail is None else np.minimum(tail, d)
    D = smin(body, paw, .01); D = smin(D, head, .009); D = smin(D, np.minimum(*ears), .007); D = smin(D, tail, .006); D = np.maximum(D, -(P[..., 1] - .003))
    v, f, n, _ = marching_cubes(D, 0, spacing=(h,) * 3); org = np.array([a[0] for a in ax])
    from scipy.ndimage import map_coordinates
    at = lambda F: map_coordinates(F, (v / h).T, order=1); ds = {'head': at(head), 'tail': at(tail), 'earL': at(ears[0]), 'earR': at(ears[1]), 'paw': at(paw), 'body': at(body)}; v = v + org
    f = f[:, ::-1]; c = v[f]; vol = np.einsum('ij,ij->i', c[:, 0], np.cross(c[:, 1], c[:, 2])).sum()
    if vol < 0: f = f[:, ::-1]
    # ---- bones: body, breath, head, left ear, right ear, tail tip ----
    k = lambda d, w: np.exp(-np.clip(d, 0, None) / w); ang = np.degrees(np.arctan2(v[:, 2] / .86, v[:, 0])) % 360; W = np.zeros((len(v), 6))
    W[:, 1] = np.clip(v[:, 1] / .13, 0, 1) * k(ds['body'], .01) * np.clip(1 - np.linalg.norm(v - HEAD, axis=1) / .075, 0, 1).__rsub__(1)
    W[:, 2] = k(ds['head'], .006) * (ds['head'] < ds['body']) ; W[:, 3] = 3 * k(ds['earL'], .003) * (v[:, 1] > HEAD[1] + .036); W[:, 4] = 3 * k(ds['earR'], .003) * (v[:, 1] > HEAD[1] + .036)
    W[:, 5] = 2 * k(ds['tail'], .004) * np.clip((ang - 45) / 30, 0, 1) * (ang < 120) * (ds['tail'] < ds['body']); W[:, 0] = np.clip(1 - W[:, 1:].sum(1), 0, 1) + 1e-4; W /= W.sum(1, keepdims=True)
    # ---- coat: silver tabby with a white bib, socks and tail tip ----
    R = np.random.default_rng(3); base, dark, white, pink = srgb('#a39c92'), srgb('#4c4743'), srgb('#efeae2'), srgb('#c98d84'); mix = lambda a, b, t: a + (b - a) * t[:, None]
    rad = np.hypot(v[:, 0], v[:, 2] / .86); wob = .5 * np.sin(rad * 60 + v[:, 1] * 30); st = np.clip(np.sin(np.radians(ang) * 11 + wob * 1.5) * 1.8 - .5, 0, 1) * np.clip(v[:, 1] / .05, 0, 1); C = mix(np.tile(base, (len(v), 1)), dark, st * .75 * (ds['body'] < .004)); spine = np.exp(-((rad - .118) / .014) ** 2) * (v[:, 1] > .1); C = mix(C, dark, spine * .6)
    C = mix(C, dark, (ds['tail'] < .003) * np.clip(np.sin(np.radians(ang) * 14) * 2, 0, 1) * .7); C = mix(C, white, (ds['tail'] < .003) * np.clip((ang - 62) / 6, 0, 1) * (ang < 120)); C = mix(C, white, np.clip(1 - ds['paw'] / .004, 0, 1) * (ds['paw'] < ds['body'] + .002))
    q = v - HEAD; cy, sy = np.cos(YAW), np.sin(YAW); x, z = q[:, 0] * cy - q[:, 2] * sy, q[:, 0] * sy + q[:, 2] * cy; hd = (ds['head'] < .003).astype(float) * (z > -.03)
    C = mix(C, white, hd * np.clip((z - .034) / .008, 0, 1) * np.clip(1 - (np.abs(x) - .017) / .01, 0, 1) * (q[:, 1] < .004)); C = mix(C, dark, hd * (np.abs(np.abs(x) - .013) < .0035) * (q[:, 1] > .016) * .8)
    for s in (-1, 1): # shut eyes
        ex, ez = x - s * .0255, z; e = hd * (np.abs(q[:, 1] - (.004 - 9 * (ex) ** 2 * 1.6)) < .0027) * (np.abs(ex) < .0125) * (z > .02); C = mix(C, srgb('#1c1715'), e * 1.0)
    C = mix(C, pink, hd * (np.hypot(x - .0, (q[:, 1] + .006) * 1.3) < .0062) * (z > .05)); fur = np.clip(1 - hd * (np.hypot(x, q[:, 1] + .006) < .008) * (z > .04), 0, 1) * (1 - .6 * np.maximum(ds['earL'] < .003, ds['earR'] < .003)) * (1 - .45 * hd); fur *= np.clip(v[:, 1] / .012, 0, 1)
    m = M(v, f, None, C, 'fur', 'cat', 180); m.uv = np.stack([np.radians(ang) * .11, v[:, 1] + rad], 1); m.w = W; m.fur = fur; return m
if __name__ == '__main__': m = build(); print(len(m.v), len(m.f), np.ptp(m.v, axis=0), abs(m.w.sum(1) - 1).max())
