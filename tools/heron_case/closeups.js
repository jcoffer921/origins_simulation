"use strict";
/* Close-ups: a piece of the room, enlarged without blur, and what a closer eye would see drawn over
   it in squares. Every one is made the same way, whether it matters or not. */
const UNIT = 4, DARK = "#17131c", PAPER = "#f3e6c8", LINE = "#8a7a66", CLAY = "#cfc3ac";

function lines(p, x, y, widths, color = LINE, gap = 4) { widths.forEach((w, i) => p(x, y + i * gap, w, 1, color)); }
function sheet(p, x, y, w, h, color = PAPER) { p(x - 1, y - 1, w + 2, h + 2, DARK); p(x, y, w, h, color); p(x, y + h - 1, w, 1, "#d8c39a"); }

const OVER = {
  border(p) { p(0, 0, 80, 60, "#7d4a30"); for (let y = 6; y < 60; y += 11) p(0, y, 80, 1, "#653a26"); sheet(p, 9, 7, 62, 46, "#f8f0dc"); p(14, 11, 52, 31, "#16254d");
    for (let i = 0; i < 9; i++) p(16 + i * 6, 12 + (i * 7) % 17, 1, 4, "#4f70b5"); p(27, 14, 26, 26, "#c9973a"); p(28, 15, 24, 24, "#6d5638"); p(36, 21, 8, 16, "#2c4aa8"); p(38, 18, 4, 3, "#2c4aa8"); p(39, 25, 2, 8, "#f8f0dc"); },
  chip(p) { p(30, 34, 5, 2, "#8a5b16"); p(33, 36, 6, 2, "#8a5b16"); p(32, 33, 2, 2, "#fbe38c"); p(38, 38, 3, 2, "#fbe38c"); p(47, 45, 4, 3, DARK); p(48, 45, 2, 2, "#3c62cc"); },
  crack(p) { [[33, 18, 6], [31, 19, 11], [30, 21, 13], [29, 23, 16], [28, 26, 18], [28, 29, 17], [27, 32, 19], [29, 35, 16], [30, 38, 13], [32, 41, 9], [35, 43, 4]].forEach(([x, y, w]) => p(x, y, w, 3, "#2c4aa8")); p(32, 21, 3, 18, "#4a6ed6"); p(38, 27, 1, 15, "#f4ecd8"); p(35, 41, 4, 1, "#f4ecd8"); p(38, 26, 4, 2, "#f4ecd8");
    [[43, 17], [42, 20], [43, 23], [41, 26], [42, 29], [40, 32], [41, 35], [39, 38], [40, 41], [38, 44]].forEach(([x, y]) => p(x, y, 1, 3, DARK)); p(25, 50, 3, 1, "#f4ecd8"); p(31, 52, 2, 1, "#f4ecd8"); p(45, 51, 3, 1, "#f4ecd8"); },
  letter(p) { sheet(p, 14, 6, 52, 48); p(20, 11, 26, 3, "#4a3a30"); lines(p, 20, 19, [38, 34, 24]); p(20, 33, 34, 2, "#4a3a30"); p(20, 38, 34, 2, "#4a3a30"); p(46, 45, 14, 3, "#b03a2c"); },
  prints(p) { [[34, 50], [42, 43], [34, 34], [42, 27], [34, 18]].forEach(([x, y]) => { p(x, y, 4, 6, "#1c2740b0"); p(x, y + 7, 4, 2, "#1c2740b0"); }); },
  soil(p) { p(22, 14, 34, 5, "#c0603c"); p(22, 19, 34, 2, "#7d3521"); p(24, 21, 30, 24, "#a94f30"); p(27, 45, 24, 3, "#7d3521"); p(26, 21, 4, 22, "#cf7850"); p(25, 15, 28, 3, "#3a2219"); p(36, 15, 7, 3, DARK); p(18, 45, 3, 1, "#3a2219"); p(58, 46, 4, 1, "#3a2219"); },
  camera(p) { p(18, 40, 46, 12, "#4d6a72"); p(20, 38, 40, 3, "#c9b48e"); p(22, 16, 36, 23, DARK); p(23, 17, 34, 21, "#e4dcc8"); p(23, 30, 34, 8, "#4b4650"); p(33, 19, 14, 12, DARK); p(35, 21, 10, 8, "#33456f"); p(37, 22, 3, 3, "#a9c4ea"); p(26, 20, 4, 4, "#d9604a"); p(50, 20, 5, 3, "#fbe38c"); p(27, 34, 26, 2, DARK); },
  screen(p) { p(8, 6, 64, 48, DARK); p(9, 7, 62, 46, "#e4dcc8"); p(18, 16, 44, 22, DARK); p(20, 18, 40, 18, "#9fc08a"); [[24, 21, 6, 1], [24, 21, 1, 12], [24, 26, 6, 1], [29, 26, 1, 7], [24, 32, 6, 1], [33, 24, 1, 1], [33, 29, 1, 1]].forEach(one => p(...one, "#1d2b1d"));
    for (let i = 0; i < 18; i++) p(37 + Math.floor(i / 2), 35 - i, 12, 1, "#d5e8c4"); p(22, 44, 8, 4, "#d9604a"); p(50, 44, 8, 4, "#4b4650"); },
  sign(p) { sheet(p, 24, 17, 34, 22); p(28, 21, 26, 3, "#b03a2c"); p(28, 26, 26, 3, "#b03a2c"); lines(p, 33, 33, [17], "#2c4aa8"); },
  log(p) { sheet(p, 12, 7, 56, 46); p(17, 11, 26, 3, "#4a3a30"); for (let i = 0; i < 3; i++) { p(17, 19 + i * 6, 3, 3, "#b03a2c"); p(23, 20 + i * 6, 18 + i * 7, 1, LINE); } p(12, 38, 56, 1, "#d8c39a"); lines(p, 17, 42, [44, 30], "#2c4aa8"); },
  glove(p) { p(26, 14, 1, 6, "#d9a441"); p(18, 20, 16, 20, DARK); p(19, 21, 14, 18, "#a8673a"); p(14, 26, 5, 9, DARK); p(15, 27, 5, 7, "#a8673a"); p(19, 35, 14, 5, "#6d3d22"); p(22, 22, 2, 12, "#c4834e"); p(55, 14, 2, 26, DARK); p(60, 14, 2, 26, DARK); p(55, 14, 7, 2, DARK); sheet(p, 40, 44, 34, 10); lines(p, 43, 47, [27, 20]); },
  brush(p) { p(6, 14, 68, 32, DARK); p(8, 16, 64, 28, "#efe8d8"); p(8, 16, 64, 3, "#cfc6b2"); p(20, 26, 22, 1, "#d6ccb8"); p(46, 36, 16, 1, "#d6ccb8"); for (let i = 0; i < 13; i++) p(18 + i * 3, 38 - i * 2, 4, 3, i > 9 ? "#f8f4ea" : i > 7 ? "#c9973a" : "#7a4a2a"); p(4, 48, 40, 4, "#7d8b93"); },
  note(p) { sheet(p, 26, 32, 30, 17, CLAY); lines(p, 30, 36, [22], "#7a6a58"); lines(p, 30, 40, [15], "#7a6a58"); p(46, 39, 7, 8, "#b3a68e"); p(48, 41, 3, 1, "#cfc3ac"); p(47, 43, 5, 1, "#cfc3ac"); p(48, 45, 3, 1, "#cfc3ac"); },
  squares(p) { p(6, 8, 68, 46, DARK); p(7, 9, 66, 44, "#b07b44"); p(10, 12, 60, 38, "#8a5a30"); [[14, 16], [38, 14], [24, 30], [47, 31]].forEach(([x, y]) => { p(x, y, 19, 15, "#5e3b20"); p(x, y, 18, 14, "#dcc49a"); p(x + 9, y, 1, 14, "#c4a878"); p(x, y + 7, 18, 1, "#c4a878"); }); p(7, 9, 66, 3, "#e8d6a8"); p(11, 7, 58, 3, "#d8c08a"); },
  mitt(p) { p(8, 36, 24, 10, DARK); p(9, 37, 22, 8, "#c9a878"); p(9, 40, 22, 1, "#a98858"); p(60, 34, 12, 12, DARK); p(61, 35, 10, 10, "#d9c49c"); p(61, 39, 10, 1, "#a98858"); p(61, 42, 10, 1, "#a98858"); p(38, 24, 16, 22, DARK); p(39, 25, 14, 20, "#a8673a"); p(53, 30, 5, 9, DARK); p(52, 31, 5, 7, "#a8673a"); p(39, 40, 14, 5, "#6d3d22"); p(42, 26, 2, 13, "#c4834e"); },
  news(p) { sheet(p, 16, 5, 48, 50); p(20, 8, 40, 4, "#4a3a30"); p(20, 15, 22, 16, DARK); p(21, 16, 20, 14, "#8fa3b0"); p(27, 21, 8, 6, "#e5c04a"); lines(p, 20, 33, [22], "#4a3a30"); lines(p, 45, 16, [15, 13, 15, 11, 15, 12]); lines(p, 20, 39, [40, 36, 40, 28]); },
  label(p) { p(28, 44, 26, 8, DARK); p(29, 45, 24, 6, "#e5c04a"); lines(p, 32, 47, [18, 12], "#4a3a30", 2); },
  hours(p) { [[12, 14], [48, 11], [12, 16], [48, 12]].forEach(([x, w], i) => { const y = i < 2 ? 12 : 34; sheet(p, x, y, 22, 9); lines(p, x + 3, y + 3, [w], "#4a3a30"); lines(p, x + 3, y + 6, [9], "#b03a2c"); p(x + 10, y + 12, 2, 4, "#c9973a"); }); },
};

/* A picture of a note: pieces of `room` and `photo`, which may both be missing. */
function closeup(shot, draw, room, photo) {
  const canvas = document.createElement("canvas"), g = canvas.getContext("2d");
  canvas.width = 80 * UNIT; canvas.height = 60 * UNIT;
  g.imageSmoothingEnabled = false;
  g.fillStyle = "#4a3a34"; g.fillRect(0, 0, canvas.width, canvas.height);
  if (shot === "photo") {
    if (photo) { g.imageSmoothingEnabled = true; const part = draw === "unmarked" ? 0.86 : 1;  // the painted time is in the last rows
      g.drawImage(photo, photo.width * (1 - part) / 2, 0, photo.width * part, photo.height * part, 0, 0, canvas.width, canvas.height); }
    else { g.fillStyle = "#c9973a"; g.fillRect(110, 40, 100, 140); g.fillStyle = "#2c4aa8"; g.fillRect(140, 90, 40, 80); }
  } else if (room) g.drawImage(room, ...shot, 0, 0, canvas.width, canvas.height);
  const p = (x, y, w, h, color) => { g.fillStyle = color; g.fillRect(x * UNIT, y * UNIT, w * UNIT, h * UNIT); };
  if (OVER[draw]) OVER[draw](p);
  return canvas;
}
