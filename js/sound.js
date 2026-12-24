// Soft sounds, made here rather than recorded: rain, wind, birds, crickets, a crackling fire.
export class Sound {
  constructor() { this.on = false; }
  async start() {
    if (!this.a) {
      const a = this.a = new (window.AudioContext || window.webkitAudioContext)(), n = a.sampleRate * 4; this.out = a.createGain(); this.out.gain.value = 0; this.out.connect(a.destination); this.outside = a.createBiquadFilter(); this.outside.type = 'lowpass'; this.outside.frequency.value = 900; this.outside.Q.value = 0.3; this.outside.connect(this.out);
      const noise = (pink) => { const b = a.createBuffer(2, n, a.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let p = 0, q = 0, r = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; if (pink) { p = 0.997 * p + w * 0.03; q = 0.96 * q + w * 0.07; r = 0.7 * r + w * 0.2; d[i] = (p + q + r) * 0.6; } else d[i] = w; } const m = 2000; for (let i = 0; i < m; i++) { const k = i / m; d[i] = d[i] * k + d[n - m + i] * (1 - k); } } return b; }; this.pink = noise(true); this.white = noise(false);
      const bed = (buf, type, f, q, to, end) => { const s = a.createBufferSource(), fl = a.createBiquadFilter(), g = a.createGain(); s.buffer = buf; s.loop = true; if (end) s.loopEnd = 3.95; fl.type = type; fl.frequency.value = f; fl.Q.value = q; g.gain.value = 0; s.connect(fl).connect(g).connect(to); s.start(0, Math.random() * 3); return { g: g.gain, f: fl.frequency }; };
      this.rain = bed(this.white, 'bandpass', 2600, 0.35, this.outside, 1); this.pane = bed(this.white, 'highpass', 3800, 0.4, this.out, 1); this.wind = bed(this.pink, 'bandpass', 380, 0.8, this.outside, 1); this.hush = bed(this.pink, 'lowpass', 220, 0.5, this.out, 1); this.hearth = bed(this.pink, 'lowpass', 170, 0.7, this.out, 1);
    }
    await this.a.resume(); this.on = true; this.out.gain.setTargetAtTime(0.8, this.a.currentTime, 0.7); this.next = 0; clearInterval(this.iv); this.iv = setInterval(() => this.little(), 160); if (this.m) this.mood(this.m);
  }
  stop() { this.on = false; clearInterval(this.iv); if (this.a) { this.out.gain.setTargetAtTime(0, this.a.currentTime, 0.25); setTimeout(() => !this.on && this.a.suspend(), 1200); } }
  mood(m) { this.m = m; if (!this.on) return; const t = this.a.currentTime, s = (p, v) => p.setTargetAtTime(v, t, 1.1), rain = m.w === 'rain' ? 1 : 0; s(this.outside.frequency, 750 + 9000 * m.open); s(this.rain.g, rain * (0.11 + 0.13 * m.open)); s(this.pane.g, rain * 0.012 * (1 - m.open)); s(this.wind.g, { spring: 0.1, summer: 0.07, autumn: 0.2, winter: 0.26 }[m.s] * (0.4 + m.open)); s(this.hush.g, 0.1); s(this.hearth.g, 0.22 * m.fire); }
  tone(f0, f1, d, v, to, type = 'sine', pan = 0, at = 0) { const a = this.a, t = a.currentTime + at, o = a.createOscillator(), g = a.createGain(), p = a.createStereoPanner(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + d * 0.2); g.gain.exponentialRampToValueAtTime(0.0001, t + d); p.pan.value = pan; o.connect(g).connect(p).connect(to); o.start(t); o.stop(t + d + 0.02); }
  tick(f, v, d, to, pan = 0, q = 3, at = 0) { const a = this.a, t = a.currentTime + at, s = a.createBufferSource(), fl = a.createBiquadFilter(), g = a.createGain(), p = a.createStereoPanner(); s.buffer = this.white; fl.type = 'bandpass'; fl.frequency.value = f; fl.Q.value = q; g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.0001, t + d); p.pan.value = pan; s.connect(fl).connect(g).connect(p).connect(to); s.start(t, Math.random() * 3, d + 0.05); }
  /** Single drops, birds, crickets and sparks, a few at a time. */
  little() {
    const m = this.m; if (!m || !this.on || document.hidden) return; const R = Math.random, pan = () => R() * 1.4 - 0.7;
    if (m.w === 'rain') for (let i = 0; i < 3; i++) if (R() < 0.6) this.tick(1400 + R() * 3800, 0.02 + R() * 0.05, 0.03, this.out, pan(), 7, R() * 0.16);
    if (m.fire > 0.3 && R() < 0.3 * m.fire) this.tick(900 + R() * 2600, 0.05 + R() * 0.14, 0.02 + R() * 0.03, this.out, 0.55, 2);
    if (m.day > 0.5 && m.w !== 'rain' && (m.s === 'spring' || m.s === 'summer') && R() < (m.s === 'spring' ? 0.06 : 0.025)) { const f = 2300 + R() * 1900, n = 2 + (R() * 4 | 0), p = pan(), v = 0.022 + R() * 0.03, up = R() < 0.5; for (let i = 0; i < n; i++) this.tone(f * (1 + R() * 0.12), f * (up ? 1.35 : 0.74), 0.07 + R() * 0.06, v, this.outside, 'sine', p, i * 0.13); }
    if (m.s === 'summer' && m.day < 0.35 && m.w === 'clear' && R() < 0.22) { const p = pan(); for (let i = 0; i < 4; i++) this.tone(4300, 4250, 0.035, 0.014, this.outside, 'triangle', p, i * 0.052); }
  }
  pour() { if (this.on) for (let i = 0; i < 30; i++) this.tone(420 + i * 16 + Math.random() * 160, 700 + i * 22, 0.06, 0.022, this.out, 'sine', 0.3, 1.5 + i * 0.07); }
  strike() { if (this.on) { this.tick(3200, 0.12, 0.35, this.out, 0.3, 0.8); } } puff() { if (this.on) this.tick(600, 0.2, 0.25, this.out, 0.3, 0.6); } latch() { if (this.on) { this.tick(1700, 0.14, 0.04, this.out, 0, 4); this.tick(500, 0.16, 0.09, this.out, 0, 2, 0.12); } }
  squeak() { if (this.on && Math.random() < 0.2) this.tone(900 + Math.random() * 500, 1100 + Math.random() * 500, 0.07, 0.012, this.out); }
  purr() { if (this.on) for (let i = 0; i < 60; i++) this.tick(110, 0.3 * Math.sin(i / 60 * Math.PI), 0.04, this.out, -0.3, 1.2, i * 0.045); }
}
