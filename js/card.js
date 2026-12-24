// The postcard: your window, with the date, the season and the weather.
import { LOOK } from './data.js';
export function postcard(img, { season, date, weather, note, zh, concept }) {
  const c = document.createElement('canvas'), W = c.width = 1620, H = c.height = 1200, x = c.getContext('2d'), L = LOOK[season], F = (px, w = 700) => `${w} ${px}px Averia, WenKai, 'PingFang SC', sans-serif`; x.fillStyle = L.paper; x.fillRect(0, 0, W, H); const w = 1500, h = 900, k = Math.max(w / img.width, h / img.height), sw = w / k, sh = h / k; x.drawImage(img, (img.width - sw) / 2, (img.height - sh) / 2, sw, sh, 60, 60, w, h);
  x.fillStyle = L.ink; x.textBaseline = 'alphabetic'; x.font = F(44); x.fillText(note || date, 60, 1036, 1080); x.font = F(30, 400); x.fillText(note ? `${date}${zh ? '，' : '. '}${weather}` : weather, 60, 1092, 1080); x.textAlign = 'right'; x.font = F(44); x.fillText(zh ? '一扇窗' : 'One Window', W - 60, 1036); x.font = F(26, 400); x.fillText(`Lullwick. ${concept}`, W - 60, 1092); x.textAlign = 'left'; return c;
}
