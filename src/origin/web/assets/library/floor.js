/* Where she may walk. No drawing here, so that everything can be tried in a moment.

   The floor is seen at a slant: a step up or down the picture is twice as long on the floor as the same step to
   the side. So all distances here are taken with heights doubled, and the slanted lines of the room become true
   corners. */
const CELL = 8;
const pull = points => points.map(([x, y]) => [x, y * 2]);

export function within(points, x, y) {
  let inside = false;
  for (let i = 0, j = points.length - 1; i < points.length; j = i++) { const [a, b] = points[i], [c, d] = points[j]; if (b > y !== d > y && x < (c - a) * (y - b) / (d - b) + a) inside = !inside; }
  return inside;
}
function edge(points, x, y) {  // the distance to the nearest side
  let least = Infinity;
  for (let i = 0, j = points.length - 1; i < points.length; j = i++) {
    const [a, b] = points[j], [c, d] = points[i], t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)));
    least = Math.min(least, Math.hypot(a + (c - a) * t - x, b + (d - b) * t - y));
  }
  return least;
}
export const apart = (points, x, y) => within(pull(points), x, y * 2) ? 0 : edge(pull(points), x, y * 2);

/* How far down the outline of a thing reaches at x. Beyond its ends the end itself counts. */
export function front(points, x) {
  const left = Math.min(...points.map(p => p[0])), right = Math.max(...points.map(p => p[0])), at = Math.max(left, Math.min(right, x)); let low = -Infinity;
  for (let i = 0, j = points.length - 1; i < points.length; j = i++) {
    const [a, b] = points[j], [c, d] = points[i]; if (at < Math.min(a, c) || at > Math.max(a, c)) continue;
    low = Math.max(low, a === c ? Math.max(b, d) : b + (d - b) * (at - a) / (c - a));
  }
  return low;
}

export class Floor {
  constructor(room) {
    this.foot = room.foot; this.edge = pull(room.floor); this.solid = [...room.thing, ...room.block].map(one => {
      const points = pull(one.base), xs = points.map(p => p[0]), ys = points.map(p => p[1]); return { points, box: [Math.min(...xs) - room.foot, Math.min(...ys) - room.foot, Math.max(...xs) + room.foot, Math.max(...ys) + room.foot] };
    });
    this.wide = Math.ceil(room.width / CELL); this.high = Math.ceil(room.height * 2 / CELL); this.cells = new Uint8Array(this.wide * this.high);
    for (let n = 0; n < this.cells.length; n++) { const [x, y] = this.centre(n); this.cells[n] = this.free(x, y) ? 1 : 0; }
    // Only what can be walked to counts as open: a few corners behind things cannot
    const seen = this.cells.slice(), found = [this.nearest(...room.start, true)]; seen[found[0]] = 2;
    for (const n of found) for (const next of [n - 1, n + 1, n - this.wide, n + this.wide]) if (seen[next] === 1) { seen[next] = 2; found.push(next); }
    const all = this.cells.reduce((a, b) => a + b, 0); this.cut = 1 - found.length / all; this.cells = seen.map(v => v === 2 ? 1 : 0);
  }
  centre(n) { return [(n % this.wide + 0.5) * CELL, (Math.floor(n / this.wide) + 0.5) * CELL / 2]; }
  free(x, y, foot = this.foot) {
    const h = y * 2;
    return within(this.edge, x, h) && edge(this.edge, x, h) >= foot && this.solid.every(({ points, box }) => x < box[0] || x > box[2] || h < box[1] || h > box[3] || !within(points, x, h) && edge(points, x, h) >= foot);
  }
  open(x, y) {  // free, and next to a place that can be walked to
    if (!this.free(x, y)) return false;
    const i = Math.floor(x / CELL), j = Math.floor(y * 2 / CELL);
    for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) if (this.cells[(j + b) * this.wide + i + a]) return true;
    return false;
  }
  nearest(x, y, any = false) {
    let best = -1, least = Infinity;
    for (let n = 0; n < this.cells.length; n++) if (this.cells[n]) { const [a, b] = this.centre(n), far = (a - x) ** 2 + (2 * (b - y)) ** 2; if (far < least && (any || this.cells[n])) { least = far; best = n; } }
    return best;
  }
  clear([a, b], [c, d], near = () => false) {
    const steps = Math.ceil(Math.hypot(c - a, 2 * (d - b)) / 3);
    for (let i = 1; i <= steps; i++) if (!this.free(a + (c - a) * i / steps, b + (d - b) * i / steps) || near(a + (c - a) * i / steps, b + (d - b) * i / steps)) return false;
    return true;
  }

  /* The way as points with straight lines between them, around whatever is `near` somebody. */
  route(from, to, near) {
    const { wide } = this, cells = near ? this.cells.map((v, n) => v && !near(...this.centre(n)) ? 1 : 0) : this.cells, start = this.nearest(...from), end = this.nearest(...to), cost = new Float32Array(cells.length).fill(Infinity), come = new Int32Array(cells.length).fill(-1), rows = [[start]]; cost[start] = 0;
    for (let r = 0; r < rows.length && cost[end] === Infinity; r++) for (let k = 0; rows[r] && k < rows[r].length; k++) {
      const n = rows[r][k]; if (cost[n] < r - 0.01 || cost[n] >= r + 1) continue;
      for (const [d, long] of [[-1, 1], [1, 1], [-wide, 1], [wide, 1], [-wide - 1, 1.414], [-wide + 1, 1.414], [wide - 1, 1.414], [wide + 1, 1.414]]) {
        const next = n + d; if (!cells[next]) continue;
        const across = d - Math.sign(d) * wide; if (long > 1 && !(cells[n + across] && cells[n + Math.sign(d) * wide])) continue;
        const now = cost[n] + long; if (now < cost[next] - 0.001) { cost[next] = now; come[next] = n; (rows[Math.floor(now)] ||= []).push(next); }
      }
    }
    if (cost[end] === Infinity) return [];
    const points = []; for (let n = end; n >= 0; n = come[n]) points.unshift(this.centre(n));
    if (this.open(...to)) points.push([...to]);
    const path = []; let at = from, i = 0;
    while (i < points.length) { let j = points.length - 1; while (j > i && !this.clear(at, points[j], near)) j--; at = points[j]; path.push(at); i = j + 1; }
    return path;
  }
}

export class Walker {
  constructor(floor, me, speed) { Object.assign(this, { floor, me, speed, path: [], stuck: 0 }); }
  /* One step, sliding along whatever is in the way. dx and dy are a direction on the floor. */
  move(dx, dy, seconds) {
    const { me, floor } = this, long = Math.hypot(dx, dy) || 1, from = [me.x, me.y]; let left = this.speed * seconds;
    if (dx || dy) while (left > 1e-6) {
      const by = Math.min(left, 2), x = dx / long * by, y = dy / long * by; left -= by;
      const go = [0, 0.35, -0.35, 0.8, -0.8, 1.1, -1.1, 1.35, -1.35].map(a => { const c = Math.cos(a), s = Math.sin(a); return [(x * c - y * s) * c, (x * s + y * c) * c / 2]; }).find(([a, b]) => floor.open(me.x + a, me.y + b));
      if (!go) break; me.x += go[0]; me.y += go[1];
    }
    const gone = Math.hypot(me.x - from[0], 2 * (me.y - from[1])); me.walked += gone; me.moving = gone > 0.05; return gone;
  }
  go(x, y) { const { floor, me } = this; this.path = floor.route([me.x, me.y], [x, y]); this.stuck = 0; }
  follow(seconds) {
    const { me } = this; me.moving = false; let time = seconds;
    while (this.path.length && time > 1e-6) {
      const [x, y] = this.path[0], dx = x - me.x, dy = 2 * (y - me.y), long = Math.hypot(dx, dy); if (long < 0.5) { me.x = x; me.y = y; this.path.shift(); continue; }
      const took = Math.min(time, long / this.speed), gone = this.move(dx, dy, took); time -= took; this.way(dx, dy);
      if (gone < 0.2 * took * this.speed) { if (++this.stuck > 20) this.path = []; else { const end = this.path.at(-1), { stuck } = this; this.go(...end); this.stuck = stuck; } break; }
    }
  }
  /* The walk has only four directions. The old one is kept until another is clearly better. */
  way(dx, dy) {
    const sides = [dy, -dy, -dx, dx], best = sides.indexOf(Math.max(...sides)); if (sides[this.me.way] < sides[best] * 0.75) this.me.way = best;
  }
}
