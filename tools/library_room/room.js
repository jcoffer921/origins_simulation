/* The library on the screen: the picture, the player in front of and behind things, keys and mouse. */
import { Floor, Walker, apart } from "./floor.js";
import { DARK, LIGHT, NIGHT, behind, covered, covers, cutouts, edges, enlarged, fit, sheet, upper } from "./picture.js";
const KEYS = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const NEAR = 46;
const canvas = document.getElementById("room"), g = canvas.getContext("2d"), photos = document.getElementById("photos"), quiet = matchMedia("(prefers-reduced-motion: reduce)"), held = new Set();
const load = src => new Promise((done, fail) => { const one = new Image(); one.onload = () => done(one); one.onerror = fail; one.src = src; });
const [room, painted, drawn] = await Promise.all([fetch("/library").then(r => r.json()), load("/art/library.png"), load("/art/player.webp")]);

const picture = covered(room, painted), scene = sheet(room.width, room.height, true), s = scene.getContext("2d", { willReadFrequently: true });

const things = cutouts(room, picture);

/* --- The player ---
   The sheet has four rows (front, back, left, right) of one pose at rest and four steps. A cell is 80 by 120,
   with the feet at 40, 116. It is enlarged once: each new pixel is the middle of four samples, with a hard edge. */

const BIG = room.figure, WIDE = 80 * BIG, HIGH = 120 * BIG, FOOT = [40 * BIG, 116 * BIG];
const walk = enlarged(drawn, BIG), edge = edges(walk, WIDE, HIGH, FOOT);

const floor = new Floor(room), me = { x: room.start[0], y: room.start[1], way: 1, walked: 0, moving: false }, walker = new Walker(floor, me, room.speed); let outlined = false;
const body = upper(BIG);

const fronts = () => things.filter(one => behind(one, me.x, me.y));
function notice() {  // the outline comes when enough of her is hidden, and goes a little later, so that it does not flicker
  const all = fronts(), x = Math.round(me.x), y = Math.round(me.y);
  outlined = body.filter(([a, b]) => covers(all, x + Math.round(a), y + Math.round(b))).length / body.length > (outlined ? 0.18 : 0.25);
}

/* The whole room at its own size: the picture, then the player, then what stands in front of her. */
function compose(her = true, front = true) {
  s.imageSmoothingEnabled = false; s.drawImage(picture, 0, 0); if (!her) return;
  const x = Math.round(me.x), y = Math.round(me.y), pose = me.moving ? 1 + Math.floor(me.walked / room.stride) % 4 : 0;
  s.fillStyle = "#00000055"; s.beginPath(); s.ellipse(x, y - 4, 20 * BIG, 6 * BIG, 0, 0, 7); s.fill();
  s.drawImage(walk, pose * WIDE, me.way * HIGH, WIDE, HIGH, x - FOOT[0], y - FOOT[1], WIDE, HIGH);
  if (!front) return; const all = fronts(); for (const one of all) s.drawImage(one.c, one.x, one.y);
  if (outlined) for (const [color, line] of [[DARK, edge(pose, me.way).dark], [LIGHT, edge(pose, me.way).light]]) { s.fillStyle = color; for (const [a, b] of line) if (covers(all, x + a, y + b)) s.fillRect(x + a, y + b, 1, 1); }
}

/* --- The screen: the whole room, or closer and following her --- */

let close = 0, wanted = 0, eye = [room.width / 2, room.height / 2];
const view = () => fit(room, canvas, close, eye);
let twice = null;
function draw() {
  compose(); const { scale, left, top, wide, high } = view(); g.fillStyle = NIGHT; g.fillRect(0, 0, canvas.width, canvas.height); g.imageSmoothingEnabled = false;
  if (Number.isInteger(scale) || close > 0) g.drawImage(scene, left, top, wide, high);
  else {  // a size in between: enlarged with sharp edges first, then made a little smaller, so that no row is doubled
    const n = Math.ceil(scale); twice ||= sheet(1, 1); if (twice.width !== room.width * n) { twice.width = room.width * n; twice.height = room.height * n; }
    const t = twice.getContext("2d"); t.imageSmoothingEnabled = false; t.drawImage(scene, 0, 0, twice.width, twice.height); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(twice, left, top, wide, high);
  }
  if (near() && photos.hidden) prompt(scale, left, top);
}
const table = things.find(one => one.photos), near = () => apart(table.base, me.x, me.y) <= NEAR;
function prompt(scale, left, top) {
  const big = Math.max(1, canvas.height / 941), text = "[E] Browse photos"; g.font = `${Math.round(18 * big)}px Georgia, serif`; g.textBaseline = "middle"; g.textAlign = "center";
  const w = g.measureText(text).width + 28 * big, h = 34 * big, x = Math.round(left + 845 * scale), y = Math.round(top + 506 * scale); g.fillStyle = "#0a1030"; g.fillRect(x - w / 2, y - h / 2, w, h); g.strokeStyle = "#f0d264"; g.lineWidth = 2 * big; g.strokeRect(x - w / 2 + 3 * big, y - h / 2 + 3 * big, w - 6 * big, h - 6 * big); g.fillStyle = "#f3e6c8"; g.fillText(text, x, y);
}

/* --- One moment --- */

function tick(seconds) {
  let dx = 0, dy = 0; for (const code of held) if (KEYS[code]) { dx += KEYS[code][0]; dy += KEYS[code][1]; }
  if (!photos.hidden) { me.moving = false; walker.path = []; }
  else if (dx || dy) { walker.path = []; walker.move(Math.sign(dx), Math.sign(dy), seconds); walker.way(Math.sign(dx), Math.sign(dy)); }
  else walker.follow(seconds);
  const calm = quiet.matches; notice();
  close = calm ? wanted : wanted > close ? Math.min(wanted, close + seconds * 5) : Math.max(wanted, close - seconds * 5);
  const part = calm ? 1 : 1 - Math.exp(-10 * seconds); eye = [me.x, me.y - 80].map((to, i) => Math.abs(to - eye[i]) < 0.5 ? to : eye[i] + (to - eye[i]) * part);
}
let last = 0;
function frame(now) { requestAnimationFrame(frame); const seconds = Math.min(0.05, (now - last) / 1000); last = now; if (!trial.paused) { tick(seconds); draw(); } }

/* --- Keys and mouse --- */

const open = yes => { photos.hidden = !yes; if (yes) held.clear(); };
addEventListener("keydown", event => {
  if (event.ctrlKey || event.altKey || event.metaKey) return;
  if (KEYS[event.code]) event.preventDefault(); if (photos.hidden) held.add(event.code);
  if (event.code === "KeyE" && !event.repeat && near()) open(true); if (event.code === "Escape") open(false);
});
addEventListener("keyup", event => held.delete(event.code)); addEventListener("blur", () => held.clear());
let turned = 0, at = 0;
addEventListener("wheel", event => {
  event.preventDefault(); if (event.ctrlKey) return; const by = event.deltaY * (event.deltaMode ? 33 : 1), now = performance.now(); if (now - at > 250 || Math.sign(by) !== Math.sign(turned)) turned = 0; at = now;
  turned += by; if (Math.abs(turned) >= 40) { wanted = turned < 0 ? 1 : 0; turned = 0; }
}, { passive: false });
canvas.addEventListener("pointerdown", event => {
  if (event.button || !photos.hidden) return; canvas.focus(); const { scale, left, top } = view(), d = canvas.width / innerWidth;
  walker.go((event.clientX * d - left) / scale, (event.clientY * d - top) / scale);
});
function size() { canvas.width = Math.round(innerWidth * devicePixelRatio); canvas.height = Math.round(innerHeight * devicePixelRatio); }
addEventListener("resize", size); size();

const trial = window.trial = {
  room, floor, me, things, scene, picture, painted, compose, draw, view, tick, paused: false, ready: true, get path() { return walker.path; },
  move: (dx, dy, seconds) => walker.move(dx, dy, seconds), walk: seconds => walker.follow(seconds), go: (x, y) => walker.go(x, y), place: (x, y) => { me.x = x; me.y = y; me.moving = false; walker.path = []; },
  settle: notice, get outlined() { return outlined; }, behind: (name, x, y) => behind(things.find(one => one.name === name), x, y),
  places: step => { const all = []; for (let y = 230; y < 941; y += step / 2) for (let x = 100; x < 1600; x += step) if (floor.open(x, y)) all.push([x, y]); return all; },
  toScreen: (x, y) => { const { scale, left, top } = view(), d = canvas.width / innerWidth; return [(left + x * scale) / d, (top + y * scale) / d]; },
};
canvas.focus(); requestAnimationFrame(now => { last = now; frame(now); });
