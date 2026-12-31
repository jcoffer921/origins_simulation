/* Draws everybody, the player included, from the same sheets with one routine, so that nobody looks pasted in.
   `put` is what somebody wears and looks like (outfit in library.py). Without it: the player. */
import { sheet } from "./picture.js";
export const WIDE = 80, HIGH = 136, UP = 16;  // a cell of the walking sheet with 16 more rows above it for tall hair
const ROW = [0, 1, 2, 2], NOD = [0, 1, -1, 1, -1];  // the head's rise and fall in each step; the right side mirrors the left
const CHIN = 27;  // below the mouth. From here down a beard turns gray with the temples, as in web/portrait.py
const STUBBLE = 1;  // drawn as a shade of the skin, so gray stubble brings its own color: above the mouth and below
export const SHEETS = ["body", "head", "skin", "hair", "beard", "own"];
const hex = (d, i) => ((d[i] << 16) | (d[i + 1] << 8) | d[i + 2]).toString(16).padStart(6, "0");

export class Figures {
  constructor(pictures) {
    this.sheets = Object.fromEntries(SHEETS.map((name, n) => { const m = pictures[n], c = sheet(m.width, m.height, true), q = c.getContext("2d"); q.drawImage(m, 0, 0); return [name, { w: m.width, data: q.getImageData(0, 0, m.width, m.height).data }]; }));
    this.left = 0;  // colors of the sheets that stayed on somebody by mistake, for the tests
  }
  part(name, column, row, down = UP, high = 120) {
    const { w, data } = this.sheets[name], made = new Array(WIDE * HIGH).fill(null);
    for (let y = 0; y < high; y++) for (let x = 0; x < WIDE; x++) { const i = ((row * high + y) * w + column * WIDE + x) * 4, to = y + down; if (data[i + 3] > 127 && to >= 0 && to < HIGH) made[to * WIDE + x] = hex(data, i); }
    return made;
  }
  dots(put, way, pose = 0) {
    const row = ROW[way], nod = NOD[pose], all = this.part("body", pose, row), over = (part, change = c => c) => part.forEach((c, i) => { if (c) all[i] = change(c, i); });
    if (!put) over(this.part("head", pose, row));
    else {
      const dyed = c => put.colors[c] ?? c, hair = put.own ? this.part("own", put.hair, row, nod, 64) : this.part("hair", put.hair, row, UP + nod);
      all.forEach((c, i) => { if (c) all[i] = dyed(c); }); over(this.part("skin", put.skin, row, UP + nod));
      const under = i => Math.floor(i / WIDE) - UP - nod >= CHIN;
      if (put.beard) { const plain = this.part("beard", 0, row, UP + nod); over(this.part("beard", put.beard, row, UP + nod).map((c, i) => c !== plain[i] ? c : null), (c, i) => put.beard === STUBBLE && put.stubble?.[+under(i)] || put.temples && under(i) && put.temples[c] || dyed(c)); }
      const beside = i => { const x = i % WIDE, y = Math.floor(i / WIDE) - UP - nod; return row === 2 ? x >= 36 && x <= 47 && y >= 11 && y <= 22 : Math.abs(x - 40) >= 7 && y >= 9 && y <= 19; };
      over(hair, (c, i) => put.temples && beside(i) && put.temples[c] || dyed(c));
      const fresh = new Set([...Object.values(put.colors), ...Object.values(put.temples ?? {})]); this.left += all.filter(c => c && put.colors[c] && !fresh.has(c)).length;
    }
    return way === 3 ? all.map((_, i) => all[i - i % WIDE + WIDE - 1 - i % WIDE]) : all;
  }
  /* Enlarged with a hard edge: each new pixel is the middle of four samples */
  cell(put, way, pose, by) {
    const all = this.dots(put, way, pose), w = WIDE * by, h = HIGH * by, c = sheet(w, h, true), q = c.getContext("2d"), to = q.createImageData(w, h), rgb = all.map(one => one && [0, 2, 4].map(k => parseInt(one.slice(k, k + 2), 16)));
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let n = 0, r = 0, g = 0, b = 0;
      for (const v of [0.25, 0.75]) for (const u of [0.25, 0.75]) { const one = rgb[Math.floor((y + v) / by) * WIDE + Math.floor((x + u) / by)]; if (one) { n++; r += one[0]; g += one[1]; b += one[2]; } }
      if (n >= 2) { const i = (y * w + x) * 4; to.data[i] = Math.round(r / n); to.data[i + 1] = Math.round(g / n); to.data[i + 2] = Math.round(b / n); to.data[i + 3] = 255; }
    }
    q.putImageData(to, 0, 0); return c;
  }
}

/* The world's date on the painted sign, and no clock: the simulation has no time of day. */
export function dated(picture, date) {
  const q = picture.getContext("2d"); q.drawImage(picture, 1425, 100, 235, 84, 1425, 14, 235, 84);
  q.fillStyle = "#070b22"; q.fillRect(130, 72, 180, 32); q.font = "25px Georgia, serif"; q.textAlign = "center"; q.textBaseline = "alphabetic"; q.fillStyle = "#f3e6c8"; q.fillText(date, 213, 95);
}
