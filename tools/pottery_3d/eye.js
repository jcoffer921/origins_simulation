/* The camera above and behind Maya, and what has to fade so that she can be seen. */
import { toward } from "./walk.js";
const LOW = 35 * Math.PI / 180, HIGH = 60 * Math.PI / 180, QUARTER = Math.PI / 2, FAR = [4.6, 8, 13.5];
const between = (a, b, t) => a + (b - a) * t;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export class Eye {
  constructor(me) {
    this.yaw = this.toYaw = 0; this.zoom = this.toZoom = 1; this.tilt = 0; this.pitch = this.low(1); this.free = true; this.pulled = 0;
    this.at = { x: me.x, y: 1, z: me.z };
  }
  low(zoom) { return between(LOW, HIGH, zoom / 2); }  // low when close, high when far
  get distance() { return this.zoom < 1 ? between(FAR[0], FAR[1], this.zoom) : between(FAR[1], FAR[2], this.zoom - 1); }

  wheel(by) { this.toZoom = clamp(this.toZoom + by, 0, 2); }
  height(by) { this.tilt = clamp(this.low(this.toZoom) + this.tilt + by, LOW, HIGH) - this.low(this.toZoom); }
  turn(by) { this.toYaw += by; }
  quarter(by) { this.toYaw = (Math.round(this.toYaw / QUARTER) + by) * QUARTER; }
  /* The right button is held and the mouse moves. With quarter turns, every 140 pixels are one. */
  drag(dx, dy) {
    this.height(dy * 0.004);
    if (this.free) return this.turn(-dx * 0.006);
    this.pulled += dx; if (Math.abs(this.pulled) >= 140) { this.quarter(-Math.sign(this.pulled)); this.pulled = 0; }
  }
  switch() { this.free = !this.free; this.pulled = 0; if (!this.free) this.quarter(0); }

  /* Without gliding everything is where it should be at once. */
  step(seconds, me, calm) {
    const part = calm ? 1 : 1 - Math.exp(-9 * seconds), close = calm ? 1 : 1 - Math.exp(-14 * seconds);
    const pull = (now, want, by) => Math.abs(want - now) < 1e-4 ? want : between(now, want, by);
    this.zoom = pull(this.zoom, this.toZoom, part); this.yaw = pull(this.yaw, this.toYaw, part);
    this.pitch = clamp(pull(this.pitch, clamp(this.low(this.toZoom) + this.tilt, LOW, HIGH), part), LOW, HIGH);
    this.at.x = pull(this.at.x, me.x, close); this.at.z = pull(this.at.z, me.z, close);
  }
  set(zoom, yaw, degrees) { this.zoom = this.toZoom = zoom; this.yaw = this.toYaw = yaw; this.pitch = degrees * Math.PI / 180; this.tilt = this.pitch - this.low(zoom); }
  /* It looks a little past her, more so from far away, so that what lies ahead fills the picture. */
  place() {
    const flat = Math.cos(this.pitch) * this.distance, s = Math.sin(this.yaw), c = Math.cos(this.yaw), past = 0.2 + this.zoom * 0.95, to = { x: this.at.x - s * past, y: this.at.y, z: this.at.z - c * past };
    return { x: to.x + s * flat, y: to.y + Math.sin(this.pitch) * this.distance, z: to.z + c * flat, to };
  }
  /* Keys mean what they show on the screen: up is away from the camera. */
  way(right, up) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw); return [right * c - up * s, -right * s - up * c]; }
}

/* Does the line between two points go through a box? */
export function crosses({ min, max }, a, b) {
  let near = 0, far = 1;
  for (const k of ["x", "y", "z"]) {
    const d = b[k] - a[k];
    if (Math.abs(d) < 1e-9) { if (a[k] < min[k] || a[k] > max[k]) return false; continue; }
    const p = (min[k] - a[k]) / d, q = (max[k] - a[k]) / d;
    near = Math.max(near, Math.min(p, q)); far = Math.min(far, Math.max(p, q)); if (near > far) return false;
  }
  return true;
}

/* The points of Maya that have to be seen: hips, chest and head, and a little to both sides so that things fade before she is behind them. */
export function points(me, yaw) {
  const all = [];
  for (const side of [-0.45, 0, 0.45]) for (const y of [0.7, 1.2, 1.7]) all.push({ x: me.x + Math.cos(yaw) * side, y, z: me.z - Math.sin(yaw) * side });
  return all;
}

const THIN = 0.14, QUICK = 0.12;  // how much of it is left, and the seconds it takes

export class Fader {
  constructor(name, object, box, materials) { this.name = name; this.object = object; this.box = box; this.materials = materials.map(m => [m, m.opacity]); this.opacity = 1; }
  step(seconds, eye, spots, calm) {
    const want = spots.some(one => crosses(this.box, eye, one)) ? THIN : 1, most = calm ? 1 : seconds / QUICK;
    const next = want < this.opacity ? Math.max(want, this.opacity - most) : Math.min(want, this.opacity + most);
    if (next !== this.opacity) this.show(next);
  }
  show(opacity) {
    this.opacity = opacity;
    for (const [m, own] of this.materials) { m.opacity = own * opacity; const clear = m.opacity < 1; if (m.transparent !== clear) { m.transparent = clear; m.needsUpdate = true; } m.depthWrite = opacity === 1; }
  }
}
