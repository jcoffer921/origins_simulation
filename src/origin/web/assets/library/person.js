import { behind } from "./picture.js";
import { HIGH, UP, WIDE } from "./figures.js";
let made = 0;

/* Somebody on the screen, cut where something stands in front of them */
export class Person {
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
