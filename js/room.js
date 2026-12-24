// The room. Loads what Blender made, and gives it light that has bounced, sun that moves and surfaces that feel right.
import * as T from '../vendor/three.js';
const u = (value) => ({ value }), V2 = T.Vector2, V3 = T.Vector3, V4 = T.Vector4, C = T.Color;
export const STATES = ['sky', 'am', 'pm', 'lamp', 'candle', 'fire'];
/** GitHub Pages does not compress binary files, so they are stored compressed. */
export const unzip = async (url) => { const r = await fetch(url); if (!r.ok) throw new Error(`${url} ${r.status}`); return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
const loader = new T.TextureLoader();
export const tex = (url, o = {}) => loader.loadAsync(url).then((t) => { t.colorSpace = T.NoColorSpace; if (o.wrap) { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = o.aniso ?? 4; } else { t.generateMipmaps = !!o.mip; t.minFilter = o.mip ? T.LinearMipmapLinearFilter : T.LinearFilter; } return t; });

/** Shared by everything in the room. */
export const G = {
  sun: u(new V3(0, 1, 0)), sunC: u(new C(0, 0, 0)), shM: u(new T.Matrix4()), shT: u(null), shPx: u(1 / 1024), shOn: u(0), skyC: u(new C(1, 1, 1)), dayDir: u(1),
  out: u(null), rect: u(new V4()), lamp: u(new V3()), candle: u(new V3()), fire: u(new V3()), lampI: u(0), candI: u(0), fireI: u(0), time: u(0), breeze: u(null), brN: u(new V3(1, 1, 1)), wind: u(0),
  rest: u(new V4(1, 1, 1, 1)), restTin: u(1), words: u(null), wRect: u(new V4()), rRect: u(new V4()), wCut: u(new V4()), wA: u(1), paint: u(new C(1, 1, 1)), paint2: u(new C(0, 0, 0)), wGlow: u(0.1), glow: u(0), bones: u(Array.from({ length: 6 }, () => new T.Matrix4())), drift: u(1),
};
// name: [texture, tiles per uv, bump, roughness, shine, metal]
const FEEL = {
  plaster: ['plaster', 1, 0.55, 0.95, 0.4], paint: ['brush', 1, 0.18, 0.38, 1], wood: ['wood', 1, 0.6, 0.42, 1], linen: ['linen', 1, 0.8, 1, 0.15], cotton: ['cotton', 7, 0.8, 1, 0.15], wool: ['wool', 4.4, 0.9, 1, 0.1], sheer: ['linen', 5, 0.5, 1, 0.1], drape: ['linen', 4.4, 0.8, 1, 0.12],
  ceramic: ['speckle', 1.2, 0.25, 0.14, 1], stone: ['speckle', 2.5, 0.7, 0.34, 1], enamel: ['speckle', 0, 0, 0.16, 1], brass: ['brush', 1, 0.2, 0.26, 1, 1], iron: ['stone', 2, 0.35, 0.5, 1], stonework: ['stone', 2, 0.8, 0.9, 0.4], glass: ['brush', 0, 0, 0.05, 1], ice: ['brush', 0, 0, 0.08, 1], bark: ['wood', 1, 0.9, 0.95, 0.2], petal: ['brush', 0, 0, 0.8, 0.3], leaf: ['brush', 0, 0, 0.55, 0.6], berry: ['brush', 0, 0, 0.2, 1],
  peel: ['speckle', 3, 0.9, 0.36, 1], peach: ['speckle', 0, 0, 0.85, 0.3], squash: ['speckle', 1, 0.5, 0.5, 0.8], egg: ['speckle', 3, 0.2, 0.5, 0.7], wax: ['brush', 0, 0, 0.35, 0.7], soot: ['brush', 0, 0, 1, 0], label: ['brush', 1, 0.2, 0.6, 0.5], page: ['brush', 1, 0.15, 0.8, 0.3], paper: ['brush', 1, 0.3, 0.9, 0.2], shade: ['linen', 3, 0.4, 1, 0.1], snow: ['stone', 6, 0.35, 0.9, 0.5], liquid: ['brush', 0, 0, 0.06, 1], liquid2: ['brush', 0, 0, 0.1, 1], marsh: ['speckle', 1, 0.2, 0.9, 0.2], fur: ['brush', 0, 0, 1, 0.1],
};
const COMMON = `
uniform vec3 sun, sunC, skyC, lampP, candP, fireP; uniform mat4 shM; uniform highp sampler2D shT; uniform float shPx, shOn, lampI, candI, fireI, time, dayDir, glow;
uniform sampler2D outT; uniform vec4 rect; uniform vec3 pr[6];
varying vec3 vP, vN; varying vec2 vU, vB; varying vec3 vC;
vec3 probe(vec3 n){ vec3 a = n * n; return (n.x > 0. ? pr[0] : pr[1]) * a.x + (n.y > 0. ? pr[2] : pr[3]) * a.y + (n.z > 0. ? pr[4] : pr[5]) * a.z; }
float shade(vec3 p, vec3 n){ if (shOn < .5) return 0.; vec4 q = shM * vec4(p + n * (.009 + .034 * (1. - max(dot(n, sun), 0.))), 1.); vec3 s = q.xyz * .5 + .5; if (s.x < 0. || s.x > 1. || s.y < 0. || s.y > 1.) return 0.; float a = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2832, o = 0.; for (int i = 0; i < 9; i++) { float r = sqrt((float(i) + .5) / 9.); vec2 d = vec2(cos(a), sin(a)) * r * shPx * 2.6; a += 2.39996; o += step(s.z - .0016, texture2D(shT, s.xy + d).x); } return o / 9.; }
float ggx(float nh, float r){ float a = r * r, d = nh * nh * (a * a - 1.) + 1.; return a * a / (3.1416 * d * d + 1e-5); }
vec3 spot(vec3 P, vec3 N, vec3 V, vec3 L0, float I, vec3 c, float r, float size){ vec3 L = L0 - P; float d2 = dot(L, L), d = sqrt(d2); L /= d; float r2 = clamp(r + size / d * .4, 0., 1.); vec3 H = normalize(L + V); return c * I * ggx(max(dot(N, H), 0.), max(r2, .06)) * max(dot(N, L), 0.) / (d2 + .02) * .25; }
/** What the surface mirrors: mostly the window. */
vec3 pane(vec3 P, vec3 R, float r){ if (R.z > -.02) return vec3(0.); float t = (-.1 - P.z) / R.z; vec3 h = P + R * t; float s = .012 + r * t * .55; vec2 lo = vec2(-.76, .87), hi = vec2(.76, 2.31); vec2 m = smoothstep(lo - s, lo + s, h.xy) * (1. - smoothstep(hi - s, hi + s, h.xy)); float bar = 1. - .85 * exp(-pow(h.x / (s + .03), 2.)) * step(r, .5); return textureLod(outT, clamp((h.xy - rect.xy) / rect.zw, .02, .98), 1.5 + r * 6.5).rgb * m.x * m.y * bar; }
`;
const VERT = `
attribute vec2 ub; attribute vec4 col; uniform vec3 pLo, pSp; uniform vec2 uLo, uSp; varying vec3 vP, vN; varying vec2 vU, vB; varying vec3 vC;
#ifdef CLOTH
attribute float vid; uniform highp sampler2DArray breeze; uniform vec3 brN; uniform float wind, time, side;
vec3 at(float i, float j, int f, int g, float k){ i = clamp(i, 0., brN.x - 1.); j = clamp(j, 0., brN.y - 1.); ivec2 q = ivec2(int(j), int(i)); vec3 r = texelFetch(breeze, ivec3(q, 0), 0).xyz, d = mix(texelFetch(breeze, ivec3(q, f), 0).xyz, texelFetch(breeze, ivec3(q, g), 0).xyz, k); return (r + d * wind) * vec3(side, 1., 1.); }
#endif
#ifdef FUR
attribute vec4 w, w2; uniform mat4 bones[6]; uniform float shells; varying float vK; varying vec3 vR;
#endif
#if defined(SNOWY) || defined(HEAP)
uniform float drift;
#endif
#ifdef HEAP
varying float vH;
#endif
void main(){ vec3 p = pLo + position * pSp, n = normalize(normal); vU = uLo + uv * uSp; vB = ub; vC = pow(col.rgb, vec3(2.2));
#ifdef CLOTH
  { float i = floor((vid + .5) / brN.y), j = vid - i * brN.y, t = mod(time * 7.5 + side * 5.3 + 40., brN.z); int f = int(t), g = int(mod(floor(t) + 1., brN.z)); float k = fract(t); vec3 c = at(i, j, f + 1, g + 1, k), base = vec3(side * .915, 2.485, .2); vec3 du = at(i + 1., j, f + 1, g + 1, k) - at(i - 1., j, f + 1, g + 1, k), dv = at(i, j + 1., f + 1, g + 1, k) - at(i, j - 1., f + 1, g + 1, k); p = base + c; n = normalize(cross(dv, du)) * side; if (n.z < 0. && dot(n, normalize(normal)) < 0.) n = -n; }
#endif
#ifdef FUR
  { mat4 M = bones[0] * w.x + bones[1] * w.y + bones[2] * w.z + bones[3] * w.w + bones[4] * w2.x + bones[5] * w2.y; vR = p; vK = float(gl_InstanceID) / shells; p = (M * vec4(p, 1.)).xyz; n = normalize(mat3(M) * n); float L = w2.z * .0105; p += (n + vec3(.12, -.55, .2) * vK * vK) * L * vK; }
#endif
#ifdef SNOWY
  p.y = .772 + (p.y - .772) * drift;
#endif
#ifdef HEAP
  { float b = p.y > 1.9 ? 1.95 : .884, k = sin(uv.y * 1.5708); p.y = b + ((p.y - b) * 1.25 + (b > 1. ? .006 : .022) * k) * drift; vH = uv.y; }
#endif
  vec4 W = modelMatrix * vec4(p, 1.); vP = W.xyz; vN = normalize(mat3(modelMatrix) * n); gl_Position = projectionMatrix * viewMatrix * W; }`;
const FRAG = `
uniform sampler2D det, base, cnd, fir, rest1, rest2, words, art; uniform float detS, detK, rough, shine, metal, cndK, firK, candF, fireF, wA, restTin, alpha, wGlow; uniform vec4 rest, wRect, rRect, wCut; uniform vec3 paint, paint2, pc1, pc2; uniform int pat;
#ifdef HEAP
varying float vH;
#endif
#ifdef FUR
varying float vK; varying vec3 vR;
float h13(vec3 p){ p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
#endif
void main(){ vec3 P = vP, V = normalize(cameraPosition - P), N0 = normalize(vN); 
#ifdef TWO
  if (dot(N0, V) < 0.) N0 = -N0;
#endif
  vec3 N = N0, alb = vC; float ro = rough;
#ifdef FUR
  { vec3 q = vR * 640., c = floor(q); float r = h13(c), d = length(fract(q) - .5); if (vK > 0. && (r * .75 + .25 < vK || d > .62 * (1. - vK * .75))) discard; alb *= mix(.42, 1.12, vK) * (.86 + .28 * h13(c + 7.)); }
#endif
#ifdef DETAIL
  { vec4 t = texture2D(det, vU * detS); vec3 a = dFdx(P), b = dFdy(P); vec2 s = dFdx(vU), q = dFdy(vU); vec3 bx = cross(b, N), ax = cross(N, a); vec3 Tn = bx * s.x + ax * q.x, Bn = bx * s.y + ax * q.y; float m = inversesqrt(max(max(dot(Tn, Tn), dot(Bn, Bn)), 1e-20)); vec2 k = (t.rg * 2. - 1.) * detK; N = normalize(N + (Tn * k.x + Bn * k.y) * m); alb *= t.b * 1.3; ro = clamp(ro * (1.45 - t.b * .6), .03, 1.); }
#endif
  if (pat == 1) { float f = fract(vU.x / .052); alb = mix(alb, pc1 * alb / max(alb.g, .05) * .8, smoothstep(.0, .04, f) * smoothstep(.42, .38, f)); }
  if (pat == 2) { vec2 f = smoothstep(.46, .5, abs(fract(vU / .046) - .5) * 2.) ; float k = (f.x + f.y) * .5; alb = mix(alb, pc1, k * .85); }
  if (pat == 3) { vec2 q = vU / vec2(.024, .024); float r = mod(floor(q.y), 9.), z = abs(fract(q.x / 6.) * 6. - 3.); alb = mix(alb, pc1, step(5., r) * step(r, 7.) * step(abs(z - (r - 4.)), .6) + step(r, .5) * step(1., mod(q.x, 2.))); }
  if (pat == 4) { vec2 a = abs(fract(vU / .21) - .5) * 2.; float k = smoothstep(.52, .56, a.x), l = smoothstep(.52, .56, a.y), m = 1. - smoothstep(.03, .05, min(abs(a.x - .24), abs(a.y - .24))); alb = mix(alb, pc1 * .9, (k + l) * .42); alb = mix(alb, pc2, m * .75); }
  if (pat == 5) { float f = fract(vU.y / .3); alb = mix(alb, pc1, smoothstep(.0, .01, f) * smoothstep(.1, .09, f) + smoothstep(.14, .15, f) * smoothstep(.17, .16, f)); }
  float lit = 0.;
#ifdef WORDS
  { vec4 r = P.y > 1. ? wRect : rRect; vec2 q = (P.xy - r.xy) / r.zw, gs = vec2(1., P.y > 1. ? .75 : .25) / r.zw, gx = dFdx(P.xy) * gs, gy = dFdy(P.xy) * gs; if (q.x > 0. && q.x < 1. && q.y > 0. && q.y < 1. && P.z > .6) { float t = P.y > 1. ? mix(wCut.x, 1., q.y) : q.y * wCut.y; float k = textureGrad(words, vec2(q.x, t), gx, gy).r * (P.y > 1. ? wA : 1.); alb = mix(alb, P.y > 1. ? paint : paint2, k * .96); lit = k * step(1., P.y); } }
#endif
#ifdef ART
  alb = pow(texture2D(art, vU).rgb, vec3(2.2)) * .95;
#endif
#ifdef PROBE
  vec3 E = probe(N), E0 = E;
#else
  vec3 E0 = texture2D(base, vB).rgb; vec3 Ec = texture2D(cnd, vB).rgb, Ef = texture2D(fir, vB).rgb; Ec = Ec * Ec * cndK * candF * vec3(1., .56, .24); Ef = Ef * Ef * firK * fireF * vec3(1., .42, .13); vec3 E = E0;
  // light mostly comes from the window by day and from the lamp after dark, so bumps lean that way
  vec3 D = normalize(mix(lampP, vec3(clamp(P.x, -.6, .6), 1.65, -.1), dayDir) - P); float a = dot(N, D) * .5 + .62, b = dot(N0, D) * .5 + .62; E *= clamp(a / b, .3, 1.8); 
  E += Ec * clamp((dot(N, normalize(candP - P)) * .5 + .6) / (dot(N0, normalize(candP - P)) * .5 + .6), .4, 1.6) + Ef;
#ifdef RESTS
  { vec3 r = texture2D(rest1, vB).rgb, s = texture2D(rest2, vB).rgb; E *= mix(1., r.r, rest.x) * mix(1., r.g, rest.y) * mix(1., r.b, rest.z) * mix(1., s.r, rest.w) * mix(1., s.g, restTin); }
#endif
#endif
  float sh = dot(sunC, vec3(1.)) > .001 ? shade(P, N0) : 0., nl = dot(N, sun); vec3 S = sunC * sh; vec3 c = alb * (E + S * max(nl, 0.)) * (1. - metal);
#ifdef THRU
  { float w = smoothstep(.92, .62, abs(P.x)) * smoothstep(.7, .95, P.y) * smoothstep(2.45, 2.2, P.y); c += alb * (skyC * THRU * w + S * max(-nl, 0.) * .5 + sunC * max(-dot(N0, sun) + .2, 0.) * w * THRU * .8); }
#endif
#ifdef TEA
  c += alb * (skyC * .34 + vec3(1., .63, .33) * (lampI * .16 + candI * .03));   // light goes through tea
#endif
#ifdef CLOTH
  c += alb * (skyC * .05 + lampI * vec3(.03, .02, .012));   // deep folds still catch a little
#endif
#ifdef FUR
  { float rim = pow(1. - max(dot(N0, V), 0.), 2.5); c += alb * (skyC * .1 * max(-N0.z + .5, 0.) + E * .5) * rim * vK * 1.3; }
#endif
#ifdef GLOWS
  c += alb * vec3(1., .5, .2) * glow * (GLOWS);
#endif
  vec3 R = reflect(-V, N); float nv = max(dot(N, V), 0.), F = .04 + .96 * pow(1. - nv, 5.) * (1. - ro) * .9; vec3 F3 = mix(vec3(F), alb * 1.5, metal); vec3 sp = pane(P, R, ro) + spot(P, N, V, lampP, lampI, vec3(1., .72, .42), ro, .1) + spot(P, N, V, candP, candI, vec3(1., .56, .24), ro, .02) + spot(P, N, V, fireP, fireI, vec3(1., .42, .13), ro, .2) * step(.6, P.z) + S * ggx(max(dot(N, normalize(sun + V)), 0.), max(ro, .1)) * .2; sp += (E0 + .01) * (metal * .8 + (1. - ro) * .12);
  c += sp * F3 * shine; c = mix(c, max(c, paint * wGlow), lit); float A = alpha;
#ifdef GLASSY
  A = clamp(.1 + F * 1.6 + dot(sp, vec3(.2)) , 0., 1.) ; c = sp * (.05 + F) * 1.6 + alb * E * .22; A = max(A * .55, .1);
#endif
#ifdef HEAP
  // packed against the glass: daylight soaks through the top, the lamp and the candle warm it from inside
  { float g = fract(sin(dot(floor(P.xy * 900.), vec2(12.99, 78.23))) * 43758.5); vec3 q = candP - P; c = skyC * mix(vec3(.4, .47, .62), vec3(.98, 1., 1.03), smoothstep(.15, 1., vH)) * (.93 + .1 * g) + sunC * .12 * vH + vec3(1., .72, .46) * (lampI * .055 * (.6 + .4 * vH) + candI * .0045 / (dot(q, q) + .012)); }
#endif
  gl_FragColor = vec4(max(c, 0.), A); }`;
const DEPTHV = VERT.replace('gl_Position = projectionMatrix', '\n#ifdef FUR\n if (gl_InstanceID > 0) W.xyz = vec3(9e3);\n#endif\n gl_Position = projectionMatrix');
export const quadPass = (fs, uni) => new T.ShaderMaterial({ vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: fs, uniforms: uni, depthTest: false, depthWrite: false, blending: T.NoBlending });

let details, breeze;
export async function shared(base, renderer) {
  if (details) return; const names = [...new Set([...Object.values(FEEL).map((f) => f[0]), 'knit'])], aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const [ts, m, b] = await Promise.all([Promise.all(names.map((n) => tex(`${base}tex/${n}.webp`, { wrap: 1, aniso }))), fetch(`${base}data/breeze.json`).then((r) => r.json()), unzip(`${base}data/breeze.bin.gz`)]);
  details = Object.fromEntries(names.map((n, i) => [n, ts[i]])); const n = m.nu * m.nv, rest = new Float32Array(b, 0, n * 4), q = new Int16Array(b, n * 16), d = new Float32Array(n * 4 * (m.frames + 1)); d.set(rest); for (let i = 0; i < q.length; i++) d[n * 4 + i] = q[i] / 32767 * m.k;
  breeze = new T.DataArrayTexture(d, m.nv, m.nu, m.frames + 1); breeze.type = T.FloatType; breeze.format = T.RGBAFormat; breeze.minFilter = breeze.magFilter = T.NearestFilter; breeze.needsUpdate = true; G.breeze.value = breeze; G.brN.value.set(m.nu, m.nv, m.frames);
}
/** Send everything to the graphics card again after the page has been away. */
export const refresh = () => { if (breeze) breeze.needsUpdate = true; if (details) Object.values(details).forEach((t) => { t.needsUpdate = true; }); };

const PATS = { spring: { p2: [2, '#c98296'], blanket: [2, '#fbeeee'] }, summer: { p2: [1, '#3d6f97'], blanket: [5, '#d8563c'] }, autumn: { p2: [2, '#22383e'], blanket: [4, '#d59a35', '#1f3036'] }, winter: { p1: [3, '#a3282c'] } };
export async function loadRoom(base, s, small) {
  const names = ['set', 'goods'].flatMap((g) => STATES.map((st) => `${s}-${g}-${st}`)), [m, b, ...ts] = await Promise.all([fetch(`${base}data/${s}.json`).then((r) => r.json()), unzip(`${base}data/${s}.bin.gz`), ...names.map((n) => tex(`${base}light/${n}.webp`)), tex(`${base}light/${s}-rest1.webp`), tex(`${base}light/${s}-rest2.webp`)]);
  return new Room(m, b, Object.fromEntries(names.map((n, i) => [n.slice(s.length + 1), ts[i]])), ts.slice(-2), s, small);
}
export class Room {
  constructor(m, b, lights, rests, season, small) {
    Object.assign(this, { m, lights, rests, season }); this.at = m.places; this.g = new T.Group(); this.nodes = {}; this.shadow = new T.Scene(); this.shadowNodes = {}; this.pr = u(Array.from({ length: 6 }, () => new V3())); this.mats = []; this.own = { candF: u(0), fireF: u(0) };
    const size = lights['set-sky'].image.width; this.lm = {}; for (const [g, k] of [['set', size], ['goods', size / 2]]) this.lm[g] = new T.WebGLRenderTarget(small ? Math.min(k, 1024) : k, small ? Math.min(k, 1024) : k, { type: T.HalfFloatType, depthBuffer: false });
    this.mix = Object.fromEntries(['set', 'goods'].map((g) => [g, quadPass('varying vec2 v; uniform sampler2D a, b, c, d; uniform vec3 wa, wb, wc, wd; void main(){ vec3 A = texture2D(a, v).rgb, B = texture2D(b, v).rgb, C = texture2D(c, v).rgb, D = texture2D(d, v).rgb; gl_FragColor = vec4(A * A * wa + B * B * wb + C * C * wc + D * D * wd, 1.); }', { a: u(lights[`${g}-sky`]), b: u(lights[`${g}-am`]), c: u(lights[`${g}-pm`]), d: u(lights[`${g}-lamp`]), wa: u(new V3()), wb: u(new V3()), wc: u(new V3()), wd: u(new V3()) })]));
    for (const e of m.meshes) this.piece(e, b, small);
  }
  piece(e, b, small) {
    const n = e.n, fur = e.m === 'fur', g = fur ? new T.InstancedBufferGeometry() : new T.BufferGeometry(), A = (K, off, k, size, norm) => new T.BufferAttribute(new K(b, off, n * size), size, norm);
    g.setAttribute('position', A(Uint16Array, e.p, 0, 4, true)); g.setAttribute('normal', A(Int8Array, e.q, 0, 4, true)); g.setAttribute('uv', A(Uint16Array, e.u, 0, 2, true)); g.setAttribute('ub', A(Uint16Array, e.b, 0, 2, true)); g.setAttribute('col', A(Uint8Array, e.c, 0, 4, true)); if (e.v != null) g.setAttribute('vid', A(Float32Array, e.v, 0, 1)); if (e.w != null) { g.setAttribute('w', A(Uint8Array, e.w, 0, 4, true)); g.setAttribute('w2', A(Uint8Array, e.w2, 0, 4, true)); } g.setIndex(new T.BufferAttribute(new (e.xw === 2 ? Uint16Array : Uint32Array)(b, e.x, e.i), 1));
    const name = e.m.startsWith('page') ? 'page' : e.m, f = FEEL[name] ?? FEEL.paint, L = this.lights, D = {}, plant = ['petal', 'leaf', 'bark', 'berry'].includes(name), glass = name === 'glass' || name === 'ice', two = ['sheer', 'drape', 'petal', 'leaf', 'shade', 'label', 'page', 'paper', 'liquid', 'snow'].includes(name);
    if (f[1] || name === 'label') D.DETAIL = 1; if (plant) D.PROBE = 1; if (two) D.TWO = 1; if (e.node.startsWith('curt')) D.CLOTH = 1; if (fur) D.FUR = 1; if (e.g === 'set' && !plant) D.RESTS = 1; if (glass) D.GLASSY = 1; if (name === 'sheer') D.THRU = '.42'; if (name === 'drape') D.THRU = '.05'; if (name === 'petal' || name === 'leaf') D.THRU = '.35'; if (name === 'liquid2' || name === 'liquid' || (name === 'wax' && this.season === 'summer')) D.TEA = 1; if (name === 'label' || name === 'page') D.ART = 1; if (name === 'plaster' || (name === 'paint' && !e.node)) D.WORDS = 1; if (name === 'snow') D[e.node === 'snow' ? 'SNOWY' : 'HEAP'] = 1;
    if (name === 'shade') D.GLOWS = '3.2 * (.55 + .45 * smoothstep(1.8, 1.68, vP.y))'; if (name === 'wax') D.GLOWS = '1.'; if (e.node === 'candle' && ['glass', 'ceramic', 'stone', 'enamel'].includes(name)) D.GLOWS = name === 'glass' ? '.9' : '.05';
    const pats = PATS[this.season], own = { pLo: u(new V3(...e.lo)), pSp: u(new V3(...e.sp)), uLo: u(new V2(...e.ulo)), uSp: u(new V2(...e.us)), det: u(details[f[0]]), detS: u(f[1] || 1), detK: u(f[2]), rough: u(f[3]), shine: u(f[4]), metal: u(f[5] ?? 0), alpha: u(name === 'sheer' ? 0.94 : name === 'liquid2' ? 0.85 : 1), pat: u(0), pc1: u(new C()), pc2: u(new C()), glow: u(0), art: u(null), side: u(e.node === 'curtL' ? -1 : 1), shells: u(small ? 13 : 20), base: u(this.lm[e.g].texture), cnd: u(L[`${e.g}-candle`]), fir: u(L[`${e.g}-fire`]), cndK: u(this.m.light[`${e.g}-candle`]), firK: u(this.m.light[`${e.g}-fire`]), rest1: u(this.rests[0]), rest2: u(this.rests[1]) };
    const setPat = (p) => { if (p) { own.pat.value = p[0]; own.pc1.value.set(p[1]); own.pc2.value.set(p[2] ?? p[1]); } }; if (name === 'wool') { setPat(pats.blanket); if (this.season === 'winter') { own.det.value = details.knit; own.detS.value = 3.4; own.detK.value = 1.3; } if (this.season === 'summer') { own.det.value = details.linen; own.detS.value = 5; } }
    if (fur) g.instanceCount = own.shells.value;
    const uni = { ...own, sun: G.sun, sunC: G.sunC, skyC: G.skyC, lampP: G.lamp, candP: G.candle, fireP: G.fire, shM: G.shM, shT: G.shT, shPx: G.shPx, shOn: G.shOn, lampI: G.lampI, candI: G.candI, fireI: G.fireI, time: G.time, dayDir: G.dayDir, outT: G.out, rect: G.rect, pr: this.pr, candF: this.own.candF, fireF: this.own.fireF, rest: G.rest, restTin: G.restTin, words: G.words, wRect: G.wRect, rRect: G.rRect, wCut: G.wCut, wA: G.wA, paint: G.paint, paint2: G.paint2, wGlow: G.wGlow, breeze: G.breeze, brN: G.brN, wind: G.wind, bones: G.bones, drift: G.drift };
    if (name === 'shade') uni.glow = G.lampI; if (name === 'wax' || e.node === 'candle') uni.glow = G.candI;
    const mt = new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: COMMON + FRAG, uniforms: uni, defines: D, side: two || glass ? T.DoubleSide : T.FrontSide, transparent: glass || name === 'sheer' || name === 'liquid2', depthWrite: !glass });
    const q = new T.Mesh(g, mt); q.frustumCulled = false; q.renderOrder = glass ? 6 : name === 'liquid2' ? 5 : name === 'sheer' ? 4 : 0; q.name = e.m; const key = e.node || 'still'; (this.nodes[key] ??= this.add(new T.Group())).add(q); this.mats.push([e, mt]);
    // two cushions share a mesh, so the pattern goes by colour: only the second colour is patterned
    if (name === 'cotton') { const p = pats.p1 ?? pats.p2; setPat(p); mt.fragmentShader = mt.fragmentShader.replaceAll('if (pat == ', `if (${pats.p1 ? 'vP.x < -.5 && vP.z < .52 &&' : '(vP.x > 0. || vP.z > .54) &&'} pat == `); }
    if (!glass && !['sheer', 'liquid', 'liquid2', 'page', 'label', 'soot'].includes(name) && e.node !== 'snow') { const sm = new T.ShaderMaterial({ vertexShader: DEPTHV, fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }', uniforms: uni, defines: D, side: T.DoubleSide, colorWrite: false }), o = new T.Mesh(g, sm); o.frustumCulled = false; (this.shadowNodes[key] ??= (() => { const k = new T.Group(); this.shadow.add(k); return k; })()).add(o); }
  }
  add(o) { this.g.add(o); return o; }
  /** Pictures for the two pages of the book and the label on the tin. */
  art(kind, t) { for (const [e, m] of this.mats) if (e.m === kind) m.uniforms.art.value = t; }
  /** Mix the baked light for this moment. Done only when something has changed. */
  relight(run, w) {
    const K = this.m.light; for (const g of ['set', 'goods']) { const U = this.mix[g].uniforms; const put = (q, c, k) => q.value.set(c.r * k, c.g * k, c.b * k); put(U.wa, w.sky, K[`${g}-sky`]); put(U.wb, w.sun, K[`${g}-am`] * w.east); put(U.wc, w.sun, K[`${g}-pm`] * (1 - w.east)); put(U.wd, w.lamp, K[`${g}-lamp`]); run(this.mix[g], this.lm[g]); }
    const p = this.m.probes.vase; for (let i = 0; i < 6; i++) { const o = this.pr.value[i]; ['x', 'y', 'z'].forEach((a, k) => { const c = 'rgb'[k]; o[a] = p.sky[i][k] * w.sky[c] + p.am[i][k] * w.sun[c] * w.east + p.pm[i][k] * w.sun[c] * (1 - w.east) + p.lamp[i][k] * w.lamp[c] + p.candle[i][k] * w.cand[c] + p.fire[i][k] * w.fire[c]; }); }
  }
  each(node, f) { [this.nodes[node], this.shadowNodes[node]].forEach((o) => o && f(o)); }
  dispose() { this.g.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); this.shadow.traverse((o) => o.material?.dispose()); Object.values(this.lights).forEach((t) => t.dispose()); this.rests.forEach((t) => t.dispose()); Object.values(this.lm).forEach((t) => t.dispose()); }
}
