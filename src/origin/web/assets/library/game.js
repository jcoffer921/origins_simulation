/* The Millbrook Library as a Phaser game: one scene with the picture, the player and whoever is visiting. Phaser loads, draws,
   follows and listens. Where people may walk is in floor.js, how the picture is prepared in picture.js, who visits in
   visits.js and how everybody looks in figures.js. The page says where its world is and gives the token for asking. */
import { Floor, Walker, apart as reach } from "./floor.js";
import { DARK, LIGHT, NIGHT, behind, covered, covers, cutouts, edges, fit, sheet, upper } from "./picture.js";
import { Figures, HIGH, SHEETS, UP, WIDE, dated } from "./figures.js";
import { Visits, apart, crowded } from "./visits.js";
const KEYS = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const NEAR = 46, BUMP = 26, OUTLINE = 2000, SIGN = 3000;  // people are drawn by how far down the room they stand, and these two over them
const canvas = document.getElementById("room"), photos = document.getElementById("photos"), panel = document.getElementById("talk"), quiet = matchMedia("(prefers-reduced-motion: reduce)");
const { at: WORLD, token: TOKEN } = document.body.dataset;
const size = () => [Math.round(innerWidth * devicePixelRatio), Math.round(innerHeight * devicePixelRatio)];
const busy = () => !photos.hidden || !panel.hidden;
let made = 0;

/* Somebody on the screen, cut where something stands in front of them */
class Person {
  constructor(scene, me, put) {
    const { big } = scene; Object.assign(this, { scene, me, put, cells: new Map(), key: `person ${made++}`, wide: WIDE * big, high: HIGH * big, foot: [40 * big, (116 + UP) * big] });
    this.texture = scene.textures.createCanvas(this.key, this.wide, this.high); this.image = scene.add.image(0, 0, this.key).setOrigin(this.foot[0] / this.wide, this.foot[1] / this.high);
  }
  get pose() { return this.me.moving ? 1 + Math.floor(this.me.walked / this.scene.room.stride) % 4 : 0; }
  cell(way, pose) { const key = pose + 5 * way; if (!this.cells.has(key)) this.cells.set(key, this.scene.figures.cell(this.put, way, pose, this.scene.big)); return this.cells.get(key); }
  show(seen = 1, front = true) {
    const { me, pose, foot, scene: { big, things } } = this, x = Math.round(me.x), y = Math.round(me.y), now = `${x} ${y} ${me.way} ${pose} ${front}`;
    this.image.setPosition(x, y).setDepth(1 + me.y).setAlpha(seen).setVisible(seen > 0); if (this.now === now) return; this.now = now;
    const q = this.texture.getContext(); q.clearRect(0, 0, this.wide, this.high); q.fillStyle = "#00000055"; q.beginPath(); q.ellipse(foot[0], foot[1] - 4, 20 * big, 6 * big, 0, 0, 7); q.fill(); q.drawImage(this.cell(me.way, pose), 0, 0);
    if (front) { q.globalCompositeOperation = "destination-out"; for (const one of things) if (behind(one, me.x, me.y)) q.drawImage(one.c, one.x - x + foot[0], one.y - y + foot[1]); q.globalCompositeOperation = "source-over"; }
    this.texture.refresh();
  }
  remove() { this.image.destroy(); this.scene.textures.remove(this.key); }
}

class Library extends Phaser.Scene {
  constructor() { super("library"); }

  preload() { this.load.json("room", `${WORLD}room`); this.load.json("world", `${WORLD}world`); this.load.image("painted", "/library/art/library.png"); for (const name of SHEETS) this.load.image(name, `/library/art/${name}.webp`); }

  create() {
    const room = this.room = this.cache.json.get("room"), world = this.cache.json.get("world"), big = this.big = room.figure, painted = this.textures.get("painted").getSourceImage(), picture = this.picture = covered(room, painted);
    if (world.date) dated(picture, world.date);
    this.textures.addCanvas("picture", picture); this.add.image(0, 0, "picture").setOrigin(0);
    this.things = cutouts(room, picture); this.table = this.things.find(one => one.photos); this.figures = new Figures(SHEETS.map(name => this.textures.get(name).getSourceImage()));

    this.floor = new Floor(room); this.me = { x: room.start[0], y: room.start[1], way: 1, walked: 0, moving: false }; this.person = new Person(this, this.me);
    this.visits = new Visits(room, this.floor, world.people, this.me, () => quiet.matches); this.shown = new Map();
    // The player cannot walk through people, and a click leads around them. She can always step away from somebody.
    const { floor, me } = this, all = () => this.visits.all, around = Object.create(floor, {
      open: { value: (x, y) => floor.open(x, y) && !all().some(v => { const d = apart(v.me, { x, y }); return d < BUMP && d < apart(v.me, me); }) },
      route: { value: (from, to) => { const way = all().length ? floor.route(from, to, crowded(me, all().filter(v => !v.me.moving).map(v => v.me), BUMP + 6)) : []; return way.length ? way : floor.route(from, to); } } });
    this.walker = new Walker(around, me, room.speed);

    const { wide, high, foot } = this.person, walk = sheet(wide * 5, high * 4, true); for (let way = 0; way < 4; way++) for (let pose = 0; pose < 5; pose++) walk.getContext("2d").drawImage(this.person.cell(way, pose), pose * wide, way * high);
    this.edge = edges(walk, wide, high, foot); this.line = this.textures.createCanvas("outline", wide + 2, high + 2); this.outline = this.add.image(0, 0, "outline").setOrigin(0).setDepth(OUTLINE);
    this.box = this.add.rectangle(0, 0, 10, 10, 0x0a1030); this.words = this.add.text(0, 0, "", { fontFamily: "Georgia, serif", color: "#f3e6c8" }).setOrigin(0.5); this.sign = this.add.container(0, 0, [this.box, this.words]).setDepth(SIGN);
    this.body = upper(big); this.held = new Set(); this.outlined = false; this.close = 0; this.wanted = 0; this.eye = [room.width / 2, room.height / 2];
    this.cameras.main.setBackgroundColor(NIGHT); this.listen(); this.show(); expose(this, painted);
  }

  /* --- Keys and mouse --- */

  listen() {
    const { held } = this;
    this.input.keyboard.on("keydown", event => {
      if (event.ctrlKey || event.altKey || event.metaKey) return;
      if (event.code === "Escape") { photos.hidden = true; this.hush(); }
      if (busy()) return; if (KEYS[event.code]) event.preventDefault(); held.add(event.code); if (KEYS[event.code]) this.wants = null;
      if (event.code === "KeyE" && !event.repeat) { event.preventDefault(); const who = this.visits.near(); if (who) this.talk(who); else if (this.near()) { photos.hidden = false; held.clear(); } }
    });
    this.input.keyboard.on("keyup", event => held.delete(event.code)); addEventListener("blur", () => held.clear());
    let turned = 0, at = 0;
    this.input.on("wheel", (pointer, over, across, down) => {
      if (pointer.event.ctrlKey || busy()) return; const by = down * (pointer.event.deltaMode ? 33 : 1), now = performance.now(); if (now - at > 250 || Math.sign(by) !== Math.sign(turned)) turned = 0; at = now;
      turned += by; if (Math.abs(turned) >= 40) { this.wanted = turned < 0 ? 1 : 0; turned = 0; }
    });
    this.input.on("pointerdown", pointer => {
      if (!pointer.leftButtonDown() || busy() || pointer.event.target !== canvas) return; canvas.focus(); const { scale, left, top } = this.view(), x = (pointer.x - left) / scale, y = (pointer.y - top) / scale;
      this.wants = [...this.visits.all].sort((a, b) => b.me.y - a.me.y).find(v => Math.abs(x - v.me.x) < 30 && y > v.me.y - 172 && y < v.me.y + 5) ?? null;
      if (this.wants) this.approach(this.wants); else this.walker.go(x, y);
    });
  }

  /* --- Talking --- */

  approach({ me }) {  // the shortest way to a place beside them
    const ways = [[44, 0], [-44, 0], [0, 22], [0, -22], [36, 14], [-36, 14]].map(([a, b]) => [me.x + a, me.y + b]).filter(at => this.floor.open(...at)).map(at => this.floor.route([this.me.x, this.me.y], at, crowded(this.me, [me], BUMP + 6))).filter(way => way.length);
    const long = way => way.reduce(([sum, last], at) => [sum + Math.hypot(at[0] - last[0], 2 * (at[1] - last[1])), at], [0, [this.me.x, this.me.y]])[0];
    this.walker.path = ways.sort((a, b) => long(a) - long(b))[0] ?? []; this.walker.stuck = 0;
  }
  async talk(who) {
    this.wants = null; this.held.clear(); this.walker.path = []; this.me.moving = false; this.with = who; this.visits.talk(who); panel.replaceChildren(who.name); panel.hidden = false; panel.focus();
    try { const reply = await fetch(`${WORLD}person/${who.id}`); if (!reply.ok) throw 0; this.tell(await reply.json()); } catch { if (this.with === who) this.tell({ ...who, broken: "This could not be read. Close it and try again." }); }
  }
  hush() { if (panel.hidden) return; panel.hidden = true; if (this.with) this.visits.done(this.with); this.with = null; canvas.focus(); }
  tell(data) {  // text only, so nothing in a name or a line can become part of the page
    if (this.with?.id !== data.id) return; const tag = (name, text = "", ...inside) => { const one = document.createElement(name); one.append(text, ...inside); return one; };
    const shut = tag("button", "Close (Esc)"); shut.onclick = () => this.hush(); if (data.broken) { panel.replaceChildren(tag("h1", data.name), tag("p", data.broken), shut); return; }
    const face = new Image(); face.alt = ""; face.src = `data:image/png;base64,${data.portrait}`; const parts = [tag("header", face, tag("div", tag("h1", data.name), tag("p", `${data.age} years old`), tag("p", data.does)))];
    // The newest item of their page always comes first. If it can be asked about, its questions follow it.
    parts.push(tag("article", ...(data.newest.date ? [tag("time", data.newest.date)] : []), tag("p", data.newest.text)));
    for (const moment of [...data.moments].sort((a, b) => b.newest - a.newest)) {
      const part = moment.newest ? parts.at(-1) : tag("article", tag("time", moment.date), tag("p", moment.text)); for (const { question, said } of moment.answers) part.append(tag("p", tag("b", question)), tag("p", `${data.name} said: “${said}”`));
      if (data.left) for (const { id, text } of moment.questions) { const button = tag("button", text); button.dataset.question = id; button.onclick = () => this.question(data, moment, id); part.append(button); }
      if (!moment.newest) parts.push(part);
    }
    if (data.nothing) parts.push(tag("p", data.nothing)); else parts.push(tag("p", tag("small", `${data.left || "No"} question${data.left === 1 ? "" : "s"} left in ${data.year}`)));
    if (data.problem) parts.push(tag("p", data.problem)); parts.push(tag("footer", shut)); panel.replaceChildren(...parts); panel.focus();
  }
  async question(data, moment, question) {
    for (const one of panel.querySelectorAll("button[data-question]")) one.disabled = true; let next;
    try {
      const reply = await fetch(`${WORLD}ask`, { method: "POST", body: new URLSearchParams({ token: TOKEN, who: data.id, person: moment.person, moment: moment.key, question, year: data.year }) });
      if (reply.status !== 409 && !reply.ok) throw 0; next = reply.ok ? await reply.json() : { ...data, problem: await reply.text() };  // 409 says why in words
    } catch { next = { ...data, problem: "The question could not be asked. Try again." }; }
    this.tell(next);
  }

  /* --- One moment --- */

  update(_, passed) { if (!trial.paused) { this.tick(Math.min(0.05, passed / 1000)); this.show(); } }

  tick(seconds) {
    const { me, walker } = this; let dx = 0, dy = 0; for (const code of this.held) if (KEYS[code]) { dx += KEYS[code][0]; dy += KEYS[code][1]; }
    if (busy()) { me.moving = false; walker.path = []; }
    else if (dx || dy) { walker.path = []; walker.move(Math.sign(dx), Math.sign(dy), seconds); walker.way(Math.sign(dx), Math.sign(dy)); }
    else walker.follow(seconds);
    this.visits.tick(seconds);
    if (this.wants && !busy()) { const who = this.wants; if (!this.visits.all.includes(who)) this.wants = null; else if (apart(who.me, me) <= 50 && this.visits.near() === who) this.talk(who); else if (!walker.path.length) { if ((this.again = (this.again ?? 0) + 1) > 40) { this.wants = null; this.again = 0; } else this.approach(who); } }
    else this.again = 0;
    this.notice(); const calm = quiet.matches, { close, wanted } = this;
    this.close = calm ? wanted : wanted > close ? Math.min(wanted, close + seconds * 5) : Math.max(wanted, close - seconds * 5);
    const part = calm ? 1 : 1 - Math.exp(-10 * seconds); this.eye = [me.x, me.y - 80].map((to, i) => Math.abs(to - this.eye[i]) < 0.5 ? to : this.eye[i] + (to - this.eye[i]) * part);
  }

  near() { return reach(this.table.base, this.me.x, this.me.y) <= NEAR; }
  fronts() { return this.things.filter(one => behind(one, this.me.x, this.me.y)); }
  notice() {  // the outline comes when enough of her is hidden, and goes a little later, so that it does not flicker
    const all = this.fronts(), x = Math.round(this.me.x), y = Math.round(this.me.y);
    this.outlined = this.body.filter(([a, b]) => covers(all, x + Math.round(a), y + Math.round(b))).length / this.body.length > (this.outlined ? 0.18 : 0.25);
  }

  /* --- What is on the screen --- */

  view() { return fit(this.room, { width: this.scale.width, height: this.scale.height }, this.close, this.eye); }

  show(view = this.view()) {
    this.place(); this.look(view); const who = busy() ? null : this.visits.near(), text = who ? `${who.name}  [E] Talk` : !busy() && this.near() ? "[E] Browse photos" : "", big = Math.max(1, this.scale.height / 941);
    this.sign.setVisible(!!text).setScale(1 / view.scale).setPosition(...(who ? [who.me.x, Math.max(30, who.me.y - 196)] : [845, 506])); if (!text) return;
    if (this.said !== text + big) { this.said = text + big; this.words.setFontSize(Math.round(18 * big)).setText(text); this.box.setSize(this.words.width + 22 * big, 28 * big).setOrigin(0.5).setStrokeStyle(2 * big, 0xf0d264); }
  }

  look({ scale, left, top }) {
    const camera = this.cameras.main, half = [this.scale.width / 2, this.scale.height / 2];
    camera.setZoom(scale).setScroll((half[0] - left) / scale - half[0], (half[1] - top) / scale - half[1]);
  }

  place(her = true, front = true) {
    const { me, person, visits, shown } = this, x = Math.round(me.x), y = Math.round(me.y), { pose } = person, all = this.fronts(); person.show(her ? 1 : 0, front);
    for (const v of visits.all) { if (!shown.has(v)) shown.set(v, new Person(this, v.me, v.outfit)); shown.get(v).show(v.seen, front); }
    for (const [v, one] of shown) if (!visits.all.includes(v)) { one.remove(); shown.delete(v); }
    const lined = her && front && this.outlined; this.outline.setVisible(lined); if (!lined) return;
    const now = `${x} ${y} ${me.way} ${pose}`; if (this.lined === now) return; this.lined = now;
    const g = this.line.getContext(), [a0, b0] = person.foot, { dark, light } = this.edge(pose, me.way); g.clearRect(0, 0, this.line.width, this.line.height);
    for (const [color, line] of [[DARK, dark], [LIGHT, light]]) { g.fillStyle = color; for (const [a, b] of line) if (covers(all, x + a, y + b)) g.fillRect(a + a0 + 1, b + b0 + 1, 1, 1); }
    this.line.refresh(); this.outline.setPosition(x - a0 - 1, y - b0 - 1);
  }
}

/* For the tests, with the same names as in the first trial. `compose` puts the room at its own size on `scene`. */
const trial = window.trial = { paused: false, ready: false };
function expose(game, painted) {
  const { room, floor, me, walker, things, picture, visits } = game, scene = sheet(room.width, room.height, true), s = scene.getContext("2d", { willReadFrequently: true });
  const render = () => { const r = game.game.renderer; r.preRender(); game.game.scene.render(r); r.postRender(); };
  Object.defineProperties(trial, { path: { get: () => walker.path }, outlined: { get: () => game.outlined }, visitors: { get: () => visits.all } });
  Object.assign(trial, {
    game: game.game, room, floor, me, things, scene, picture, painted, date: game.cache.json.get("world").date, view: () => game.view(), tick: seconds => game.tick(seconds),
    compose(her = true, front = true) { game.place(her, front); game.look({ scale: 1, left: 0, top: 0 }); game.sign.setVisible(false); render(); s.clearRect(0, 0, room.width, room.height); s.drawImage(canvas, 0, 0); },
    draw() { game.show(); render(); },
    move: (dx, dy, seconds) => walker.move(dx, dy, seconds), walk: seconds => walker.follow(seconds), go: (x, y) => walker.go(x, y), place: (x, y) => { me.x = x; me.y = y; me.moving = false; walker.path = []; },
    settle: () => game.notice(), behind: (name, x, y) => behind(things.find(one => one.name === name), x, y),
    places: step => { const all = []; for (let y = 230; y < 941; y += step / 2) for (let x = 100; x < 1600; x += step) if (floor.open(x, y)) all.push([x, y]); return all; },
    toScreen: (x, y) => { const { scale, left, top } = game.view(); return [(left + x * scale) / devicePixelRatio, (top + y * scale) / devicePixelRatio]; },
    visit: seconds => visits.tick(seconds), only: all => { visits.all.splice(0, visits.all.length, ...all); visits.pause = 1e9; },
    bring: (id, x, y) => { const v = visits.one(visits.people.find(one => one.id === id), x, y); v.time = 1e9; v.stops = 2; return v; },
    fill: () => { trial.only([]); for (const spot of room.spot) visits.stand(visits.one(visits.next(), spot.x, spot.y), spot); return visits.all; }, ready: true,
  });
}

if (!document.createElement("canvas").getContext("webgl")) document.getElementById("sorry").hidden = false;
else {
  const [width, height] = size();
  const game = new Phaser.Game({ type: Phaser.WEBGL, canvas, scene: Library, backgroundColor: NIGHT, banner: false, audio: { noAudio: true }, smoothPixelArt: true, roundPixels: false,
    scale: { mode: Phaser.Scale.NONE, width, height, zoom: 1 / devicePixelRatio } });
  addEventListener("resize", () => { game.scale.resize(...size()); game.scale.setZoom(1 / devicePixelRatio); });  // in this order, or the page keeps the old size
  canvas.focus();
}
