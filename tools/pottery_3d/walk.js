/* Where feet may be, and where people go and why. No drawing here, so that ten minutes can be tried in a second.

   Everybody has a place of work and three errands. An errand starts about every 30 seconds, and never more
   than two people walk at once. Only somebody who stands is in the way of Maya; whoever walks goes around
   her, and passes through her only if there is no other way. */
const CELL = 0.15, FINE = 0.04, WAYS = { front: 0, right: Math.PI / 2, back: Math.PI, left: -Math.PI / 2 };
const apart = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

export class Floor {
  constructor(room) {
    this.room = room; this.body = room.body;
    this.solid = room.thing.filter(one => !one.from);  // what hangs or lies on something else is in nobody's way
    this.left = Math.min(...room.areas.map(a => a[0])); this.back = Math.min(...room.areas.map(a => a[1]));
    this.wide = Math.ceil((Math.max(...room.areas.map(a => a[2])) - this.left) / CELL); this.deep = Math.ceil((Math.max(...room.areas.map(a => a[3])) - this.back) / CELL);
    this.cells = new Uint8Array(this.wide * this.deep);
    this.cells.forEach((_, n) => { const { x, z } = this.centre(n); this.cells[n] = this.open(x, z) ? 1 : 0; });
    // The same in small squares, each open only if all of it is: for straight lines, which ask very often
    this.row = Math.ceil(this.wide * CELL / FINE); const rows = Math.ceil(this.deep * CELL / FINE); this.fine = new Uint8Array(this.row * rows);
    for (let j = 0; j < rows; j++) for (let i = 0; i < this.row; i++) this.fine[j * this.row + i] = this.open(this.left + (i + 0.5) * FINE, this.back + (j + 0.5) * FINE, this.body + 0.71 * FINE) ? 1 : 0;
  }
  centre(n) { return { x: this.left + (n % this.wide + 0.5) * CELL, z: this.back + (Math.floor(n / this.wide) + 0.5) * CELL }; }

  open(x, z, body = this.body) {
    if (!this.room.areas.some(([a, b, c, d]) => x >= a && x <= c && z >= b && z <= d)) return false;
    return this.solid.every(({ box, round }) => (round ? Math.hypot(x - round[0], z - round[1]) - round[2]
      : Math.hypot(Math.max(box[0] - x, 0, x - box[2]), Math.max(box[1] - z, 0, z - box[3]))) >= body);
  }
  doorway(x, z) { return this.room.doors.some(([a, b, c, d]) => x > a - 0.6 && x < c + 0.6 && z > b - 0.1 && z < d + 0.1); }

  nearest(x, z, fits = () => true) {
    let best = -1, least = Infinity;
    for (let n = 0; n < this.cells.length; n++) if (this.cells[n]) { const at = this.centre(n), far = (at.x - x) ** 2 + (at.z - z) ** 2; if (far < least && fits(at)) { least = far; best = n; } }
    return best;
  }

  /* The cells that are free when nobody may come closer to `others` than two bodies. Whoever is already that close to
     somebody is not held by them. */
  without(others, from) {
    const free = this.cells.slice(), far = 2 * this.body;
    for (const one of others) if (apart(one, from) >= far) {
      const reach = Math.ceil(far / CELL) + 1, cx = Math.floor((one.x - this.left) / CELL), cz = Math.floor((one.z - this.back) / CELL);
      for (let j = Math.max(0, cz - reach); j <= Math.min(this.deep - 1, cz + reach); j++) for (let i = Math.max(0, cx - reach); i <= Math.min(this.wide - 1, cx + reach); i++)
        if (apart(this.centre(j * this.wide + i), one) < far) free[j * this.wide + i] = 0;
    }
    return free;
  }
  clear(a, b, others) {  // may somebody walk there in a straight line?
    const steps = Math.ceil(apart(a, b) / 0.04);
    for (let i = 0; i <= steps; i++) { const x = a.x + (b.x - a.x) * i / steps, z = a.z + (b.z - a.z) * i / steps; if (!this.fine[Math.floor((z - this.back) / FINE) * this.row + Math.floor((x - this.left) / FINE)] || others.some(one => apart(one, { x, z }) < 2 * this.body)) return false; }
    return true;
  }
  near(free, at) {
    let best = -1, least = 1.5;
    for (let n = 0; n < free.length; n++) if (free[n]) { const far = apart(this.centre(n), at); if (far < least) { least = far; best = n; } }
    return best;
  }

  /* The way as points with straight lines between them, or null. */
  route(from, to, others) {
    const { wide } = this, free = this.without(others, from), start = this.near(free, from), end = this.near(free, to);
    if (start < 0 || end < 0) return null;
    const cost = new Float32Array(free.length).fill(Infinity), come = new Int32Array(free.length).fill(-1), rows = [[start]], goal = this.centre(end);
    const guess = n => { const at = this.centre(n), dx = Math.abs(at.x - goal.x) / CELL, dz = Math.abs(at.z - goal.z) / CELL; return Math.max(dx, dz) + 0.414 * Math.min(dx, dz); };
    const first = guess(start); cost[start] = 0;
    search: for (let r = 0; r < rows.length; r++) for (let k = 0; rows[r] && k < rows[r].length; k++) {
      const n = rows[r][k]; if (n === end) break search;
      if (cost[n] + guess(n) - first > r + 1.01) continue;
      for (const [d, long] of [[-1, 1], [1, 1], [-wide, 1], [wide, 1], [-wide - 1, 1.414], [-wide + 1, 1.414], [wide - 1, 1.414], [wide + 1, 1.414]]) {
        const next = n + d; if (!free[next] || Math.abs(next % wide - n % wide) > 1) continue;
        if (long > 1 && !(free[n + (d % wide === 0 ? 0 : Math.sign(d) * wide)] && free[next - Math.sign(d) * wide])) continue;  // not across a corner
        const now = cost[n] + long; if (now < cost[next] - 0.001) { cost[next] = now; come[next] = n; (rows[Math.max(r, Math.floor(now + guess(next) - first))] ||= []).push(next); }
      }
    }
    if (cost[end] === Infinity) return null;
    const cells = []; for (let n = end; n !== start; n = come[n]) cells.unshift(this.centre(n));
    cells.unshift(this.centre(start));
    if (this.open(to.x, to.z) && apart(to, goal) < 2 * CELL) cells.push({ x: to.x, z: to.z });
    // Straight on for as far as nothing is in the way
    const held = others.filter(one => apart(one, from) >= 2 * this.body), path = []; let at = { x: from.x, z: from.z }, i = 0;
    while (i < cells.length) { let j = cells.length - 1; while (j > i && !this.clear(at, cells[j], held)) j--; at = cells[j]; path.push(at); i = j + 1; }
    return path;
  }
  /* Can somebody get from there to all these places, around the others? */
  reaches(from, places, others) {
    const free = this.without(others, from), start = this.near(free, from); if (start < 0) return false;
    const found = [start]; free[start] = 2;
    for (const n of found) for (const next of [n - 1, n + 1, n - this.wide, n + this.wide]) if (free[next] === 1 && Math.abs(next % this.wide - n % this.wide) < 2) { free[next] = 2; found.push(next); }
    return places.every(([x, z]) => { const end = this.near(free, { x, z }); return end >= 0 && free[end] === 2; });
  }
}

const floors = new WeakMap();  // the floor of a room is the same for everybody

export class Crowd {
  constructor(room) {
    this.room = room; this.time = 0;
    if (!floors.has(room)) floors.set(room, new Floor(room));
    this.floor = floors.get(room);
    this.people = Object.entries(room.people).map(([id, one], i, all) => ({ id, rank: i, home: { at: one.at, way: one.way, work: one.work }, list: one.errand,
      x: one.at[0], z: one.at[1], yaw: WAYS[one.way], moving: false, walked: 0, path: [], errands: 0, doing: "", carries: "",
      mode: "work", due: 2 + i * room.every / all.length, errand: null, aim: null }));
  }
  standing() { return this.people.filter(p => !p.moving); }

  step(seconds, maya, calm) {
    this.time += seconds; this.maya = maya;
    for (const p of this.people) if (p.moving) this.walk(p, seconds * this.room.walking);
    const wants = this.standing().map(p => [p, this.wish(p, calm)]).filter(([, wish]) => wish);
    // Who is out comes first, then whoever has done the least
    wants.sort(([a, x], [b, y]) => x.rank - y.rank || a.errands - b.errands || a.due - b.due);
    for (const [p, wish] of wants) if (this.people.filter(one => one.moving).length < this.room.at_once) { wish.go(); this.set(p, wish.to); }
    for (const p of this.people) this.turn(p, seconds);
  }

  /* What somebody who stands would do next. */
  wish(p, calm) {
    const back = { rank: 0, to: p.home, go: () => { if (p.mode === "do") p.carries = p.errand.back || ""; p.mode = "back"; p.doing = ""; } };
    if (p.mode === "do") return this.time >= p.until || calm ? back : null;
    if (!calm && this.time >= p.due) return { rank: 1, to: p.list[p.errands % p.list.length], go: () => {
      p.errand = p.list[p.errands % p.list.length]; p.errands++; p.due = Math.max(p.due + this.room.every, this.time + this.room.every / 2); p.carries = p.errand.out || ""; p.mode = "go"; } };
    const [x, z] = p.home.at;  // somebody stood in their place, and has gone
    return (p.x !== x || p.z !== z) && this.vacant(p, { x, z }) ? { rank: 2, to: p.home, go: () => { p.mode = "back"; } } : null;
  }

  /* May they stop there? Not on anybody, nor where somebody else is about to stop. */
  vacant(p, at) {
    const far = 2 * this.floor.body;
    return apart(this.maya, at) >= far && this.people.every(one => one === p || apart(one.moving ? one.aim : one, at) >= far);
  }

  /* On the way to that place, or as near to it as there is room. If Maya has taken it, they leave her a way out. */
  set(p, to) {
    p.to = to; const [x, z] = to.at;
    p.aim = { x, z };
    if (!this.vacant(p, p.aim)) p.aim = this.floor.centre(this.floor.nearest(x, z, at => this.vacant(p, at) && apart(this.maya, at) >= 1 && !this.floor.doorway(at.x, at.z)));
    p.path = this.floor.route(p, p.aim, this.others(p)) || this.floor.route(p, p.aim, []);
    p.moving = true; p.seen = this.ahead(p);
  }
  /* Whom they go around: Maya, whoever stands, and of two who walk the second goes around the first. */
  others(p) { return [this.maya, ...this.people.filter(one => one !== p && (!one.moving || one.rank < p.rank && apart(one, p) < 2.5))]; }

  /* Who is in the next two meters of the way, or on the place itself. */
  ahead(p) {
    const points = [p.aim]; let at = p, left = 2;
    for (const next of p.path) { const long = apart(at, next); for (let d = 0; d < Math.min(long, left); d += 0.2) points.push({ x: at.x + (next.x - at.x) * d / long, z: at.z + (next.z - at.z) * d / long }); left -= long; at = next; if (left <= 0) break; }
    return this.others(p).filter(one => points.some(at => apart(one, at) < 2 * this.floor.body)).map(one => `${one.id || ""}${Math.round(one.x * 5)},${Math.round(one.z * 5)}`).join();
  }

  walk(p, most) {
    const seen = this.ahead(p);
    if (seen && seen !== p.seen) this.set(p, p.to); else p.seen = seen;
    while (most > 0 && p.path.length) {
      const to = p.path[0], long = apart(p, to), far = Math.min(most, long);
      if (long <= most) { p.x = to.x; p.z = to.z; p.path.shift(); } else { p.x += (to.x - p.x) * far / long; p.z += (to.z - p.z) * far / long; }
      p.walked += far; most -= far;
    }
    if (p.path.length) return;
    if (!this.vacant(p, p)) return this.set(p, p.to);  // somebody was quicker
    p.moving = false;
    if (p.mode === "go") { p.mode = "do"; p.doing = p.errand.what; p.until = this.time + this.room.stay; } else { p.mode = "work"; p.carries = ""; }
  }

  /* Heads turn into the way they walk, not all at once. */
  turn(p, seconds) {
    const next = p.path[0], want = !p.moving ? WAYS[p.to ? p.to.way : p.home.way] : next && apart(p, next) > 0.01 ? Math.atan2(next.x - p.x, next.z - p.z) : p.yaw;
    p.yaw = toward(p.yaw, want, 9 * seconds);
  }
  /* What their hands are at: walking, carrying something down, or a kind of work. */
  task(p) { return p.moving ? "walk" : p.mode === "do" ? p.errand.work || "reach" : p.home.work; }
}

export function toward(yaw, want, most) {
  const by = Math.atan2(Math.sin(want - yaw), Math.cos(want - yaw));
  return Math.abs(by) <= most ? want : yaw + Math.sign(by) * most;
}

/* Maya: moved by keys, or along a way she was shown. */
export class Walker {
  constructor(crowd, me) { this.crowd = crowd; this.me = me; this.path = []; this.stuck = 0; }
  free(x, z) { const { me, crowd } = this; return crowd.floor.open(x, z) && crowd.standing().every(p => Math.hypot(p.x - x, p.z - z) >= Math.min(2 * crowd.floor.body, apart(p, me))); }

  /* One step into a direction, sliding along whatever is in the way. Says how far she got. */
  move(dx, dz, seconds) {
    const { me } = this, long = Math.hypot(dx, dz) || 1, from = { x: me.x, z: me.z }; let left = this.crowd.room.running * seconds * Math.min(1, long);
    while (left > 1e-6) { const by = Math.min(left, 0.03); left -= by;
      const x = dx / long * by, z = dz / long * by;
      if (this.free(me.x + x, me.z + z)) { me.x += x; me.z += z; continue; }
      const turned = [0.4, -0.4, 0.8, -0.8, 1.2, -1.2].map(a => [x * Math.cos(a) - z * Math.sin(a), x * Math.sin(a) + z * Math.cos(a), Math.cos(a)]).find(([a, b, c]) => this.free(me.x + a * c, me.z + b * c));
      if (!turned) break;
      me.x += turned[0] * turned[2]; me.z += turned[1] * turned[2];
    }
    const gone = apart(me, from); me.walked += gone; me.moving = gone > 0.001;
    if (me.moving) me.yaw = toward(me.yaw, Math.atan2(me.x - from.x, me.z - from.z), 12 * seconds);
    return gone;
  }
  go(x, z) {
    const { floor } = this.crowd, others = this.crowd.standing(), at = { x, z };
    const free = one => floor.open(one.x, one.z) && others.every(p => apart(p, one) >= 2 * floor.body), to = free(at) ? at : floor.centre(floor.nearest(x, z, free));
    this.path = floor.route(this.me, to, others) || []; this.to = this.path.at(-1) || null; this.stuck = 0;
  }
  follow(seconds) {
    const { me } = this; me.moving = false; let time = seconds;
    while (this.path.length && time > 1e-6) {
      const [to] = this.path, long = apart(me, to);
      if (long < 0.02) { this.path.shift(); continue; }
      const took = Math.min(time, long / this.crowd.room.running), gone = this.move((to.x - me.x) / long, (to.z - me.z) / long, took); time -= took;
      if (gone < 0.2 * took * this.crowd.room.running) { if (++this.stuck > 40) this.path = []; else if (this.stuck % 5 === 0) { const { x, z } = this.to, { stuck } = this; this.go(x, z); this.stuck = stuck; } break; }
    }
    if (!this.path.length) this.to = null;
  }
}
