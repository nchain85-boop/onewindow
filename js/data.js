// The year, the shop and the weather. Plain rules with no drawing, so they can be tested on their own.
export const SEASONS = ['spring', 'summer', 'autumn', 'winter'];
export const KINDS = ['candle', 'tea', 'cup', 'blanket'];
/** Colours the page wears. paper and ink are for the pages of the book; wall matches the paint in the room. */
export const LOOK = {
  spring: { wall: '#8f9a66', paper: '#f4d9dc', ink: '#3a2430', mark: '#a12f50', paint: '#fbf3e6' },
  summer: { wall: '#6896b2', paper: '#f8d95f', ink: '#1d3340', mark: '#a83a20', paint: '#ffffff' },
  autumn: { wall: '#b87d38', paper: '#e3a04a', ink: '#33180f', mark: '#6d1d14', paint: '#ffedc8' },
  winter: { wall: '#67394f', paper: '#dfe5ee', ink: '#341a28', mark: '#a11f2b', paint: '#ffe3d2' },
};
const p = (id, price, yuan, stock, en, zh) => ({ id, season: id.split('-')[0], kind: id.split('-')[1], price, yuan, stock, en, zh });
/** name, what it smells, tastes or feels like, and one useful fact */
export const GOODS = [
  p('spring-candle', 24, 218, 34, ['First Rain', 'Smells of wet garden paths, hyacinth and snapped green stems.', 'Soy wax in a stoneware pot. Burns for 40 hours.'], ['初雨', '闻起来像雨后的石板路、风信子和刚折断的青茎。', '大豆蜡，粗陶杯。可燃约40小时。']),
  p('spring-tea', 13, 118, 52, ['Orchard Green', 'Tastes of fresh peas and almond, with cherry blossom at the end.', 'Loose green tea, 80g. Two minutes, not quite boiling.'], ['果园青', '有嫩豌豆和杏仁的味道，尾韵是樱花。', '散装绿茶80克。水不要全开，泡两分钟。']),
  p('spring-cup', 19, 172, 27, ['Petal cup', 'Thin at the lip and light enough to forget you are holding.', 'Porcelain, 150ml, with its saucer.'], ['花瓣杯', '杯口很薄，轻得让人忘了手里拿着它。', '白瓷，150毫升，配小碟。']),
  p('spring-blanket', 78, 698, 11, ['Blossom throw', 'Soft lambswool for mornings that start cold and change their mind.', 'Lambswool, 130 by 180cm, with a short fringe.'], ['落花毯', '柔软的羊羔毛，留给先冷后暖的早晨。', '羊羔毛，130×180厘米，短流苏。']),
  p('summer-candle', 24, 218, 41, ['Fig at Noon', 'Smells of fig leaves, hot stone and salt drying on skin.', 'Soy wax in a ribbed glass. Burns for 40 hours.'], ['正午无花果', '闻起来像无花果叶、晒热的石头和皮肤上风干的海盐。', '大豆蜡，玻璃杯。可燃约40小时。']),
  p('summer-tea', 12, 108, 63, ['Cold Peach', 'Tastes of white peach and lemon peel. Made to be poured over ice.', 'Loose black tea, 90g. Leave it in the fridge overnight.'], ['冰桃红茶', '白桃和柠檬皮的味道，专门用来配冰块。', '散装红茶90克。放冰箱冷泡一夜。']),
  p('summer-cup', 14, 128, 48, ['Tall glass', 'Rattles nicely when the ice moves.', 'Pressed glass, 380ml.'], ['高玻璃杯', '冰块一动，声音很好听。', '压制玻璃，380毫升。']),
  p('summer-blanket', 64, 578, 0, ['Picnic linen', 'Cool, crumpled and better every time it is washed.', 'Washed linen, 140 by 200cm.'], ['野餐亚麻毯', '清凉、微皱，越洗越好。', '水洗亚麻，140×200厘米。']),
  p('autumn-candle', 26, 236, 22, ['Bonfire Pear', 'Smells of baked pear, clove and smoke from somebody else’s garden.', 'Beeswax and soy in stoneware. Burns for 45 hours.'], ['篝火梨', '闻起来像烤梨、丁香，还有邻居院子里飘来的烟。', '蜂蜡与大豆蜡，粗陶杯。可燃约45小时。']),
  p('autumn-tea', 15, 136, 38, ['Rainy Oolong', 'Tastes of roasted chestnut, cedar and dried plum.', 'Dark oolong, 75g. The same leaves make four pots.'], ['雨天乌龙', '烤栗子、雪松和话梅的味道。', '焙火乌龙75克。同一泡茶叶可以泡四壶。']),
  p('autumn-cup', 22, 198, 4, ['Puddle mug', 'The glaze pools at the bottom like rain in a lane.', 'Stoneware, 260ml. Each one is a little different.'], ['水洼杯', '釉色积在杯底，像小巷里的雨水。', '粗陶，260毫升，每只略有不同。']),
  p('autumn-blanket', 92, 828, 9, ['Harvest check', 'Heavy enough to win an argument about going out.', 'Wool, 140 by 190cm, fringed at both ends.'], ['秋收格纹毯', '分量十足，足以说服你今天不出门。', '羊毛，140×190厘米，两端流苏。']),
  p('winter-candle', 26, 236, 19, ['Snowed In', 'Smells of pine needles, orange peel and very cold air.', 'Soy wax in an enamel cup. Burns for 45 hours.'], ['大雪封门', '闻起来像松针、橙皮和特别冷的空气。', '大豆蜡，搪瓷杯。可燃约45小时。']),
  p('winter-tea', 14, 128, 26, ['Midnight Cocoa', 'Tastes of dark chocolate and chestnut, with a pinch of salt.', 'Drinking chocolate, 200g. Warm the milk slowly.'], ['午夜可可', '黑巧克力和栗子的味道，加一小撮盐。', '可可粉200克。牛奶要慢慢加热。']),
  p('winter-cup', 21, 189, 31, ['Red band mug', 'Holds a proper amount, and room for marshmallows.', 'Stoneware, 300ml.'], ['红圈马克杯', '容量实在，还放得下棉花糖。', '粗陶，300毫升。']),
  p('winter-blanket', 110, 988, 7, ['Long Night throw', 'Chunky, slow-knitted wool. The cat has already claimed this one.', 'Merino wool, 120 by 170cm.'], ['长夜粗针毯', '粗针慢织的羊毛。这一条，猫已经占了。', '美丽诺羊毛，120×170厘米。']),
];
export const good = (id) => GOODS.find((g) => g.id === id);
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** The year runs 0 to 4, starting on the first of March. */
export const seasonOf = (y) => SEASONS[Math.min(3, Math.floor(y))];
export const monthOf = (y) => (Math.floor(clamp(y, 0, 3.9999) * 3) + 2) % 12;
export const third = (y) => Math.floor(((clamp(y, 0, 3.9999) * 3) % 1) * 3);
export const yearFrom = (d) => (((d.getMonth() + (d.getDate() - 1) / 31 - 2 + 12) % 12) / 3);
/** Sunrise and sunset, about right for the middle of England. */
export const daylight = (y) => { const m = (y * 3 + 2) % 12, half = 6.1 + 2.15 * Math.sin(((m - 2.65) / 12) * 2 * Math.PI); return [12.4 - half, 12.4 + half]; };
export const HOURS = [5, 24];
export const WEATHER = { spring: ['clear', 'rain', 'mist'], summer: ['clear', 'rain', 'mist'], autumn: ['rain', 'clear', 'mist'], winter: ['snow', 'clear', 'mist'] };
/** Where the sun is, and how much each kind of light counts, at any hour of the year. */
export function light(y, h, w) {
  const [a, b] = daylight(y), t = (h - a) / (b - a), top = 0.32 + 0.72 * Math.sin(clamp((b - a - 8) / 8.5) * Math.PI / 2), el = top * Math.sin(Math.PI * clamp(t, -0.12, 1.12)), az = mix(-1.32, 1.32, clamp(t, 0, 1));
  const day = smooth(a - 0.8, a + 0.9, h) * (1 - smooth(b - 0.9, b + 0.75, h)), up = smooth(-0.02, 0.1, el), gold = (1 - smooth(0.1, 0.5, el)) * day, open = { clear: 1, mist: 0.16, rain: 0.03, snow: 0.05 }[w];
  return { sun: [Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)], up: up * open, day, gold, dusk: clamp(1 - Math.abs(h - b - 0.15) / 0.95) * (w === 'clear' ? 1 : 0.45), east: 1 - smooth(-0.8, 0.8, az), night: 1 - day, open };
}
/** Evenings light themselves, one lamp at a time. Nobody needs a fire in July, though it can still be lit. */
export const evening = (y, h, w) => { const dark = 1 - light(y, h, w).day, dim = { clear: 0, mist: 0.1, rain: 0.16, snow: 0.14 }[w]; return { lamp: smooth(0.3, 0.6, dark + dim), candle: smooth(0.5, 0.72, dark + dim), fire: seasonOf(y) === 'summer' ? 0 : smooth(0.62, 0.9, dark + dim) }; };
// ---------- the shop's own settings, kept in this browser ----------
const KEY = 'lullwick-plan', ls = () => { try { return globalThis.localStorage; } catch { return null; } };
export const START = { spring: 2, summer: 5, autumn: 8, winter: 11 };
export function loadPlan() { let s = {}; try { s = JSON.parse(ls()?.getItem(KEY) || '{}') || {}; } catch { s = {}; } return { show: Object.fromEntries(GOODS.map((g) => [g.id, s.show?.[g.id] !== false])), stock: Object.fromEntries(GOODS.map((g) => { const n = s.stock?.[g.id]; return [g.id, Number.isInteger(n) && n >= 0 ? Math.min(n, 9999) : g.stock]; })), launch: Object.fromEntries(SEASONS.map((k) => [k, /^\d{4}-\d\d-\d\d$/.test(s.launch?.[k]) ? s.launch[k] : null])) }; }
export function savePlan(p) { try { ls()?.setItem(KEY, JSON.stringify(p)); return true; } catch { return false; } }
/** Add to the basket without promising more than the shelf holds. */
export function addTo(basket, id, stock, n = 1) { const b = { ...basket }, v = clamp((b[id] || 0) + n, 0, stock); if (v) b[id] = v; else delete b[id]; return b; }
export const total = (basket, key = 'price') => Object.entries(basket).reduce((s, [id, n]) => s + (good(id)?.[key] || 0) * n, 0);
export const money = (g, zh) => (zh ? `¥${(g.yuan ?? g).toLocaleString('en')}` : `£${g.price ?? g}`);
/** The season the shop has in its window on a given day: whichever launched last, going by day and month. */
export function inWindow(plan, day) { const n = (m, d) => m * 100 + d, on = n(day.getMonth() + 1, day.getDate()), o = SEASONS.map((s) => { const [, m, d] = (plan.launch[s] ?? `0-${START[s] + 1}-1`).split('-').map(Number); return [n(m, d), s]; }).sort((a, b) => a[0] - b[0]); return (o.filter(([k]) => k <= on).pop() ?? o[3])[1]; }
