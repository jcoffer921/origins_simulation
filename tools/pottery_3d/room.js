/* The page: light, the two looks, keys and mouse. Who goes where is in walk.js, the camera in eye.js, the shapes in models.js. */
import * as THREE from "./three/three.module.min.js";
import { Crowd, Walker } from "./walk.js";
import { Eye, points } from "./eye.js";
import { Figure, furnish } from "./models.js";

const ROWS = 360;  // about as many lines of squares in the pixel-styled look
const KEYS = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const canvas = document.getElementById("room"), quiet = matchMedia("(prefers-reduced-motion: reduce)"), held = new Set();
const room = await (await fetch("/room")).json();
const WAY = { front: 0, right: Math.PI / 2, back: Math.PI, left: -Math.PI / 2 };

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.NoToneMapping;
const scene = new THREE.Scene(); scene.background = new THREE.Color("#1d1730");
const camera = new THREE.PerspectiveCamera(40, 16 / 9, 0.3, 60);

/* Warm evening light. Only the low sun casts shadows; the lamps and the kiln just glow. Nothing is above the
   rooms, and walls cast no shadow, so that no room lies in the dark. */
scene.add(new THREE.HemisphereLight("#e6d6d2", "#6d5f86", 1.95));
const sun = new THREE.DirectionalLight("#ffd3a0", 2.1); sun.position.set(-7, 11, 7.5); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -10.5, right: 10.5, top: 7.5, bottom: -7.5, near: 2, far: 28 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2.5; scene.add(sun);
for (const [x, y, z, color, strength, reach] of [[-2.4, 2.15, -0.7, "#ffbf78", 3, 5], [0.6, 2.15, -0.7, "#ffbf78", 3, 5], [3, 2.15, 0.6, "#ffbf78", 3, 5], [-7.5, 1.7, -1.9, "#ff9a50", 4.5, 4.5], [7, 2.2, -0.9, "#ffbf78", 2.6, 4.5]]) {
  const glow = new THREE.PointLight(color, strength, reach, 1.6); glow.position.set(x, y, z); scene.add(glow);
}

const faders = furnish(room, scene), crowd = new Crowd(room);
const me = { x: room.player.at[0], z: room.player.at[1], yaw: WAY[room.player.way], walked: 0, moving: false, carries: "" };
const walker = new Walker(crowd, me), eye = new Eye(me), maya = new Figure("maya", scene), figures = {};
for (const p of crowd.people) { figures[p.id] = new Figure(p.id, scene); faders.push(figures[p.id].fader); }
const mark = new THREE.Mesh(new THREE.RingGeometry(0.13, 0.19, 20), new THREE.MeshBasicMaterial({ color: "#ffd98a", transparent: true, opacity: 0.8, depthWrite: false }));
mark.rotation.x = -Math.PI / 2; mark.position.y = 0.035; mark.name = "where she is going"; mark.visible = false; scene.add(mark);

/* --- The two looks: the same scene, drawn small and enlarged with sharp edges, or as it is --- */

const small = new THREE.WebGLRenderTarget(16, 9, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(16, 9) });
const sheet = new THREE.Scene(), flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const enlarge = new THREE.ShaderMaterial({
  uniforms: { picture: { value: small.texture }, depth: { value: small.depthTexture }, size: { value: new THREE.Vector2() }, square: { value: 1 }, range: { value: new THREE.Vector2(camera.near, camera.far) } },
  vertexShader: "void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }",
  // Squares, fewer colors, and a dark line where something stands out from what is behind it
  fragmentShader: `uniform sampler2D picture; uniform highp sampler2D depth; uniform vec2 size, range; uniform float square;
    float far(ivec2 at) { float d = texelFetch(depth, clamp(at, ivec2(0), ivec2(size) - 1), 0).r; return range.x * range.y / (range.y - d * (range.y - range.x)); }
    void main() { ivec2 at = ivec2(floor(gl_FragCoord.xy / square)); gl_FragColor = vec4(texelFetch(picture, at, 0).rgb, 1.0);
      #include <colorspace_fragment>
      gl_FragColor.rgb = floor(gl_FragColor.rgb * 40.0 + 0.5) / 40.0;
      float here = far(at), across = far(at + ivec2(1, 0)) + far(at - ivec2(1, 0)) - 2.0 * here, down = far(at + ivec2(0, 1)) + far(at - ivec2(0, 1)) - 2.0 * here;
      if (max(across, down) > 0.16) gl_FragColor.rgb *= 0.42; }`, depthTest: false, depthWrite: false });
const cover = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), enlarge); cover.frustumCulled = false; sheet.add(cover);

const trial = window.trial = { THREE, room, Crowd, crowd, me, eye, faders, scene, camera, renderer, figures, maya: maya.group, look: "pixel", square: 1, paused: false, ready: false, frames: null };

function size() {
  const scale = Math.min(devicePixelRatio, 2), w = Math.round(innerWidth * scale), h = Math.round(innerHeight * scale);
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  trial.square = Math.max(2, Math.round(h / ROWS)); small.setSize(Math.ceil(w / trial.square), Math.ceil(h / trial.square));
  enlarge.uniforms.size.value.set(small.width, small.height); enlarge.uniforms.square.value = trial.square;
}
trial.draw = () => {
  if (trial.look === "clean") { renderer.setRenderTarget(null); renderer.render(scene, camera); return; }
  const { width, height } = canvas, w = small.width * trial.square, h = small.height * trial.square;
  camera.setViewOffset(width, height, 0, height - h, w, h);  // whole squares, also when the window is not a multiple of them
  renderer.setRenderTarget(small); renderer.render(scene, camera); camera.clearViewOffset();
  renderer.setRenderTarget(null); renderer.render(sheet, flat);
};

/* --- One moment --- */

trial.move = (dx, dz, seconds) => walker.move(dx, dz, seconds);
trial.walk = seconds => walker.follow(seconds);
trial.go = (x, z) => walker.go(x, z);
trial.place = (x, z) => { me.x = x; me.z = z; walker.path = []; walker.to = null; };
Object.defineProperty(trial, "path", { get: () => walker.path });

function look(seconds, calm) {
  eye.step(seconds, me, calm); const at = eye.place(); camera.position.set(at.x, at.y, at.z); camera.lookAt(at.to.x, at.to.y, at.to.z); camera.updateMatrixWorld();
}
function show(seconds, calm) {
  time += seconds;
  maya.pose(me, "stand", time, seconds, calm); for (const p of crowd.people) figures[p.id].pose(p, crowd.task(p), time, seconds, calm);
  look(seconds, calm); const spots = points(me, eye.yaw); for (const one of faders) one.step(seconds, camera.position, spots, calm);
  mark.visible = Boolean(walker.to); if (walker.to) mark.position.set(walker.to.x, 0.035, walker.to.z);
}
let time = 0, last = 0;
trial.tick = seconds => {
  const calm = quiet.matches; let right = 0, up = 0;
  for (const code of held) { if (KEYS[code]) { right += KEYS[code][0]; up += KEYS[code][1]; } }
  if (eye.free) eye.turn((held.has("KeyE") - held.has("KeyQ")) * 1.7 * seconds); eye.height((held.has("KeyR") - held.has("KeyF")) * 0.6 * seconds);
  if (right || up) { walker.path = []; walker.to = null; walker.move(...eye.way(Math.sign(right), Math.sign(up)), seconds); } else walker.follow(seconds);
  crowd.step(seconds, me, calm); show(seconds, calm);
};
trial.settle = () => show(1, true);  // as if everything had finished moving
trial.screen = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x + 1) / 2 * innerWidth, (1 - p.y) / 2 * innerHeight]; };

function frame(now) {
  requestAnimationFrame(frame);
  const past = now - last; last = now; if (trial.paused) return;
  const start = performance.now(); trial.tick(Math.min(0.05, past / 1000)); trial.draw();
  if (trial.frames) trial.frames.push([past, performance.now() - start]);
}

/* --- Keys and mouse --- */

const say = () => {
  document.getElementById("turning").textContent = eye.free ? "turning freely" : "quarter turns";
  document.getElementById("look").textContent = trial.look === "pixel" ? "pixel-styled" : "clean";
};
const ONCE = {
  KeyC: () => eye.switch(), KeyL: () => { trial.look = trial.look === "pixel" ? "clean" : "pixel"; }, KeyH: () => { const keys = document.getElementById("keys"); keys.hidden = !keys.hidden; },
  KeyQ: () => { if (!eye.free) eye.quarter(-1); }, KeyE: () => { if (!eye.free) eye.quarter(1); },
};
addEventListener("keydown", event => {
  if (event.ctrlKey || event.altKey || event.metaKey) return;
  if (KEYS[event.code]) event.preventDefault();
  held.add(event.code); if (!event.repeat && ONCE[event.code]) { ONCE[event.code](); say(); }
});
addEventListener("keyup", event => held.delete(event.code));
addEventListener("blur", () => { held.clear(); turning = null; });

let rolled = 0, rolledAt = 0;
addEventListener("wheel", event => {  // one notch is one step; a touchpad sends many small ones
  event.preventDefault(); if (event.ctrlKey) return;
  const now = performance.now(), by = event.deltaY * (event.deltaMode ? 33 : 1); if (now - rolledAt > 250 || Math.sign(by) !== Math.sign(rolled)) rolled = 0; rolledAt = now;
  rolled += by; if (Math.abs(rolled) >= 60) { eye.wheel(Math.sign(rolled)); rolled = 0; }
}, { passive: false });

let turning = null;
canvas.addEventListener("pointerdown", event => { canvas.focus(); if (event.button === 2) { turning = [event.clientX, event.clientY]; canvas.setPointerCapture(event.pointerId); } else if (event.button === 0) click(event); });
canvas.addEventListener("pointermove", event => { if (!turning) return; eye.drag(event.clientX - turning[0], event.clientY - turning[1]); turning = [event.clientX, event.clientY]; });
for (const kind of ["pointerup", "pointercancel"]) canvas.addEventListener(kind, event => { if (kind === "pointercancel" || event.button === 2) turning = null; });
addEventListener("contextmenu", event => event.preventDefault());

/* To the place on the floor under the pointer, or next to the thing that was clicked. */
const ray = new THREE.Raycaster();
function click(event) {
  ray.setFromCamera(new THREE.Vector2(event.clientX / innerWidth * 2 - 1, 1 - event.clientY / innerHeight * 2), camera);
  const hit = ray.intersectObjects([scene.getObjectByName("floor"), ...faders.filter(f => f.opacity > 0.5).map(f => f.object)])[0]
    || { point: ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), new THREE.Vector3()) };
  if (hit.point) walker.go(hit.point.x, hit.point.z);
}

/* Everything is drawn once thin and once whole, in both looks, so that nothing has to be prepared while playing. */
addEventListener("resize", size); size(); say();
for (const opacity of [0.5, 1]) for (const one of ["clean", "pixel"]) { trial.look = one; for (const f of faders) f.show(opacity); show(0, true); trial.draw(); }
time = 0; canvas.focus(); trial.ready = true; requestAnimationFrame(now => { last = now; frame(now); });
