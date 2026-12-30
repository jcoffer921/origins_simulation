"use strict";
/* Walking, and the panels. The rules and the clock are in Python: this file knows nothing about the
   case, and is sent only what has been found. */
const $ = id => document.getElementById(id);
const stage = $("stage"), g = stage.getContext("2d"), panel = $("panel");
const VIEW = { w: 480, h: 240 }, SPEED = 84, FOOT = { w: 10, h: 6 }, REACH = 17;
const maya = new Image(); maya.src = "/maya.png";
let state, token, floor, blocked, sprites = {}, world;
let me = { x: 0, y: 0, way: 0, walked: 0, moving: false };
let held = new Set(), path = [], goal = null, near = null, busy = false, saved = "", stopped = 0, last = 0, over = null;

/* --- Talking to the game --- */

async function call(what) {
  const reply = await fetch("/do", { method: "POST", headers: { "Content-Type": "application/json", "X-Token": token },
    body: JSON.stringify({ do: what, at: [Math.round(me.x), Math.round(me.y)] }) });
  const answer = await reply.json();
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
    if (answer.result.gone.length) $("news").textContent = answer.result.gone.join(" ");
    return answer.result;
  } catch (error) {
    $("news").textContent = error.message || "The game does not answer. Is it still running?";
    return null;
  } finally { busy = false; }
}

function take(next) {
  state = next;
  document.querySelectorAll(".clock").forEach(one => { one.textContent = state.clock; });
  $("open-notes").firstChild.textContent = `Notebook (${state.notes.length}) `;
  block();
}

async function begin() {
  const reply = await fetch("/state"), first = await reply.json();
  if (!reply.ok) return show("This game cannot be opened", [make("p", {}, first.error)], []);
  token = first.token; floor = first.floor;
  for (const person of first.people) sprites[person.id] = drawPerson(person.colors);
  world = drawFloor(floor);
  take(first);
  me.x = first.at ? first.at[0] : floor.start[0] * TILE + 8;
  me.y = first.at ? first.at[1] : floor.start[1] * TILE + 10;
  if (hits(me.x, me.y)) { me.x = floor.start[0] * TILE + 8; me.y = floor.start[1] * TILE + 10; }
  size(); requestAnimationFrame(frame);
  if (state.ending) theEnd();
  else if (!state.left) accuse();
  else if (!state.began && !first.at) help(true);
  else stage.focus();
}

/* --- Walking --- */

function fill(to, area, value) {
  for (let y = area.y; y < area.y + (area.h || 1); y++) for (let x = area.x; x < area.x + (area.w || 1); x++) to[y * floor.width + x] = value;
}

function block() {
  blocked = new Uint8Array(floor.width * floor.height).fill(1);
  [...floor.rooms, ...floor.doors].forEach(area => fill(blocked, area, 0));
  [...floor.furniture, ...state.things].filter(one => !one.wall).forEach(one => fill(blocked, one, 1));
  state.people.filter(one => one.here).forEach(one => fill(blocked, { x: one.x, y: one.y }, 1));
  if (hits(me.x, me.y)) { const free = nearest(square(me)); if (free && me.x) [me.x, me.y] = centre(free); }
}

const wall = (x, y) => blocked[Math.floor(y / TILE) * floor.width + Math.floor(x / TILE)] !== 0;
const hits = (x, y) => [[-FOOT.w / 2, -FOOT.h], [FOOT.w / 2 - 1, -FOOT.h], [-FOOT.w / 2, -1], [FOOT.w / 2 - 1, -1]].some(([a, b]) => wall(x + a, y + b));
const square = at => [Math.floor(at.x / TILE), Math.floor((at.y - 3) / TILE)];
const centre = ([x, y]) => [x * TILE + 8, y * TILE + 11];

/* The squares from here to the first one that will do, by the shortest way. */
function way(from, done) {
  const seen = new Map([[from.join(), null]]), edge = [from];
  while (edge.length) {
    const at = edge.shift();
    if (done(at)) { const steps = []; for (let step = at; step; step = seen.get(step.join())) steps.unshift(step); return steps; }
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const next = [at[0] + a, at[1] + b];
      if (!seen.has(next.join()) && !blocked[next[1] * floor.width + next[0]]) { seen.set(next.join(), at); edge.push(next); }
    }
  }
  return null;
}
function nearest([x, y]) {
  let best = null, least = 1e9;
  blocked.forEach((shut, i) => { const a = i % floor.width, b = Math.floor(i / floor.width), far = (a - x) ** 2 + (b - y) ** 2;
    if (!shut && far < least) { least = far; best = [a, b]; } });
  return best;
}

const targets = () => [...state.people.filter(p => p.here).map(p => ({ ...p, w: 1, h: 1, person: true })), ...state.things];
function apart(one, x, y) {
  const dx = Math.max(one.x * TILE - x, 0, x - (one.x + one.w) * TILE), dy = Math.max(one.y * TILE - y, 0, y - (one.y + one.h) * TILE);
  return Math.hypot(dx, dy);
}
function beside() {
  const ahead = [[0, 6], [0, -6], [-6, 0], [6, 0]][me.way];
  return targets().filter(one => apart(one, me.x, me.y - 3) <= REACH)
    .sort((a, b) => apart(a, me.x + ahead[0], me.y - 3 + ahead[1]) - apart(b, me.x + ahead[0], me.y - 3 + ahead[1]))[0] || null;
}

function step(seconds) {
  let dx = held.has("right") - held.has("left"), dy = held.has("down") - held.has("up"), most = SPEED * seconds;
  if (dx || dy) { path = []; goal = null; if (dx && dy) most *= Math.SQRT1_2; }
  else if (path.length) {
    const [x, y] = centre(path[0]);
    if (Math.abs(x - me.x) < 1 && Math.abs(y - me.y) < 1) { me.x = x; me.y = y; path.shift(); return step(0); }
    if (Math.abs(x - me.x) >= 1) { dx = Math.sign(x - me.x); most = Math.min(most, Math.abs(x - me.x)); }
    else { dy = Math.sign(y - me.y); most = Math.min(most, Math.abs(y - me.y)); }
  }
  me.moving = Boolean(dx || dy);
  if (!me.moving) return;
  me.way = dx ? (dx < 0 ? 2 : 3) : (dy < 0 ? 1 : 0);
  const before = [me.x, me.y];
  if (dx && !hits(me.x + dx * most, me.y)) me.x += dx * most;
  if (dy && !hits(me.x, me.y + dy * most)) me.y += dy * most;
  const gone = Math.hypot(me.x - before[0], me.y - before[1]);
  me.walked += gone;
  if (gone < 0.01 && most > 0.01) { me.moving = false; if (path.length) path.shift(); }
}

function frame(now) {
  const seconds = Math.min(0.05, (now - last) / 1000); last = now;
  const was = me.moving;
  if (!panel.open) step(seconds); else me.moving = false;
  if (was && !me.moving) stopped = now;
  if (goal && !path.length && !me.moving) { const one = goal; goal = null; if (apart(one, me.x, me.y - 3) <= REACH) use(one); }
  if (!me.moving && !busy && !panel.open && now - stopped > 600 && saved !== `${Math.round(me.x)},${Math.round(me.y)}`) {
    saved = `${Math.round(me.x)},${Math.round(me.y)}`; call(null).catch(() => {});
  }
  near = panel.open ? near : beside();
  paint(now); tell();
  requestAnimationFrame(frame);
}

function camera() { return Math.round(Math.max(0, Math.min(floor.width * TILE - VIEW.w, me.x - VIEW.w / 2))); }

function paint(now) {
  const x = camera(), y = 0;
  g.drawImage(world, -x, -y);
  const flat = floor.furniture.filter(one => one.wall).concat(state.things.filter(one => one.wall));
  flat.forEach(one => drawThing(g, one, x, y));
  const on = one => one.kind === "rolls" || one.kind === "coffee" || one.kind === "pie" ? 0.5 : 0;
  const all = [...floor.furniture, ...state.things].filter(one => !one.wall)
    .map(one => ({ foot: (one.y + one.h) * TILE + on(one), draw: () => drawThing(g, one, x, y) }));
  state.people.filter(one => one.here).forEach(one => { const a = one.x * TILE + 8, b = one.y * TILE + 13;
    all.push({ foot: b, draw: () => { shadow(g, a - x, b); g.drawImage(sprites[one.id], a - 16 - x, b - 46); } }); });
  all.push({ foot: me.y, draw: () => {
    shadow(g, Math.round(me.x) - x, Math.round(me.y));
    const pose = me.moving ? 1 + Math.floor(me.walked / 10) % 4 : 0;
    g.drawImage(maya, pose * WIDE, me.way * TALL, WIDE, TALL, Math.round(me.x) - 16 - x, Math.round(me.y) - 46, WIDE, TALL); } });
  all.sort((a, b) => a.foot - b.foot).forEach(one => one.draw());
  if (near && !panel.open) drawArrow(g, (near.x + near.w / 2) * TILE - x, near.person ? near.y * TILE - 34 : near.wall ? near.y * TILE + 2 : near.y * TILE - 14, now);
}

let told = "";
function tell() {
  const [x, y] = square(me);
  const room = floor.rooms.find(r => x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h);
  if (room) $("room").textContent = room.name;
  let text = "Walk with the arrow keys or WASD, or click.";
  if (near && near.person) text = `E: Talk to ${near.name}`;
  else if (near) text = near.seen ? `E: Look at ${near.name} again` : `E: Examine ${near.name} (${state.minutes.look} minutes)`;
  if (text !== told) $("hint").textContent = told = text;
}

/* --- Panels --- */

function make(kind, props = {}, ...inside) {
  const one = document.createElement(kind);
  for (const [key, value] of Object.entries(props)) key in one ? one[key] = value : one.setAttribute(key, value);
  one.append(...inside.filter(part => part !== null)); return one;
}
const button = (text, action, props = {}) => make("button", { type: "button", onclick: action, ...props }, text);
const face = (who, size) => make("img", { className: "face", src: `/face/${who.id}.png`, width: size, height: size, alt: "" });
const cost = (text, what) => [text, make("span", {}, `${state.minutes[what]} minutes`)];

/* `over` is what happens when it is closed; false means it stays open. */
function show(title, body, foot, { closed = null, focus = null } = {}) {
  held.clear(); over = closed;
  panel.replaceChildren(make("p", { className: "clock" }, state ? state.clock : ""), make("h1", {}, title), ...body, ...(foot.length ? [make("div", { className: "end" }, ...foot)] : []));
  panel.setAttribute("aria-label", title);
  if (!panel.open) panel.showModal();
  panel.scrollTop = 0;
  (focus || panel.querySelector("button:not(:disabled)") || panel).focus({ preventScroll: !focus });
}
function close() {
  if (over === false) return;
  const after = over; over = null;
  if (after) return after();
  if (state && !state.left && !state.ending) return accuse();
  panel.close(); stage.focus();
}
panel.addEventListener("cancel", event => event.preventDefault());
// A browser may close it after a second Esc whatever the page says. The last choice stays open.
panel.addEventListener("close", () => { if (over === false) panel.showModal(); });

function use(one) {
  if (one.person) return talk(state.people.find(p => p.id === one.id));
  return look(state.things.find(t => t.id === one.id));
}

async function look(thing, closer = false) {
  let found = null;
  if (!thing.seen || closer) {
    found = await act("look", thing.id);
    if (!found) return;
    thing = state.things.find(t => t.id === thing.id);
  }
  const name = thing.name[0].toUpperCase() + thing.name.slice(1);
  const seen = state.notes.filter(n => n.id === thing.id || n.from === `${name}, closer`);
  const more = thing.more && state.left ? button("", () => look(thing, true)) : null;
  if (more) more.append(`Look closer (${state.minutes.look} minutes)`);
  show(name, seen.map(n => make("p", { className: found && n.id === found.note ? "said" : "soft" }, n.text)),
    [button("Done", close, { className: "main" }), more].filter(Boolean));
}

function speaker(who) {
  // Sample only the painted floor, without people, hints or position markers.
  const backdrop = make("canvas", { width: 96, height: 96 });
  backdrop.getContext("2d").drawImage(world, camera(), 0, VIEW.w, VIEW.h, 0, 0, 96, 96);
  return make("span", { className: "cameo", "aria-hidden": "true" },
    make("span", { className: "cameo-window" }, backdrop, face(who, 256)));
}

function talk(who, note = null) {
  const said = note && state.notes.find(n => n.id === note);
  const asks = state.left ? who.asks : [];
  const list = make("div", { className: "asks" }, ...asks.map((ask, i) =>
    make("button", { type: "button", onclick: () => ask_(who, ask.id) }, `${i < 9 ? i + 1 + ". " : ""}`, ...cost(ask.text, "ask"))));
  if (!asks.length) list.append(make("p", { className: "soft" }, state.left ? "You have nothing new to ask for now." : "It is eight o'clock."));
  const before = state.notes.filter(n => n.who === who.id && n.id !== note);
  const words = said ? [make("p", { className: "asked" }, said.asked), make("p", { className: "said", "aria-live": "polite" }, `“${said.text}”`)]
    : [make("p", { className: "said soft" }, who.about)];
  show(who.name, [make("div", { className: "talk" }, speaker(who), make("div", {}, ...words, list,
    before.length ? make("details", {}, make("summary", {}, "What they told you before"),
      ...before.map(n => make("p", {}, make("span", { className: "asked" }, n.asked, " "), `“${n.text}”`))) : null))],
  [button("Goodbye", close, { className: "main" }), button("Notebook", () => notebook()),
    button(`Accuse ${who.name.split(" ")[0]}…`, () => accuse(who.id, () => talk(state.people.find(p => p.id === who.id))))]);
}
async function ask_(who, question) {
  const result = await act("ask", question);
  if (result) talk(state.people.find(p => p.id === who.id), result.note);
}

function noteButton(note, picked, press) {
  const one = make("button", { type: "button" }, make("span", { className: "from" }, note.asked ? `${note.from}: ${note.asked}` : note.from),
    note.asked ? `“${note.text}”` : note.text);
  one.setAttribute("aria-pressed", picked.includes(note.id));
  one.onclick = () => { press(note.id); one.setAttribute("aria-pressed", picked.includes(note.id)); };
  one.dataset.note = note.id;
  return one;
}

function notebook(message = "") {
  const picked = [], says = make("p", { className: "message", "aria-live": "polite" }, message);
  const same = button("", async () => {
    const result = await act("compare", ...picked);
    if (!result) return;
    if (!state.left) return notebook(heard(result));
    says.textContent = heard(result);
    picked.length = 0; panel.querySelectorAll("[data-note]").forEach(b => b.setAttribute("aria-pressed", false)); ready();
  }, { className: "main" });
  same.append(`These don't match (${state.minutes.compare} minutes)`);
  const ready = () => { same.disabled = picked.length !== 2 || !state.left; };
  const list = make("ul", { className: "notes" }, ...state.notes.map(note => make("li", {}, noteButton(note, picked, id => {
    if (picked.includes(id)) picked.splice(picked.indexOf(id), 1);
    else { if (picked.length === 2) { const first = picked.shift(); panel.querySelector(`[data-note="${first}"]`).setAttribute("aria-pressed", false); } picked.push(id); }
    ready();
  }))));
  ready();
  show("Notebook", [make("p", { className: "soft" }, state.notes.length ? "Choose two things that cannot both be right, or that do not fit together."
    : "Nothing yet. What you see and hear is kept here."), list],
  []);
  panel.append(make("div", { className: "sticky" }, says, make("div", { className: "end" }, button("Close", close), same,
    button("Accuse someone…", () => accuse(null, () => notebook())))));
  if (!state.notes.length) panel.querySelector(".end button").focus();
}
function heard(result) {
  if (result.known) return "You have already noticed that.";
  if (!result.found) return "Nothing comes of it.";
  const names = result.new.map(id => { const p = state.people.find(one => one.id === id); return p.name.split(" ")[0] + (p.here ? "" : ", who has gone home"); });
  return names.length ? `That does not fit. You have something new to ask ${names.join(" and ")}.` : "That does not fit, but it gives you nothing new to ask.";
}

function accuse(who = null, back = null) {
  const picked = [], late = !state.left;
  let named = who;
  const go = button("", async () => { if (await act("accuse", named, picked)) theEnd(); }, { className: "main" });
  const ready = () => { go.disabled = !named; const p = state.people.find(one => one.id === named);
    go.textContent = p ? `Accuse ${p.name.split(" ")[0]} with ${picked.length} of 3` : "Choose a person"; };
  const people = make("div", { className: "people" }, ...state.people.map(p => {
    const one = make("button", { type: "button" }, face(p, 64), p.name, p.here ? "" : " (gone home)");
    one.setAttribute("aria-pressed", p.id === named);
    one.onclick = () => { named = p.id; [...people.children].forEach(b => b.setAttribute("aria-pressed", b === one)); ready(); };
    return one;
  }));
  const list = make("ul", { className: "notes" }, ...state.notes.map(note => make("li", {}, noteButton(note, picked, id => {
    if (picked.includes(id)) picked.splice(picked.indexOf(id), 1); else if (picked.length < 3) picked.push(id);
    ready();
  }))));
  ready();
  const give = button(late ? "Let it go" : "Let it go and leave", async () => { if (await act("let go")) theEnd(); });
  show(late ? "Eight o'clock" : "Accuse someone", [
    make("p", {}, `${late ? "Walt wants to lock up. " : ""}You can accuse one person, once. This ends the evening. Someone who has gone home is called back.`),
    people, make("h2", {}, "Show up to three things from your notebook"), list], [], { closed: late ? false : back });
  panel.append(make("div", { className: "sticky end" }, late ? null : button("Not yet", close), go, give));
}

function theEnd() {
  const end = state.ending, table = rows => make("table", {}, ...rows.map(row => make("tr", {}, ...row.map(cell => make("td", {}, cell)))));
  show(end.title, [make("img", { className: "town", src: "/town.webp", alt: "" }), ...end.text.map(t => make("p", {}, t)),
    make("h2", {}, "What really happened"), table(end.happened.map(h => [h.when, h.what])),
    make("h2", {}, "What pointed to it"), table(end.clues.map(c => [c.found ? "Found" : "Missed", c.what])),
    make("p", { className: "soft" }, `You stopped at ${state.clock}. To play again, start the tool with another empty folder.`)], [], { closed: false, focus: panel });
}

function help(first = false) {
  const line = (keys, text) => make("tr", {}, make("td", {}, keys), make("td", {}, text)), m = state.minutes;
  show(first ? state.title : "How to play", [
    ...(first ? [make("img", { className: "town", src: "/town.webp", alt: "Oakridge at night" }), ...state.intro.map(t => make("p", {}, t))] : []),
    make("table", {}, line("Arrow keys, WASD, or click", "Walk. It takes no time."),
      line("E, Enter, Space, or click", `Examine what is next to you (${m.look} minutes), or talk (${m.ask} minutes a question).`),
      line("N", `Your notebook. Put two things together and say that they don't match (${m.compare} minutes). Accuse someone from there too.`),
      line("Arrow keys, Tab, 1 to 9, Esc", "Choose, answer and close, in every panel.")),
    make("p", { className: "soft" }, "The evening ends at 8:00 PM, and people go home before that. There is not enough time for everything. People may be wrong, and people may lie."),
    first ? null : make("p", { className: "soft" }, "The rooms, the things and the people standing in them are placeholders.")].filter(Boolean),
  [button(first ? "Look around" : "Back", close, { className: "main" })]);
  panel.querySelector(".main").focus();
}

/* --- Keys and clicks --- */

const KEYS = { ArrowUp: "up", KeyW: "up", ArrowDown: "down", KeyS: "down", ArrowLeft: "left", KeyA: "left", ArrowRight: "right", KeyD: "right" };
addEventListener("keydown", event => {
  if (!state || event.ctrlKey || event.altKey || event.metaKey) return;
  if (panel.open) return inPanel(event);
  if (KEYS[event.code]) { held.add(KEYS[event.code]); event.preventDefault(); }
  else if (event.repeat || document.activeElement.tagName === "BUTTON" && ["Enter", "Space"].includes(event.code)) return;
  else if (["KeyE", "Enter", "Space"].includes(event.code)) { event.preventDefault(); path = []; goal = null; if (near = beside()) use(near); }
  else if (event.code === "KeyN") { event.preventDefault(); notebook(); }
  else if (event.code === "KeyH") { event.preventDefault(); help(); }
});
addEventListener("keyup", event => { held.delete(KEYS[event.code]); });
addEventListener("blur", () => held.clear());

function inPanel(event) {
  if (event.repeat && ["Enter", "Space"].includes(event.code)) return event.preventDefault();  // a held key spends time once
  if (event.code === "Escape") { event.preventDefault(); if (!event.repeat) close(); return; }
  const all = [...panel.querySelectorAll("button:not(:disabled), summary")], at = all.indexOf(document.activeElement);
  const move = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[event.code];
  if (move && all.length) { event.preventDefault(); all[(at + move + all.length) % all.length].focus(); }
  const number = /^(?:Digit|Numpad)([1-9])$/.exec(event.code), asks = panel.querySelectorAll(".asks button");
  if (number && !event.repeat && asks[number[1] - 1]) { event.preventDefault(); asks[number[1] - 1].click(); }
}

stage.addEventListener("click", event => {
  if (!state || panel.open || busy) return;
  const area = stage.getBoundingClientRect(), edge = stage.clientLeft, scale = stage.clientWidth / VIEW.w;
  const x = (event.clientX - area.left - edge) / scale + camera(), y = (event.clientY - area.top - edge) / scale;
  const tall = one => one.person ? 34 : one.wall ? 0 : 14;
  const hit = targets().filter(one => x >= one.x * TILE - (one.person ? 4 : 0) && x < (one.x + one.w) * TILE + (one.person ? 4 : 0)
    && y >= one.y * TILE - tall(one) && y < (one.y + one.h) * TILE).sort((a, b) => a.w * a.h - b.w * b.h || b.y - a.y)[0] || null;
  held.clear();
  const from = square(me);
  if (hit) {
    if (apart(hit, me.x, me.y - 3) <= REACH) { path = []; goal = null; return use(hit); }
    path = way(from, at => { const [a, b] = centre(at); return apart(hit, a, b - 3) <= REACH - 5; }) || [];
    goal = hit;
  } else {
    const [a, b] = nearest([Math.floor(x / TILE), Math.floor(y / TILE)]);
    path = way(from, at => at[0] === a && at[1] === b) || []; goal = null;
  }
  stage.focus();
});
$("open-notes").onclick = () => state && !panel.open && notebook();
$("open-help").onclick = () => state && !panel.open && help();

function size() {
  // An oversized stage makes mobile browsers shrink the conversation with it.
  const fit = (document.documentElement.clientWidth - 8) / VIEW.w;
  const scale = fit < 1 ? fit : Math.max(1, Math.min(Math.floor(fit), Math.floor((innerHeight - 130) / VIEW.h)));
  stage.style.width = `${VIEW.w * scale + 8}px`; stage.style.height = `${VIEW.h * scale + 8}px`;
}
addEventListener("resize", size);
begin().catch(() => { $("news").textContent = "The game does not answer. Is it still running?"; });
