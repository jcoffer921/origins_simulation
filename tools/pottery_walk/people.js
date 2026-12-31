"use strict";
/* Where people go, and why. No drawing here, so that ten minutes can be tried in a second.

   Everybody has a place of work and three errands. An errand starts about every 30 seconds, and never
   more than two people walk at once. Only somebody who stands is in the way of the player; whoever
   walks goes around the player if there is room, and can be walked through if there is not. */
const CELL = 16, FOOT = { w: 30, h: 12 }, HOLD = 10;  // seconds somebody waits for the player

class Crowd {
  constructor(room) {
    this.room = room; this.time = 0;
    this.wide = Math.floor(room.width / CELL); this.high = Math.floor(room.height / CELL);
    this.floor = new Uint8Array(this.wide * this.high);
    this.floor.forEach((_, n) => { this.floor[n] = this.open(...this.centre(n)) ? 1 : 0; });
    this.people = Object.entries(room.people).map(([id, one], i, all) => ({ id, name: one.name, line: one.line, home: { at: one.at, way: one.way }, list: one.errand,
      x: one.at[0], y: one.at[1], way: one.way, moving: false, walked: 0, path: [], errands: 0, doing: "", carries: "", held: 0,
      mode: "work", due: 2 + i * room.every / all.length, errand: null }));
  }

  /* --- The floor --- */
  open(x, y) {
    const left = x - FOOT.w / 2, right = x + FOOT.w / 2, top = y - FOOT.h, { solid, walk } = this.room;
    if (solid.some(([a, b, w, h]) => a < right && left < a + w && b < y && top < b + h)) return false;
    return [[left, top], [right - 1, top], [left, y - 1], [right - 1, y - 1]].every(([p, q]) => walk.some(([a, b, w, h]) => p >= a && p < a + w && q >= b && q < b + h));
  }
  doorway(x, y) { return this.room.doors.some(([a, b, w, h]) => x > a - FOOT.w / 2 && x < a + w + FOOT.w / 2 && y > b - 4 && y < b + h + 14); }
  /* May the player stand there? Somebody they already overlap does not hold them. */
  free(x, y, from) {
    return this.open(x, y) && !this.people.some(p => !p.moving && meet(p, { x, y }) && !meet(p, from));
  }
  centre(n) { return [n % this.wide * CELL + 8, Math.floor(n / this.wide) * CELL + 14]; }
  nearest(x, y, fits = () => true) {
    let best = -1, least = 1e9;
    for (let n = 0; n < this.floor.length; n++) if (this.floor[n]) { const [a, b] = this.centre(n), far = (a - x) ** 2 + (b - y) ** 2; if (far < least && fits(a, b)) { least = far; best = n; } }
    return best;
  }

  /* The shortest way, as points. Going through somebody in `avoid` costs a long way around, but it is
     never forbidden, so there is always a way. For the player, who cannot go through anybody, `solid`
     closes those places, unless that leaves no way at all. */
  route(from, to, avoid, solid = false) {
    const { wide } = this, floor = this.floor.slice();
    if (solid) floor.forEach((open, n) => { const [x, y] = this.centre(n); if (open && avoid.some(one => meet(one, { x, y }) && !meet(one, from))) floor[n] = 0; });
    const inside = (x, y) => this.nearest(x, y, (a, b) => floor[(b - 14) / CELL * wide + (a - 8) / CELL]);
    const start = inside(from.x, from.y), end = inside(...to), cost = new Int32Array(floor.length).fill(1e9), rows = [[end]];
    const extra = new Uint8Array(floor.length);
    for (const one of avoid) for (let n = 0; n < floor.length; n++) if (floor[n]) { const [x, y] = this.centre(n); if (Math.abs(x - one.x) < 40 && Math.abs(y - one.y) < 22) extra[n] = 25; }
    cost[end] = 0;
    for (let c = 0; c < rows.length; c++) for (const n of rows[c] || []) if (cost[n] === c) {
      for (const next of [n - 1, n + 1, n - wide, n + wide]) if (floor[next]) { const now = c + 1 + extra[n]; if (now < cost[next]) { cost[next] = now; (rows[now] ||= []).push(next); } }
    }
    if (cost[start] === 1e9) return this.route(from, to, avoid);
    const path = []; let at = start, way = 0;
    while (at !== end) {  // straight on for as long as it is no longer
      const least = Math.min(...[-1, 1, -wide, wide].filter(d => floor[at + d]).map(d => cost[at + d] + extra[at + d]));
      if (!(way && floor[at + way] && cost[at + way] + extra[at + way] === least)) way = [-1, 1, -wide, wide].find(d => floor[at + d] && cost[at + d] + extra[at + d] === least);
      at += way; path.push(this.centre(at));
    }
    path.push(to);
    return path;
  }

  /* --- Going about their work --- */
  step(seconds, player, calm) {
    this.time += seconds; this.player = player;
    for (const p of this.people) {
      if (p.held && this.time > p.held) this.release(p);
      if (p.moving) this.walk(p, seconds * this.room.walking);
    }
    const wants = this.people.filter(p => !p.moving && !p.held).map(p => [p, this.wish(p, calm)]).filter(([, wish]) => wish);
    // Who is out comes first, then whoever has done the least
    wants.sort(([a, x], [b, y]) => x.rank - y.rank || a.errands - b.errands || a.due - b.due);
    for (const [p, wish] of wants) if (this.people.filter(one => one.moving).length < this.room.at_once) { wish.go(); this.set(p, wish.to); }
  }

  /* What somebody who stands would do next. */
  wish(p, calm) {
    const back = { rank: 0, to: p.home, go: () => { if (p.mode === "do") p.carries = p.errand.back || ""; p.mode = "back"; p.doing = ""; } };
    if (p.mode === "go") return calm ? back : { rank: 0, to: p.errand, go() {} };
    if (p.mode === "back") return { rank: 0, to: p.home, go() {} };
    if (p.mode === "do") return this.time >= p.until ? back : null;
    if (!calm && this.time >= p.due) return { rank: 1, to: p.list[p.errands % p.list.length], go: () => {
      p.errand = p.list[p.errands % p.list.length]; p.errands++; p.due = Math.max(p.due + this.room.every, this.time + this.room.every / 2); p.carries = p.errand.out || ""; p.mode = "go"; } };
    const [x, y] = p.home.at;  // somebody stood in their place, and has gone
    return (p.x !== x || p.y !== y) && this.vacant(p, x, y) ? { rank: 2, to: p.home, go: () => { p.mode = "back"; } } : null;
  }

  vacant(p, x, y) { return !meet(this.player, { x, y }) && !this.people.some(one => one !== p && !one.moving && meet(one, { x, y })); }
  others(p) { return [this.player, ...this.people.filter(one => one !== p)]; }

  /* On the way to that place, or as near to it as there is room. */
  set(p, to) {
    p.to = to; p.aim = to.at;
    if (!this.vacant(p, ...to.at)) p.aim = this.centre(this.nearest(...to.at, (x, y) => this.vacant(p, x, y) && !this.doorway(x, y)));
    p.path = this.route(p, p.aim, this.others(p)); p.moving = true; p.seen = this.ahead(p);
  }

  /* Who stands in the next few steps, or on the place itself. */
  ahead(p) {
    const near = p.path.slice(0, 8);
    return [this.player, ...this.people.filter(one => one !== p && !one.moving)].filter(one => near.some(([x, y]) => meet(one, { x, y })) || meet(one, { x: p.aim[0], y: p.aim[1] }))
      .map(one => `${one.id || ""}${Math.round(one.x / CELL)},${Math.round(one.y / CELL)}`).join();
  }

  walk(p, most) {
    const seen = this.ahead(p);
    if (seen && seen !== p.seen) this.set(p, p.to);
    if (p.held && !this.doorway(p.x, p.y) && this.vacant(p, p.x, p.y)) { p.moving = false; return; }
    while (most > 0 && p.path.length) {
      const [x, y] = p.path[0], dx = x - p.x, dy = y - p.y;
      if (!dx && !dy) { p.path.shift(); continue; }
      const far = Math.min(most, Math.abs(dx || dy));
      if (dx) { p.x += Math.sign(dx) * far; p.way = dx < 0 ? "left" : "right"; } else { p.y += Math.sign(dy) * far; p.way = dy < 0 ? "back" : "front"; }
      if (Math.abs(p.x - x) < 0.001) p.x = x; if (Math.abs(p.y - y) < 0.001) p.y = y;
      p.walked += far; most -= far;
    }
    if (p.path.length) return;
    if (!this.vacant(p, p.x, p.y)) return this.set(p, p.to);  // somebody was quicker
    p.moving = false; p.way = p.to.way;
    if (p.mode === "go") { p.mode = "do"; p.doing = p.errand.what; p.until = this.time + this.room.stay; p.carries = ""; }
    else { p.mode = "work"; p.carries = ""; }
  }

  /* Somebody was spoken to: they stop, but not in a doorway, and wait. */
  hold(p, long = HOLD) { p.held = this.time + long; }
  release(p) {
    p.held = 0;
    if (p.mode === "work") p.way = p.home.way;
    if (p.mode === "do") p.way = p.errand.way;
  }
  turn(p, to) { const dx = to.x - p.x, dy = to.y - p.y; p.way = Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? "left" : "right") : dy < 0 ? "back" : "front"; }
}

const meet = (a, b) => Math.abs(a.x - b.x) < 34 && Math.abs(a.y - b.y) < 14;
