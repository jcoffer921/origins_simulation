/* What both library pages need to draw: the picture without what is painted over it, what can hide somebody, the
   walking figure enlarged, its edge, and how the room fits the screen. Nothing here knows how it reaches the screen. */
import { front } from "./floor.js";
export const NIGHT = "#02061a", LIGHT = "#fffbe8", DARK = "#0a0814";
export const sheet = (w, h, often = false) => { const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d", { willReadFrequently: often }); return c; };
const line = (q, points) => { q.beginPath(); points.forEach(([x, y], i) => i ? q.lineTo(x, y) : q.moveTo(x, y)); q.closePath(); };

const height = (curve, x) => { const i = Math.max(1, curve.findIndex(p => p[0] >= x)), [a, b] = curve[i - 1], [c, d] = curve[i]; return b + (d - b) * (x - a) / (c - a); };

/* The picture without the painted player, the marker and the label */
export function covered(room, painted) {
  const c = sheet(room.width, room.height), q = c.getContext("2d"); q.drawImage(painted, 0, 0);
  const all = q.getImageData(0, 0, room.width, room.height), from = all.data.slice(), wrap = (v, n) => (v % n + n) % n;
  const mark = points => { const m = sheet(room.width, room.height), p = m.getContext("2d"); line(p, points); p.fill(); return p.getImageData(0, 0, room.width, room.height).data; };
  for (const { mask, fill } of room.cover) {
    const where = mark(mask);
    for (const one of fill) {
      const inside = mark(one.in);
      for (let n = 0; n < room.width * room.height; n++) if (where[n * 4 + 3] > 127 && inside[n * 4 + 3] > 127) {
        const x = n % room.width, y = Math.floor(n / room.width); let a, b;
        if (one.color) { for (let k = 0; k < 3; k++) all.data[n * 4 + k] = one.color[k]; continue; }
        if (one.along) { a = one.from[0] + wrap(x - one.from[0], one.from[1]); b = Math.round(y + height(one.along, a) - height(one.along, x)); }  // follows a curve
        else if (one.tile) { a = one.tile[0] + wrap(x - one.tile[0], one.tile[1]); b = Math.round(y + one.tile[2] * (a - x)); }
        else if (one.take) { a = one.take[0] + wrap(x, one.take[2]); b = one.take[1] + wrap(y, one.take[3]); }
        else { a = x + one.move[0]; b = y + one.move[1]; }
        for (let k = 0; k < 3; k++) all.data[n * 4 + k] = from[(b * room.width + a) * 4 + k] * (one.shade ?? 1);
      }
    }
  }
  q.putImageData(all, 0, 0); return c;
}

/* What can hide her, cut out along its outline */
export const cutouts = (room, picture) => room.thing.map(({ name, base, shape, photos }) => {
  const xs = shape.map(p => p[0]), ys = shape.map(p => p[1]), x = Math.min(...xs), y = Math.min(...ys), w = Math.max(...xs) - x, h = Math.max(...ys) - y, c = sheet(w, h, true), q = c.getContext("2d");
  line(q, shape.map(([a, b]) => [a - x, b - y])); q.fill(); const own = q.getImageData(0, 0, w, h); for (let i = 3; i < own.data.length; i += 4) own.data[i] = own.data[i] > 127 ? 255 : 0; q.putImageData(own, 0, 0);
  q.globalCompositeOperation = "source-in"; q.drawImage(picture, -x, -y); return { name, base, photos, c, x, y, w, h, solid: own.data };
});
export const behind = (one, x, y) => y < front(one.base, x);
export const covers = (all, x, y) => all.some(one => { const a = x - one.x, b = y - one.y; return a >= 0 && b >= 0 && a < one.w && b < one.h && one.solid[(b * one.w + a) * 4 + 3]; });
/* Points spread over her from the waist up: hidden legs need no outline */
export function upper(big) { const body = []; for (let y = 54; y < 110; y += 5) for (let x = -14; x <= 14; x += 4) body.push([x * big, -y * big]); return body; }

/* The sheet enlarged once: each new pixel is the middle of four samples, with a hard edge */
export function enlarged(drawn, BIG) {
  const w = drawn.width, small = sheet(w, drawn.height, true), q = small.getContext("2d"); q.drawImage(drawn, 0, 0);
  const from = q.getImageData(0, 0, w, drawn.height).data, c = sheet(w * BIG, drawn.height * BIG, true), to = c.getContext("2d").createImageData(c.width, c.height);
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) {
    const sum = [0, 0, 0]; let n = 0;
    for (const u of [0.25, 0.75]) for (const v of [0.25, 0.75]) { const i = (Math.floor((y + v) / BIG) * w + Math.floor((x + u) / BIG)) * 4; if (from[i + 3] > 127) { n++; for (let k = 0; k < 3; k++) sum[k] += from[i + k]; } }
    if (n >= 2) { const i = (y * c.width + x) * 4; for (let k = 0; k < 3; k++) to.data[i + k] = Math.round(sum[k] / n); to.data[i + 3] = 255; }
  }
  c.getContext("2d").putImageData(to, 0, 0); return c;
}

/* Her edge in one pose: a light line just inside it, and a dark one just outside so that it can be read on pale things too */
export function edges(walk, WIDE, HIGH, FOOT) {
  const edges = new Map();
  return function edge(pose, way) {
    const key = pose + 5 * way; if (edges.has(key)) return edges.get(key);
    const w = WIDE, h = HIGH, pixels = walk.getContext("2d").getImageData(pose * w, way * h, w, h).data, lines = { light: [], dark: [] };
    const own = (a, b) => a >= 0 && b >= 0 && a < w && b < h && pixels[(b * w + a) * 4 + 3] > 127;
    const meets = (a, b, n, what) => { for (let d = -n; d <= n; d++) for (let e = -n; e <= n; e++) if (own(a + e, b + d) === what) return true; return false; };
    for (let b = -1; b <= h; b++) for (let a = -1; a <= w; a++) if (own(a, b) ? meets(a, b, 2, false) : meets(a, b, 1, true)) lines[own(a, b) ? "light" : "dark"].push([a - FOOT[0], b - FOOT[1]]);
    edges.set(key, lines); return lines;
  };
}

/* How the room fits the screen: 0 is the whole room, 1 is closer, around the point `eye` */
export function fit(room, canvas, close, eye) {
  const w = canvas.width / room.width, h = canvas.height / room.height, most = Math.min(w, h), even = Math.floor(most);
  const whole = even && even / most > 0.8 ? even : most;  // pixels are whole squares unless that would waste much of the screen
  const big = Math.max(2, Math.round(whole * 2)), scale = close === 0 ? whole : close === 1 ? big : whole + (big - whole) * close, wide = room.width * scale, high = room.height * scale;
  const place = (size, long, at) => long <= size ? Math.floor((size - long) / 2) : Math.round(Math.max(size - long, Math.min(0, size / 2 - at * scale)));
  return { scale, left: place(canvas.width, wide, eye[0]), top: place(canvas.height, high, eye[1]), wide, high };
}
