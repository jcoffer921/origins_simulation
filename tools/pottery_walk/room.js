"use strict";
/* The room on the screen: the player, light and rain, and talking. Who goes where is in people.js. */
const canvas = document.getElementById("room"), g = canvas.getContext("2d");
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const KEYS = { ArrowUp: "up", KeyW: "up", ArrowDown: "down", KeyS: "down", ArrowLeft: "left", KeyA: "left", ArrowRight: "right", KeyD: "right" };
const REACH = 80, SPEAK = 5000;
let room, crowd, art = {}, figures = {}, fronts = [], glow = [], rain = null, last = 0;
let me = { x: 0, y: 0, way: "front", walked: 0, moving: false }, held = new Set(), path = [], goal = null, speaking = null;

const load = src => new Promise((done, fail) => { const one = new Image(); one.onload = () => done(one); one.onerror = fail; one.src = src; });
const sheet = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };

async function begin() {
  room = await (await fetch("/room")).json();
  [art.empty, art.player] = await Promise.all([load("/art/room-empty.webp"), load("/art/maya.png")]);
  for (const [who, look] of Object.entries(room.people)) figures[who] = figure(art.player, who, look);
  fronts = room.front.map(({ foot, shape }) => {
    const c = sheet(room.width, room.height), q = c.getContext("2d");
    q.beginPath(); shape.forEach(([x, y], i) => i ? q.lineTo(x, y) : q.moveTo(x, y)); q.clip(); q.drawImage(art.empty, 0, 0);
    return { foot, c };
  });
  [me.x, me.y] = room.player.at;
  crowd = new Crowd(room); light();
  requestAnimationFrame(now => { last = now; frame(now); });
  canvas.focus(); window.ready = true;
}

/* --- Light and rain --- */

function light() {
  const x0 = Math.min(...room.windows.map(w => w[0])), y0 = room.windows[0][1], w = Math.max(...room.windows.map(one => one[0] + one[2])) - x0, h = room.windows[0][3];
  const mask = sheet(w, h), q = mask.getContext("2d"); q.drawImage(art.empty, -x0, -y0);
  const glass = q.getImageData(0, 0, w, h), d = glass.data;
  for (let i = 0; i < d.length; i += 4) {  // only where the picture shows night, so leaves and lamps stay dry
    const x = x0 + i / 4 % w, night = d[i + 2] > d[i] * 1.35 && d[i + 2] > d[i + 1] * 1.08 && d[i + 2] > 45;
    d[i + 3] = night && room.windows.some(one => x >= one[0] && x < one[0] + one[2]) ? 255 : 0;
  }
  q.putImageData(glass, 0, 0);
  rain = { x: x0, y: y0, mask, c: sheet(w, h), drops: Array.from({ length: 150 }, (_, i) => ({ x: i * 397.13 % w, y: i * 211.7 % h, fast: 330 + i * 83 % 260, long: 7 + i % 4 * 3 })) };
  const ball = (r, color) => { const c = sheet(r * 2, r * 2), b = c.getContext("2d"), s = b.createRadialGradient(r, r, 0, r, r, r);
    s.addColorStop(0, `rgba(${color},.55)`); s.addColorStop(0.35, `rgba(${color},.2)`); s.addColorStop(1, `rgba(${color},0)`); b.fillStyle = s; b.fillRect(0, 0, r * 2, r * 2); return c; };
  glow = [...room.lamps.map(([x, y], i) => ({ x, y, r: 150, c: ball(150, "255,190,90"), at: i * 2.1 })), { x: room.kiln[0], y: room.kiln[1], r: 170, c: ball(170, "255,140,50"), at: 5 }];
}

function weather(now, seconds) {
  const q = rain.c.getContext("2d"), { width, height } = rain.c;
  q.globalCompositeOperation = "source-over"; q.clearRect(0, 0, width, height); q.fillStyle = "rgba(170,200,255,.5)";
  for (const one of rain.drops) { if (!calm.matches) one.y = (one.y + one.fast * seconds) % (height + 20); q.fillRect(Math.round(one.x / 2) * 2, Math.round(one.y / 2) * 2 - 20, 2, one.long); }
  q.globalCompositeOperation = "destination-in"; q.drawImage(rain.mask, 0, 0);
  g.drawImage(rain.c, rain.x, rain.y);
  g.globalCompositeOperation = "lighter";
  for (const one of glow) { const t = now / 1000 + one.at; g.globalAlpha = 0.4 + (calm.matches ? 0 : 0.05 * Math.sin(t * 2.3) + 0.04 * Math.sin(t * 7.1) * Math.sin(t * 0.9)); g.drawImage(one.c, one.x - one.r, one.y - one.r); }
  g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
}

/* --- The player --- */

function step(seconds) {
  let dx = held.has("right") - held.has("left"), dy = held.has("down") - held.has("up"), most = room.speed * seconds;
  if (dx || dy) { path = []; if (goal) { crowd.release(goal); goal = null; } if (dx && dy) most *= Math.SQRT1_2; }
  while (path.length && path[0][0] === me.x && path[0][1] === me.y) path.shift();
  if (!dx && !dy && path.length) {  // one direction after the other, and the other one first if a corner is in the way
    const [x, y] = path[0], ways = Math.sign(x - me.x), across = ways && crowd.free(me.x + ways * Math.min(most, Math.abs(x - me.x)), me.y, me);
    if (across || y === me.y) { dx = Math.sign(x - me.x); most = Math.min(most, Math.abs(x - me.x)); } else { dy = Math.sign(y - me.y); most = Math.min(most, Math.abs(y - me.y)); } }
  me.moving = Boolean(dx || dy);
  if (!me.moving) return;
  me.way = dx ? (dx < 0 ? "left" : "right") : dy < 0 ? "back" : "front";
  const was = { x: me.x, y: me.y };
  if (dx && crowd.free(me.x + dx * most, me.y, me)) me.x += dx * most;
  if (dy && crowd.free(me.x, me.y + dy * most, me)) me.y += dy * most;
  const gone = Math.hypot(me.x - was.x, me.y - was.y);
  me.walked += gone;
  if (gone < 0.01) { me.moving = false; if (path.length) path = crowd.route(me, path.at(-1), crowd.people.filter(p => !p.moving), true); if (++me.caught > 20) { path = []; me.caught = 0; } }
  else me.caught = 0;
}

const far = p => Math.hypot(p.x - me.x, (p.y - me.y) * 1.3);

/* Go to somebody who waits, and talk. */
function toward(p) {
  hush(); if (goal) crowd.release(goal);
  goal = p; crowd.hold(p); p.asked = "";
}
function follow() {
  if (speaking && (performance.now() > speaking.until || far(speaking) > 200)) hush();
  if (!goal) return;
  if (!goal.held) { goal = null; path = []; return; }  // waited long enough
  if (me.moving) crowd.hold(goal);                      // they see the player coming
  if (goal.moving) return;                              // still leaving a doorway
  if (far(goal) <= REACH && !me.moving) {
    const p = goal; goal = null; path = []; crowd.turn(p, me); crowd.turn(me, p);
    crowd.hold(p, SPEAK / 1000 + 1); speaking = p; p.until = performance.now() + SPEAK;
    document.getElementById("said").textContent = `${p.name}: ${p.line}`;
  } else if (far(goal) > REACH && !path.length && goal.asked !== `${goal.x},${goal.y}`) {
    goal.asked = `${goal.x},${goal.y}`;
    const others = crowd.people.filter(p => !p.moving), to = crowd.nearest(goal.x, goal.y, (x, y) => !others.some(p => meet(p, { x, y })) && Math.hypot(x - goal.x, (y - goal.y) * 1.3) <= REACH);
    if (to >= 0) path = crowd.route(me, crowd.centre(to), others, true);
  }
}
function hush() { if (speaking) { crowd.release(speaking); speaking = null; document.getElementById("said").textContent = ""; } }

const near = () => crowd.people.filter(p => far(p) <= REACH + 30).sort((a, b) => far(a) - far(b))[0];
addEventListener("keydown", event => {
  if (event.ctrlKey || event.altKey || event.metaKey || !crowd) return;
  if (KEYS[event.code]) { held.add(KEYS[event.code]); event.preventDefault(); }
  else if (event.code === "KeyE" && !event.repeat) { if (speaking) hush(); else { const p = near(); if (p) toward(p); } }
  else if (event.code === "Escape") hush();
});
addEventListener("keyup", event => held.delete(KEYS[event.code]));
addEventListener("blur", () => held.clear());
canvas.addEventListener("pointerdown", event => {
  const r = canvas.getBoundingClientRect(), x = (event.clientX - r.left) * room.width / r.width, y = (event.clientY - r.top) * room.height / r.height;
  const hit = crowd.people.filter(p => Math.abs(x - p.x) < 40 && y > p.y - 190 && y < p.y + 8).sort((a, b) => b.y - a.y)[0];
  if (hit) return toward(hit);
  hush(); if (goal) { crowd.release(goal); goal = null; }
  path = crowd.route(me, crowd.centre(crowd.nearest(x, y)), crowd.people.filter(p => !p.moving), true);
});

/* --- Drawing --- */

function frame(now) {
  const seconds = Math.min(0.05, (now - last) / 1000); last = now;
  step(seconds); crowd.step(seconds, me, calm.matches); follow();
  g.imageSmoothingEnabled = false;
  g.drawImage(art.empty, 0, 0); weather(now, seconds);
  const all = [...crowd.people.map(p => ({ foot: p.y, draw: () => person(p, figures[p.id], now) })), { foot: me.y, draw: () => person(me, art.player, now) },
    ...fronts.map(one => ({ foot: one.foot, draw: () => g.drawImage(one.c, 0, 0) }))];
  all.sort((a, b) => a.foot - b.foot).forEach(one => one.draw());
  if (speaking) bubble(speaking);
  requestAnimationFrame(frame);
}

function person(p, from, now) {
  const big = room.big, x = Math.round(p.x), y = Math.round(p.y), row = ROWS.indexOf(p.way), pose = p.moving ? 1 + Math.floor(p.walked / (9 * big)) % 4 : 0;
  const breath = p.id && !p.moving && !calm.matches && Math.floor(now / 900 + p.home.at[0]) % 2 ? big : 0;  // the head sinks by one square
  const item = () => { if (p.carries) drawItem(g, p.carries, x + (p.way === "left" ? -7 : p.way === "right" ? 7 : 0) * big, y - 18 * big, big); };
  g.fillStyle = "#00000055"; g.beginPath(); g.ellipse(x, y - 4, 9 * big, 2.5 * big, 0, 0, 7); g.fill();
  if (p.way === "back") item();
  const draw = (top, rows, down) => g.drawImage(from, pose * WIDE, row * TALL + top, WIDE, rows, x - 16 * big, y - (46 - top) * big + down, WIDE * big, rows * big);
  draw(NECK, TALL - NECK, 0); draw(0, NECK, breath);
  if (p.way !== "back") item();
}

function bubble(p) {
  g.font = "28px Georgia, serif"; g.textBaseline = "top";
  const lines = [""]; for (const word of p.line.split(" ")) { const longer = `${lines.at(-1)} ${word}`.trim(); if (g.measureText(longer).width > 420) lines.push(word); else lines[lines.length - 1] = longer; }
  const w = Math.max(...lines.map(one => g.measureText(one).width), g.measureText(p.name).width) + 40, h = lines.length * 36 + 66;
  const x = Math.max(10, Math.min(room.width - w - 10, p.x - w / 2)), y = Math.max(10, p.y - 200 - h);
  g.fillStyle = "#0e1230"; g.fillRect(x, y, w, h); g.strokeStyle = "#f0d264"; g.lineWidth = 3; g.strokeRect(x + 5, y + 5, w - 10, h - 10);
  g.fillStyle = "#f0d264"; g.fillText(p.name, x + 20, y + 16); g.fillStyle = "#f3e6c8"; lines.forEach((one, i) => g.fillText(one, x + 20, y + 52 + i * 36));
}
begin();
