"use strict";
/* The four people in the player's size and style. The body is the player's own, in other colors with an
   apron; the head is drawn here. Every pose is 32 by 48. */
const WIDE = 32, TALL = 48, DARK = "#100e12", GOLD = "#f7b50c";

// The colors of the player's picture, by what they are
const PARTS = { "#783916": ["skin", 1], "#a85423": ["skin", 0], "#b9612b": ["skin", 0],
  "#ffdf55": ["top", 0], "#ffca20": ["top", 0], "#f7b50c": ["top", 0], "#b46b05": ["top", 1], "#814108": ["top", 1],
  "#fff5d6": ["apron", 0], "#edcf92": ["apron", 1], "#4069ae": ["legs", 0], "#345999": ["legs", 0], "#23396b": ["legs", 1], "#12172a": ["legs", 1] };
const NECK = 23;  // the first row below the head

const ROWS = ["front", "back", "left", "right"];

/* All poses of one person, laid out like the player's: four directions down, standing and four steps across. */
function figure(player, who, look) {
  const c = document.createElement("canvas"); c.width = WIDE * 5; c.height = TALL * 4;
  const g = c.getContext("2d", { willReadFrequently: true });
  g.drawImage(player, 0, 0);
  for (let row = 0; row < 3; row++) for (let pose = 0; pose < 5; pose++) {
    const way = ROWS[row], all = g.getImageData(pose * WIDE, row * TALL, WIDE, TALL), d = all.data;
    let up = 0;  // the head rises and sinks a little with each step
    while (!d.subarray(up * WIDE * 4, (up + 1) * WIDE * 4).some((v, i) => i % 4 === 3 && v)) up++;
    up -= 2;
    for (let i = 0; i < d.length; i += 4) {
      if (i / 4 < (NECK + up) * WIDE) { d[i + 3] = 0; continue; }
      const part = PARTS["#" + [d[i], d[i + 1], d[i + 2]].map(v => v.toString(16).padStart(2, "0")).join("")];
      if (d[i + 3] && part) { const to = look[part[0]][part[1]]; for (let k = 0; k < 3; k++) d[i + k] = parseInt(to.slice(1 + 2 * k, 3 + 2 * k), 16); }
    }
    g.putImageData(all, pose * WIDE, row * TALL);
    const p = (x, y, w, h, color) => { g.fillStyle = color; g.fillRect(x + pose * WIDE, y + up + row * TALL, w, h); };
    BODY[way](p, look, who); HEAD[way](p, look); HAIR[who][way](p, look.hair[0], look.hair[1], look);
  }
  for (let pose = 0; pose < 5; pose++) { g.save(); g.translate((pose + 1) * WIDE, 3 * TALL); g.scale(-1, 1); g.clearRect(0, 0, WIDE, TALL); g.drawImage(c, pose * WIDE, 2 * TALL, WIDE, TALL, 0, 0, WIDE, TALL); g.restore(); }
  return c;
}

/* What they carry. The squares are as large as those of the figures. */
const ITEMS = {
  cup: [[0, 0, 6, 6, DARK], [1, 1, 4, 4, "#e4d3b4"], [1, 1, 4, 1, "#fff5d6"], [6, 2, 1, 2, DARK]],
  tool: [[0, 0, 3, 9, DARK], [1, 1, 1, 3, "#e4d3b4"], [1, 4, 1, 4, "#a8673a"]],
  clay: [[0, 0, 8, 6, DARK], [1, 1, 6, 4, "#7a5a4c"], [2, 1, 3, 1, "#9c7a68"]],
  pot: [[0, 0, 7, 8, DARK], [1, 1, 5, 6, "#cfb08a"], [1, 1, 5, 1, "#8f6e50"], [1, 2, 1, 5, "#e8d0ac"]],
  parcel: [[0, 0, 9, 6, DARK], [1, 1, 7, 4, "#c98f56"], [4, 1, 1, 4, "#efe0b8"]],
  box: [[0, 0, 11, 9, DARK], [1, 1, 9, 7, "#b97a45"], [1, 1, 9, 2, "#d39a60"], [5, 1, 1, 7, "#efe0b8"]],
  paper: [[0, 0, 11, 4, DARK], [1, 1, 9, 2, "#f0e2c4"], [1, 1, 1, 2, "#c9ad86"]],
};
function drawItem(g, name, x, y, big) {
  const wide = Math.max(...ITEMS[name].map(([a, , w]) => a + w));
  for (const [a, b, w, h, color] of ITEMS[name]) { g.fillStyle = color; g.fillRect(x + (a - Math.floor(wide / 2)) * big, y + b * big, w * big, h * big); }
}

const plaid = p => { for (const x of [8, 10, 21, 23]) for (let y = 25; y < 32; y += 3) p(x, y, 1, 1, "#c4555a"); };
const BODY = {
  front(p, { apron: [a, b], top }, who) {
    if (who === "theo") plaid(p);
    p(12, 25, 8, 2, top[0]); p(12, 25, 1, 3, a); p(19, 25, 1, 3, a);   // the shirt, and the straps
    p(12, 28, 8, 5, a); p(10, 33, 12, 1, b); p(10, 34, 12, 6, DARK); p(11, 34, 10, 5, a); p(11, 38, 10, 1, b); p(13, 35, 6, 1, b);
    if (who === "imani") for (const [x, y] of [[13, 29], [17, 30], [15, 36], [18, 37]]) p(x, y, 1, 1, "#c9ad9c");
  },
  back(p, { apron: [a, b], top }, who) {
    p(12, 25, 8, 8, top[0]); p(12, 28, 8, 1, top[1]); p(12, 31, 8, 1, top[1]);
    if (who === "theo") { plaid(p); for (let y = 25; y < 32; y += 3) for (let x = 13; x < 20; x += 3) p(x, y, 1, 1, "#c4555a"); }
    p(11, 33, 10, 1, a); p(14, 32, 4, 3, b); p(13, 32, 2, 2, a); p(17, 32, 2, 2, a); p(14, 35, 1, 4, a); p(17, 35, 1, 3, a);
  },
  left(p, { apron: [a, b] }, who) {
    if (who === "theo") for (const [x, y] of [[12, 25], [15, 24], [17, 27], [13, 29], [16, 31]]) p(x, y, 1, 1, "#c4555a");
    p(11, 26, 2, 7, a); p(11, 33, 4, 6, a); p(11, 38, 4, 1, b); p(10, 33, 1, 6, DARK); p(11, 33, 7, 1, b);
  },
};
const HEAD = {
  left(p, { skin: [a, b] }) {
    p(12, 21, 8, 3, DARK); p(13, 21, 6, 3, b); p(9, 9, 14, 12, DARK); p(10, 21, 11, 1, DARK); p(8, 15, 1, 3, DARK);
    p(10, 10, 12, 10, a); p(9, 16, 1, 1, a); p(10, 20, 10, 1, b); p(11, 15, 1, 3, DARK); p(10, 19, 2, 1, b); p(17, 15, 1, 3, b);
  },
  front(p, { skin: [a, b] }) {
    p(12, 21, 8, 4, DARK); p(13, 21, 6, 3, b); p(14, 24, 4, 1, b);
    p(8, 14, 16, 5, DARK); p(9, 15, 1, 3, b); p(22, 15, 1, 3, b);
    p(9, 9, 14, 11, DARK); p(10, 20, 12, 1, DARK); p(11, 21, 10, 1, DARK);
    p(10, 10, 12, 10, a); p(11, 20, 10, 1, b); p(13, 15, 1, 3, DARK); p(18, 15, 1, 3, DARK); p(14, 19, 4, 1, b);
  },
  back(p, { skin: [a, b] }) { p(12, 21, 8, 3, DARK); p(13, 21, 6, 2, a); p(13, 22, 6, 1, b); p(8, 14, 16, 5, DARK); p(9, 15, 1, 3, a); p(22, 15, 1, 3, a); },
};
/* Rows of a rounded shape, dark at the edge: [first row, [left, width], ...] */
const round = (p, y, rows, color) => { rows.forEach(([x, w], i) => p(x - 1, y + i - (i ? 0 : 1), w + 2, i ? 1 : 2, DARK)); const [x, w] = rows.at(-1); p(x, y + rows.length, w, 1, DARK); rows.forEach(([a, b], i) => p(a, y + i, b, 1, color)); };
const cap = (p, h, l) => { round(p, 6, [[12, 8], [10, 12], [9, 14], [9, 14], [9, 14]], h); p(12, 7, 6, 1, l); };       // hair on the skull, from the front
const nape = (p, h, l) => { round(p, 6, [[12, 8], [10, 12], [9, 14], [9, 14], [9, 14], [9, 14], [9, 14], [9, 14], [9, 14], [9, 14], [9, 14], [10, 12], [10, 12], [11, 10]], h); p(12, 8, 6, 1, l); };
const bun = (p, h, l) => { round(p, 1, [[14, 4], [13, 6], [12, 8], [12, 8], [13, 6]], h); p(14, 2, 3, 1, l); };
const puff = (p, h, l) => { round(p, 1, [[11, 3], [9, 13], [7, 17], [7, 18], [6, 19], [7, 18], [7, 17], [9, 14]], h); p(17, 0, 4, 1, DARK); p(17, 1, 4, 1, h); for (const [x, y] of [[10, 3], [15, 2], [20, 4], [9, 6], [14, 5], [18, 7]]) p(x, y, 2, 1, l); };
const rear = (p, h, from = 18, to = 19) => p(from, 9, 22 - from, to - 9, h);                                           // the back of the head, from the side
const shift = (p, by) => (x, y, w, h, color) => p(x + by, y, w, h, color);
const HAIR = {
  imani: {
    front(p, h, l) { cap(p, h, l); p(10, 10, 12, 2, h); p(12, 11, 8, 1, l); puff(p, h, l);
      for (const x of [11, 17]) { p(x, 14, 4, 5, GOLD); p(x + 1, 15, 2, 3, "#6b3a22"); p(x + 1, 16, 2, 1, DARK); } p(15, 15, 2, 1, GOLD); p(8, 19, 1, 2, GOLD); p(23, 19, 1, 2, GOLD); },
    back(p, h, l) { nape(p, h, l); puff(p, h, l); },
    left(p, h, l) { cap(p, h, l); p(11, 10, 11, 2, h); rear(p, h); puff(shift(p, 2), h, l); p(10, 14, 4, 5, GOLD); p(11, 15, 2, 3, "#6b3a22"); p(11, 16, 1, 1, DARK); p(14, 15, 3, 1, GOLD); p(17, 18, 1, 2, GOLD); },
  },
  theo: {
    front(p, h, l) { round(p, 4, [[11, 9], [9, 13], [8, 16], [8, 16], [8, 16], [8, 16]], h); for (const [x, y] of [[11, 5], [16, 4], [20, 6], [9, 8], [14, 7], [18, 8]]) p(x, y, 2, 1, l); p(9, 10, 3, 1, h); p(15, 10, 3, 1, h); p(20, 10, 3, 1, h);
      p(9, 11, 1, 6, h); p(22, 11, 1, 6, h); p(10, 18, 12, 2, h); p(11, 20, 10, 1, h); p(14, 18, 4, 1, "#9c5a3c"); },
    back(p, h, l) { nape(p, h, l); round(p, 4, [[11, 9], [9, 13], [8, 16], [8, 16], [8, 16], [8, 16]], h); p(8, 10, 16, 1, h);
      for (const [x, y] of [[11, 5], [16, 4], [20, 6], [9, 8], [14, 7], [18, 8], [11, 11], [16, 12], [20, 10], [13, 15], [18, 16]]) p(x, y, 2, 1, l); },
    left(p, h, l) { round(p, 4, [[11, 9], [9, 13], [8, 16], [8, 16], [8, 16], [8, 16]], h); rear(p, h, 18, 17); for (const [x, y] of [[11, 5], [16, 4], [20, 6], [9, 8], [14, 7], [18, 8], [20, 12]]) p(x, y, 2, 1, l);
      p(15, 10, 2, 8, h); p(10, 18, 8, 2, h); p(10, 20, 9, 1, h); p(10, 18, 2, 1, "#9c5a3c"); },
  },
  nora: {
    front(p, h, l) { cap(p, h, l); p(10, 10, 12, 2, h); p(10, 12, 4, 1, h); p(9, 11, 1, 7, h); p(22, 11, 1, 7, h); p(20, 12, 2, 1, h); bun(p, h, l); },
    back(p, h, l) { nape(p, h, l); bun(p, h, l); },
    left(p, h, l) { cap(p, h, l); p(10, 10, 12, 1, h); p(10, 11, 2, 2, h); p(14, 11, 4, 3, h); rear(p, h); bun(shift(p, 4), h, l); },
  },
  edith: {
    front(p, h, l) { cap(p, h, l); p(10, 10, 12, 1, h); p(10, 11, 3, 1, h); p(19, 11, 3, 1, h); p(9, 11, 1, 5, h); p(22, 11, 1, 5, h); bun(p, h, l);
      for (const x of [11, 17]) { p(x, 14, 4, 1, "#5a4630"); p(x, 18, 4, 1, "#5a4630"); p(x, 14, 1, 5, "#5a4630"); p(x + 3, 14, 1, 5, "#5a4630"); } p(15, 15, 2, 1, "#5a4630"); },
    back(p, h, l) { nape(p, h, l); bun(p, h, l); },
    left(p, h, l) { cap(p, h, l); p(10, 10, 12, 1, h); p(13, 11, 5, 3, h); rear(p, h, 18, 18); bun(shift(p, 4), h, l);
      p(10, 14, 4, 1, "#5a4630"); p(10, 18, 4, 1, "#5a4630"); p(13, 14, 1, 5, "#5a4630"); p(14, 15, 3, 1, "#5a4630"); },
  },
};
