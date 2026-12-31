/* Who is in the library, where they go and how they keep out of each other's way. Nothing here draws. A visit is made
   up for the screen: it is never saved and never a fact about anybody. */
import { Walker } from "./floor.js";
const MOST = 4, PASS = 28, AROUND = 36;  // people at once; how near they come to each other; how wide they walk around somebody
export const apart = (a, b) => Math.hypot(a.x - b.x, 2 * (a.y - b.y));
/* Whether a place is too near somebody. Whoever already stands nearer than that may go on, but not much nearer: eight pixels, the size of a cell of the floor. */
export const crowded = (me, all, wide) => { const far = all.map(o => [o, Math.min(wide, apart(me, o) - 8)]); return (x, y) => far.some(([o, d]) => apart(o, { x, y }) < d); };
export const towards = (me, other) => { const dx = other.x - me.x, dy = 2 * (other.y - me.y), sides = [dy, -dy, -dx, dx]; me.way = sides.indexOf(Math.max(...sides)); };

export class Visits {
  constructor(room, floor, people, player, calm, roll = Math.random) {
    Object.assign(this, { room, floor, people, player, calm, roll, all: [], coming: 0, pause: 3 });
    for (let n = 0; n < 3 && people.length; n++) this.start();
  }
  between(a, b) { return a + (b - a) * this.roll(); }
  one(person, x, y) {
    const me = { x, y, way: 0, walked: 0, moving: false }, v = { ...person, me, doing: "stay", spot: null, time: 0, stops: 0, waited: 0, tries: 0, seen: 1 };
    v.walker = new Walker(this.floor, me, this.between(105, 130)); this.all.push(v); return v;
  }
  next() {  // the next of the lot who is not here
    for (let n = 0; n < this.people.length; n++) { const person = this.people[this.coming++ % this.people.length]; if (!this.all.some(v => v.id === person.id)) return person; }
    return null;
  }
  /* A place where nobody is or is going, and where the player does not stand */
  spot(v) {
    const free = this.room.spot.filter(s => s !== v?.spot && !this.all.some(o => o !== v && o.spot === s) && !this.others(v).some(o => apart(o, s) < AROUND));
    return free.length ? free[Math.floor(this.roll() * free.length)] : null;
  }
  doors(v) { const { door } = this.room; return [door, ...door.others.map(([x, y]) => ({ x, y }))].filter(d => !this.others(v).some(o => apart(o, d) < AROUND)); }
  others(v) { return [this.player, ...this.all.filter(o => o !== v).map(o => o.me)]; }
  start() {  // already there when the player opens the page
    const spot = this.spot(null), person = spot && this.next(); if (person) this.stand(this.one(person, spot.x, spot.y), spot);
  }
  stand(v, spot) { Object.assign(v, { doing: "stay", spot, time: this.between(8, 18), stops: v.stops || Math.floor(this.between(1, 4)) }); v.me.way = spot.way; v.me.moving = false; }

  tick(seconds) {
    if (this.calm()) return;
    for (const v of [...this.all]) this.move(v, seconds);
    if (this.all.length < MOST && (this.pause -= seconds) <= 0) {
      const [door] = this.doors(null), person = door && this.next(); if (!person) return;
      const v = this.one(person, door.x, door.y); v.seen = 0; v.me.way = 1; v.stops = Math.floor(this.between(2, 5)); this.pause = this.between(2, 9); this.go(v);
    }
  }
  move(v, seconds) {
    const { me, walker } = v;
    if (v.doing === "talk") { me.moving = false; return; }
    v.seen = v.doing === "gone" ? v.seen - seconds * 3 : Math.min(1, v.seen + seconds * 3);
    if (v.doing === "gone") { me.moving = false; if (v.seen <= 0) this.all.splice(this.all.indexOf(v), 1); return; }
    if (v.doing === "stay") { if ((v.time -= seconds) <= 0) this.go(v); return; }
    if (!walker.path.length) {
      if (apart(me, v.goal) < 3) { me.moving = false; v.tries = 0; if (v.spot) { v.stops--; const { stops } = v; this.stand(v, v.spot); v.stops = stops; } else v.doing = "gone"; return; }
      this.route(v);
    }
    const [x, y] = walker.path[0] ?? [me.x, me.y], long = apart(me, { x, y }), by = Math.min(1, walker.speed * seconds / (long || 1)), then = { x: me.x + (x - me.x) * by, y: me.y + (y - me.y) * by };
    const blocked = !walker.path.length || this.others(v).some(o => { const d = apart(then, o); return d < PASS && d < apart(me, o); });
    if (!blocked) { v.waited = 0; walker.follow(seconds); return; }
    me.moving = false; v.waited += seconds; if (v.waited < 0.5) return;
    v.waited = 0; this.route(v); if (++v.tries > 5) { v.tries = 0; this.go(v, true); }  // no way there: somewhere else
  }
  route(v) { v.walker.path = this.floor.route([v.me.x, v.me.y], [v.goal.x, v.goal.y], crowded(v.me, this.others(v), AROUND)); v.walker.stuck = 0; }
  go(v, again = false) {
    const ways = this.doors(v);
    const leaves = v.stops <= 0 && ways.length > 0 && !(again && !v.spot), spot = leaves ? null : this.spot(v);
    if (!leaves && !spot) { v.doing = "stay"; v.time = 2; v.me.moving = false; return; }
    v.spot = spot; v.goal = spot ?? ways[0]; v.doing = "walk"; this.route(v);
  }

  /* Whoever the player can talk to here */
  near(reach = 64) { return this.all.filter(v => v.seen === 1 && v.doing !== "gone" && apart(v.me, this.player) <= reach).sort((a, b) => apart(a.me, this.player) - apart(b.me, this.player))[0] ?? null; }
  talk(v) { v.doing = "talk"; v.walker.path = []; v.me.moving = false; towards(v.me, this.player); towards(this.player, v.me); }
  done(v) { v.doing = "stay"; v.time = 1.5; }
}
