/* A theft case in the diner (tools/diner_cases.py), drawn with Phaser like the library and from the same parts. It shows
   what /case gives it, which is only what the player has learned. Who did it, and every rule, stays with the Python side. */
import { Floor, Walker } from "/library/floor.js";
import { DARK, LIGHT, NIGHT, behind, covers, cutouts, edges, fit, sheet, upper } from "/library/picture.js";
import { Figures, SHEETS } from "/library/figures.js";
import { Person } from "/library/person.js";
const KEYS = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const BUMP = 26, NEAR = 62, OUTLINE = 2000, SIGN = 3000;
const $ = id => document.getElementById(id), canvas = $("room"), panels = ["talk", "intro", "book", "name", "recap"].map($), quiet = matchMedia("(prefers-reduced-motion: reduce)");
const size = () => [Math.round(innerWidth * devicePixelRatio), Math.round(innerHeight * devicePixelRatio)];
const apart = (a, b) => Math.hypot(a.x - b.x, 2 * (a.y - b.y)), busy = () => panels.some(one => !one.hidden);
// Text only, so nothing in a name or a line can become part of the page
const tag = (name, ...inside) => { const one = document.createElement(name); one.append(...inside); return one; };
const button = (text, act) => { const one = tag("button", text); one.onclick = act; return one; };
const face = person => { const one = new Image(); one.alt = ""; one.src = `data:image/png;base64,${person.portrait}`; return one; };
let state = null, scene = null, shown = 0;

/* --- What the player knows --- */

async function send(path, given = {}) {
  const reply = await fetch(path, { method: "POST", body: new URLSearchParams({ token: document.body.dataset.token, ...given }) });
  if (!reply.ok) throw new Error(await reply.text()); const got = await reply.json(); take(got.state); return got;
}
function take(next) {
  const fresh = !state || state.case !== next.case; state = next; const list = tag("ul", ...[...state.facts, ...(state.back?.facts ?? []), ...(state.rules ?? []).slice(0, 1)].map(one => tag("li", one)));
  $("case").replaceChildren(tag("h1", "The people who worked that day"), tag("p", state.place), tag("p", `${state.date}, ${state.hours}`), list, tag("p", tag("small", `Case ${state.case} of ${state.of}. Today is ${state.today}.`)));
  $("open-name").textContent = state.recap ? "What happened" : "Name someone"; if (fresh) scene?.people();
}
function open(id, ...parts) { for (const one of panels) one.hidden = one.id !== id; scene?.rest(); const panel = $(id), now = ++shown; panel.replaceChildren(...parts); panel.scrollTop = 0; panel.focus(); return () => shown === now && !panel.hidden; }
function shut() { shown++; for (const one of panels) one.hidden = true; canvas.focus(); }
const close = () => button("Close (Esc)", shut);

async function ask(person) {
  if (state.questions) return talk(person);
  const head = tag("header", face(person), tag("div", tag("h1", person.name), tag("p", `${person.age} years old`), tag("p", person.work ?? "Did not work here that day"))), still = open("talk", head);
  if (state.recap) { $("talk").append(tag("p", "This case is over."), tag("footer", close())); return; }
  try { const { answer } = await send("/ask", { who: person.id }); if (still()) $("talk").append(tag("blockquote", `“${answer.said.join(" ")}”`), tag("footer", close(), button("Notebook (N)", book))); }
  catch { if (still()) $("talk").append(tag("p", "This could not be read. Close it and try again."), tag("footer", close())); }
}

/* --- Questions that follow from what was told (tools/diner_questions.py). The first three cases have none --- */

const cell = one => `${one.room}, ${one.with.length ? `with ${one.with.join(", ")}` : "no coworkers"}`, marked = (one, name) => { one.className = name; return one; };
function headed(person) {
  const here = state.people.some(one => one.id === person.id), work = person.work ? here ? person.work : `${person.work}. Worked when it came back, not in the hour it was taken` : "Did not work here that day";
  return tag("header", face(person), tag("div", tag("h1", person.name), tag("p", `${person.age} years old`), tag("p", work)));
}
/* One person: what they just said, and everything that can be asked now. The newest three that follow from something come first. */
function talk(person, answer, noted) {
  const parts = [headed(person)], foot = tag("footer", close(), button("Notebook (N)", book)); if (state.recap) { open("talk", ...parts, tag("p", "This case is over."), foot); return; }
  if (answer) parts.push(marked(tag("p", `“${answer.asked}”`), "asked"), tag("blockquote", `“${answer.said.join(" ")}”`), ...(noted ? [tag("p", noted)] : []));
  const { general, follow } = state.questions[person.id] ?? { general: [], follow: [] }, pick = one => marked(button(one.asked ? `${one.text} (asked)` : one.text, () => put("/ask", { question: one.key })), one.asked ? "done" : "");
  const put = async (path, given) => { const still = open("talk", headed(person)); try { const got = await send(path, { who: person.id, ...given }); if (still()) talk(person, got.answer, note(person, given)); } catch { if (still()) $("talk").append(tag("p", "This could not be read. Close it and try again."), tag("footer", close())); } };
  const list = tag("div", ...general.map(pick)); if (state.notebook.some(row => row.id === person.id && row.cells)) list.append(button("Hold somebody’s statement against them …", () => hold(person, put)));
  parts.push(marked(list, "ask")); if (follow.length) parts.push(tag("h2", "Because of what you heard"), marked(tag("div", ...follow.slice(0, 3).map(pick)), "ask"));
  if (follow.length > 3) { const more = tag("details", tag("summary", "Earlier ones"), marked(tag("div", ...follow.slice(3).map(pick)), "ask")); parts.push(more); }
  open("talk", ...parts, foot);
}
function note(person, given) { const row = state.notebook.find(one => one.row === `${given.mine}+`); return row && Number(given.time) === row.changed ? `In your notebook now: ${state.times[row.changed]}, ${cell(row.cells[row.changed])}.` : ""; }
/* First the time, then whose statement. Every one can be chosen, and nothing says which of them fit. */
function hold(person, put) {
  const rows = state.notebook.filter(row => row.cells), mine = rows.filter(row => row.id === person.id), list = marked(tag("div"), "ask"), back = button("Back", () => talk(person));
  state.times.forEach((time, at) => { const said = mine.filter(row => row.changed === null || row.changed === at); for (const row of said) list.append(button(`${time}${said.length > 1 ? row.changed === null ? ", at first" : ", now" : ""}: ${cell(row.cells[at])}`, () => whose(row, at))); });
  const whose = (row, at) => {
    const others = rows.filter(one => one.id !== person.id && (one.changed === null || one.changed === at)), twice = one => others.filter(other => other.id === one.id).length > 1, said = one => `${one.short}${twice(one) ? one.changed === null ? ", at first" : ", now" : ""}: ${cell(one.cells[at])}`;
    open("talk", headed(person), tag("p", `${person.name} says about ${state.times[at]}: ${cell(row.cells[at])}.`), tag("h2", others.length ? "Whose statement do you hold against that?" : "Nobody else has told you where they were yet."),
      marked(tag("div", ...others.map(one => button(said(one), () => put("/hold", { mine: row.row, theirs: one.row, time: at })))), "ask"), tag("footer", button("Back", () => hold(person, put)), close()));
  };
  open("talk", headed(person), tag("h2", "About which time?"), list, tag("footer", back, close()));
}
function intro() {
  if (!state.rules || state.recap || state.notebook.length || state.again.length) return;
  open("intro", tag("h1", state.back ? "Something was taken, and it came back" : "Something was taken"), tag("p", `${state.place}. ${state.date}, ${state.hours}.`), tag("ul", ...[...state.facts, ...(state.back?.facts ?? [])].map(one => tag("li", one))),
    tag("h2", "Good to know"), tag("ul", ...state.rules.map(one => tag("li", one))), tag("footer", button("Start", shut)));
}
function grid(times, rows) { const table = tag("table", tag("thead", tag("tr", ...["Who", ...times].map(one => tag("th", one)))), tag("tbody", ...rows)); return table; }
function pages() {
  const line = (head, cells, why) => { const said = cells ?? [tag("td", why)]; if (!cells) said[0].colSpan = 4; return tag("tr", tag("th", head), ...said); }, parts = [tag("h1", "Notebook")];
  const rows = state.notebook.map(row => row.changed === null ? line(row.name, row.cells?.map(one => tag("td", cell(one))), "Did not say") : marked(line(`${row.short}, now`, row.cells.map((one, at) => at === row.changed ? tag("td", cell(one)) : marked(tag("td", "As before"), "same"))), "changed"));
  parts.push(rows.length ? tag("p", "Where they say they were, and who they say was there.") : tag("p", "Nobody has been asked about that hour yet."), ...(rows.length ? [grid(state.times, rows)] : []));
  if (state.back) { const then = state.again.map(row => line(row.name, row.cells?.map(one => tag("td", cell(one))), row.why)); parts.push(tag("h2", `When it came back: ${state.back.date}`), then.length ? grid(state.back.times, then) : tag("p", "Nobody has been asked about that hour yet.")); }
  if (state.told.length) parts.push(tag("h2", "What else they told"), tag("ul", ...state.told.map(one => tag("li", one.asked ? `${one.name}, asked “${one.asked}”: “${one.said.join(" ")}”` : `${one.name}: “${one.said.join(" ")}”`))));
  if (state.callers.length) parts.push(tag("h2", "Others you can ask"), ...state.callers.map(one => button(`Ask ${one.name}`, () => ask(one))));
  parts.push(tag("h2", "Good to know"), tag("ul", ...state.rules.map(one => tag("li", one)))); open("book", ...parts, tag("footer", close()));
}

function book() {
  if (state.questions) return pages();
  const rows = state.notebook.filter(row => state.people.some(one => one.id === row.id)), table = tag("table", tag("thead", tag("tr", ...["Who", ...state.times].map(one => tag("th", one))))), body = tag("tbody");
  for (const row of rows) { const said = row.cells ? row.cells.map(one => tag("td", cell(one))) : [tag("td", "Did not say")]; if (!row.cells) said[0].colSpan = 4; body.append(tag("tr", tag("th", row.name), ...said)); } table.append(body);
  const more = state.notebook.flatMap(row => row.more.map(text => tag("li", `${row.name}: “${text}”`))), parts = [tag("h1", "Notebook")];
  parts.push(rows.length ? tag("p", "Where they say they were, and who they say was there.") : tag("p", "Nobody has been asked yet."), ...(rows.length ? [table] : []));
  if (more.length) parts.push(tag("h2", "What else they told"), tag("ul", ...more));
  if (state.callers.length) parts.push(tag("h2", "Somebody else you can ask"), ...state.callers.map(one => button(`Ask ${one.name}`, () => ask(one))));
  open("book", ...parts, tag("footer", close()));
}
function name() {
  if (state.recap) return recap(); let chosen = null; const sure = button("Name them", async () => { if (!chosen) return; sure.disabled = true; try { await send("/name", { who: chosen.id }); recap(); } catch { sure.disabled = false; } }); sure.disabled = true;
  const all = state.people.map(one => { const pick = button("", () => { chosen = one; for (const other of all) other.ariaPressed = other === pick; sure.disabled = false; sure.textContent = `Name ${one.name}`; }); pick.ariaPressed = false; pick.append(face(one), one.name, tag("small", one.work)); return pick; }), faces = tag("div", ...all); faces.className = "faces";
  open("name", tag("h1", "Who took it?"), tag("p", "You name one person, once. It is only a guess and changes nothing. Then you see what happened."), faces, tag("footer", sure, close()));
}
function recap() {
  const { right, named, thief, facts, timeline } = state.recap, list = tag("dl"); for (const [what, text] of facts) list.append(tag("dt", what), tag("dd", text));
  const times = tag("dl"); for (const [when, text] of timeline) times.append(tag("dt", when), tag("dd", text));
  const last = state.case === state.of, on = last ? tag("p", "That was the last case. Thank you for playing.") : button("Next case", async () => { on.disabled = true; try { await send("/next"); shut(); intro(); } catch { on.disabled = false; } });
  open("recap", tag("h1", right ? `Right. It was ${thief}.` : `No. It was ${thief}, not ${named}.`), list, tag("h2", "Timeline"), times, tag("footer", on, close()));
}
$("open-book").onclick = book; $("open-name").onclick = name;
addEventListener("keydown", event => { if (event.ctrlKey || event.altKey || event.metaKey || !state) return; if (event.code === "Escape" && busy()) shut(); if (event.code === "KeyN" && !event.repeat) { event.preventDefault(); if ($("book").hidden) book(); else shut(); } });

/* --- The room --- */

/* The doors are painted shut. Each opening shows floor, darker upward. */
function opened(room, painted) {
  const c = sheet(room.width, room.height), q = c.getContext("2d"); q.drawImage(painted, 0, 0);
  for (const { shape, color } of room.opening) { const ys = shape.map(p => p[1]), shade = q.createLinearGradient(0, Math.min(...ys), 0, Math.max(...ys)); shade.addColorStop(0, "#0b0d14"); shade.addColorStop(0.45, "#12151f"); shade.addColorStop(1, color); q.fillStyle = shade; q.beginPath(); shape.forEach((p, i) => i ? q.lineTo(...p) : q.moveTo(...p)); q.closePath(); q.fill(); }
  return c;
}

class Diner extends Phaser.Scene {
  constructor() { super("diner"); }

  preload() { this.load.json("room", "/room"); this.load.json("case", "/case"); this.load.image("painted", "/diner.webp"); for (const one of SHEETS) this.load.image(one, `/library/art/${one}.webp`); }

  create() {
    const room = this.room = this.cache.json.get("room"), big = this.big = room.figure, picture = this.picture = opened(room, this.textures.get("painted").getSourceImage());
    this.textures.addCanvas("picture", picture); this.add.image(0, 0, "picture").setOrigin(0);
    this.things = cutouts({ thing: [...room.thing, ...room.wall] }, picture); this.figures = new Figures(SHEETS.map(one => this.textures.get(one).getSourceImage()));
    this.floor = new Floor({ ...room, block: [] }); this.me = { x: room.start[0], y: room.start[1], way: 1, walked: 0, moving: false }; this.person = new Person(this, this.me); this.staff = [];
    const { floor, me } = this, near = (x, y, wide) => this.staff.some(one => apart(one.me, { x, y }) < Math.min(wide, apart(one.me, me) - 8)), around = Object.create(floor, {
      open: { value: (x, y) => floor.open(x, y) && !this.staff.some(one => { const d = apart(one.me, { x, y }); return d < BUMP && d < apart(one.me, me); }) },
      route: { value: (from, to) => { const way = floor.route(from, to, (x, y) => near(x, y, BUMP + 6)); return way.length ? way : floor.route(from, to); } } });
    this.around = around; this.walker = new Walker(around, me, room.speed);
    const { wide, high, foot } = this.person, walk = sheet(wide * 5, high * 4, true); for (let way = 0; way < 4; way++) for (let pose = 0; pose < 5; pose++) walk.getContext("2d").drawImage(this.person.cell(way, pose), pose * wide, way * high);
    this.edge = edges(walk, wide, high, foot); this.line = this.textures.createCanvas("outline", wide + 2, high + 2); this.outline = this.add.image(0, 0, "outline").setOrigin(0).setDepth(OUTLINE);
    this.box = this.add.rectangle(0, 0, 10, 10, 0x0a1030); this.words = this.add.text(0, 0, "", { fontFamily: "Georgia, serif", color: "#f3e6c8" }).setOrigin(0.5); this.sign = this.add.container(0, 0, [this.box, this.words]).setDepth(SIGN);
    this.body = upper(big); this.held = new Set(); this.outlined = false; this.close = 0; this.wanted = 0; this.eye = [room.width / 2, room.height / 2];
    this.cameras.main.setBackgroundColor(NIGHT); this.listen(); scene = this; take(this.cache.json.get("case")); this.show(); expose(this);
    if (state.recap) recap(); else intro();
  }

  /* Everybody who worked that day, each at their place. They only stand. */
  people() {
    for (const one of this.staff) one.drawn.remove(); const { me, room } = this;
    this.staff = state.people.map(one => { const at = { x: one.x, y: one.y, way: one.way, walked: 0, moving: false }; return { ...one, me: at, drawn: new Person(this, at, one.outfit) }; });
    Object.assign(me, { x: room.start[0], y: room.start[1], way: 1, moving: false }); this.rest();
  }
  rest() { this.held.clear(); this.walker.path = []; this.me.moving = false; this.wants = null; }

  listen() {
    const { held } = this;
    this.input.keyboard.on("keydown", event => {
      if (event.ctrlKey || event.altKey || event.metaKey || busy()) return; if (document.activeElement !== canvas && document.activeElement !== document.body) return;
      if (KEYS[event.code]) { event.preventDefault(); this.wants = null; } held.add(event.code); if (event.code === "KeyE" && !event.repeat) { event.preventDefault(); const who = this.near(); if (who) ask(who); }
    });
    this.input.keyboard.on("keyup", event => held.delete(event.code)); addEventListener("blur", () => held.clear());
    let turned = 0, at = 0;
    this.input.on("wheel", (pointer, over, across, down) => {
      if (pointer.event.ctrlKey || busy()) return; const by = down * (pointer.event.deltaMode ? 33 : 1), now = performance.now(); if (now - at > 250 || Math.sign(by) !== Math.sign(turned)) turned = 0; at = now;
      turned += by; if (Math.abs(turned) >= 40) { this.wanted = turned < 0 ? 1 : 0; turned = 0; }
    });
    this.input.on("pointerdown", pointer => {
      if (!pointer.leftButtonDown() || busy() || pointer.event.target !== canvas) return; canvas.focus(); const { scale, left, top } = this.view(), x = (pointer.x - left) / scale, y = (pointer.y - top) / scale;
      this.wants = [...this.staff].sort((a, b) => b.me.y - a.me.y).find(one => Math.abs(x - one.me.x) < 30 && y > one.me.y - 172 && y < one.me.y + 5) ?? null; this.tries = 0;
      if (this.wants) this.approach(this.wants); else this.walker.go(x, y);
    });
  }
  approach({ me }) {  // the shortest way to a place beside them
    const from = [this.me.x, this.me.y], ways = [[44, 0], [-44, 0], [0, 22], [0, -22], [36, 14], [-36, 14], [36, -14], [-36, -14]].map(([a, b]) => [me.x + a, me.y + b]).filter(at => this.floor.open(...at)).map(at => this.around.route(from, at)).filter(way => way.length);
    const long = way => way.reduce(([sum, last], at) => [sum + Math.hypot(at[0] - last[0], 2 * (at[1] - last[1])), at], [0, from])[0]; this.walker.path = ways.sort((a, b) => long(a) - long(b))[0] ?? []; this.walker.stuck = 0;
  }
  near() { const { me } = this, all = this.staff.filter(one => apart(one.me, me) <= NEAR).sort((a, b) => apart(a.me, me) - apart(b.me, me)); return all[0] ?? null; }

  update(_, passed) { if (!trial.paused) { this.tick(Math.min(0.05, passed / 1000)); this.show(); } }
  tick(seconds) {
    const { me, walker } = this; let dx = 0, dy = 0; for (const code of this.held) if (KEYS[code]) { dx += KEYS[code][0]; dy += KEYS[code][1]; }
    if (busy()) { me.moving = false; walker.path = []; }
    else if (dx || dy) { walker.path = []; walker.move(Math.sign(dx), Math.sign(dy), seconds); walker.way(Math.sign(dx), Math.sign(dy)); }
    else walker.follow(seconds);
    if (this.wants && !busy()) { const who = this.wants; if (apart(who.me, me) <= 50) { const a = who.me.x - me.x, b = 2 * (who.me.y - me.y), sides = [b, -b, -a, a]; me.way = sides.indexOf(Math.max(...sides)); ask(who); } else if (!walker.path.length) { if (++this.tries > 40) this.wants = null; else this.approach(who); } }
    this.notice(); const calm = quiet.matches, { close, wanted } = this; this.close = calm ? wanted : wanted > close ? Math.min(wanted, close + seconds * 5) : Math.max(wanted, close - seconds * 5);
    const part = calm ? 1 : 1 - Math.exp(-10 * seconds); this.eye = [me.x, me.y - 80].map((to, i) => Math.abs(to - this.eye[i]) < 0.5 ? to : this.eye[i] + (to - this.eye[i]) * part);
  }
  fronts() { return this.things.filter(one => behind(one, this.me.x, this.me.y)); }
  notice() { const all = this.fronts(), x = Math.round(this.me.x), y = Math.round(this.me.y); this.outlined = this.body.filter(([a, b]) => covers(all, x + Math.round(a), y + Math.round(b))).length / this.body.length > (this.outlined ? 0.18 : 0.25); }

  view() { return fit(this.room, { width: this.scale.width, height: this.scale.height }, this.close, this.eye); }
  show(view = this.view()) {
    this.place(); const { scale, left, top } = view, camera = this.cameras.main, half = [this.scale.width / 2, this.scale.height / 2]; camera.setZoom(scale).setScroll((half[0] - left) / scale - half[0], (half[1] - top) / scale - half[1]);
    const who = busy() ? null : this.near(), text = who ? `${who.name}  [E] Ask` : "", big = Math.max(1, this.scale.height / 941); this.sign.setVisible(!!who).setScale(1 / scale); if (!who) return; this.sign.setPosition(who.me.x, Math.max(30, who.me.y - 196));
    if (this.said !== text + big) { this.said = text + big; this.words.setFontSize(Math.round(18 * big)).setText(text); this.box.setSize(this.words.width + 22 * big, 28 * big).setOrigin(0.5).setStrokeStyle(2 * big, 0xf0d264); }
  }
  place() {
    const { me, person } = this, x = Math.round(me.x), y = Math.round(me.y), { pose } = person, all = this.fronts(); person.show(); for (const one of this.staff) one.drawn.show();
    this.outline.setVisible(this.outlined); if (!this.outlined) return; const now = `${x} ${y} ${me.way} ${pose}`; if (this.lined === now) return; this.lined = now;
    const g = this.line.getContext(), [a0, b0] = person.foot, { dark, light } = this.edge(pose, me.way); g.clearRect(0, 0, this.line.width, this.line.height);
    for (const [color, line] of [[DARK, dark], [LIGHT, light]]) { g.fillStyle = color; for (const [a, b] of line) if (covers(all, x + a, y + b)) g.fillRect(a + a0 + 1, b + b0 + 1, 1, 1); }
    this.line.refresh(); this.outline.setPosition(x - a0 - 1, y - b0 - 1);
  }
}

/* For the tests. It knows no more than the page does. */
const trial = window.trial = { paused: false, ready: false };
function expose(game) {
  const { floor, me, things, walker } = game; Object.defineProperties(trial, { staff: { get: () => game.staff }, state: { get: () => state }, outlined: { get: () => game.outlined }, path: { get: () => walker.path } });
  Object.assign(trial, { game: game.game, floor, around: game.around, me, things, place: (x, y) => { me.x = x; me.y = y; walker.path = []; }, go: (x, y) => walker.go(x, y), tick: seconds => game.tick(seconds), move: (dx, dy, seconds) => walker.move(dx, dy, seconds),
    behind: (name, x, y) => behind(things.find(one => one.name === name), x, y), toScreen: (x, y) => { const { scale, left, top } = game.view(); return [(left + x * scale) / devicePixelRatio, (top + y * scale) / devicePixelRatio]; }, ready: true });
}

if (!document.createElement("canvas").getContext("webgl")) $("sorry").hidden = false;
else {
  const [width, height] = size(), game = new Phaser.Game({ type: Phaser.WEBGL, canvas, scene: Diner, backgroundColor: NIGHT, banner: false, audio: { noAudio: true }, smoothPixelArt: true, roundPixels: false, scale: { mode: Phaser.Scale.NONE, width, height, zoom: 1 / devicePixelRatio } });
  addEventListener("resize", () => { game.scale.resize(...size()); game.scale.setZoom(1 / devicePixelRatio); }); canvas.focus();
}
