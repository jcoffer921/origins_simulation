"use strict";
/* Walking, light, rain and the panels. The rules and the clock are in Python: this file knows nothing
   about the case, and is sent only what has been found. Walking and the keys work as in the second
   case (tools/kitchen_case/play.js); places are pixels of the room picture instead of squares. */
const $ = id => document.getElementById(id);
const stage = $("stage"), room = $("room"), g = room.getContext("2d"), panel = $("panel"), tip = $("tip");
const FOOT = { w: 30, h: 12 }, CELL = 16, REACH = 55, NEARBY = 230;
const calm = matchMedia("(prefers-reduced-motion: reduce)");
let state, token, floor, art = {}, base, mask, fronts = [], glow, cells;
let me = { x: 0, y: 0, way: 0, walked: 0, moving: false };
let still = null, posed = {}, moving = true;  // the room as painted, how people are drawn now, and the switch
let held = new Set(), path = [], goal = null, near = null, under_mouse = null, busy = false, saved = "", stopped = 0, last = 0, over = null, onKey = null;

/* --- Talking to the game --- */

async function call(what) {
  const reply = await fetch("/do", { method: "POST", headers: { "Content-Type": "application/json", "X-Token": token },
    body: JSON.stringify({ do: what, at: [Math.round(me.x), Math.round(me.y)] }) });
  const answer = printed(await reply.text());
  if (!reply.ok) throw new Error(answer.error);
  saved = `${Math.round(me.x)},${Math.round(me.y)}`;
  return answer;
}

/* Do something that may take time. What came of it, or nothing if it was refused. */
async function act(...what) {
  if (busy) return null;
  busy = true;
  try {
    const answer = await call(what);
    take(answer.state);
    const { gone, notice } = answer.result;
    if (gone.length || notice) news([...gone, notice || ""].join(" "), notice ? 15000 : 7000);
    return answer.result;
  } catch (error) {
    news(error.message || "The game does not answer. Is it still running?");
    return null;
  } finally { busy = false; }
}

let hush = 0;
function news(text, long = 7000) {
  $("news").textContent = text; $("news").hidden = false;
  clearTimeout(hush); hush = setTimeout(() => { $("news").hidden = true; }, long);
}

/* The case is written with plain quotes. The page shows printed ones. */
const printed = text => JSON.parse(text, (_, value) => typeof value === "string" ? value.replace(/(^|[\s(])"/g, "$1“").replace(/"/g, "”").replace(/'/g, "’") : value);

function take(next) {
  const before = state && state.people.map(p => p.here).join();
  state = next;
  $("clock").querySelector("span").textContent = state.clock;
  if (before !== state.people.map(p => p.here).join()) { build(); block(); }
}

/* A picture that is missing is no trouble: a plain shape stands in for it. */
const load = src => new Promise(done => { const one = new Image(); one.onload = () => done(one); one.onerror = () => done(null); one.src = src; });

async function begin() {
  size();
  const reply = await fetch("/state"), first = printed(await reply.text());
  if (!reply.ok) return show(sheetOf("This game cannot be opened", make("p", {}, first.error)), { closed: false });
  token = first.token; floor = first.floor;
  const names = ["room-people", "room-empty", "studio-photo", ...first.people.map(p => p.id)];
  const found = await Promise.all([...names.map(name => load(`/art/${name}.webp`)), load("/art/maya.png"), document.fonts.ready]);
  names.forEach((name, i) => { art[name] = found[i]; });
  art.maya = found[names.length];
  $("place").textContent = first.place; $("title").textContent = first.title;
  take(first); light();
  [me.x, me.y] = first.at && !hits(...first.at) ? first.at : floor.start;
  requestAnimationFrame(frame);
  if (state.ending) theEnd();
  else if (state.facing) facing();
  else if (!state.left) theory();
  else if (!state.began && !first.at) help(true);
  else room.focus();
}

/* --- The room --- */

const outline = shape => { const p = new Path2D(); shape.forEach(([x, y], i) => i ? p.lineTo(x, y) : p.moveTo(x, y)); p.closePath(); return p; };
function sheetCanvas(w = floor.width, h = floor.height) { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; }

/* The room as it is now. Everybody is painted in it, and whoever has left is painted over with the
   same piece of the empty room. */
function build() {
  base = sheetCanvas();
  const b = base.getContext("2d", { willReadFrequently: !mask });
  b.imageSmoothingEnabled = false;
  if (art["room-people"]) b.drawImage(art["room-people"], 0, 0); else plain(b);
  for (const one of state.people) {
    if (one.here && !art["room-people"]) { b.fillStyle = "#8d6aa5"; b.fillRect(one.mark[0] - 25, one.mark[1], 50, one.foot - one.mark[1]); }
    if (!one.here && art["room-empty"]) b.drawImage(art["room-empty"], ...one.box, ...one.box);
  }
  print(b);
  if (state.moving && art["room-people"] && art["room-empty"]) { still = sheetCanvas(); still.getContext("2d").drawImage(base, 0, 0); posed = {}; }
  cut();
}

/* What the player can stand behind. */
function cut() {
  fronts = [...state.front, ...state.people.filter(p => p.here)].map(one => {
    const xs = one.shape.map(p => p[0]), ys = one.shape.map(p => p[1]), x = Math.min(...xs), y = Math.min(...ys);
    const c = sheetCanvas(Math.max(...xs) - x, Math.max(...ys) - y), q = c.getContext("2d");
    q.translate(-x, -y); q.clip(outline(one.shape)); q.drawImage(base, 0, 0);
    return { foot: one.foot, x, y, w: c.width, h: c.height, c };
  }).sort((a, b) => a.foot - b.foot);
}

/* Small movements, only if the game was started with --moving. They mean nothing. */
function move(now) {
  if (!still) return;
  const there = moving && !calm.matches ? state.people.filter(p => p.here).map(p => p.id) : [];
  const pose = Motion.pose(there, now);
  if (JSON.stringify(pose) === JSON.stringify(posed)) return;
  const b = base.getContext("2d");
  posed = pose;
  b.drawImage(still, 0, 0);
  Motion.draw(b, still, art["room-empty"], pose);
  cut();
}

function plain(b) {
  b.fillStyle = "#1b1622"; b.fillRect(0, 0, floor.width, floor.height);
  b.fillStyle = "#6b4630"; floor.walk.forEach(r => b.fillRect(...r));
  b.fillStyle = "#3d2a22"; floor.solid.forEach(r => b.fillRect(...r));
  b.fillStyle = "#34506b"; state.things.forEach(t => b.fillRect(...t.at));
}

/* The print on the table: too small to read. */
function print(b) {
  const one = state.things.find(t => t.id === "photo"), photo = art["studio-photo"];
  if (!one) return;
  const [x, y, w, h] = one.at;
  b.save(); b.translate(x + w / 2, y + h / 2); b.rotate(0.035);
  b.fillStyle = "#120d14"; b.fillRect(-w / 2 - 1, -h / 2 - 1, w + 2, h + 2);
  b.fillStyle = "#f3e6c8"; b.fillRect(-w / 2 + 1, -h / 2 + 1, w - 2, h - 2);
  b.imageSmoothingEnabled = true;
  if (photo) b.drawImage(photo, 0, 0, photo.width, photo.height * 0.86, -w / 2 + 6, -h / 2 + 5, w - 12, h - 15);
  b.restore();
}

/* Rain falls only where the picture shows night through the glass, so leaves and lamps stay dry. */
function light() {
  const lamps = state.light, wide = lamps.windows, x0 = Math.min(...wide.map(w => w[0])), y0 = wide[0][1];
  const w = Math.max(...wide.map(one => one[0] + one[2])) - x0, h = wide[0][3];
  if (art["room-people"]) {
    const from = base.getContext("2d").getImageData(x0, y0, w, h), d = from.data;
    for (let i = 0; i < d.length; i += 4) {
      const x = x0 + i / 4 % w, glass = wide.some(one => x >= one[0] && x < one[0] + one[2]);
      const night = d[i + 2] > d[i] * 1.35 && d[i + 2] > d[i + 1] * 1.08 && d[i + 2] > 45;
      d[i] = d[i + 1] = d[i + 2] = 255; d[i + 3] = glass && night ? 255 : 0;
    }
    mask = sheetCanvas(w, h); mask.getContext("2d").putImageData(from, 0, 0);
    mask.x = x0; mask.y = y0; mask.rain = sheetCanvas(w, h);
    mask.drops = Array.from({ length: 150 }, (_, i) => ({ x: (i * 397.13) % w, y: (i * 211.7) % h, fast: 330 + (i * 83) % 260, long: 7 + i % 4 * 3 }));
  }
  const ball = (r, color) => { const c = sheetCanvas(r * 2, r * 2), q = c.getContext("2d"), s = q.createRadialGradient(r, r, 0, r, r, r);
    s.addColorStop(0, `rgba(${color},.55)`); s.addColorStop(0.35, `rgba(${color},.2)`); s.addColorStop(1, `rgba(${color},0)`); q.fillStyle = s; q.fillRect(0, 0, r * 2, r * 2); return c; };
  glow = [...lamps.lamps.map(([x, y], i) => ({ x, y, r: 150, c: ball(150, "255,190,90"), at: i * 2.1, least: 0.3, most: 0.22 })),
    { x: lamps.kiln[0], y: lamps.kiln[1], r: 170, c: ball(170, "255,140,50"), at: 5, least: 0.4, most: 0.4, slow: true }];
}

function weather(now, seconds) {
  if (mask) {
    const q = mask.rain.getContext("2d"), h = mask.rain.height;
    q.globalCompositeOperation = "source-over"; q.clearRect(0, 0, mask.rain.width, h); q.fillStyle = "rgba(170,200,255,.5)";
    for (const one of mask.drops) { if (!calm.matches) one.y = (one.y + one.fast * seconds) % (h + 20); q.fillRect(Math.round(one.x / 2) * 2, Math.round(one.y / 2) * 2 - 20, 2, one.long); }
    q.globalCompositeOperation = "destination-in"; q.drawImage(mask, 0, 0);
    g.drawImage(mask.rain, mask.x, mask.y);
  }
  g.globalCompositeOperation = "lighter";
  for (const one of glow) {
    const t = now / 1000 + one.at;
    const beat = calm.matches ? 0.5 : one.slow ? 0.5 + 0.5 * Math.sin(t * 1.3) * Math.cos(t * 0.37) : 0.5 + 0.22 * Math.sin(t * 2.3) + 0.16 * Math.sin(t * 7.1) * Math.sin(t * 0.9);
    g.globalAlpha = one.least + one.most * beat;
    g.drawImage(one.c, one.x - one.r, one.y - one.r);
  }
  g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
}

/* --- Walking --- */

let solid = [];
function block() {
  solid = [...floor.solid, ...state.people.filter(p => p.here).map(p => p.solid)];
  cells = new Set();
  for (let i = 0; i < Math.floor(floor.width / CELL); i++) for (let j = 0; j < Math.floor(floor.height / CELL); j++) if (!hits(...centre([i, j]))) cells.add(`${i},${j}`);
  if (me.x && hits(me.x, me.y)) [me.x, me.y] = centre(nearest(me.x, me.y));
}
function hits(x, y) {
  const left = x - FOOT.w / 2, right = x + FOOT.w / 2, top = y - FOOT.h;
  if (solid.some(([a, b, w, h]) => a < right && left < a + w && b < y && top < b + h)) return true;
  return ![[left, top], [right - 1, top], [left, y - 1], [right - 1, y - 1]].every(([p, q]) => floor.walk.some(([a, b, w, h]) => p >= a && p < a + w && q >= b && q < b + h));
}
const centre = ([i, j]) => [i * CELL + 8, j * CELL + 14];
function nearest(x, y) {
  let best = null, least = 1e9;
  for (const cell of cells) { const at = cell.split(",").map(Number), [a, b] = centre(at), far = (a - x) ** 2 + (b - y) ** 2; if (far < least) { least = far; best = at; } }
  return best;
}

/* The squares from here to that place, by the shortest way. */
function way(x, y) {
  const from = nearest(me.x, me.y), to = nearest(x, y).join(), seen = new Map([[from.join(), null]]), edge = [from];
  for (let n = 0; n < edge.length; n++) {
    const at = edge[n];
    if (at.join() === to) { const steps = []; for (let s = at; s; s = seen.get(s.join())) steps.unshift(s); return steps; }
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const next = [at[0] + a, at[1] + b], key = next.join();
      if (cells.has(key) && !seen.has(key)) { seen.set(key, at); edge.push(next); }
    }
  }
  return null;
}

const targets = () => [...state.people.filter(p => p.here).map(p => ({ ...p, at: p.box, person: true, reach: 62 })), ...state.things];
const apart = (one, x, y) => Math.min(...one.by.map(([a, b]) => Math.hypot(a - x, b - y)));
function beside() {
  const ahead = [[0, 14], [0, -14], [-14, 0], [14, 0]][me.way];
  return targets().filter(one => apart(one, me.x, me.y) <= (one.reach || REACH))
    .sort((a, b) => apart(a, me.x + ahead[0], me.y + ahead[1]) / (a.reach || REACH) - apart(b, me.x + ahead[0], me.y + ahead[1]) / (b.reach || REACH))[0] || null;
}

function step(seconds) {
  let dx = held.has("right") - held.has("left"), dy = held.has("down") - held.has("up"), most = floor.speed * seconds;
  if (dx || dy) { path = []; goal = null; if (dx && dy) most *= Math.SQRT1_2; }
  else if (path.length) {
    const [x, y] = centre(path[0]);
    if (Math.abs(x - me.x) < 1 && Math.abs(y - me.y) < 1) { me.x = x; me.y = y; path.shift(); return path.length ? step(seconds) : step(0); }
    if (Math.abs(x - me.x) >= 1) { dx = Math.sign(x - me.x); most = Math.min(most, Math.abs(x - me.x)); }
    else { dy = Math.sign(y - me.y); most = Math.min(most, Math.abs(y - me.y)); }
  }
  me.moving = Boolean(dx || dy);
  if (!me.moving) return;
  me.way = dx ? (dx < 0 ? 2 : 3) : (dy < 0 ? 1 : 0);
  const before = [me.x, me.y];
  if (dx && !hits(me.x + dx * most, me.y)) me.x += dx * most;
  if (dy && !hits(me.x, me.y + dy * most)) me.y += dy * most;
  if (me.x === before[0] && me.y === before[1] && !(dx && dy)) around(dx, dy, most);
  const gone = Math.hypot(me.x - before[0], me.y - before[1]);
  me.walked += gone;
  if (gone < 0.01 && most > 0.01) { me.moving = false; if (path.length) path.shift(); }
}

/* Caught on a corner by a few pixels: slide around it. */
function around(dx, dy, most) {
  for (let far = 1; far <= 14; far++) for (const side of [far, -far]) {
    const x = me.x + (dx ? 0 : side), y = me.y + (dy ? 0 : side);
    if (hits(x, y) || hits(x + dx * 3, y + dy * 3)) continue;
    const go = Math.sign(side) * Math.min(most, far);
    if (dx) me.y += go; else me.x += go;
    return;
  }
}

/* Turn to what is being looked at. */
function face(one) {
  const [x, y, w, h] = one.at, dx = x + w / 2 - me.x, dy = y + h / 2 - me.y;
  me.way = Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 2 : 3) : (dy < 0 ? 1 : 0);
}

function frame(now) {
  const seconds = Math.min(0.05, (now - last) / 1000); last = now;
  const was = me.moving, open = !panel.hidden;
  if (!open) step(seconds); else me.moving = false;
  if (was && !me.moving) stopped = now;
  if (goal && !path.length && !me.moving) { const one = goal; goal = null; if (apart(one, me.x, me.y) <= (one.reach || REACH)) use(one); }
  if (!me.moving && !busy && !open && now - stopped > 600 && saved !== `${Math.round(me.x)},${Math.round(me.y)}`) {
    saved = `${Math.round(me.x)},${Math.round(me.y)}`; call(null).catch(() => {});
  }
  near = open ? near : beside();
  move(now); paint(now, seconds); tell(open, under_mouse && targets().find(one => one.id === under_mouse) || near);
  requestAnimationFrame(frame);
}

function paint(now, seconds) {
  g.imageSmoothingEnabled = false;
  g.drawImage(base, 0, 0);
  weather(now, seconds);
  const x = Math.round(me.x), y = Math.round(me.y), big = floor.maya;
  g.fillStyle = "#00000055"; g.beginPath(); g.ellipse(x, y - 4, 9 * big, 2.5 * big, 0, 0, 7); g.fill();
  const pose = me.moving ? 1 + Math.floor(me.walked / (9 * big)) % 4 : 0;
  if (art.maya) g.drawImage(art.maya, pose * 32, me.way * 48, 32, 48, x - 16 * big, y - 46 * big, 32 * big, 48 * big);
  else { g.fillStyle = "#e0a92e"; g.fillRect(x - 24, y - 168, 48, 168); }
  for (const one of fronts) if (one.foot > y && one.x < x + 16 * big && one.x + one.w > x - 16 * big && one.y < y) g.drawImage(one.c, one.x, one.y);
  if (!panel.hidden) return;
  for (const one of targets()) if ((!near || one.id !== near.id) && apart(one, me.x, me.y) < NEARBY) corners(one, true);
  if (near) corners(near);
}

/* Four gold corners around what can be used from here, and faint ones around what is a few steps away.
   They are the same for everything, whether it matters or not. */
function corners(one, faint = false) {
  const [x, y, w, h] = one.person ? [one.mark[0] - 46, one.mark[1] - 4, 92, 96] : one.at, n = Math.min(16, w / 3, h / 3);
  g.globalAlpha = faint ? 0.8 : 1;
  for (const [color, wide] of faint ? [["#120d14", 6], ["#f0d264", 2]] : [["#120d14", 7], ["#f0d264", 3]]) {
    g.strokeStyle = color; g.lineWidth = wide; g.beginPath();
    for (const [a, b, c, d] of [[x - 5, y - 5, 1, 1], [x + w + 5, y - 5, -1, 1], [x - 5, y + h + 5, 1, -1], [x + w + 5, y + h + 5, -1, -1]]) { g.moveTo(a + n * c, b); g.lineTo(a, b); g.lineTo(a, b + n * d); }
    g.stroke();
  }
  g.globalAlpha = 1;
}

/* The name of what can be used from here, and what it costs. With the mouse, of whatever it points at,
   however far away: a click walks there and uses it. */
let told = "";
function tell(open, one) {
  const click = one && (!near || one.id !== near.id);
  $("keys").classList.toggle("faint", !open && me.y > 860 && me.x < 640);
  const tall = 46 * floor.maya, shown = one && (one.person ? [one.mark[0], one.mark[1], 0, 200] : one.at);
  // Above the thing, or under it when the player's own head would be behind the words
  const under = shown && !one.person && shown[1] - 78 < me.y - tall * 0.45 && shown[1] - 30 > me.y - tall && me.y < shown[1] + shown[3] && shown[1] + shown[3] < 800;
  const now = open || !one ? "" : [one.id, one.seen, one.more, under, click].join();
  if (now === told) return;
  told = now; tip.hidden = !now;
  if (!now) return;
  tip.replaceChildren(make("kbd", {}, click ? "Click" : "E"), ...(one.person ? [`Talk to ${one.name.split(" ")[0]}`]
    : one.seen && one.more ? [`Look closer at the ${one.name}`, dot(), `${state.minutes.look} min`]
    : one.seen ? [`Look again at the ${one.name}`] : [`Examine ${one.name}`, dot(), `${state.minutes.look} min`]));
  const [x, y, w, h] = shown, half = tip.offsetWidth / 2;
  tip.classList.toggle("under", Boolean(under));
  tip.style.left = `${Math.max(half + 8, Math.min(floor.width - half - 8, x + w / 2))}px`;
  tip.style.top = `${under ? y + h + 30 : Math.max(124, y - 78)}px`;
}

/* --- Panels --- */

function make(kind, props = {}, ...inside) {
  const one = document.createElement(kind);
  for (const [key, value] of Object.entries(props)) key in one ? one[key] = value : one.setAttribute(key, value);
  one.append(...inside.flat().filter(part => part !== null && part !== undefined)); return one;
}
const button = (inside, action, props = {}) => make("button", { type: "button", onclick: action, ...props }, inside);
const dot = () => make("b", { className: "dot" });
const key = text => make("kbd", {}, text);
const green = (text, action, props = {}) => button(text, action, { className: "green", ...props });
const sheetOf = (title, ...inside) => make("section", { className: "frame sheet big-sheet" }, make("h2", {}, title), ...inside);
const first = name => name.split(" ")[0];
const sizeOf = text => text.length > 150 ? "long" : text.length > 78 ? "mid" : "";

/* `closed` is what happens when it is closed; false means it stays open. `keys` gets a key first. */
function show(inside, { closed = null, focus = null, dim = true, keys = null, title = "" } = {}) {
  held.clear(); over = closed; onKey = keys;
  panel.replaceChildren(...[inside].flat());
  panel.setAttribute("aria-label", title || (panel.querySelector("h2") || {}).textContent || "");
  panel.classList.toggle("dim", dim);
  panel.hidden = false;
  for (const one of ["open-notes", "keys"]) $(one).hidden = true;
  room.tabIndex = -1;
  (focus || panel.querySelector("button:not(:disabled)") || panel).focus();
}
function close() {
  if (over === false) return;
  const after = over; over = null;
  if (after) return after();
  if (state && !state.left && !state.ending) return theory();
  panel.hidden = true; panel.replaceChildren();
  for (const one of ["open-notes", "keys"]) $(one).hidden = false;
  room.tabIndex = 0; room.focus();
}

/* The picture of a note: a close-up of a thing, or whoever said it. */
function picture(note, className = "pic") {
  let shot = note.shot;
  if (note.who) { const [x, y] = state.people.find(p => p.id === note.who).mark; shot = [x - 62, y - 5, 124, 93]; }
  const one = make("span", { className }, closeup(shot, note.draw, art["room-people"], art["studio-photo"]));
  if (note.stamp) one.append(make("span", { className: "stamp" }, note.stamp));
  return one;
}
function portrait(who, className) {
  return art[who.id] ? make("img", { className, src: art[who.id].src, alt: "" }) : make("div", { className }, who.name[0]);
}

function speaker(who) {
  const image = make("img", { className: "face", src: `/face/${who.id}.png`, alt: "", width: 320, height: 320 });
  return make("span", { className: "cameo", "aria-hidden": "true" },
    make("span", { className: "cameo-window" }, image));
}

function use(one) {
  face(one);
  return one.person ? talk(state.people.find(p => p.id === one.id)) : look(state.things.find(t => t.id === one.id));
}

async function look(thing, closer = false) {
  const again = thing.seen && !closer;  // back for the closer look
  let found = null;
  if (!again) {
    found = await act("look", thing.id);
    if (!found) return;
    thing = state.things.find(t => t.id === thing.id);
  }
  const seen = state.notes.filter(n => n.of === thing.id), latest = seen[seen.length - 1];
  const more = thing.more && state.left ? green(`Look closer (${state.minutes.look} min)`, () => look(thing, true)) : null;
  const done = green("Done", close);
  show(make("section", { className: "frame sheet look" }, picture(latest),
    make("div", {}, make("h2", {}, seen[0].from), ...seen.map(n => make("p", { className: n === latest ? "" : "old", "aria-live": "polite" }, n.text)),
      make("div", { className: "buttons" }, more, done))), { dim: false, focus: again && more || done });
}

function talk(who, note = null) {
  const said = note && state.notes.find(n => n.id === note), asks = state.left ? who.asks : [];
  const rows = asks.map((ask, i) => {
    const shown = ask.shows && state.notes.find(n => n.id === ask.shows);
    return button([key(i + 1), shown ? picture(shown) : null, make("span", {}, ask.text), make("span", { className: "cost" }, `${state.minutes.ask} min`)], () => ask_(who, ask.id), { className: "row" });
  });
  rows.push(button([key(rows.length + 1), "See you later."], close, { className: "row" }));
  const words = said ? [make("p", { className: "asked" }, said.asked), make("p", { className: `said ${sizeOf(said.text)}`, "aria-live": "polite" }, said.text)]
    : [make("p", { className: "said mid soft" }, state.left ? who.about : "It is eight o'clock.")];
  const again = () => talk(state.people.find(p => p.id === who.id), note);
  show(make("section", { className: "frame talk" }, speaker(who),
    make("div", { className: "who" }, make("h2", {}, who.name), make("i", {}, who.role + (who.until ? `, here until ${who.until}` : "")),
      make("div", { className: "buttons" }, button([key("N"), " Notebook"], () => notebook([], again), { className: "link", tabIndex: -1 }),
        button(`Accuse ${first(who.name)}…`, () => name(who.id, again), { className: "link", tabIndex: -1 }))),
    said && said.tone ? make("p", { className: "tone" }, said.tone) : null,
    ...words, make("div", { className: rows.length > 4 ? "asks two" : "asks" }, ...rows)),
  { dim: false, focus: rows[0], title: who.name, keys: event => {
    const number = /^(?:Digit|Numpad)([1-9])$/.exec(event.code);
    if (number && rows[number[1] - 1]) { rows[number[1] - 1].click(); return true; }
    if (event.code === "Digit0" && rows[9]) { rows[9].click(); return true; }
    if (event.code === "KeyN") { notebook([], again); return true; }
  } });
}
async function ask_(who, question) {
  const result = await act("ask", question);
  if (result) talk(state.people.find(p => p.id === who.id), result.note);
}

/* The open notebook: two notes, side by side. */
let two = [];
function notebook(picked = [], back = null, message = "", focus = null) {
  two = (picked.length ? picked : two).filter(id => state.notes.some(n => n.id === id)).slice(0, 2);
  const again = (chosen, words = "", at = null) => notebook(chosen, back, words, at);
  const page = side => {
    const note = state.notes.find(n => n.id === two[side]);
    const change = green([make("span", { "aria-hidden": "true" }, "↻"), note ? "Change" : "Choose"], () => choose(id => { const next = [...two]; if (id) next[side] = id; again(next, "", side); }, two.filter(Boolean)), { disabled: !state.notes.length });
    change.dataset.side = side;
    return make("div", { className: "page" }, make("div", { className: "label" }, note ? note.who ? "Statement" : "Observation" : side ? "Another note" : "One note"),
      ...(note ? [picture(note, "pic big"), make("h3", {}, note.from), note.asked ? make("p", { className: "asked" }, note.asked) : null, make("p", { className: `text ${note.text.length > 125 ? "long" : note.text.length > 85 ? "mid" : ""}` }, note.text)]
        : [make("div", { className: "none" }, state.notes.length ? "Nothing chosen" : "Nothing yet")]),
      make("div", { className: "change" }, change));
  };
  const compare = async () => {
    if (same.disabled) return;
    const result = await act("compare", ...two);
    if (result) again(two, heard(result));
  };
  const same = button([key("E"), "I think these don’t match", dot(), `${state.minutes.compare} min`], compare, { className: "frame over act", disabled: !(two[0] && two[1] && two[0] !== two[1] && state.left && !state.facing) });
  const says = message || (state.notes.length ? "" : "What you see and hear is kept here.");
  show([make("section", { className: "book" }, make("div", { className: "pages" }, page(0), page(1)), make("div", { className: "ribbon" })),
    make("h2", { className: "frame over top" }, "Compare notes"),
    says ? make("p", { className: "frame over says", role: "status" }, says) : null, same,
    button([key("Esc"), "Back"], close, { className: "frame corner left" }),
    state.facing ? null : button("Your theory…", () => theory(() => again([])), { className: "frame corner right" }),
    button([key("T"), "Timeline"], () => timeline(() => again([])), { className: "frame corner second" })].filter(Boolean),
  { closed: back, title: "Compare notes", keys: event => { if (event.code === "KeyE") { compare(); return true; } if (event.code === "KeyT") { timeline(() => again([])); return true; } if (event.code === "KeyN") { close(); return true; } } });
  const at = focus === null ? (same.disabled ? panel.querySelector(".change button:not(:disabled)") : same) : focus === 0 && !two[1] ? panel.querySelector("[data-side='1']") : same.disabled ? panel.querySelector(`[data-side='${focus}']`) : same;
  (at || panel.querySelector(".corner.left")).focus();
}
function heard(result) {
  if (result.known) return "You have already noticed that.";
  if (!result.found) return "Nothing comes of it.";
  const names = result.new.map(id => { const p = state.people.find(one => one.id === id); return first(p.name) + (p.here ? "" : ", who has gone home"); });
  return names.length ? `That does not fit. You have something new to ask ${names.join(" and ")}.` : "That does not fit, but it gives you nothing new to ask.";
}

/* Leaf through the notebook and take one note. Six to an opening. */
let shelf = { kind: "all", at: null };
function choose(done, without = [], drop = null) {
  const kinds = [["all", "All"], ["things", "Things"], ...state.people.map(p => [p.id, first(p.name)])];
  const of = kind => state.notes.filter(n => !without.includes(n.id) && (kind === "all" || (kind === "things" ? !n.who : n.who === kind)));
  const open = (kind, at, focus = null) => {
    const notes = of(kind), most = Math.max(0, Math.ceil(notes.length / 6) - 1);
    at = Math.max(0, Math.min(most, at === null ? most : at)); shelf = { kind, at };
    const items = notes.slice(at * 6, at * 6 + 6).map(note => button([picture(note), make("span", {}, make("b", {}, note.asked ? `${first(note.from)}: ${note.asked}` : note.from), note.text)],
      () => done(note.id), { className: note.text.length > 130 ? "item tight" : "item" }));
    const turn = (text, to) => to < 0 || to > most ? make("span") : button(text, () => open(kind, to, to > at ? "later" : "earlier"));
    const tabs = make("div", { className: "tabs" }, ...kinds.map(([id, name]) => button(name, () => open(id, null, id), { "aria-pressed": id === kind })));
    show([make("section", { className: "book" }, make("div", { className: "pages" },
      make("div", { className: "page" }, tabs, ...items.slice(0, 3), make("div", { className: "turn" }, turn("‹ Earlier", at - 1), make("span"))),
      make("div", { className: "page" }, make("div", { className: "tabs" }, make("span", { style: "line-height:31px" }, notes.length ? `${at * 6 + 1} to ${at * 6 + items.length} of ${notes.length}` : "Nothing here")), ...items.slice(3), make("div", { className: "turn" }, make("span"), turn("Later ›", at + 1)))),
    make("div", { className: "ribbon" })), make("h2", { className: "frame over top" }, "Choose a note"),
    button([key("Esc"), "Back"], close, { className: "frame corner left" }),
    drop ? button("Take it back", drop, { className: "frame corner right" }) : null].filter(Boolean),
    { closed: () => done(null), title: "Choose a note", keys: event => {
      const number = /^(?:Digit|Numpad)([1-6])$/.exec(event.code);
      if (number && items[number[1] - 1]) { items[number[1] - 1].click(); return true; }
      if (event.code === "PageDown" && at < most || event.code === "PageUp" && at > 0) { open(kind, at + (event.code === "PageDown" ? 1 : -1)); return true; }
    } });
    const tab = tabs.children[kinds.findIndex(([id]) => id === focus)];
    (tab || items[0] || tabs.children[0]).focus();
  };
  open(of(shelf.kind).length ? shelf.kind : "all", shelf.at);
}

/* The timeline: who was where before the player came in, in the words of the notes and with whoever
   said them. All of it comes from Python, and only for notes that are in the notebook. Nothing marks
   what is true, what does not fit or what is missing. Reading it takes no time. */
const SPAN = { begins: 1080, ends: 1110, before: 0, axis: 210, minute: 28, none: 1080, wide: 1430 };
const inked = sheetCanvas(1, 1).getContext("2d");
function timeline(back = null) {
  const source = one => first(state.notes.find(n => n.id === one.note).who ? state.notes.find(n => n.id === one.note).from : "") || state.notes.find(n => n.id === one.note).from;
  const spot = minute => minute < SPAN.begins ? SPAN.before : SPAN.axis + (minute - SPAN.begins) * SPAN.minute, edge = spot(SPAN.ends);
  const place = (one, size) => {
    inked.font = `${size}px Crimson`;
    const { from, to } = one, words = Math.min(560, inked.measureText(`${source(one)}: “${one.words}”`).width + 14);
    if (from === undefined && to === undefined) return { left: SPAN.none, wide: SPAN.wide - SPAN.none, bar: null };
    const x = from === undefined ? SPAN.before : spot(from), y = to === undefined ? edge : to < SPAN.begins ? SPAN.axis - 14 : spot(to);
    // The words begin where the time that was given is, or end there when there is no room
    const at = from === undefined ? Math.max(SPAN.before, y - words) : Math.max(SPAN.before, Math.min(x, SPAN.none - 20 - words));
    const left = Math.min(x, at), right = Math.max(y, at + words);
    return { left, wide: right - left, text: at - left, bar: { left: x - left, wide: y - x, open: from === undefined ? "no-start" : to === undefined ? "no-end" : x === y ? "moment" : "" } };
  };
  const pack = size => [...state.people.map(p => [p.id, first(p.name)]), ["room", "The room"]].map(([id, name]) => {
    const lanes = [], order = one => one.from ?? one.to ?? 9999;
    for (const one of state.timeline.filter(t => t.who === id).sort((a, b) => order(a) - order(b))) {
      const put = place(one, size), free = lanes.find(lane => lane.every(({ put: q }) => put.left > q.left + q.wide + 8 || put.left + put.wide + 8 < q.left));
      if (free) free.push({ one, put }); else lanes.push([{ one, put }]);
    }
    return { name, lanes };
  });
  let size = 21, tall = 40, rows = pack(size);
  while (size > 14 && rows.reduce((sum, row) => sum + Math.max(1, row.lanes.length) * tall + 14, 0) > 660) { size -= 1; tall = size + 12; rows = pack(size); }
  const whole = make("div", { className: "whole", "aria-live": "polite" }), claims = [];
  const time = ({ from, to }) => { const say = m => m < SPAN.begins ? "before 6:00" : `${Math.floor(m / 60) - 12}:${String(m % 60).padStart(2, "0")}`;
    return from === undefined ? to === undefined ? "No time given" : `Until ${say(to)}` : to === undefined ? `From ${say(from)}` : from === to || from < SPAN.begins ? say(from) : `${say(from)} to ${say(to)}`; };
  const read = one => { const note = state.notes.find(n => n.id === one.note); whole.replaceChildren(make("b", {}, note.who ? first(note.from) : note.from), note.asked ? make("i", {}, ` ${note.asked} `) : " ", make("span", {}, note.text)); };
  const grid = rows.map(({ name, lanes }) => make("div", { className: "lane", style: `height:${Math.max(1, lanes.length) * tall + 14}px` }, make("h3", {}, name),
    make("div", { className: "times" }, ...lanes.flatMap((lane, n) => lane.map(({ one, put }) => {
      const claim = button([put.bar ? make("span", { className: `bar ${put.bar.open}`, style: `left:${put.bar.left}px;width:${put.bar.wide}px` }) : null,
        make("span", { className: "words", style: `margin-left:${put.text || 0}px` }, make("b", {}, `${source(one)}:`), ` “${one.words}”`)],
      () => notebook([one.note], () => timeline(back)), { className: "claim", style: `left:${put.left}px;top:${7 + n * tall}px;width:${put.wide}px;height:${tall - 4}px;font-size:${size}px`,
        "aria-label": `${name}. ${time(one)}. ${source(one)}: ${one.words}`, onfocus: () => read(one), onmouseenter: () => read(one) });
      claims.push(claim); return claim;
    })))));
  const ticks = [["Before 6:00", SPAN.before], ...[0, 5, 10, 15, 20, 25, 30].map(m => [`6:${String(m).padStart(2, "0")}`, SPAN.axis + m * SPAN.minute, true]), ["No time given", SPAN.none]];
  whole.append(make("span", { className: "soft" }, state.timeline.length ? "Point at a line to read all of it." : "Nothing yet. What you are told about the time before you came in is put here."));
  show(make("section", { className: "frame sheet timeline" }, make("h2", {}, "Timeline"),
    make("p", { className: "soft" }, "Only what you have seen and been told, and who said it. A claim is not a fact. Dots mean that no beginning or no end was given."),
    make("div", { className: "ticks", "aria-hidden": "true" }, ...ticks.map(([text, x, mid]) => make("span", { className: mid ? "mid" : "", style: `left:${x}px` }, text))),
    ...grid, whole, make("div", { className: "buttons" }, green([key("Esc"), "Back"], close), make("span", { className: "soft" }, "Choosing a line puts it in Compare notes. Reading takes no time."))),
  { closed: back, title: "Timeline", focus: claims[0], keys: event => { if (event.code === "KeyT") { close(); return true; } if (event.code === "KeyN") { notebook([], () => timeline(back)); return true; } } });
}

/* The theory: WHO, HOW and WHY, filled in from the notebook. It is kept as it is changed, and nothing
   here says whether it is any good. */
const LINES = [["WHO", 2], ["HOW", 2], ["WHY", 1]];
async function name(who, back) {
  if (state.theory.who === who || await act("theory", who, ...state.theory.lines)) theory(back);
}
function theory(back = null, focus = null) {
  const late = !state.left, { who, lines } = state.theory, named = state.people.find(p => p.id === who);
  const keep = async (next, at, person = who) => { await act("theory", person, ...next); theory(back, at); };
  const cards = state.people.map(p => button([portrait(p, "face"), make("span", {}, (p.id === who ? "✓ " : "") + first(p.name)), p.here ? null : make("small", {}, "gone home")], () => keep(lines, p.id, p.id), { className: "card", "aria-pressed": p.id === who, "aria-label": `WHO: ${p.name}${p.here ? "" : ", gone home"}` }));
  const all = lines.flat(), slots = {};
  const rows = LINES.map(([word, most], n) => {
    const boxes = Array.from({ length: most }, (_, i) => {
      const note = state.notes.find(one => one.id === lines[n][i]), at = `${word}${i}`;
      const put = id => { if (!id) return theory(back, at); const next = lines.map(line => [...line]); next[n][Math.min(i, next[n].length)] = id; keep(next, at); };
      const drop = () => { const next = lines.map(line => [...line]); next[n].splice(i, 1); keep(next, at); };
      return slots[at] = button(note ? [picture(note), make("span", {}, make("b", {}, note.asked ? `${first(note.from)}: ${note.asked}` : note.from), note.text)] : ["Empty"],
        () => choose(put, all.filter(id => !note || id !== note.id), note ? drop : null),
        { className: note ? "slot" : "slot none-yet", disabled: !state.notes.length, "aria-label": `${word}: ${note ? note.from + ". " + note.text : "empty"}` });
    });
    return make("div", { className: "line" }, make("h3", {}, word), n ? null : make("div", { className: "cards" }, ...cards), ...boxes);
  });
  const go = green(named ? `Say it to ${first(named.name)}` : "Choose a person", async () => { if (await act("say")) facing(); }, { disabled: !named });
  const give = green(late ? "Let it go" : "Let it go and leave", async () => { if (await act("let go")) theEnd(); });
  show(sheetOf(late ? "Eight o’clock: your theory" : "Your theory",
    make("p", {}, late ? "The courier is at the door. Say it to one person, who answers once. Then accuse them, or let it go."
      : `Say it to one person, and they answer once. That takes no time. Then accuse them, which ends the evening, or step back (${state.minutes.step} min).`),
    ...rows, make("div", { className: "buttons" }, late ? null : green("Not yet", close), go, give, green("Timeline", () => timeline(() => theory(back, focus))))),
  { closed: late ? false : back, title: "Your theory" });
  const next = slots[focus] || cards[state.people.findIndex(p => p.id === focus)] || (named ? go : cards[0]);
  (next.disabled ? cards[0] : next).focus();
}

/* They have heard it, and answer once. It looks the same whoever they are. */
function facing() {
  const { who: id, text, called } = state.facing, who = state.people.find(p => p.id === id), late = !state.left;
  const rows = [button([key(1), `I accuse you, ${first(who.name)}.`, make("span", { className: "cost" }, "ends the evening")], async () => { if (await act("accuse")) theEnd(); }, { className: "row" }),
    late ? button([key(2), "Let it go.", make("span", { className: "cost" }, "ends the evening")], async () => { if (await act("let go")) theEnd(); }, { className: "row" })
      : button([key(2), "Step back, and keep looking.", make("span", { className: "cost" }, `${state.minutes.step} min`)], async () => { if (await act("step back")) { over = null; close(); } }, { className: "row" })];
  show(make("section", { className: "frame talk" }, speaker(who),
    make("div", { className: "who" }, make("h2", {}, who.name), make("i", {}, who.role),
      make("div", { className: "buttons" }, button([key("N"), " Notebook"], () => notebook([], facing), { className: "link", tabIndex: -1 }))),
    make("p", { className: "asked" }, `${called ? called + " " : ""}You say what you think happened.`), make("p", { className: `said ${sizeOf(text)}`, "aria-live": "polite" }, text),
    make("div", { className: "asks" }, ...rows)),
  { closed: false, dim: false, focus: rows[1], title: who.name, keys: event => {
    const number = /^(?:Digit|Numpad)([12])$/.exec(event.code);
    if (number) { rows[number[1] - 1].click(); return true; }
    if (event.code === "KeyN") { notebook([], facing); return true; }
  } });
}

function theEnd(part = state.ending.won ? "yours" : "over") {
  const end = state.ending, table = (rows, small) => make("table", { className: small ? "small" : "" }, ...rows.map(row => make("tr", {}, ...row.map(cell => make("td", {}, cell)))));
  const { who, lines } = state.theory, named = state.people.find(p => p.id === who);
  const mine = verdict => () => [...LINES.map(([word], n) => make("div", { className: "line said-line" }, make("h3", {}, word),
    n ? null : make("div", { className: named ? "named" : "slot none-yet" }, ...(named ? [portrait(named, "face"), named.name] : ["Empty"])),
    ...lines[n].map(id => { const note = state.notes.find(one => one.id === id); return make("div", { className: "slot" }, picture(note), make("span", {}, make("b", {}, note.asked ? `${first(note.from)}: ${note.asked}` : note.from), note.text)); }),
    n && !lines[n].length ? make("div", { className: "slot none-yet" }, "Empty") : null)),
    end.said || !named ? null : make("p", { className: "soft" }, "You kept this theory to yourself."), verdict ? make("p", { className: "point" }, end.point) : null];
  const spent = Object.entries({ look: "Looking", ask: "Asking", compare: "Comparing", step: "Stepping back" }).map(([what, name]) => {
    const [times, minutes] = end.spent[what]; return [name, `${minutes} minutes`, times === 1 ? "once" : `${times} times`]; });
  const got = end.clues.filter(c => c.found), missed = end.clues.filter(c => !c.found);
  // What gives the case away is behind a warning, and can be skipped. After a loss that is also where the
  // theory broke and what came of it. The first warning is the same for every loss, so it tells nothing.
  const parts = { yours: ["Your theory", mine(end.won)], judged: ["Your theory", mine(true)],
    over: ["The evening is over", () => [make("p", { className: "point" }, "What comes next can spoil the case, because it may give the answer away. Skip it if you want to play this case again.")]],
    warned: ["What came of it", () => [make("p", { className: "point" }, "This can spoil the case, because it may give the answer away. Skip it if you want to play this case again.")]],
    came: [end.title, () => [make("div", { className: "end" }, picture({ shot: "photo", draw: "unmarked" }), make("div", {}, ...end.text.map(t => make("p", {}, t))))]],
    recap: ["Recap: where the time went", () => [table([...spent, ["Not used", `${state.left} minutes`, ""]]), make("p", { className: "point" }, "The rest of the recap gives the case away: which clues you found, which you missed, and what happened. Skip it if you want to play this case again.")]],
    clues: [`Recap: ${got.length} of ${end.clues.length} clues found`, () => [table([...got, ...missed].map(c => [c.found ? "Found" : "Missed", c.what]), true)]],
    happened: ["Recap: what really happened", () => [table(end.happened.map(h => [h.when, h.what]))]] };
  const go = (to, text) => green(text, () => theEnd(to));
  const ways = { over: [go("yours", "Skip the spoilers"), go("judged", "Show where my theory broke or held (spoilers)")],
    yours: end.won ? [go("came", "What came of it"), go("recap", "Recap")]
      : [go("recap", "Recap"), go("judged", "Show where it broke or held (spoilers)"), go("warned", "What came of it (spoilers)")],
    judged: [go("warned", "What came of it (spoilers)"), go("recap", "Recap")],
    warned: [go("yours", "Skip the spoilers"), go("came", "Show what came of it (spoilers)")], came: [go("recap", "Recap"), go("yours", "Your theory")],
    recap: [go("yours", "Skip the spoilers"), go("clues", "Show the clues (spoilers)"), go("happened", "Show what happened (spoilers)")],
    clues: [go("happened", "What really happened"), go("recap", "Where the time went"), go("yours", "Your theory")],
    happened: [go("clues", "The clues"), go("recap", "Where the time went"), go("yours", "Your theory")] }[part];
  show(sheetOf(parts[part][0], ...parts[part][1](), make("div", { className: "buttons" }, ...ways, green("Play again", again),
    part === "over" ? null : make("span", { className: "soft", style: "font-size:21px" }, `You stopped at ${state.clock}.`))), { closed: false, focus: ways[0] });
}

/* The same case from the start. The finished evening is kept in a file of its own. */
async function again() {
  if (busy) return;
  busy = true;
  try {
    const reply = await fetch("/again", { method: "POST", headers: { "Content-Type": "application/json", "X-Token": token }, body: "{}" });
    if (!reply.ok) throw new Error((await reply.json()).error);
    location.reload();
  } catch (error) { news(error.message || "The game does not answer. Is it still running?"); busy = false; }
}

function help(begins = false) {
  const line = (keys, text) => make("tr", {}, make("td", {}, keys), make("td", {}, text)), m = state.minutes;
  show(sheetOf(begins ? state.title : "How to play", ...(begins ? state.intro.map(t => make("p", { style: "margin-top:12px;font-size:31px" }, t)) : []),
    make("div", { style: "height:14px" }),
    make("table", {}, line("Arrow keys, WASD, or click", "Walk. It takes no time."),
      line("E, Enter, Space, or click", `Gold corners mark what you can use. Examine it (${m.look} minutes), or talk (${m.ask} minutes a question).`),
      line("N", `Your notebook. Put two notes side by side and say that they don’t match (${m.compare} minutes). Your theory is there too.`),
      line("T", "Your timeline: who was where before you came in, and who says so. Reading it takes no time."),
      line("Your theory", `Fill in WHO, HOW and WHY, and say it to somebody. They answer you once. Then accuse them, or step back and keep looking (${m.step} minutes).`),
      line("Arrow keys, Tab, 1 to 9, Esc", "Choose, answer and go back, in every panel."),
      line("M", "Music on or off, at any time."),
      state.moving ? line("P", "People move a little, or keep still. It never means anything.") : null),
    make("p", { className: "soft", style: "margin-top:14px" }, "The evening ends at 8:00 PM, and people go home before that. There is not enough time for everything. People may be wrong, and people may lie."),
    begins ? null : make("p", { className: "soft", style: "margin-top:10px;font-size:23px" }, "Font: Crimson Text, SIL Open Font License 1.1."),
    make("div", { className: "buttons" }, green(begins ? "Look around" : "Back", close))));
}

/* --- Keys and clicks --- */

const KEYS = { ArrowUp: "up", KeyW: "up", ArrowDown: "down", KeyS: "down", ArrowLeft: "left", KeyA: "left", ArrowRight: "right", KeyD: "right" };
addEventListener("keydown", event => {
  if (!state && panel.hidden || event.ctrlKey || event.altKey || event.metaKey) return;
  if (!panel.hidden) return inPanel(event);
  under_mouse = null;
  if (KEYS[event.code]) { held.add(KEYS[event.code]); event.preventDefault(); }
  else if (event.repeat || document.activeElement.tagName === "BUTTON" && ["Enter", "Space"].includes(event.code)) return;
  else if (["KeyE", "Enter", "Space"].includes(event.code)) { event.preventDefault(); path = []; goal = null; near = beside(); if (near) use(near); }
  else if (event.code === "KeyN") { event.preventDefault(); notebook(); }
  else if (event.code === "KeyT") { event.preventDefault(); timeline(); }
  else if (event.code === "KeyP" && still) { event.preventDefault(); moving = !moving; news(`Small movements are ${moving ? "on" : "off"}.`, 3000); }
  else if (event.code === "KeyH") { event.preventDefault(); help(); }
});
addEventListener("keyup", event => { held.delete(KEYS[event.code]); });
addEventListener("blur", () => held.clear());

function inPanel(event) {
  if (event.repeat && !event.code.startsWith("Arrow") && event.code !== "Tab") return event.preventDefault();  // a held key spends time once
  if (onKey && onKey(event)) return event.preventDefault();
  if (event.code === "Escape") { event.preventDefault(); return close(); }
  const all = [...panel.querySelectorAll("button:not(:disabled)")], at = all.indexOf(document.activeElement);
  const move = event.code === "Tab" ? (event.shiftKey ? -1 : 1) : { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[event.code];
  if (move) { event.preventDefault(); if (all.length) all[at < 0 ? 0 : (at + move + all.length) % all.length].focus(); }
}

function pointed(event) {
  const area = room.getBoundingClientRect(), x = (event.clientX - area.left) * floor.width / area.width, y = (event.clientY - area.top) * floor.height / area.height;
  const hit = targets().filter(({ at: [a, b, w, h] }) => x >= a - 4 && x < a + w + 4 && y >= b - 4 && y < b + h + 4).sort((a, b) => a.at[2] * a.at[3] - b.at[2] * b.at[3])[0] || null;
  return { x, y, hit };
}
room.addEventListener("pointermove", event => { if (state && panel.hidden && event.pointerType === "mouse") under_mouse = (pointed(event).hit || {}).id; });
room.addEventListener("pointerleave", () => { under_mouse = null; });
room.addEventListener("click", event => {
  if (!state || !panel.hidden || busy) return;
  const { x, y, hit } = pointed(event);
  held.clear();
  if (hit) {
    if (apart(hit, me.x, me.y) <= (hit.reach || REACH)) { path = []; goal = null; return use(hit); }
    const ways = hit.by.map(spot => way(...spot)).filter(Boolean).sort((a, b) => a.length - b.length);
    path = ways[0] || []; goal = hit;
  } else { path = way(x, y) || []; goal = null; }
  room.focus();
});
$("open-notes").onclick = () => state && panel.hidden && notebook();
$("open-help").onclick = () => state && panel.hidden && help();

/* The whole stage is scaled to the window. Nothing ever scrolls. */
function size() {
  const scale = Math.min(innerWidth / 1672, innerHeight / 941);
  stage.style.transform = `translate(${Math.round((innerWidth - 1672 * scale) / 2)}px, ${Math.round((innerHeight - 941 * scale) / 2)}px) scale(${scale})`;
}
addEventListener("resize", size);
begin().catch(() => news("The game does not answer. Is it still running?"));
