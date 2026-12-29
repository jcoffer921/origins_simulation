"use strict";
/* Everything seen on the floor. Rooms, things and people are PLACEHOLDERS, drawn from rectangles in
   the same pixel size as Maya, who is the only finished figure. To replace one, draw a picture here. */
const TILE = 16, WIDE = 32, TALL = 48;
const DARK = "#17131c";

function painter(g, left, top) {
  return (x, y, w, h, color) => { g.fillStyle = color; g.fillRect(left + x, top + y, w, h); };
}

/* A box standing on the floor: its top, and the front below it. */
function box(p, w, h, up, top, front, edge = DARK) {
  p(0, -up, w, h + up, edge);
  p(1, 1 - up, w - 2, h - 3, top);
  p(1, h - 1 - up, w - 2, up, front);
}

const FURNITURE = {
  window(p, w, h) { p(0, 2, w, h + 6, "#6b4a32"); p(2, 4, w - 4, h + 2, "#14264f"); p(2, 12, w - 4, h - 6, "#0c1733");
    p(8, 7, 1, 1, "#fff1cf"); p(27, 6, 1, 1, "#fff1cf"); p(37, 9, 1, 1, "#b9c3d6"); p(w / 2 - 1, 4, 2, h + 2, "#6b4a32"); },
  counter(p, w, h) { box(p, w, h, 8, "#c98f55", "#7d4a2b"); for (let x = 10; x < w - 4; x += 20) p(x, 10, 1, 5, "#5d3520"); },
  booth(p, w, h) { p(0, -10, w, 12, DARK); p(1, -9, w - 2, 10, "#96303e"); p(1, -9, w - 2, 2, "#c24b58");
    p(4, 4, w - 8, h - 8, DARK); p(5, 5, w - 10, h - 14, "#d9b482"); p(5, h - 9, w - 10, 4, "#8a5a35");
    p(w / 2 - 3, 8, 3, 5, "#c24b32"); p(w / 2 + 1, 9, 3, 4, "#f4ead0"); p(0, h - 4, w, 4, DARK); p(1, h - 4, w - 2, 3, "#96303e"); },
  plant(p) { p(4, 6, 8, 9, DARK); p(5, 7, 6, 7, "#a5603a"); p(2, -8, 12, 14, "#245a3c"); p(5, -11, 5, 12, "#378052"); },
  frontdoor(p, w) { p(2, 0, w - 4, 16, "#6b4a32"); p(4, 2, w / 2 - 6, 12, "#2b4a80"); p(w / 2 + 2, 2, w / 2 - 6, 12, "#2b4a80"); },
  backdoor(p) { p(0, 4, 16, 28, DARK); p(1, 5, 14, 27, "#56636e"); p(11, 19, 2, 2, "#ffc72c"); },
  oven(p, w, h) { box(p, w, h, 12, "#9aa4ae", "#5b6570"); p(5, 5, w - 10, 7, DARK); p(6, 6, w - 12, 5, "#7a3a1c"); },
  sink(p, w, h) { box(p, w, h, 8, "#b7c1c9", "#6d7984"); p(6, -5, 15, 9, "#4a5661"); p(27, -5, 15, 9, "#4a5661"); p(23, -11, 2, 7, "#e4e9ed");
    p(29, -8, 9, 5, "#f4ead0"); p(31, -11, 8, 4, "#e4d7b8"); },
  table(p, w, h) { box(p, w, h, 6, "#aeb8c0", "#66717b"); p(w - 16, 1, 9, 5, "#8a5a35"); p(w - 13, 2, 7, 1, "#e4e9ed"); },
  boxes(p, w, h) { p(0, -8, w, h + 8, DARK); p(1, -7, w - 2, 14, "#c99c63"); p(1, 7, 14, h - 8, "#a87d49"); p(16, 7, w - 17, h - 8, "#b58a54");
    p(5, 12, 6, 3, "#f4ead0"); p(20, 14, 7, 3, "#f4ead0"); },
  heater(p, w, h) { p(1, -22, w - 2, h + 22, DARK); p(2, -21, w - 4, h + 20, "#cfd6da"); p(2, -21, 3, h + 20, "#eef1f3"); p(6, 4, 4, 3, "#e8862e"); },
  board(p, w) { p(0, 0, w, 26, "#8a5a35"); p(2, 2, w - 4, 22, "#23302b"); p(12, 5, 22, 2, "#f19ab5"); p(6, 10, 30, 1, "#e98aa8");
    p(6, 14, 24, 1, "#e98aa8"); p(6, 18, 28, 1, "#e98aa8"); p(36, 25, 5, 1, "#f19ab5"); },
  jukebox(p) { p(0, -18, 16, 33, DARK); p(1, -17, 14, 31, "#8a3fa0"); p(3, -15, 10, 9, "#ffc72c"); p(4, -14, 8, 7, "#fff1cf"); p(3, -3, 10, 2, "#4fd0c8"); p(3, 2, 10, 9, "#5a2470"); },
  photo(p) { p(7, 6, 18, 15, "#caa24c"); p(9, 8, 14, 11, "#d8cdb4"); p(14, 10, 4, 4, "#6b5a48"); p(12, 14, 8, 5, "#8d7c66"); p(19, 9, 2, 3, "#eee6d2"); },
  pie(p) { p(1, -12, 14, 13, "#dfe8ee"); p(2, -11, 12, 11, "#8fa6b5"); p(4, -5, 8, 4, "#c78743"); p(5, -6, 5, 2, "#a3283a"); },
  coffee(p) { p(1, -16, 14, 17, DARK); p(2, -15, 12, 15, "#7d8791"); p(4, -13, 8, 3, "#2a3038"); p(5, -7, 6, 6, "#2f1c12"); p(12, -12, 1, 1, "#ff5a4a"); },
  station(p, w, h) { box(p, w, h, 8, "#b9824d", "#6f4428"); p(5, -8, 3, 6, "#b3242b"); p(12, -6, 8, 4, "#f4ead0"); p(24, -9, 4, 7, "#8a4a22"); p(24, -10, 4, 2, "#dfe5ea"); },
  cards(p) { p(4, 4, 24, 20, "#5b4030"); p(6, 6, 20, 16, "#2f231d"); for (let i = 0; i < 6; i++) p(8 + (i % 3) * 6, 8 + (i > 2) * 7, 4, 5, i < 3 ? "#f4ead0" : "#8d7c66"); },
  stove(p, w, h) { box(p, w, h, 12, "#3b434c", "#22272d"); p(5, -13, 14, 9, DARK); p(6, -12, 12, 7, "#aeb8c0"); p(7, -12, 10, 2, "#cf4a2c"); p(24, -9, 6, 3, "#e8862e"); },
  fridge(p, w, h) { p(0, -30, w, h + 30, DARK); p(1, -29, w - 2, h + 28, "#d9e0e4"); p(1, -29, 4, h + 28, "#f2f5f6"); p(1, -12, w - 2, 1, "#8b98a3");
    p(w - 6, -24, 2, 8, "#77838d"); p(w - 6, -8, 2, 10, "#77838d"); p(9, -25, 10, 11, "#fff6c9"); p(11, -23, 6, 1, "#59636e"); p(11, -20, 5, 1, "#59636e"); },
  rolls(p, w) { p(2, -4, w - 4, 17, "#59636e"); p(3, -3, w - 6, 15, "#8b98a3"); for (let y = 0; y < 3; y++) for (let x = 0; x < 4; x++) p(5 + x * 6, y * 5 - 2, 5, 3, "#c98f55"); },
  clipboard(p) { p(3, 5, 11, 17, "#8a5a35"); p(4, 8, 9, 12, "#f4ead0"); p(6, 4, 5, 3, "#aeb8c0"); p(6, 11, 5, 1, "#59636e"); p(6, 14, 4, 1, "#59636e"); },
  jar(p, w, h) { box(p, w, h, 10, "#a5743f", "#6b4526"); p(4, -20, 8, 13, "#dfe8ee"); p(5, -16, 6, 8, "#b8b2a4"); p(4, -21, 8, 2, "#c9a24a"); p(5, -14, 6, 3, "#ffffff"); },
  jars(p, w, h) { box(p, w, h, 10, "#a5743f", "#6b4526"); for (let i = 0; i < 4; i++) { p(2 + i * 6, -18, 5, 11, "#c5d6df"); p(2 + i * 6, -19, 5, 2, "#c9a24a"); } },
  desk(p, w, h) { box(p, w, h, 6, "#8a5a35", "#55331e"); p(6, -1, 11, 13, "#f7f2e2"); p(8, 2, 7, 1, "#59636e"); p(8, 5, 6, 1, "#59636e"); p(20, 4, 8, 8, "#e4d7b8"); p(22, 0, 7, 6, "#d8c9a0"); },
  bowl(p, w, h) { box(p, w, h, 8, "#b7c1c9", "#6d7984"); p(5, 5, 18, 10, "#1f2329"); p(7, 9, 12, 5, "#e4e9ed"); p(9, 9, 8, 2, "#c9c2b0"); p(15, 4, 2, 6, "#8a5a35"); p(28, 6, 15, 4, "#e2622a"); p(28, -5, 14, 8, "#4a5661"); },
  mop(p) { p(3, 6, 10, 9, DARK); p(4, 7, 8, 7, "#3f6fae"); p(8, -22, 2, 29, "#c99c63"); p(5, 3, 8, 5, "#d9d2c3"); },
};

const FLOORS = {
  wood(p, x, y) { p(x, y, 16, 16, "#a9713f"); p(x, y + 7, 16, 1, "#8d5b30"); p(x, y + 15, 16, 1, "#8d5b30"); p(x + (y % 32 ? 4 : 12), y, 1, 7, "#8d5b30"); p(x + (y % 32 ? 12 : 4), y + 8, 1, 7, "#8d5b30"); },
  tile(p, x, y) { p(x, y, 16, 16, (x + y) / 16 % 2 ? "#cdd3d6" : "#e3e7e8"); p(x, y + 15, 16, 1, "#b1babf"); p(x + 15, y, 1, 16, "#b1babf"); },
  stone(p, x, y) { p(x, y, 16, 16, "#7a7f86"); p(x, y + 15, 16, 1, "#666b72"); p(x + (y % 32 ? 5 : 11), y, 1, 15, "#6e7379"); },
};
const WALLS = { wood: ["#d8b98a", "#7d4a2b"], tile: ["#bcd3d0", "#7fa19d"], stone: ["#9c8f7e", "#6b6054"] };

/* The rooms never change, so they are drawn once. */
function drawFloor(floor) {
  const canvas = document.createElement("canvas");
  canvas.width = floor.width * TILE; canvas.height = floor.height * TILE;
  const g = canvas.getContext("2d"), p = painter(g, 0, 0);
  p(0, 0, canvas.width, canvas.height, "#241a20");
  for (const room of floor.rooms) {
    for (let y = room.y; y < room.y + room.h; y++) for (let x = room.x; x < room.x + room.w; x++) FLOORS[room.kind](p, x * TILE, y * TILE);
    const [wall, trim] = WALLS[room.kind];
    p(room.x * TILE, 8, room.w * TILE, 40, wall);
    p(room.x * TILE, 34, room.w * TILE, 14, trim);
    p(room.x * TILE, 33, room.w * TILE, 1, DARK); p(room.x * TILE, 47, room.w * TILE, 1, DARK);
    g.fillStyle = "#00000030"; g.fillRect(room.x * TILE, 48, room.w * TILE, 4);
  }
  for (const door of floor.doors) {
    p(door.x * TILE, door.y * TILE, 16, door.h * TILE, "#8a5a35");
    p(door.x * TILE, door.y * TILE - 28, 16, 28, "#3a2a2a");
    p(door.x * TILE, door.y * TILE - 2, 16, 2, "#5d3520");
  }
  return canvas;
}

/* Someone who stands there, drawn once from the colors of their portrait. */
function drawPerson(c) {
  const canvas = document.createElement("canvas");
  canvas.width = WIDE; canvas.height = TALL;
  const p = painter(canvas.getContext("2d"), 0, 0);
  p(10, 33, 12, 13, DARK); p(11, 33, 4, 10, "#3a4354"); p(17, 33, 4, 10, "#3a4354"); p(10, 43, 5, 2, "#4a2f20"); p(17, 43, 5, 2, "#4a2f20");
  p(7, 22, 18, 13, DARK); p(10, 23, 12, 11, c.top); p(10, 32, 12, 2, c.fold); p(8, 23, 2, 6, c.top); p(22, 23, 2, 6, c.top);
  p(8, 29, 2, 5, c.skin); p(22, 29, 2, 5, c.skin); p(12, 25, 8, 9, "#f0ead8"); p(12, 28, 8, 1, "#d2c9b2");
  const hair = c.style === "bob" ? [6, 5, 20, 16] : c.style === "buzz cut" ? [8, 5, 16, 6] : [7, 4, 18, 11];
  p(hair[0], hair[1], hair[2], hair[3], DARK); p(hair[0] + 1, hair[1] + 1, hair[2] - 2, hair[3] - 2, c.hair);
  p(8, 8, 16, 14, DARK); p(9, 10, 14, 11, c.skin); p(9, 20, 14, 1, c.shade); p(13, 21, 6, 2, c.shade);
  p(9, 7, 14, 3, c.hair); p(11, 6, 8, 1, c.light);
  if (c.style === "high pony") { p(21, 0, 8, 12, DARK); p(22, 1, 6, 10, c.hair); p(23, 2, 2, 5, c.light); }
  if (c.style === "twists") for (let x = 6; x < 25; x += 4) { p(x, 2, 4, 9, DARK); p(x + 1, 3, 2, 7, c.hair); }
  if (c.style === "bob") { p(8, 9, 2, 10, c.hair); p(22, 9, 2, 10, c.hair); }
  p(12, 13, 2, 4, DARK); p(18, 13, 2, 4, DARK);
  if (c.beard) { p(11, 18, 10, c.style === "buzz cut" ? 4 : 2, c.hair); }
  return canvas;
}

function drawThing(g, thing, x, y) {
  FURNITURE[thing.kind](painter(g, thing.x * TILE - x, thing.y * TILE - y), thing.w * TILE, thing.h * TILE);
}

function shadow(g, x, y) { g.fillStyle = "#00000040"; g.fillRect(x - 9, y - 2, 18, 4); g.fillRect(x - 7, y - 3, 14, 6); }

/* A small arrow over what can be used from here. */
function drawArrow(g, x, y, time) {
  const up = Math.floor(time / 300) % 2;
  for (let i = 0; i < 5; i++) { g.fillStyle = i ? "#ffc72c" : "#fff1cf"; g.fillRect(x - 5 + i, y - 8 - up + i, 11 - 2 * i, 1); }
}
