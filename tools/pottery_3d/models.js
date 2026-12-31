/* The room and the people, made of simple shapes. Nothing is loaded: every shape and color is here. */
import * as THREE from "./three/three.module.min.js";
import { Fader } from "./eye.js";

/* Collects many small shapes into one mesh each for ordinary, glowing and glass parts, so that a piece of furniture
   is drawn at once and fades as a whole. x, y, z is the middle of the underside. */
export class Kit {
  constructor() { this.parts = { solid: [], glow: [], glass: [] }; this.into = "solid"; }
  add(shape, color, x, y, z, { rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1 } = {}) {
    const flat = shape.index ? shape.toNonIndexed() : shape;
    flat.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, "YXZ")), new THREE.Vector3(sx, sy, sz)));
    flat.computeVertexNormals(); this.parts[this.into].push([flat, new THREE.Color(color)]); return this;
  }
  box(x, y, z, w, h, d, color, turned) { const s = new THREE.BoxGeometry(w, h, d); s.translate(0, h / 2, 0); return this.add(s, color, x, y, z, turned); }
  tube(x, y, z, low, high, h, color, { sides = 10, open = false, ...turned } = {}) { const s = new THREE.CylinderGeometry(high, low, h, sides, 1, open); s.translate(0, h / 2, 0); return this.add(s, color, x, y, z, turned); }
  ball(x, y, z, r, color, { fine = 1, ...turned } = {}) { return this.add(new THREE.IcosahedronGeometry(r, fine), color, x, y, z, turned); }
  ring(x, y, z, r, thick, color, turned) { return this.add(new THREE.TorusGeometry(r, thick, 5, 12), color, x, y, z, turned); }
  shape(points, x, y, z, color, sides = 12) { return this.add(new THREE.LatheGeometry([[0, points[0][1] + 0.004], ...points].map(([a, b]) => new THREE.Vector2(a, b)), sides), color, x, y, z); }
  as(kind, draw) { const was = this.into; this.into = kind; draw(this); this.into = was; return this; }

  build(materials, { cast = true, receive = true } = {}) {
    const group = new THREE.Group();
    for (const [kind, parts] of Object.entries(this.parts)) {
      if (!parts.length) continue;
      const count = parts.reduce((n, [s]) => n + s.attributes.position.count, 0), at = new Float32Array(count * 3), out = new Float32Array(count * 3), tint = new Float32Array(count * 3); let n = 0;
      for (const [s, c] of parts) { at.set(s.attributes.position.array, n * 3); out.set(s.attributes.normal.array, n * 3); for (let i = 0; i < s.attributes.position.count; i++, n++) tint.set([c.r, c.g, c.b], n * 3); s.dispose(); }
      const whole = new THREE.BufferGeometry();
      whole.setAttribute("position", new THREE.BufferAttribute(at, 3)); whole.setAttribute("normal", new THREE.BufferAttribute(out, 3)); whole.setAttribute("color", new THREE.BufferAttribute(tint, 3));
      const mesh = new THREE.Mesh(whole, materials[kind] ||= material(kind)); mesh.castShadow = cast && kind === "solid"; mesh.receiveShadow = receive && kind === "solid"; group.add(mesh);
    }
    return group;
  }
}
const material = kind => kind === "solid" ? new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })
  : new THREE.MeshBasicMaterial({ vertexColors: true, ...(kind === "glass" ? { transparent: true, opacity: 0.16, depthWrite: false } : {}) });

/* Invented, but always the same */
const luck = seed => () => (seed = seed * 16807 % 2147483647) / 2147483647;

const WOOD = "#8c6044", DARKWOOD = "#5f4234", TOP = "#ab7a55", TEAL = "#3f7376", TEALDARK = "#34605f", BRASS = "#d3a146", METAL = "#9aa0a8", DARKMETAL = "#5a5f69";
const CLAY = "#8a6655", BISQUE = "#e2c4a0", CREAM = "#f0e2c8", BLUE = "#46669f", TERRA = "#b9643c", LEAF = ["#4f7d3e", "#66994a", "#3c6636"], CARD = "#bd8453", TAPE = "#ead7ae";

const cup = (k, x, y, z, color) => k.tube(x, y, z, 0.036, 0.043, 0.09, color, { sides: 8 }).box(x + 0.05, y + 0.025, z, 0.02, 0.045, 0.012, color);
const carton = (k, x, y, z, w, h, d) => k.box(x, y, z, w, h, d, CARD).box(x, y + h, z, 0.05, 0.004, d + 0.004, TAPE).box(x, y + h * 0.35, z + d / 2, w * 0.35, h * 0.3, 0.006, CREAM);
const leaves = (k, x, y, z, r, many, seed) => { const next = luck(seed); for (let i = 0; i < many; i++) { const a = i * 2.4, q = r * Math.sqrt((i + 0.5) / many); k.ball(x + Math.cos(a) * q, y + next() * r * 1.3 - q * 0.4, z + Math.sin(a) * q, r * (0.28 + next() * 0.16), LEAF[i % 3], { fine: 0, ry: a, rx: next() * 2 }); } };
const pots = (k, x, y, z, seed) => { const next = luck(seed); if (next() < 0.5) for (let i = 0; i < 3; i++) k.tube(x, y + i * 0.035, z, 0.07, 0.115, 0.04, BISQUE); else k.shape([[0.05, 0], [0.09, 0.07], [0.08, 0.14], [0.045, 0.18], [0.055, 0.21]], x, y, z, BISQUE, 9); };

/* Every kind of thing, drawn around the middle of its box; w, h and d are its size. */
const DRAW = {
  wall(k, { w, h, d, name, one, cx }) {
    const base = one.from || 0, along = w > d, long = along ? w : d, outside = name.startsWith("kiln room"), paint = outside ? "#a9a3a0" : name.startsWith("packing room") ? "#c9a985" : "#d8b891";
    const piece = (from, to, y0, y1, color, more = 0) => { if (to - from > 0.001) along ? k.box((from + to) / 2, y0, 0, to - from + more, y1 - y0, d + more, color) : k.box(0, y0, (from + to) / 2, w + more, y1 - y0, to - from + more, color); };
    const holes = (one.windows || []).map(([a, b]) => [a - cx, b - cx]); let from = -long / 2;
    for (const [a, b] of holes) {
      piece(from, a, base, h, paint); piece(a, b, base, 1.1, paint); piece(a, b, 2.35, h, paint); from = b;
      k.as("glow", () => { for (let i = 0; i < 6; i++) k.box((a + b) / 2, 1.1 + i * 0.21, -0.05, b - a, 0.21, 0.01, ["#e99a5c", "#d9805f", "#b0688a", "#7d5a94", "#584c8c", "#433f7a"][i]); });
      const next = luck(Math.round(a * 100) + 900); k.as("glow", () => { for (let x = a + 0.15; x < b - 0.2; x += 0.42) { const tall = 0.2 + next() * 0.45; k.box(x + 0.12, 1.1, -0.04, 0.34, tall, 0.012, "#3a2f55"); if (next() < 0.7) k.box(x + 0.12, 1.1 + tall * 0.5, -0.03, 0.06, 0.08, 0.012, "#ffcf72"); } });
      for (let i = 0; i <= 5; i++) k.box(a + (b - a) * i / 5, 1.1, 0.06, i % 5 ? 0.035 : 0.08, 1.25, 0.06, DARKWOOD);
      for (const y of [1.08, 1.7, 2.3]) k.box((a + b) / 2, y, 0.06, b - a, y === 1.7 ? 0.035 : 0.07, 0.06, DARKWOOD);
    }
    piece(from, long / 2, base, h, paint);
    if (!base) { piece(-long / 2, long / 2, 0, 0.12, DARKWOOD, 0.03); if (!outside) piece(-long / 2, long / 2, 0.12, 0.8, name.startsWith("packing room") ? "#8b6a4f" : TEAL, 0.02), piece(-long / 2, long / 2, 0.8, 0.85, DARKWOOD, 0.05); }
    piece(-long / 2, long / 2, h, h + 0.07, "#4b3547", 0.04);
    if (one.door) { const x = -cx, z = -d / 2 - 0.015; k.box(x, 0, z, 1.24, 2.14, 0.05, DARKWOOD).box(x, 0, z - 0.02, 1.06, 2.05, 0.05, "#3f6a63").ball(x + 0.42, 1, z - 0.07, 0.035, BRASS); k.as("glow", () => k.box(x, 1.2, z - 0.03, 0.7, 0.6, 0.05, "#a0628a")); k.box(x, 1.2, z - 0.035, 0.03, 0.6, 0.05, DARKWOOD); }
  },
  counter(k, { w, h, d, one, cx }) {
    k.box(0, 0.08, -0.02, w, h - 0.13, d - 0.05, TEAL).box(0, 0, -0.05, w, 0.08, d - 0.12, "#1a2d30").box(0, h - 0.05, 0, w, 0.05, d, TOP);
    const n = 9, each = w / n;
    for (let i = 0; i < n; i++) { const x = -w / 2 + (i + 0.5) * each; k.box(x, 0.14, d / 2 - 0.045, each - 0.06, 0.5, 0.02, TEALDARK).box(x, 0.68, d / 2 - 0.045, each - 0.06, 0.17, 0.02, TEALDARK).box(x, 0.75, d / 2 - 0.03, 0.12, 0.02, 0.02, BRASS).box(x + each * 0.32, 0.45, d / 2 - 0.03, 0.02, 0.1, 0.02, BRASS); }
    const [a, b] = one.sink, mid = (a + b) / 2 - cx, wide = b - a;
    k.box(mid, h, 0.02, wide, 0.02, 0.5, "#c9ced2").box(mid, h + 0.02, 0.02, wide - 0.08, 0.004, 0.42, "#6f8791").tube(mid, h, -0.26, 0.022, 0.022, 0.28, BRASS, { sides: 6 }).box(mid, h + 0.26, -0.17, 0.035, 0.035, 0.2, BRASS);
    cup(k, mid + wide / 2 + 0.14, h, 0.1, CREAM); cup(k, mid + wide / 2 + 0.28, h, 0.02, BLUE);
    k.shape([[0.09, 0], [0.13, 0.08], [0.1, 0.2], [0.12, 0.24]], -w / 2 + 3.15, h, -0.08, "#8fa3c8", 10); for (let i = 0; i < 9; i++) k.ball(-w / 2 + 3.15 + Math.cos(i * 2.4) * 0.05 * Math.sqrt(i), h + 0.36 - i * 0.012, -0.08 + Math.sin(i * 2.4) * 0.05 * Math.sqrt(i), 0.065, "#f4efe6", { fine: 0 });
    k.tube(w / 2 - 0.3, h, 0, 0.09, 0.07, 0.24, TERRA).tube(w / 2 - 0.6, h, 0.02, 0.07, 0.09, 0.16, CREAM);
  },
  cups(k, { w, h, d }) {
    k.box(0, 0, -d / 2 + 0.01, w, h, 0.02, DARKWOOD); for (const x of [-w / 2 + 0.02, w / 2 - 0.02]) k.box(x, 0, 0, 0.04, h, d, WOOD);
    const next = luck(77), colors = [CREAM, BLUE, "#7f9bc4", BISQUE, "#5f8f8a", CREAM];
    for (let i = 0; i < 4; i++) { const y = i * (h - 0.03) / 3; k.box(0, y, 0, w, 0.03, d, WOOD); if (i < 3) for (let j = 0; j < 10; j++) if (next() < 0.85) cup(k, -w / 2 + 0.17 + j * (w - 0.34) / 9, y + 0.03, 0.03, colors[Math.floor(next() * 6)]); }
    leaves(k, w / 2 - 0.25, h + 0.1, 0, 0.16, 9, 5);
  },
  case(k, { w, h, d }) {
    k.box(0, 0, 0, w, 0.85, d, WOOD).box(0, 0.1, d / 2, w - 0.24, 0.6, 0.02, DARKWOOD).box(0, 0.85, 0, w + 0.06, 0.05, d + 0.06, TOP).box(0, 0.9, 0, w - 0.1, 0.02, d - 0.1, "#efd9a6");
    for (const x of [-1, 1]) for (const z of [-1, 1]) k.box(x * (w / 2 - 0.03), 0.9, z * (d / 2 - 0.03), 0.03, h - 0.9, 0.03, BRASS);
    for (const s of [-1, 1]) k.box(0, h - 0.03, s * (d / 2 - 0.03), w - 0.03, 0.03, 0.03, BRASS).box(s * (w / 2 - 0.03), h - 0.03, 0, 0.03, 0.03, d - 0.03, BRASS);
    k.as("glass", () => k.box(0, 0.92, 0, w - 0.08, h - 0.95, d - 0.08, "#cfe4ee"));
  },
  table(k, { w, h, d }) {
    k.box(0, h - 0.07, 0, w, 0.07, d, TOP); for (let i = 1; i < 5; i++) k.box(0, h, -d / 2 + i * d / 5, w - 0.02, 0.002, 0.012, WOOD);
    for (const x of [-1, 1]) for (const z of [-1, 1]) k.box(x * (w / 2 - 0.12), 0, z * (d / 2 - 0.1), 0.11, h - 0.07, 0.11, WOOD);
    for (const z of [-1, 1]) k.box(0, h - 0.19, z * (d / 2 - 0.1), w - 0.24, 0.12, 0.05, WOOD); k.box(0, 0.2, 0, w - 0.3, 0.06, 0.1, WOOD);
    k.box(-0.45, h, -0.3, 0.6, 0.008, 0.42, CREAM, { ry: 0.12 }).ball(-0.45, h + 0.07, -0.32, 0.12, CLAY, { sy: 0.7 });                              // what Imani shapes
    k.shape([[0.06, 0], [0.14, 0.05], [0.17, 0.11]], 0.25, h, -0.25, BLUE); k.box(-1.0, h, -0.25, 0.14, 0.06, 0.09, "#e5bd45");
    for (const [x, c] of [[-1.45, BLUE], [-1.22, CREAM]]) { k.tube(x, h, 0.1, 0.06, 0.065, 0.15, c); for (let i = 0; i < 5; i++) k.box(x + Math.cos(i * 1.3) * 0.03, h + 0.1, 0.1 + Math.sin(i * 1.3) * 0.03, 0.012, 0.2 + i % 3 * 0.03, 0.012, i % 2 ? WOOD : BISQUE, { rz: Math.cos(i * 1.3) * -0.15 }); }
    k.tube(1.1, h, 0.05, 0.2, 0.2, 0.03, DARKMETAL, { sides: 14 }).shape([[0.07, 0], [0.12, 0.08], [0.1, 0.17], [0.11, 0.2]], 1.1, h + 0.03, 0.05, BISQUE); k.shape([[0.05, 0], [0.11, 0.05], [0.13, 0.09]], 0.6, h, 0.28, TERRA);
  },
  wheel(k, { r, h, one }) {
    const top = one.pot ? 0.72 : h - 0.06;
    for (let i = 0; i < 3; i++) k.box(Math.cos(i * 2.1 + 0.5) * r * 0.7, 0, Math.sin(i * 2.1 + 0.5) * r * 0.7, 0.07, 0.4, 0.07, DARKMETAL);
    k.tube(0, 0.18, 0, r * 0.6, r * 0.75, top - 0.4, METAL, { sides: 12 }).tube(0, top - 0.22, 0, r * 0.85, r, 0.2, "#c8c4bd", { sides: 14 }).tube(0, top - 0.02, 0, r * 0.9, r * 0.9, 0.01, "#6d5f58", { sides: 14 }).tube(0, top, 0, 0.2, 0.2, 0.035, DARKMETAL, { sides: 14 });
    if (one.pot) k.shape([[0.085, 0], [0.09, 0.04], [0.075, 0.12], [0.085, 0.19], [0.07, 0.19]], 0, top + 0.035, 0, "#a98a72"); else k.box(r + 0.015, top - 0.34, 0.06, 0.025, 0.36, 0.22, CREAM);
  },
  stool(k, { r, h }) { k.tube(0, h - 0.05, 0, r, r, 0.05, TOP); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.78; k.box(Math.cos(a) * r * 0.7, 0, Math.sin(a) * r * 0.7, 0.04, h - 0.05, 0.04, WOOD); } k.ring(0, 0.2, 0, r * 0.72, 0.014, WOOD, { rx: Math.PI / 2 }); },
  clayshelf(k, size) { low(k, size); const { w, h } = size;
    for (const x of [0, 1, 2]) k.ball(-w / 2 + 1.1 + x * 0.24, h + 0.09, x % 2 * 0.1 - 0.03, 0.13, CLAY, { sy: 0.8, ry: x }); k.tube(w / 2 - 0.85, h, 0, 0.08, 0.09, 0.18, BLUE); for (let i = 0; i < 6; i++) k.box(w / 2 - 0.85 + Math.cos(i) * 0.04, h + 0.12, Math.sin(i) * 0.04, 0.014, 0.24, 0.014, WOOD, { rz: Math.cos(i) * -0.16 });
    k.tube(w / 2 - 0.35, h, 0, 0.18, 0.18, 0.05, "#a9a6a2", { sides: 14 }); k.tube(-w / 2 + 0.35, h, 0, 0.12, 0.16, 0.2, TERRA); leaves(k, -w / 2 + 0.35, h + 0.3, 0, 0.26, 16, 11); },
  bowlshelf(k, size) { low(k, size); const { w, h } = size;
    k.shape([[0.08, 0], [0.17, 0.09], [0.19, 0.14]], -w / 2 + 0.35, h, 0, "#c99a5b"); for (let i = 0; i < 4; i++) k.ball(-w / 2 + 0.35 + Math.cos(i * 1.6) * 0.07, h + 0.13, Math.sin(i * 1.6) * 0.07, 0.055, "#e5bd45", { fine: 0 });
    k.tube(0.95, h, 0, 0.07, 0.08, 0.17, BLUE); for (let i = 0; i < 5; i++) k.box(0.95 + Math.cos(i) * 0.03, h + 0.1, Math.sin(i) * 0.03, 0.014, 0.24, 0.014, BISQUE); k.shape([[0.09, 0], [0.15, 0.12], [0.11, 0.26], [0.07, 0.32], [0.09, 0.36]], w / 2 - 0.3, h, 0, TERRA); },
  flowers(k, { r, h }) { k.shape([[0.16, 0], [r * 0.95, 0.2], [r * 0.8, 0.42], [r * 0.62, 0.5]], 0, 0, 0, "#d5dbe6").ring(0, 0.24, 0, r * 0.93, 0.02, BLUE, { rx: Math.PI / 2 }); leaves(k, 0, 0.62, 0, r, 12, 3); for (let i = 0; i < 9; i++) { const q = r * 0.85 * Math.sqrt((i + 0.4) / 9); k.ball(Math.cos(i * 2.4) * q, h - 0.18 - q * 0.6, Math.sin(i * 2.4) * q, 0.12, i % 3 ? "#f4efe6" : "#dcd9ec", { fine: 0 }); } },
  plant(k, { r, h }) { k.tube(0, 0, 0, r * 0.6, r * 0.85, 0.36, TERRA).tube(0, 0.35, 0, r * 0.75, r * 0.75, 0.01, "#46352c"); for (let i = 0; i < 5; i++) k.box(Math.cos(i * 1.26) * 0.08, 0.35, Math.sin(i * 1.26) * 0.08, 0.02, h - 0.7, 0.02, LEAF[2], { rz: Math.cos(i * 1.26) * -0.14, rx: Math.sin(i * 1.26) * 0.14 }); leaves(k, 0, h - 0.5, 0, r, 14, 21); leaves(k, 0, h - 0.24, 0, r * 0.7, 8, 8); },
  lamp(k, { r, h: up }) { k.box(0, up * 0.5, 0, 0.018, up * 0.5, 0.018, DARKWOOD).tube(0, 0.06, 0, r, 0.05, up * 0.45, BRASS, { sides: 12, open: true }); k.as("glow", () => k.ball(0, 0.09, 0, 0.075, "#ffe6a3").tube(0, 0.062, 0, r * 0.86, r * 0.8, 0.006, "#ffcf78", { sides: 12 })); },
  kiln(k, { r, h }) {
    k.tube(0, 0.1, 0, r, r, h - 0.1, METAL, { sides: 16, open: true }).tube(0, h - 0.02, 0, r, r, 0.02, "#d9b48c", { sides: 16 }); for (const y of [0.1, 0.42, 0.76, h - 0.06]) k.tube(0, y, 0, r + 0.02, r + 0.02, 0.05, "#7b818a", { sides: 16 });
    for (let i = 0; i < 4; i++) k.box(Math.cos(i * 1.57 + 0.78) * r * 0.7, 0, Math.sin(i * 1.57 + 0.78) * r * 0.7, 0.09, 0.1, 0.09, DARKMETAL);
    k.as("glow", () => k.tube(0, h, 0, r * 0.72, r * 0.72, 0.012, "#ffb648", { sides: 16 }).tube(0, h + 0.004, 0, r * 0.45, r * 0.45, 0.012, "#ffe08a", { sides: 16 }));
    k.box(0, 0.5, r + 0.02, 0.2, 0.26, 0.05, DARKMETAL).box(0.05, 0.62, r + 0.05, 0.05, 0.05, 0.01, "#d8453a").box(-0.32, 0.55, r - 0.04, 0.14, 0.14, 0.04, "#e8c14a", { ry: -0.42 });
    k.tube(0, h + 0.02, -r + 0.02, r, r, 0.1, METAL, { sides: 16, rx: -1.35 + Math.PI }).tube(0, h + 0.05, -r + 0.12, r * 0.8, r * 0.8, 0.02, "#e09a55", { sides: 16, rx: -1.35 + Math.PI });
  },
  rack(k, { w, h, d }) {
    for (const x of [-1, 1]) for (const z of [-1, 1]) k.box(x * (w / 2 - 0.025), 0.06, z * (d / 2 - 0.025), 0.035, h - 0.06, 0.035, METAL).ball(x * (w / 2 - 0.03), 0.04, z * (d / 2 - 0.03), 0.04, "#33363d", { fine: 0 });
    for (let i = 0; i < 4; i++) { const y = 0.16 + i * 0.44; k.box(0, y, 0, w, 0.025, d, DARKMETAL); if (i < 3) { const along = w > d, long = along ? w : d; for (let j = 0; j < 4; j++) { const at = -long / 2 + (j + 0.5) * long / 4; pots(k, along ? at : 0, y + 0.025, along ? 0 : at, 100 + i * 17 + j * 7); } } }
  },
  boxshelf(k, { w, h, d }) {
    k.box(0, 0, -d / 2 + 0.015, w, h, 0.03, DARKWOOD); for (let i = 0; i <= 4; i++) k.box(-w / 2 + 0.025 + i * (w - 0.05) / 4, 0, 0, 0.05, h, d, WOOD); const next = luck(41);
    for (let i = 0; i < 5; i++) { const y = i === 0 ? 0.06 : i * (h - 0.04) / 4; k.box(0, y, 0, w, 0.04, d, WOOD); if (i === 4) continue;
      for (let j = 0; j < 4; j++) { const x = -w / 2 + (j + 0.5) * w / 4;
        if (i === 2 && j === 2) k.box(x, y + 0.04, 0.02, 0.24, 0.07, 0.22, DARKMETAL).tube(x, y + 0.11, 0.02, 0.02, 0.02, 0.06, METAL).box(x, y + 0.17, 0.02, 0.28, 0.02, 0.24, "#c8ccd2").tube(x, y + 0.045, 0.13, 0.05, 0.05, 0.02, CREAM, { rx: Math.PI / 2 });  // the scale
        else if (j === 0) for (let m = 0; m < 4; m++) k.box(x, y + 0.04 + m * 0.045, 0, 0.6 - m % 2 * 0.06, 0.04, 0.34, m % 2 ? CREAM : BISQUE);                                                                                 // paper
        else if (i === 1 && j === 3) for (let m = 0; m < 5; m++) k.tube(x - 0.28 + m * 0.14, y + 0.11, -0.2, 0.06, 0.06, 0.4, "#d9b98a", { rx: Math.PI / 2, sides: 8 });
        else { const a = 0.24 + next() * 0.1; carton(k, x - 0.2, y + 0.04, 0, 0.34, a, 0.32); if (next() < 0.8) carton(k, x + 0.2, y + 0.04, 0.02, 0.3, 0.2 + next() * 0.14, 0.3); } } }
  },
  packing(k, { w, h, d }) {
    bench(k, w, h, d); k.box(-0.15, h, 0.02, 0.75, 0.006, 0.55, CREAM, { ry: -0.08 });
    const y = h + 0.006; k.box(-0.15, y, -0.02, 0.42, 0.02, 0.32, CARD); for (const s of [-1, 1]) k.box(-0.15, y, -0.02 + s * 0.16, 0.42, 0.22, 0.015, CARD).box(-0.15 + s * 0.21, y, -0.02, 0.015, 0.22, 0.33, CARD).box(-0.15, y + 0.19, -0.02 + s * 0.23, 0.42, 0.012, 0.13, "#d19b69", { rx: s * 0.5 });
    const next = luck(9); for (let i = 0; i < 10; i++) k.ball(-0.32 + next() * 0.34, y + 0.17 + next() * 0.05, -0.12 + next() * 0.2, 0.05, "#f3ead8", { fine: 0, ry: i });
    k.ring(-0.72, h + 0.03, 0.12, 0.06, 0.025, TAPE, { rx: Math.PI / 2 }); carton(k, 0.62, h, 0, 0.36, 0.26, 0.34);
    for (let i = 0; i < 2; i++) k.box(-0.5 + i * 0.9, 0.3, 0, 0.55, 0.14, 0.4, i ? CARD : CREAM);
  },
  side(k, { w, h, d }) { bench(k, w, h, d); k.tube(0.1, h, -0.5, 0.05, 0.055, 0.13, BLUE).box(0.11, h + 0.08, -0.5, 0.015, 0.16, 0.015, METAL); k.ring(0, h + 0.03, 0.1, 0.07, 0.025, TAPE, { rx: Math.PI / 2 }); for (let i = 0; i < 4; i++) k.box(0, h + i * 0.02, 0.5, 0.42 - i * 0.03, 0.018, 0.3, i % 2 ? BISQUE : CREAM, { ry: i * 0.06 }); },
};
function bench(k, w, h, d) { k.box(0, h - 0.06, 0, w, 0.06, d, TOP).box(0, 0.24, 0, w - 0.08, 0.04, d - 0.08, WOOD); for (const x of [-1, 1]) for (const z of [-1, 1]) k.box(x * (w / 2 - 0.06), 0, z * (d / 2 - 0.06), 0.08, h - 0.06, 0.08, WOOD); }
function low(k, { w, h, d }) {
  k.box(0, h - 0.06, 0, w, 0.06, d, TOP); for (const y of [0.05, 0.43]) k.box(0, y, 0, w - 0.02, 0.04, d - 0.03, WOOD); for (let i = 0; i <= 3; i++) k.box(-w / 2 + 0.03 + i * (w - 0.06) / 3, 0, 0, 0.06, h - 0.06, d - 0.02, WOOD);
  const next = luck(Math.round(w * 700)); for (const y of [0.09, 0.47]) for (let i = 0; i < 9; i++) { const x = -w / 2 + 0.24 + i * (w - 0.48) / 8, c = [BLUE, TERRA, CREAM, "#7f9bc4"][Math.floor(next() * 4)]; if (i % 3 < 2 || next() < 0.4) k.shape([[0.06, 0], [0.12, 0.08], [0.14, 0.13 + next() * 0.06]], x, y, 0, c, 9); }
}

/* Everything in the room. What stands fades one by one; the floor and the rugs never do. */
export function furnish(room, scene) {
  const faders = [];
  for (const one of room.thing) {
    const from = one.from || 0, [a, b, c, d] = one.box || [one.round[0] - one.round[2], one.round[1] - one.round[2], one.round[0] + one.round[2], one.round[1] + one.round[2]];
    const kit = new Kit(), cx = (a + c) / 2, cz = (b + d) / 2, wall = one.kind === "wall", name = one.name || one.kind, h = one.high - (wall ? 0 : from);
    DRAW[one.kind](kit, { w: c - a, h, d: d - b, r: one.round && one.round[2], one, name, cx, cz });
    const materials = {}, group = kit.build(materials, { cast: !wall && one.kind !== "lamp" }); group.position.set(cx, wall ? 0 : from, cz); group.name = name; scene.add(group);
    const box = new THREE.Box3().setFromObject(group);
    faders.push(new Fader(name, group, box, Object.values(materials)));
  }
  const floor = new Kit(), next = luck(1234), planks = ["#8f6248", "#855a42", "#986a4e", "#8b5f45", "#7e553e"];
  const flat = (x0, z0, x1, z1, y, color) => floor.box((x0 + x1) / 2, y - 0.02, (z0 + z1) / 2, x1 - x0, 0.02, z1 - z0, color);
  const boards = (x0, z0, x1, z1) => { flat(x0, z0, x1, z1, -0.012, "#4a2c20"); const n = Math.round((z1 - z0) / 0.2), deep = (z1 - z0) / n; for (let i = 0; i < n; i++) for (let x = x0 - next() * 1.4; x < x1;) { const long = 1.2 + next() * 1.3, a = Math.max(x0, x), b = Math.min(x1, x + long); if (b - a > 0.02) flat(a + 0.005, z0 + i * deep + 0.005, b - 0.005, z0 + (i + 1) * deep - 0.005, 0, planks[Math.floor(next() * 5)]); x += long; } };
  boards(-5.1, -4.1, 5.1, 4.1); boards(5.1, -3.3, 8.9, 2.3);
  flat(-8.9, -3.3, -5.1, 2.3, -0.012, "#5d5c66"); for (let x = -8.85; x < -5.2; x += 0.47) for (let z = -3.25; z < 2.2; z += 0.46) flat(x, z, x + 0.45, z + 0.44, 0, ["#8b8b95", "#80818c", "#94939b"][Math.floor(next() * 3)]);
  const rug = (x, z, w, d, colors) => colors.forEach((c, i) => { const s = [0, 0.09, 0.15, 0.3, 0.36][i]; flat(x - w / 2 + s, z - d / 2 + s, x + w / 2 - s, z + d / 2 - s, 0.008 + i * 0.004, c); });
  rug(0, 2.55, 2.5, 1.95, ["#c79a6b", "#3a4a72", "#c79a6b", "#34436a", "#40517c"]); for (let i = 0; i < 6; i++) floor.box(Math.cos(i * 1.047) * 0.55, 0.012, 2.55 + Math.sin(i * 1.047) * 0.4, 0.22, 0.018, 0.22, i % 2 ? "#c79a6b" : "#b56a4c", { ry: 0.785 }); floor.box(0, 0.012, 2.55, 0.36, 0.019, 0.36, "#d8b483", { ry: 0.785 });
  rug(-1.95, 0.9, 1.9, 1.15, ["#b98d62", "#465c78", "#b98d62", "#3d5270"]); rug(3.2, -0.2, 1.9, 1.2, ["#b98d62", "#465c78", "#b98d62", "#3d5270"]); rug(-6.6, 0.4, 1.5, 0.9, ["#7c2f33", "#94403d", "#7c2f33"]); rug(7.2, 0.9, 2.3, 0.95, ["#b98d62", "#4d5f63", "#b98d62", "#42545a"]);
  const ground = floor.build({}, { cast: false }); ground.name = "floor"; scene.add(ground);
  return faders;
}

/* --- People --- */

const LOOKS = {
  maya: { tall: 1.7, skin: "#9a5a34", hair: "#2b2026", top: "#f0b323", under: "#f6ead0", legs: "#41639f", shoes: "#5a3626", puff: true, earrings: true, jacket: true },
  imani: { tall: 1.72, skin: "#8f5231", hair: "#2f242c", top: "#eedcbb", apron: "#2a5569", legs: "#3e4759", shoes: "#4a3128", puff: true, glasses: "#d9a63a", earrings: true },
  theo: { tall: 1.82, skin: "#dd9a66", hair: "#7d4d2b", top: "#8e3d42", check: "#b9585a", apron: "#d9b284", legs: "#55515e", shoes: "#4a3128", curls: true, beard: true, broad: 1.1 },
  nora: { tall: 1.64, skin: "#e2a273", hair: "#262029", top: "#8b5494", apron: "#ecd0a2", legs: "#33496e", shoes: "#5a3a36", bun: true },
  edith: { tall: 1.58, skin: "#e6ab82", hair: "#c9bec2", top: "#71864f", apron: "#4c4d5b", legs: "#33415c", shoes: "#3d3036", bun: true, glasses: "#5a4630" },
};

/* What they carry, in front of them */
const ITEMS = {
  cup: k => k.tube(0, 0, 0, 0.04, 0.048, 0.1, CREAM, { sides: 8 }), tool: k => k.box(0, -0.02, 0, 0.022, 0.2, 0.022, WOOD).box(0, 0.17, 0, 0.045, 0.09, 0.012, METAL), clay: k => k.ball(0, 0.06, 0, 0.1, CLAY, { sy: 0.8 }),
  pot: k => k.shape([[0.06, 0], [0.1, 0.09], [0.085, 0.17], [0.05, 0.21], [0.06, 0.24]], 0, -0.03, 0, BISQUE, 10), parcel: k => carton(k, 0, -0.02, 0.02, 0.28, 0.16, 0.2), box: k => carton(k, 0, -0.06, 0.06, 0.4, 0.28, 0.3), paper: k => k.box(0, 0, 0.03, 0.34, 0.04, 0.26, CREAM).box(0, 0.04, 0.03, 0.33, 0.01, 0.25, BISQUE),
};

/* A person of ordinary build, with a head and hands a little too large. The middle of the body is at x = z = 0, the face
   looks along +z, and each limb turns at its joint. */
export class Figure {
  constructor(id, scene) {
    const look = LOOKS[id], wide = look.broad || 1, own = {}; this.look = look; this.phase = id.length * 1.7;
    this.group = new THREE.Group(); this.group.name = id; this.body = new THREE.Group(); this.body.scale.setScalar(look.tall / 1.7); this.group.add(this.body);
    const joint = (parent, x, y, z, draw) => { const g = new THREE.Group(); g.position.set(x, y, z); const k = new Kit(); draw(k); g.add(k.build(own)); parent.add(g); return g; };
    const dark = "#" + new THREE.Color(look.top).multiplyScalar(0.72).getHexString();
    this.hips = joint(this.body, 0, 0.86, 0, k => {
      k.tube(0, -0.06, 0, 0.15 * wide, 0.155 * wide, 0.16, look.legs, { sides: 10, sz: 0.7 });
    });
    this.chest = joint(this.hips, 0, 0.08, 0, k => {
      k.tube(0, 0, 0, 0.15 * wide, 0.185 * wide, 0.32, look.top, { sides: 10, sz: 0.66 }).tube(0, 0.32, 0, 0.185 * wide, 0.1, 0.12, look.top, { sides: 10, sz: 0.66 }).tube(0, 0.4, 0, 0.052, 0.05, 0.1, look.skin, { sides: 8 });
      if (look.check) for (const y of [0.05, 0.15, 0.25]) k.tube(0, y, 0, 0.163 * wide + y * 0.1, 0.166 * wide + y * 0.1, 0.028, look.check, { sides: 10, sz: 0.66 });
      if (look.jacket) { k.box(0, 0.02, 0.112, 0.13, 0.33, 0.03, look.under, { rx: 0.05 }).tube(0, -0.08, -0.002, 0.182, 0.172, 0.12, look.top, { sides: 10, sz: 0.72 }).box(0, -0.075, 0.118, 0.12, 0.12, 0.03, look.under); for (const s of [-1, 1]) k.box(s * 0.082, 0.1, 0.125, 0.045, 0.24, 0.02, dark, { rz: s * -0.16, rx: 0.05 }); }
      if (look.apron) {
        k.box(0, 0, 0.115, 0.24 * wide, 0.29, 0.02, look.apron, { rx: 0.06 }); for (const s of [-1, 1]) k.box(s * 0.09 * wide, 0.28, 0.115, 0.03, 0.13, 0.02, look.apron, { rx: -0.45 }).box(s * 0.075, 0.02, -0.118, 0.028, 0.4, 0.015, look.apron, { rz: s * 0.16 });
        k.tube(0, -0.06, 0, 0.168 * wide, 0.16 * wide, 0.07, look.apron, { sides: 10, sz: 0.74 }).box(0, -0.05, -0.128, 0.09, 0.05, 0.02, look.apron);
      }
    });
    if (look.apron) this.skirt = joint(this.hips, 0, 0.03, 0.115, k => k.box(0, -0.42, 0, 0.32 * wide, 0.42, 0.018, look.apron).box(0, -0.2, 0.012, 0.18, 0.11, 0.012, "#" + new THREE.Color(look.apron).multiplyScalar(0.78).getHexString()));
    this.head = joint(this.chest, 0, 0.47, 0.005, k => {
      const { skin, hair } = look, shade = "#" + new THREE.Color(skin).multiplyScalar(0.7).getHexString();
      k.ball(0, 0.135, 0, 0.13, skin, { fine: 2, sx: 0.84, sy: 1.08, sz: 0.94 }).box(0, 0.0, 0.03, 0.1, 0.06, 0.1, skin);
      k.box(0, 0.105, 0.115, 0.026, 0.045, 0.03, shade).box(0, 0.058, 0.108, 0.05, 0.01, 0.015, "#8c4438"); for (const s of [-1, 1]) k.box(s * 0.045, 0.142, 0.112, 0.024, 0.026, 0.01, "#1f1a20").box(s * 0.045, 0.18, 0.108, 0.042, 0.01, 0.014, hair).ball(s * 0.11, 0.125, 0, 0.026, skin, { fine: 0 });
      k.ball(0, 0.165, -0.018, 0.137, hair, { fine: 2, sx: 0.88, sy: 0.94, sz: 0.92 }).ball(0, 0.235, 0.02, 0.096, hair, { fine: 1, sy: 0.6, sx: 1.1, sz: 1.05 });
      if (look.puff) for (const [x, y, z, r] of [[0, 0.36, -0.02, 0.115], [0.08, 0.33, 0, 0.08], [-0.08, 0.33, 0, 0.08], [0, 0.33, 0.06, 0.075], [0, 0.32, -0.09, 0.08], [0.05, 0.39, -0.03, 0.07], [-0.05, 0.4, 0, 0.07]]) k.ball(x, y, z, r, hair, { ry: x * 9 });
      if (look.bun) k.ball(0, 0.32, -0.05, 0.07, hair).ring(0, 0.28, -0.045, 0.045, 0.012, look.top, { rx: Math.PI / 2 });
      if (look.curls) for (let i = 0; i < 16; i++) k.ball(Math.cos(i * 2.4) * 0.105 * Math.sqrt(i / 16 + 0.1), 0.275 - i * 0.0055, Math.sin(i * 2.4) * 0.115 * Math.sqrt(i / 16 + 0.1) - 0.008, 0.043, hair, { fine: 0, ry: i });
      if (look.beard) k.ball(0, 0.045, 0.045, 0.085, hair, { fine: 1, sy: 0.72, sx: 1.05 }).box(0, 0.076, 0.113, 0.075, 0.014, 0.02, hair).box(0, 0.06, 0.122, 0.04, 0.01, 0.012, "#9c5a48");
      if (look.glasses) { for (const s of [-1, 1]) k.ring(s * 0.046, 0.142, 0.122, 0.03, 0.0055, look.glasses).box(s * 0.098, 0.146, 0.065, 0.006, 0.008, 0.11, look.glasses); k.box(0, 0.144, 0.124, 0.03, 0.007, 0.007, look.glasses); }
      if (look.earrings) for (const s of [-1, 1]) k.ball(s * 0.118, 0.082, 0.005, 0.018, "#f3c13a", { fine: 0 });
    });
    this.arms = [-1, 1].map(s => {
      const upper = joint(this.chest, s * 0.2 * wide, 0.355, 0, k => k.ball(0, -0.005, 0, 0.054, look.top).tube(0, -0.27, 0, 0.042, 0.054, 0.27, look.top, { sides: 8 }));
      const lower = joint(upper, 0, -0.27, 0, k => { k.ball(0, 0, 0, 0.043, look.top).tube(0, -0.2, 0, 0.034, 0.042, 0.2, look.apron ? look.skin : look.top, { sides: 8 }); if (!look.apron) k.tube(0, -0.215, 0, 0.041, 0.041, 0.03, dark, { sides: 8 });
        k.ball(0, -0.27, 0.005, 0.058, look.skin, { sx: 0.62, sy: 1.2, sz: 0.95 }).box(-s * 0.03, -0.275, 0.03, 0.024, 0.055, 0.026, look.skin, { rx: -0.4 }); });
      return { upper, lower, side: s };
    });
    this.legs = [-1, 1].map(s => {
      const upper = joint(this.body, s * 0.085 * wide, 0.86, 0, k => k.tube(0, -0.42, 0, 0.06, 0.083, 0.44, look.legs, { sides: 8 }));
      const lower = joint(upper, 0, -0.42, 0, k => k.ball(0, 0, 0, 0.06, look.legs, { fine: 0 }).tube(0, -0.36, 0, 0.05, 0.061, 0.36, look.legs, { sides: 8 }).box(0, -0.44, 0.035, 0.09, 0.085, 0.235, look.shoes).box(0, -0.44, 0.035, 0.095, 0.022, 0.245, "#2e2220"));
      return { upper, lower };
    });
    this.items = Object.fromEntries(Object.entries(ITEMS).map(([name, draw]) => { const k = new Kit(); draw(k); const g = k.build(own); g.position.set(0, 0.1, 0.33); g.visible = false; this.chest.add(g); return [name, g]; }));
    scene.add(this.group); this.fader = new Fader(id, this.group, new THREE.Box3(), Object.values(own)); this.arm = [0, 0, 0, 0]; this.swing = 0;
  }

  /* Where they are and what they do. `walked` is in meters, so feet keep up with the floor. */
  pose({ x, z, yaw, walked, moving, carries }, task, time, seconds, calm) {
    this.group.position.set(x, 0, z); this.group.rotation.y = yaw;
    this.fader.box.min.set(x - 0.24, 0, z - 0.24); this.fader.box.max.set(x + 0.24, this.look.tall + 0.15, z + 0.24);
    this.swing += ((moving ? 1 : 0) - this.swing) * (calm ? 1 : Math.min(1, seconds * 10));
    const step = walked * Math.PI / 0.72 / (this.look.tall / 1.7), s = Math.sin(step) * this.swing, t = calm ? 0 : time + this.phase, busy = calm ? 0 : 1;
    this.legs.forEach(({ upper, lower }, i) => { const q = i ? s : -s, lift = Math.max(0, Math.cos(step) * (i ? 1 : -1)) * this.swing; upper.rotation.x = -q * 0.52; lower.rotation.x = lift * 0.85 + 0.05; });
    this.body.position.y = -0.03 * Math.abs(s); this.chest.rotation.y = s * 0.1; this.hips.rotation.y = -s * 0.06;
    if (this.skirt) this.skirt.rotation.x = -Math.abs(s) * 0.42 - 0.03;
    // Shoulder and elbow, first left and then right; negative is forward
    let want = [s * 0.5, -0.25, -s * 0.5, -0.25], lean = 0, nod = 0;
    const w = Math.sin(t * 2.6) * busy, v = Math.sin(t * 2.6 + 2) * busy;
    if (carries) want = [-0.45, -1.15, -0.45, -1.15];
    else if (task === "shape") { want = [-0.62 + w * 0.05, -0.75 + v * 0.08, -0.62 + v * 0.05, -0.75 + w * 0.08]; lean = 0.16; nod = 0.32; }
    else if (task === "rinse") { want = [-0.7 + w * 0.09, -0.72 - w * 0.09, -0.7 - w * 0.09, -0.72 + w * 0.09]; lean = 0.14; nod = 0.34; }
    else if (task === "pack") { want = [-0.68 + w * 0.08, -0.7, -0.6 + v * 0.1, -0.85 + v * 0.1]; lean = 0.13; nod = 0.32; }
    else if (task === "reach") { want = [-0.2, -0.35, -1.0 + w * 0.06, -0.45]; lean = 0.08; nod = 0.12; }
    else if (task === "look") { want = [0.05, -0.2, 0.05, -0.2]; lean = 0.12; nod = 0.2; }
    const part = calm ? 1 : Math.min(1, seconds * 10);
    [...want, lean, nod].forEach((to, i) => { this.arm[i] = (this.arm[i] || 0) + (to - (this.arm[i] || 0)) * part; });
    const [a, b, c, d, bend, down] = this.arm, near = carries ? 0.16 : 0.1;
    this.arms[0].upper.rotation.set(a, 0, -0.07 + (a < -0.3 && !moving || carries ? near : 0)); this.arms[0].lower.rotation.x = b; this.arms[1].upper.rotation.set(c, 0, 0.07 - (c < -0.3 && !moving || carries ? near : 0)); this.arms[1].lower.rotation.x = d;
    this.chest.rotation.x = bend + Math.sin(t * 1.5) * 0.008 * busy; this.head.rotation.x = down - bend * 0.4;
    for (const [name, one] of Object.entries(this.items)) one.visible = name === carries;
  }
}
