// The glass: mist you can draw on, and rain that beads, runs, joins and bends the view.
import * as T from '../vendor/three.js';
import { RECT, RZ, } from './outside.js';
import { quadPass, G } from './room.js';
const u = (value) => ({ value });
export const X0 = -0.76, X1 = 0.76, WIDE = X1 - X0;
export class Glass {
  constructor(at, small) {
    this.y0 = at[3] - 0.01; this.y1 = at[4] + 0.01; this.tall = this.y1 - this.y0; const w = small ? 768 : 1280, h = Math.round(w * this.tall / WIDE); this.small = small;
    const o = { type: T.HalfFloatType, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; this.water = new T.WebGLRenderTarget(w, h, o); this.mist = new T.WebGLRenderTarget(small ? 384 : 512, small ? 360 : 480, o); this.px = 1 / w;
    this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.MAX = small ? 1100 : 1700; this.d = new Float32Array(this.MAX * 4); const g = new T.InstancedBufferGeometry(), p = new T.PlaneGeometry(2, 2); g.index = p.index; g.setAttribute('position', p.attributes.position); this.attr = new T.InstancedBufferAttribute(this.d, 4); this.attr.usage = 35048; g.setAttribute('drop', this.attr); this.geo = g;
    const vs = (k) => `attribute vec4 drop; varying vec2 v; void main(){ v = position.xy; vec2 s = vec2(drop.z, drop.z * drop.w) * ${k}; vec2 c = vec2(drop.x / ${WIDE.toFixed(4)}, drop.y / ${this.tall.toFixed(4)}) * 2. - 1.; gl_Position = vec4(c + position.xy * s * vec2(${(2 / WIDE).toFixed(4)}, ${(2 / this.tall).toFixed(4)}), 0., 1.); }`;
    const mk = (fs, k, bl) => { const m = new T.Mesh(g, new T.ShaderMaterial({ vertexShader: vs(k), fragmentShader: fs, transparent: true, depthTest: false, depthWrite: false, ...bl })); m.frustumCulled = false; const s = new T.Scene(); s.add(m); return s; };
    this.beads = mk('varying vec2 v; void main(){ float r = dot(v * vec2(1., v.y > 0. ? .86 : 1.), v * vec2(1., v.y > 0. ? .86 : 1.)); if (r > 1.) discard; float h = 1. - r; gl_FragColor = vec4(h * h, 0., 0., 1.); }', '1.75', { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor });
    this.wipes = mk('varying vec2 v; void main(){ float r = length(v); gl_FragColor = vec4(0., 0., 0., smoothstep(1., .55, r)); }', '1.35', { blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.OneMinusSrcAlphaFactor });
    // strokes from a finger, drawn as capsules
    this.sN = 0; this.sd = new Float32Array(64 * 4); const sg = new T.InstancedBufferGeometry(); sg.index = p.index; sg.setAttribute('position', p.attributes.position); this.sa = new T.InstancedBufferAttribute(this.sd, 4); this.sa.usage = 35048; sg.setAttribute('seg', this.sa); this.sg = sg;
    const sm = new T.Mesh(sg, new T.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: { R: u(0.0125) }, vertexShader: `attribute vec4 seg; uniform float R; varying vec2 q; varying float L; void main(){ vec2 a = seg.xy, b = seg.zw, d = b - a; L = length(d); d = L > 1e-6 ? d / L : vec2(1., 0.); vec2 n = vec2(-d.y, d.x); q = vec2(position.x > 0. ? L + R : -R, position.y * R); vec2 p = a + d * q.x + n * q.y; gl_Position = vec4(p / vec2(${WIDE.toFixed(4)}, ${this.tall.toFixed(4)}) * 2. - 1., 0., 1.); }`, fragmentShader: 'uniform float R; varying vec2 q; varying float L; void main(){ float d = length(vec2(q.x - clamp(q.x, 0., L), q.y)) / R; gl_FragColor = vec4(0., 0., 0., smoothstep(1., .72, d)); }', blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.OneMinusSrcAlphaFactor })); sm.frustumCulled = false; this.strokes = new T.Scene(); this.strokes.add(sm);
    this.grow = quadPass('varying vec2 v; uniform float k, to; void main(){ gl_FragColor = vec4(to, 0., 0., k); }', { k: u(0), to: u(1) }); this.grow.blending = T.NormalBlending; this.grow.transparent = true;
    this.drops = []; this.runs = []; this.amount = 0; this.fog = 0; this.breath = 0; this.first = true; this.rnd = Math.random;
    const M = this.mat = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { w: u(this.water.texture), m: u(this.mist.texture), o: G.out, rect: G.rect, px: u(new T.Vector2(1 / w, 1 / h)), eye: u(new T.Vector3()), fog: u(0), edge: u(0.25), amb: u(new T.Color()), room: u(new T.Color()), lamp: G.lamp, cand: G.candle, lampI: G.lampI, candI: G.candI, wet: u(0), night: u(0), time: G.time, back: u(1) },
      vertexShader: 'varying vec3 P, L; void main(){ L = position; vec4 q = modelMatrix * vec4(position, 1.); P = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }',
      fragmentShader: `varying vec3 P, L; uniform sampler2D w, m, o; uniform vec4 rect; uniform vec2 px; uniform vec3 eye, amb, room, lamp, cand; uniform float fog, edge, lampI, candI, wet, night, time, back;
      vec3 far(vec3 p, vec2 off, float lod){ vec3 d = p - eye; vec2 q = (eye + d * ((${RZ.toFixed(2)} - eye.z) / d.z)).xy; return textureLod(o, clamp((q - rect.xy) / rect.zw + off, .003, .997), lod).rgb * .74; }
      vec3 soft(vec3 p){ vec3 c = far(p, vec2(0.), 5.2) * 2.; for (int i = 0; i < 6; i++) { float a = float(i) * 1.0472; c += far(p, vec2(cos(a), sin(a)) * .034, 5.2); } return c / 8.; }
      float glint(vec3 s, float r){ vec3 v = vec3(s.xy, 2. * P.z - s.z), d = v - eye; vec2 h = eye.xy + d.xy * ((P.z - eye.z) / d.z); return length(h - P.xy) / r; }
      void main(){ vec2 g = vec2((L.x - ${X0.toFixed(3)}) / ${WIDE.toFixed(4)}, (L.y - ${this.y0.toFixed(4)}) / ${this.tall.toFixed(4)}); float h = texture2D(w, g).r; vec2 e = px * 1.2; vec2 n = vec2(texture2D(w, g + vec2(e.x, 0.)).r - texture2D(w, g - vec2(e.x, 0.)).r, texture2D(w, g + vec2(0., e.y)).r - texture2D(w, g - vec2(0., e.y)).r); float k = smoothstep(.2, .32, h);
        float f = texture2D(m, g).r; vec2 c = abs(fract(vec2(g.x * 2., 0.)) - .5) * 2.; float corner = smoothstep(.5, 1., max(c.x, 1. - smoothstep(0., .32, g.y))); f = clamp(f * (fog + edge * corner), 0., 1.) * .93;
        vec3 col = vec3(0.); float a = 0.;
        if (f > .002) { vec3 s = soft(P); vec3 mc = s * .8 + amb * .16 + room * .5; mc += vec3(1., .66, .34) * (lampI * .09 * exp(-glint(lamp, .5)) + candI * 1.1 * exp(-glint(cand, .11) * 1.2)); col = mc * f; a = f; }
        if (k > .001) { vec2 t = n * -(.55 + .25 * h); float s = clamp(length(n) * 1.5, 0., 1.); vec3 r = far(P, vec2(t.x, t.y) * .55, 1.) * (1.08 - .5 * pow(s, 2.)); r += amb * .5 * smoothstep(.12, .5, dot(n, vec2(.35, -.94))) + room * .5; r += vec3(1., .62, .3) * candI * smoothstep(.8, 1., dot(normalize(n + 1e-5), normalize(cand.xy - P.xy))) * s * .5 * exp(-length(cand.xy - P.xy) * 2.6); col = mix(col, r, k); a = mix(a, 1., k); }
        // the room, faintly, once it is dark outside
        float q1 = glint(cand, .03), q2 = glint(lamp, .12); vec3 rf = vec3(1., .58, .25) * candI * (exp(-q1 * q1) * 1.6 + .1 * exp(-q1 * .4)) + vec3(1., .74, .46) * lampI * (smoothstep(1.05, .9, q2) * .1 + .02 * exp(-q2 * .7)); float fr = .04 + .5 * pow(1. - abs(normalize(eye - P).z), 4.); col += (rf + room * .4) * fr * 4. * (1. - k * .6) * night; col += amb * fr * .05; gl_FragColor = vec4(col, max(a, .02)); }` });
    const pane = (x0, x1, y0, y1) => { const q = new T.PlaneGeometry(x1 - x0, y1 - y0); q.translate((x0 + x1) / 2, (y0 + y1) / 2, at[0]); const m = new T.Mesh(q, M); m.renderOrder = 3; m.frustumCulled = false; return m; };
    const [, a, b, c, d] = at; this.bars = [c, 1.93, 1.95, d]; this.L = [pane(-b, -a + 0.002, c, 1.93), pane(-b, -a + 0.002, 1.95, d)]; this.R = [pane(a - 0.002, b, c, 1.93), pane(a - 0.002, b, 1.95, d)]; this.a = a; this.b = b; this.wipeBuf = [];
  }
  /** Which piece of glass a point is on. */
  pane(x, y) { const s = x > 0 ? 1 : -1, k = Math.abs(x); return k > this.a && k < this.b && ((y > this.bars[0] && y < this.bars[1]) || (y > this.bars[2] && y < this.bars[3])) ? s * (y > 1.94 ? 2 : 1) : 0; }
  start(r) { r.setRenderTarget(this.mist); r.setClearColor(0xffffff, 1); r.clear(); r.setClearColor(0, 0); r.setRenderTarget(null); }
  prefill(n) { this.drops.length = 0; this.runs.length = 0; for (let i = 0; i < n; i++) this.bead(); }
  bead(r) { const R = this.rnd, side = R() < 0.5 ? -1 : 1, x = side * (this.a + R() * (this.b - this.a)), y = this.bars[0] + R() * (this.bars[3] - this.bars[0]); if (!this.pane(x, y) || this.drops.length > this.MAX * 0.72) return; this.drops.push({ x, y, r: r ?? 0.0017 + 0.0046 * R() ** 2.4, s: 0.92 + R() * 0.25 }); }
  /** rain 0 to 1. Drops grow where rain lands, slide once heavy, gather what they touch and leave a broken trail. */
  step(dt, rain) {
    const D = this.drops, R = this.rnd; dt = Math.min(dt, 0.05); this.amount += (rain - this.amount) * Math.min(1, dt * 0.8); const A = this.amount;
    if (A > 0.02) { let n = A * 120 * dt; while (n > 0) { if (R() < n) { if (R() < 0.3 && D.length) { const d = D[(R() * D.length) | 0]; d.r = Math.min(0.0098, Math.cbrt(d.r ** 3 + 0.0034 ** 3)); } else this.bead(); } n -= 1; } if (R() < A * dt * 1.9) this.bead(0.0072 + R() * 0.0028); }
    if (A < 0.3 && D.length) { const k = (0.3 - A) * dt * 0.00055; for (const d of D) d.r -= k; }
    for (let i = D.length - 1; i >= 0; i--) { const d = D[i]; if (d.r < 0.0009) { D[i] = D[D.length - 1]; D.pop(); continue; } if (d.r > 0.0076 && !d.run && this.runs.length < 46) { d.run = true; d.v = 0.01; d.h = R() * 0.2; d.t = d.y; D[i] = D[D.length - 1]; D.pop(); this.runs.push(d); } }
    for (let i = this.runs.length - 1; i >= 0; i--) {
      const d = this.runs[i]; if (d.h > 0) { d.h -= dt; d.v *= 0.9; } else { d.v += (Math.max(0, d.r - 0.0046) * 80 - d.v) * dt * 2.4; if (R() < dt * 0.9) d.h = R() * 0.5; } const y = d.y; d.y -= d.v * dt; d.x += Math.sin(d.y * 70 + d.s * 40) * d.v * dt * 0.16; d.s = Math.min(1.75, 1 + d.v * 2.6);
      for (let j = D.length - 1; j >= 0; j--) { const q = D[j], dx = q.x - d.x, dy = q.y - d.y, k = d.r + q.r * 0.7; if (dx * dx + dy * dy * 0.6 < k * k && q.y < y + d.r) { d.x += dx * 0.25 * (q.r / d.r); d.r = Math.min(0.0112, Math.cbrt(d.r ** 3 + q.r ** 3)); D[j] = D[D.length - 1]; D.pop(); } }
      for (let j = 0; j < this.runs.length; j++) if (j !== i) { const q = this.runs[j]; if (Math.hypot(q.x - d.x, q.y - d.y) < d.r + q.r && q.r <= d.r && !q.dead) { d.r = Math.min(0.012, Math.cbrt(d.r ** 3 + q.r ** 3)); q.dead = true; } }
      if (d.t - d.y > 0.011 + R() * 0.02) { d.t = d.y; const t = d.r * (0.2 + R() * 0.24); if (t > 0.001 && D.length < this.MAX * 0.8) D.push({ x: d.x + (R() - 0.5) * d.r * 0.5, y: d.y + d.r * d.s * 1.3, r: t, s: 1 + R() * 0.5 }); d.r = Math.max(0.0042, d.r - t * 0.13); }
      if (d.dead || !this.pane(d.x, d.y - d.r)) { this.runs.splice(i, 1); }
    }
    if (this.breath > 0) this.breath = Math.max(0, this.breath - dt / 45);
  }
  /** A finger on the glass, in metres across the window. */
  draw(x0, y0, x1, y1) { if (this.sN > 63) return; this.sd.set([x0 - X0, y0 - this.y0, x1 - X0, y1 - this.y0], this.sN++ * 4); for (let i = this.drops.length - 1; i >= 0; i--) { const d = this.drops[i], ex = x1 - x0, ey = y1 - y0, L = ex * ex + ey * ey, t = L ? Math.max(0, Math.min(1, ((d.x - x0) * ex + (d.y - y0) * ey) / L)) : 0; if (Math.hypot(d.x - x0 - ex * t, d.y - y0 - ey * t) < 0.013) { this.drops[i] = this.drops[this.drops.length - 1]; this.drops.pop(); } } }
  /** Water gathers under a wiped patch and one drop lets go. */
  lift(x, y) { if (this.pane(x, y - 0.012) && this.runs.length < 46) this.runs.push({ x, y: y - 0.01, r: 0.0058, s: 1, v: 0, h: 0.35, t: y - 0.01, run: true }); }
  render(r, dt) {
    let n = 0; const put = (d) => { if (n < this.MAX) { this.d[n * 4] = d.x - X0; this.d[n * 4 + 1] = d.y - this.y0; this.d[n * 4 + 2] = d.r; this.d[n * 4 + 3] = d.s; n++; } }; this.runs.forEach(put); const nr = n; r.autoClear = false;
    // mist creeps back, fingers and running drops clear it
    if (!this.quad) { this.quad = new T.Mesh(new T.PlaneGeometry(2, 2), this.grow); this.quad.frustumCulled = false; this.qs = new T.Scene(); this.qs.add(this.quad); }
    r.setRenderTarget(this.mist); this.grow.uniforms.k.value = 1 - Math.exp(-dt / 38); r.render(this.qs, this.cam); this.attr.needsUpdate = true; if (nr) { this.geo.instanceCount = nr; } this.drops.forEach(put); if (nr) r.render(this.wipes, this.cam); if (this.sN) { this.sg.instanceCount = this.sN; this.sa.needsUpdate = true; r.render(this.strokes, this.cam); this.sN = 0; }
    r.setRenderTarget(this.water); r.clear(); if (n) { this.geo.instanceCount = n; r.render(this.beads, this.cam); } r.setRenderTarget(null); r.autoClear = true;
  }
}
