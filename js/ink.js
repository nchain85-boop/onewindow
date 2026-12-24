// Words that belong to the room: painted on the wall and the seat, printed in the book, stuck on the tin.
import * as T from '../vendor/three.js';
import { G } from './room.js';
import { GOODS, SEASONS, LOOK, money } from './data.js';
import { say } from './words.js';
const FACE = "Averia, WenKai, 'PingFang SC', sans-serif", font = (px, w = 700) => `${w} ${px}px ${FACE}`;
/** Break a line where it fits. Chinese may break anywhere except before punctuation. */
export function wrap(x, s, w) { const zh = /[\u4e00-\u9fff]/.test(s), parts = zh ? s.match(/[A-Za-z0-9 ]+|.[，。！？、：；]*/gu) : s.split(/(?<= )/), out = ['']; for (const p of parts) { const q = out[out.length - 1] + p; if (x.measureText(q.trimEnd()).width > w && out[out.length - 1]) out.push(p); else out[out.length - 1] = q; } return out.map((l) => l.trim()); }
const tex = (c) => { const t = new T.CanvasTexture(c); t.colorSpace = T.NoColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export class Ink {
  constructor() { const [c, x] = canvas(1024, 1024); this.c = c; this.x = x; this.t = tex(c); G.words.value = this.t; G.wCut.value.set(0.25, 0.25, 0, 0); G.rRect.value.set(-0.66, 0.19, 1.32, 0.085); }
  /** Wall lettering. r is the painted rectangle in metres; the first line is smaller. */
  wall(small, big, r, zh, left) {
    this.last = [small, big, r, zh, left]; const x = this.x, w = r.z, h = r.w, K = 1000; G.wRect.value.copy(r); x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#000'; x.fillRect(0, 0, 1024, 768); x.setTransform(1024 / (w * K), 0, 0, 768 / (h * K), 0, 0); x.fillStyle = '#fff'; x.textBaseline = 'alphabetic'; x.textAlign = left ? 'left' : 'center'; let px = Math.min(left ? 112 : 92, w * K * 0.19), A, B, a, lh;
    for (; px > 30; px -= 2) { lh = px * (zh ? 1.3 : 1.14); a = left ? Math.min(px * 0.62, 58) : px * 0.72; x.font = font(a); A = small ? wrap(x, small, w * K) : []; x.font = font(px); B = wrap(x, big, w * K); const tot = A.length * a * 1.25 + px * 0.16 + B.length * lh; if (tot < h * K && B.every((l) => x.measureText(l).width <= w * K)) break; }
    const tot = A.length * a * 1.25 + px * 0.16 + B.length * lh; let y = left ? 0 : Math.max(0, (h * K - tot) / 2); const X = left ? 4 : w * K / 2; x.font = font(a); for (const l of A) { y += a * 1.25; x.fillText(l, X, y - a * 0.25); } y += px * 0.16; x.font = font(px); for (const l of B) { y += lh; x.fillText(l, X, y - lh * 0.24); } this.t.needsUpdate = true;
  }
  /** The names of the seasons, printed on the enamel strip with a mark for every month. */
  rail(zh, s) { const x = this.x, w = 1320, h = 85; x.setTransform(1024 / w, 0, 0, 256 / h, 0, 768); x.fillStyle = '#000'; x.fillRect(0, 0, w, h); x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#fff'; for (let i = 0; i <= 12; i++) x.fillRect(w * (0.0265 + 0.947 * i / 12) - 1.5, 12, 3, i % 3 ? 9 : 22); SEASONS.forEach((k, i) => { x.font = font(zh ? 56 : 54, 700); x.fillStyle = k === s ? '#fff' : '#b4b4b4'; x.fillText(say(k, zh), w * (0.0265 + 0.947 * (i + 0.5) / 4), 66); }); this.t.needsUpdate = true; }
  /** The open book: this season's shop on the left, a tip on the right. */
  book(room, s, zh, plan, tip) {
    const L = LOOK[s], page = (f) => { const [c, x] = canvas(700, 1024); x.fillStyle = s === 'summer' ? '#f3ecd9' : '#efe7d8'; x.fillRect(0, 0, 700, 1024); x.fillStyle = L.ink; f(x); const t = tex(c); return t; };
    room.art('pageL', page((x) => { x.font = font(54); let y = 120; for (const l of wrap(x, say('bookTitle', zh, say(s, zh)), 540)) { x.fillText(l, 80, y); y += 62; } y += 18; for (const g of GOODS.filter((q) => q.season === s && plan.show[q.id])) { x.font = font(38); x.fillStyle = L.mark; x.fillText(g[zh ? 'zh' : 'en'][0], 80, y += 34); x.textAlign = 'right'; x.fillText(money(g, zh), 620, y); x.textAlign = 'left'; x.fillStyle = L.ink; x.font = font(28, 400); for (const l of wrap(x, g[zh ? 'zh' : 'en'][1], 540)) x.fillText(l, 80, y += 37); y += 28; } }));
    room.art('pageR', page((x) => { x.save(); x.translate(350, 330); draw[s](x, L); x.restore(); x.font = font(38); let y = 690; x.fillStyle = L.ink; for (const l of wrap(x, tip, 540)) { x.fillText(l, 80, y); y += 50; } }));
    { const [c, x] = canvas(1024, 256), g = GOODS.find((q) => q.id === `${s}-tea`), C = { spring: '#f4efe2', summer: '#fdf3d6', autumn: '#e6cfa0', winter: '#f3e4d4' }[s]; x.fillStyle = C; x.fillRect(0, 0, 1024, 256); x.fillStyle = L.mark; x.fillRect(0, 0, 1024, 12); x.fillRect(0, 244, 1024, 12); x.textAlign = 'center'; for (const cx of [0, 512, 1024]) { x.fillStyle = L.ink; x.font = font(46); x.fillText('Lullwick', cx, 92); x.fillStyle = L.mark; x.font = font(35); wrap(x, g[zh ? 'zh' : 'en'][0], 250).forEach((l, i) => x.fillText(l, cx, 150 + i * 38)); } room.art('label', tex(c)); }
  }
}
/** One small ink drawing a season, for the right-hand page. */
const draw = {
  spring(x, L) { x.strokeStyle = L.ink; x.lineWidth = 7; x.lineCap = 'round'; x.beginPath(); x.moveTo(-190, 170); x.bezierCurveTo(-90, 60, 30, 20, 190, -170); x.moveTo(-40, 62); x.quadraticCurveTo(10, 90, 90, 80); x.stroke(); for (const [a, b, r] of [[-110, 84, 1], [-10, 22, 1.2], [80, 78, 0.9], [90, -58, 1.15], [176, -160, 0.9]]) for (let i = 0; i < 5; i++) { x.save(); x.translate(a, b); x.rotate(i * 1.2566 + a); x.fillStyle = '#d9728c'; x.beginPath(); x.ellipse(0, -21 * r, 14 * r, 19 * r, 0, 0, 7); x.fill(); x.restore(); } },
  summer(x, L) { x.fillStyle = '#e8973a'; x.beginPath(); x.arc(0, 0, 118, 0, 7); x.fill(); x.fillStyle = L.mark; x.globalAlpha = 0.55; x.beginPath(); x.arc(0, 0, 118, -1.2, 1.5); x.quadraticCurveTo(20, 0, 42, -110); x.fill(); x.globalAlpha = 1; x.fillStyle = '#4f7a3a'; x.beginPath(); x.moveTo(0, -112); x.quadraticCurveTo(80, -220, 170, -160); x.quadraticCurveTo(100, -110, 0, -112); x.fill(); },
  autumn(x, L) { for (const [a, b, r, c] of [[-90, 40, -0.7, '#b8511f'], [40, -40, 0.4, '#d08a26'], [110, 90, 1.2, L.mark]]) { x.save(); x.translate(a, b); x.rotate(r); x.fillStyle = c; x.beginPath(); x.moveTo(0, 110); x.bezierCurveTo(-90, 40, -60, -70, 0, -120); x.bezierCurveTo(60, -70, 90, 40, 0, 110); x.fill(); x.strokeStyle = '#efe7d8'; x.lineWidth = 5; x.beginPath(); x.moveTo(0, 140); x.lineTo(0, -80); for (const y of [50, 0, -45]) { x.moveTo(0, y); x.lineTo(-34, y - 30); x.moveTo(0, y); x.lineTo(34, y - 30); } x.stroke(); x.restore(); } },
  winter(x, L) { x.strokeStyle = L.ink; x.lineWidth = 9; x.lineCap = 'round'; for (let i = 0; i < 6; i++) { x.save(); x.rotate(i * Math.PI / 3); x.beginPath(); x.moveTo(0, 0); x.lineTo(0, -165); for (const y of [-60, -105]) { x.moveTo(0, y); x.lineTo(-34, y - 34); x.moveTo(0, y); x.lineTo(34, y - 34); } x.stroke(); x.restore(); } },
};
