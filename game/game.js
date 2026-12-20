/* لعبة الأذكار — صدى الجمهورية
   مشهد ثلاثي الأبعاد خفيف، تحكم باللمس والكيبورد، أذكار من ملف adhkar.json
   الأطوار: حر (شغّال) + تحدّي الأذكار (شغّال) + سباق/مطاردة (جاهزين للإضافة بعدين) */
import * as THREE from './vendor/three.module.min.js';

const $ = (id) => document.getElementById(id);
const el = {
  canvas: $('scene'), hud: $('hud'), starCount: $('starCount'), pointCount: $('pointCount'),
  dhikrCount: $('dhikrCount'), muteBtn: $('muteBtn'), muteIco: $('muteIco'), homeBtn: $('homeBtn'),
  homeLabel: $('homeLabel'), actionBtn: $('actionBtn'), controls: $('controls'), toast: $('toast'),
  card: $('card'), cardTitle: $('cardTitle'), cardText: $('cardText'), cardSource: $('cardSource'),
  cardTip: $('cardTip'), cardOk: $('cardOk'), cardReplay: $('cardReplay'),
  exitBtn: $('exitBtn'), clockText: $('clockText'), clockPill: $('clockPill'),
  prayerBar: $('prayerBar'), prayerText: $('prayerText'), prayerGo: $('prayerGo'), prayerLater: $('prayerLater'),
  prayerStop: $('prayerStop'), prayerGoNow: $('prayerGoNow'),
  prayerDone: $('prayerDone'), prayerDoneTitle: $('prayerDoneTitle'), prayerDoneText: $('prayerDoneText'),
  prayerDoneOk: $('prayerDoneOk'),
  start: $('start'), intro: $('intro'), introTitle: $('introTitle'), introList: $('introList'),
  introStart: $('introStart'), introBack: $('introBack'),
  quiz: $('quiz'), qProgress: $('qProgress'), qScore: $('qScore'), qBarFill: $('qBarFill'),
  qText: $('qText'), qOptions: $('qOptions'), quizExit: $('quizExit'),
  result: $('result'), resTitle: $('resTitle'), resText: $('resText'),
  resAgain: $('resAgain'), resHome: $('resHome'), fade: $('fade'),
};

const AR_D = '٠١٢٣٤٥٦٧٨٩';
const ar = (n) => String(n).split('').map((c) => (/\d/.test(c) ? AR_D[+c] : c)).join('');
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const shuffle = (arr) => { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const HQ = /[?&]hq=1/.test(location.search);
const LOW_Q = /[?&]low=1/.test(location.search);

/* ------------------------------------------------------------------ */
/* renderer                                                            */
/* ------------------------------------------------------------------ */
const renderer = new THREE.WebGLRenderer({ canvas: el.canvas, antialias: true, powerPreference: 'high-performance' });
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
let pixelCap = 1.75;
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, pixelCap));

const world = new THREE.Scene();
const SKY = 0x9ed4f2;
(function skyGradient() {
  const c = document.createElement('canvas');
  c.width = 8; c.height = 256;
  const g = c.getContext('2d');
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0, '#3f86c9');
  grad.addColorStop(0.45, '#8cc6e8');
  grad.addColorStop(0.72, '#cfe6f2');
  grad.addColorStop(1, '#e9f0e2');
  g.fillStyle = grad; g.fillRect(0, 0, 8, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  world.background = tex;
})();
world.fog = new THREE.Fog(SKY, 70, 150);

const cam = new THREE.PerspectiveCamera(70, 1, 0.5, 260);
cam.position.set(0, 5, 10);

const room = new THREE.Scene();
room.background = new THREE.Color(0xd9cdb6);
const roomCam = new THREE.PerspectiveCamera(60, 1, 0.1, 80);
roomCam.position.set(0, 3.1, 8.8);
roomCam.lookAt(0, 1.35, -2.6);

const hemi = new THREE.HemisphereLight(0xffffff, 0x7fa06a, 1.25);
world.add(hemi);
const sun = new THREE.DirectionalLight(0xfff2d8, 2.0);
sun.position.set(28, 46, 18);
const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(3.4, 12, 10), new THREE.MeshBasicMaterial({ color: 0xfff3c4, fog: false }));
world.add(sunDisc);
function placeSun() {
  const t = ((clockMin % 1440) / 1440) * Math.PI * 2 - Math.PI / 2;
  const x = Math.cos(t) * 120, y = Math.sin(t) * 95, z = 40;
  sunDisc.position.set(x, Math.max(y, -20), z);
  sun.position.set(x * 0.4 + 20, Math.max(y, 12) + 10, z * 0.4 + 20);
  const day = y > 0;
  sun.intensity = day ? 2.0 : 0.35;
  hemi.intensity = day ? 1.25 : 0.55;
}
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
sun.shadow.camera.left = -60; sun.shadow.camera.right = 60;
sun.shadow.camera.top = 60; sun.shadow.camera.bottom = -60;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 160;
sun.shadow.bias = -0.0012;
world.add(sun);

room.add(new THREE.HemisphereLight(0xfff6e0, 0x404a60, 1.6));
const roomLamp = new THREE.PointLight(0xffe6b0, 12, 18, 2);
roomLamp.position.set(0, 3.2, 1.2);
room.add(roomLamp);

/* ------------------------------------------------------------------ */
/* materials + helpers                                                 */
/* ------------------------------------------------------------------ */
const matCache = new Map();
function mat(color, opts = {}) {
  const key = color + '|' + JSON.stringify(opts);
  if (!matCache.has(key)) matCache.set(key, new THREE.MeshStandardMaterial({ color, roughness: 0.88, metalness: 0.02, ...opts }));
  return matCache.get(key);
}
/* ------------------------------------------------------------------ */
/* world                                                               */
/* ------------------------------------------------------------------ */
const ROADS = [-60, -30, 0, 30, 60];
const ROAD_HALF = 4;
const WORLD_R = 72;

const ground = new THREE.Mesh(new THREE.PlaneGeometry(210, 210), mat(0x8fc96a));
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
world.add(ground);

/* ---------- merged static geometry (few draw calls) ---------- */
function mergeParts(parts) {
  const pos = [], nor = [], col = [];
  const c = new THREE.Color();
  for (const p of parts) {
    const g = p.geo;
    if (p.matrix) g.applyMatrix4(p.matrix);
    const ng = g.index ? g.toNonIndexed() : g;
    const pa = ng.attributes.position.array, na = ng.attributes.normal.array;
    c.set(p.color);
    for (let i = 0; i < pa.length; i += 3) {
      pos.push(pa[i], pa[i + 1], pa[i + 2]);
      nor.push(na[i], na[i + 1], na[i + 2]);
      col.push(c.r, c.g, c.b);
    }
    g.dispose();
    if (ng !== g) ng.dispose();
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  return geo;
}
const solidParts = [];
const glowParts = [];
const solidMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, metalness: 0.02 });
const glowMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.35, emissive: 0x1a1a1a });
function push(list, geo, color, x, y, z, ry = 0) {
  const m = new THREE.Matrix4().makeRotationY(ry);
  m.setPosition(x, y, z);
  list.push({ geo, color, matrix: m });
}
const box = (list, color, x, y, z, w, h, d, ry = 0) => push(list, new THREE.BoxGeometry(w, h, d), color, x, y, z, ry);
const cyl = (list, color, x, y, z, r, h, ry = 0) => push(list, new THREE.CylinderGeometry(r, r, h, 10), color, x, y, z, ry);
const cone = (list, color, x, y, z, r, h, ry = 0, seg = 7) => push(list, new THREE.ConeGeometry(r, h, seg), color, x, y, z, ry);
const sph = (list, color, x, y, z, r) => push(list, new THREE.SphereGeometry(r, 12, 8), color, x, y, z, 0);
const colliders = [];
const addCollider = (x, z, w, d) => colliders.push({ minX: x - w / 2, maxX: x + w / 2, minZ: z - d / 2, maxZ: z + d / 2 });

/* roads */
ROADS.forEach((v) => {
  box(solidParts, 0x4b5158, v, 0.06, 0, ROAD_HALF * 2, 0.08, 210);
  box(solidParts, 0x4b5158, 0, 0.06, v, 210, 0.08, ROAD_HALF * 2);
});

/* houses */
const HOME = { x: -15.5, z: -14, doorZ: -11 };
function house(x, z, rot, wallColor, roofColor, opts = {}) {
  const w = opts.w || 6, d = opts.d || 6, h = opts.h || 4;
  const cos = Math.cos(rot), sin = Math.sin(rot);
  box(solidParts, wallColor, x, h / 2, z, w, h, d, rot);
  push(solidParts, new THREE.ConeGeometry(Math.max(w, d) * 0.78, 2.3, 4), roofColor, x, h + 1.15, z, rot + Math.PI / 4);
  const dx = x + sin * (d / 2 + 0.06), dz = z + cos * (d / 2 + 0.06);
  box(solidParts, opts.doorColor || 0x7a4b2a, dx, 1.25, dz, 1.5, 2.5, 0.25, rot);
  const wx1 = x + cos * (-w * 0.3) + sin * (d / 2 + 0.05);
  const wz1 = z - sin * (-w * 0.3) + cos * (d / 2 + 0.05);
  const wx2 = x + cos * (w * 0.3) + sin * (d / 2 + 0.05);
  const wz2 = z - sin * (w * 0.3) + cos * (d / 2 + 0.05);
  box(glowParts, 0xbfe6ff, wx1, h * 0.62, wz1, 1.2, 1.2, 0.14, rot);
  box(glowParts, 0xbfe6ff, wx2, h * 0.62, wz2, 1.2, 1.2, 0.14, rot);
  const swap = Math.abs(sin) > 0.5;
  addCollider(x, z, swap ? d : w, swap ? w : d);
}
const WALLS = [0xf7efe0, 0xcfe6f7, 0xf7d9c4, 0xd8f0d0, 0xf7e9a8, 0xe9d5f7, 0xf3e6cf];
const ROOFS = [0xb4553f, 0x8d5a3b, 0x5b7fa6, 0x9c5b3f];
house(HOME.x, HOME.z, 0, 0xf7efe0, 0xb4553f, { doorColor: 0xc9a227 });
const BLOCKS = [];
[-45, -15, 15, 45].forEach((cx) => [-45, -15, 15, 45].forEach((cz) => BLOCKS.push([cx, cz])));
let hi = 0;
BLOCKS.forEach(([cx, cz], bi) => {
  const isHome = cx === -15 && cz === -15;
  const isMosque = cx === 15 && cz === 15;
  const isStation = cx === -15 && cz === 15;
  if (isHome) {
    house(cx + 6.5, cz - 2, Math.PI / 2, WALLS[1], ROOFS[2]);
    return;
  }
  if (isMosque || isStation) return;
  house(cx - 5, cz - 4.5, 0, WALLS[hi++ % WALLS.length], ROOFS[hi % ROOFS.length]);
  house(cx + 5, cz + 4.5, Math.PI, WALLS[hi++ % WALLS.length], ROOFS[hi % ROOFS.length]);
});

/* trees + lamps */
[[-9, -6.5], [-21.5, -6.5], [11.5, -6.5], [19.5, -6.5], [-9, 6.5], [-21.5, 6.5], [11.5, 6.5], [19.5, 6.5],
 [-39, -6.5], [-51, -6.5], [39, -6.5], [51, -6.5], [-39, 6.5], [51, 6.5],
 [-6.5, -39], [-6.5, -51], [6.5, -39], [6.5, 39], [-6.5, 39], [6.5, 51]].forEach(([x, z], i) => {
  const s = 0.9 + (i % 3) * 0.12;
  cyl(solidParts, 0x8a5a3b, x, 0.85 * s, z, 0.28 * s, 1.7 * s);
  for (let k = 0; k < 3; k++) cone(solidParts, k % 2 ? 0x3f8a3d : 0x4f9d4a, x, (1.6 + k * 0.85) * s, z, (1.55 - k * 0.36) * s, 1.7 * s, k * 0.5);
  addCollider(x, z, 1.0, 1.0);
});
[[-5.5, -5.5], [5.5, -5.5], [-5.5, 5.5], [5.5, 5.5], [-26.5, 0], [26.5, 0], [-5.5, 26.5], [5.5, -26.5], [-35.5, 0], [35.5, 0]].forEach(([x, z]) => {
  cyl(solidParts, 0x3b4148, x, 2.1, z, 0.1, 4.2);
  sph(glowParts, 0xffe08a, x, 4.25, z, 0.28);
});

/* mosque */
const MOSQUE = { x: 15, z: 8.5, doorZ: 4.5 };
(function buildMosque() {
  box(solidParts, 0xf3ead6, MOSQUE.x, 2.6, MOSQUE.z, 11, 5.2, 10);
  sph(solidParts, 0x2f8f6f, MOSQUE.x, 5.2, MOSQUE.z, 4.2);
  box(solidParts, 0x2f8f6f, MOSQUE.x, 5.6, MOSQUE.z, 11.2, 0.5, 10.2);
  cyl(solidParts, 0xf3ead6, MOSQUE.x + 6, 7.5, MOSQUE.z - 3.5, 1.0, 15);
  sph(solidParts, 0xc9a227, MOSQUE.x + 6, 15.2, MOSQUE.z - 3.5, 1.25);
  box(solidParts, 0xc9a227, MOSQUE.x, 2.4, MOSQUE.z - 5.1, 3.2, 4.8, 0.3);
  box(glowParts, 0xfff0c0, MOSQUE.x, 3.4, MOSQUE.z - 5.0, 2.2, 2.6, 0.12);
  [-3.6, 3.6].forEach((dx) => box(glowParts, 0x9fd8ff, MOSQUE.x + dx, 3.2, MOSQUE.z - 5.05, 1.4, 2.0, 0.12));
  addCollider(MOSQUE.x, MOSQUE.z, 11, 10);
})();
const mosqueBeam = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 22, 12, 1, true),
  new THREE.MeshBasicMaterial({ color: 0xffd54a, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false }));
mosqueBeam.position.set(MOSQUE.x, 11, MOSQUE.z);
world.add(mosqueBeam);
const mosqueRing = new THREE.Mesh(new THREE.TorusGeometry(2.6, 0.16, 8, 28),
  new THREE.MeshStandardMaterial({ color: 0xf2d472, emissive: 0xc9a227, emissiveIntensity: 1 }));
mosqueRing.rotation.x = -Math.PI / 2;
mosqueRing.position.set(MOSQUE.x, 0.12, MOSQUE.doorZ - 1.4);
world.add(mosqueRing);

/* vehicle station */
const STATION = { x: -15, z: 9 };
(function buildStation() {
  box(solidParts, 0x9aa0a6, STATION.x, 0.07, STATION.z, 16, 0.06, 12);
  box(solidParts, 0x8d939a, STATION.x, 0.1, STATION.z - 5.6, 16, 0.1, 0.5);
  box(solidParts, 0x2f6bd8, STATION.x - 6.6, 2.4, STATION.z - 4.6, 0.35, 4.8, 0.35);
  box(solidParts, 0x2f6bd8, STATION.x + 6.6, 2.4, STATION.z - 4.6, 0.35, 4.8, 0.35);
  box(solidParts, 0xf2d472, STATION.x, 5, STATION.z - 4.6, 13.6, 1.6, 0.4);
  box(glowParts, 0x0a1a33, STATION.x, 5, STATION.z - 4.35, 12.4, 1.1, 0.1);
})();
const homeRing = new THREE.Mesh(new THREE.TorusGeometry(1.55, 0.14, 8, 26),
  new THREE.MeshStandardMaterial({ color: 0xf2d472, emissive: 0xc9a227, emissiveIntensity: 0.9 }));
homeRing.rotation.x = -Math.PI / 2;
homeRing.position.set(HOME.x, 0.12, HOME.z + 4.6);
world.add(homeRing);
const homeArrow = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.7, 4), mat(0xf2d472, { emissive: 0x6b5310, emissiveIntensity: 0.5 }));
homeArrow.position.set(HOME.x, 8.6, HOME.doorZ + 0.2);
homeArrow.rotation.x = Math.PI;
world.add(homeArrow);

const solidMesh = new THREE.Mesh(mergeParts(solidParts), solidMat);
solidMesh.castShadow = true; solidMesh.receiveShadow = true;
world.add(solidMesh);
const glowMesh = new THREE.Mesh(mergeParts(glowParts), glowMat);
world.add(glowMesh);

/* stars */
const starGeo = new THREE.OctahedronGeometry(0.55, 0);
const starMat = new THREE.MeshStandardMaterial({ color: 0xffd54a, emissive: 0xd39a00, emissiveIntensity: 0.85, roughness: 0.3, metalness: 0.3 });
const STAR_POS = [
  [-30, -45], [-30, -15], [-30, 15], [-30, 45],
  [0, -45], [0, -15], [0, 15], [0, 45],
  [30, -45], [30, -15], [30, 15], [30, 45],
  [-60, 0], [60, 0], [-45, 0], [45, 0],
  [-15, -30], [15, -30], [-15, 30], [15, 30],
];
const stars = STAR_POS.map(([x, z], i) => {
  const m = new THREE.Mesh(starGeo, starMat);
  m.position.set(x, 1.15, z);
  m.userData.spin = 1.4 + (i % 4) * 0.25;
  m.userData.base = 1.15;
  m.userData.taken = false;
  world.add(m);
  return m;
});

/* ------------------------------------------------------------------ */
/* car + avatar                                                        */
/* ------------------------------------------------------------------ */
function buildCar() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.95, 0.72, 4.15), mat(0xd9453d, { roughness: 0.45, metalness: 0.25 }));
  body.position.y = 0.92; body.castShadow = true; g.add(body);
  const skirt = new THREE.Mesh(new THREE.BoxGeometry(1.98, 0.26, 4.0), mat(0xb8342d, { roughness: 0.6 }));
  skirt.position.y = 0.62; g.add(skirt);
  const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.56, 0.5, 2.15), mat(0xf4f7fa, { roughness: 0.35, metalness: 0.15 }));
  cabin.position.set(0, 1.42, -0.25); cabin.castShadow = true; g.add(cabin);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.26, 2.19), mat(0x27405c, { roughness: 0.15, metalness: 0.5 }));
  glass.position.set(0, 1.47, -0.25); g.add(glass);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(1.34, 0.08, 1.7), mat(0xb9c4d0, { roughness: 0.45 }));
  roof.position.set(0, 1.7, -0.3); g.add(roof);
  const hood = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.1, 1.2), mat(0xe04a42, { roughness: 0.45 }));
  hood.position.set(0, 1.28, 1.35); g.add(hood);
  const wheelGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.32, 10);
  const wheelMat = mat(0x1d2024, { roughness: 0.9 });
  const wheels = [];
  [[-0.95, 1.35], [0.95, 1.35], [-0.95, -1.35], [0.95, -1.35]].forEach(([x, z]) => {
    const w = new THREE.Mesh(wheelGeo, wheelMat);
    w.rotation.z = Math.PI / 2; w.position.set(x, 0.42, z); w.castShadow = true;
    g.add(w); wheels.push(w);
  });
  const lightMat = new THREE.MeshStandardMaterial({ color: 0xfff6cc, emissive: 0xffe680, emissiveIntensity: 1 });
  [-0.65, 0.65].forEach((x) => {
    const l = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.22, 0.1), lightMat);
    l.position.set(x, 1.0, 2.06); g.add(l);
  });
  const tailMat = new THREE.MeshStandardMaterial({ color: 0x8c1a12, emissive: 0x6b0f08, emissiveIntensity: 0.8 });
  [-0.65, 0.65].forEach((x) => {
    const l = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.18, 0.1), tailMat);
    l.position.set(x, 1.02, -2.06); g.add(l);
  });
  const blob = new THREE.Mesh(new THREE.CircleGeometry(2.0, 20), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.18 }));
  blob.rotation.x = -Math.PI / 2; blob.position.y = 0.05; blob.scale.set(0.75, 1.15, 1); g.add(blob);
  g.userData.wheels = wheels;
  return g;
}

function buildAvatar() {
  const g = new THREE.Group();
  const skin = mat(0xe0b48c);
  const legs = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.7, 8), mat(0x2b4a7a));
  legs.position.y = 0.35; g.add(legs);
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.72, 0.4), mat(0x2f6bd8));
  body.position.y = 1.06; body.castShadow = true; g.add(body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.33, 14, 12), skin);
  head.position.y = 1.68; head.castShadow = true; g.add(head);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.345, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat(0x1f2a3a));
  cap.position.y = 1.72; g.add(cap);
  [-0.42, 0.42].forEach((x) => {
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.6, 6), skin);
    arm.position.set(x, 1.08, 0); arm.rotation.z = x > 0 ? 0.16 : -0.16; g.add(arm);
  });
  g.userData.body = body;
  return g;
}

const car = buildCar();
world.add(car);
const avatar = buildAvatar();
world.add(avatar);

/* motorcycle */
function buildMoto() {
  const g = new THREE.Group();
  const wheelGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.18, 12);
  const wheelMat = mat(0x1d2024, { roughness: 0.9 });
  [0.78, -0.78].forEach((z) => {
    const w = new THREE.Mesh(wheelGeo, wheelMat);
    w.rotation.z = Math.PI / 2; w.position.set(0, 0.42, z); w.castShadow = true; g.add(w);
  });
  const frame = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.3, 1.5), mat(0x2f6bd8, { roughness: 0.5, metalness: 0.3 }));
  frame.position.set(0, 0.72, 0); g.add(frame);
  const tank = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.28, 0.55), mat(0x2f6bd8, { roughness: 0.4, metalness: 0.4 }));
  tank.position.set(0, 0.98, 0.22); g.add(tank);
  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.14, 0.62), mat(0x1f2733));
  seat.position.set(0, 0.98, -0.36); g.add(seat);
  const bar = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.07, 0.07), mat(0x3b4148));
  bar.position.set(0, 1.18, 0.62); g.add(bar);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.18, 0.1), new THREE.MeshStandardMaterial({ color: 0xfff6cc, emissive: 0xffe680, emissiveIntensity: 1 }));
  head.position.set(0, 1.05, 0.76); g.add(head);
  /* rider (modest, simple) */
  const torso = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.62, 0.3), mat(0x3f6f5a));
  torso.position.set(0, 1.32, -0.1); torso.rotation.x = -0.12; g.add(torso);
  const headM = new THREE.Mesh(new THREE.SphereGeometry(0.19, 12, 10), mat(0xd9a97e));
  headM.position.set(0, 1.72, 0.02); g.add(headM);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat(0x1f2a3a));
  cap.position.set(0, 1.75, 0.02); g.add(cap);
  [-0.26, 0.26].forEach((x) => {
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.55, 6), mat(0xd9a97e));
    arm.position.set(x, 1.28, 0.25); arm.rotation.x = 1.15; g.add(arm);
  });
  const blob = new THREE.Mesh(new THREE.CircleGeometry(1.2, 16), new THREE.MeshBasicMaterial({ color: 0, transparent: true, opacity: 0.18 }));
  blob.rotation.x = -Math.PI / 2; blob.position.y = 0.06; blob.scale.set(0.6, 1.1, 1); g.add(blob);
  g.userData.wheels = [g.children[0], g.children[1]];
  return g;
}
const moto = buildMoto();
moto.visible = false;
world.add(moto);

/* pedestrians (modest clothing, simple low-poly) */
function personGeo(kind) {
  const parts = [];
  const skin = 0xd9a97e;
  if (kind === 'woman') {
    parts.push({ geo: new THREE.ConeGeometry(0.36, 1.55, 10), color: 0x4a3a5e, matrix: new THREE.Matrix4().setPosition(0, 0.78, 0) });
    parts.push({ geo: new THREE.BoxGeometry(0.42, 0.5, 0.26), color: 0x6a5580, matrix: new THREE.Matrix4().setPosition(0, 1.42, 0) });
    parts.push({ geo: new THREE.SphereGeometry(0.17, 12, 10), color: skin, matrix: new THREE.Matrix4().setPosition(0, 1.72, 0) });
    parts.push({ geo: new THREE.SphereGeometry(0.21, 12, 10), color: 0x3a2f4e, matrix: new THREE.Matrix4().setPosition(0, 1.74, -0.02) });
  } else if (kind === 'child') {
    parts.push({ geo: new THREE.BoxGeometry(0.3, 0.62, 0.26), color: 0x3f7fbf, matrix: new THREE.Matrix4().setPosition(0, 0.62, 0) });
    parts.push({ geo: new THREE.BoxGeometry(0.34, 0.4, 0.24), color: 0xf0d060, matrix: new THREE.Matrix4().setPosition(0, 1.1, 0) });
    parts.push({ geo: new THREE.SphereGeometry(0.16, 12, 10), color: skin, matrix: new THREE.Matrix4().setPosition(0, 1.44, 0) });
  } else {
    parts.push({ geo: new THREE.BoxGeometry(0.34, 0.85, 0.28), color: 0x2b3f5e, matrix: new THREE.Matrix4().setPosition(0, 0.44, 0) });
    parts.push({ geo: new THREE.BoxGeometry(0.44, 0.66, 0.28), color: 0xe4eaf1, matrix: new THREE.Matrix4().setPosition(0, 1.2, 0) });
    parts.push({ geo: new THREE.SphereGeometry(0.17, 12, 10), color: skin, matrix: new THREE.Matrix4().setPosition(0, 1.66, 0) });
    parts.push({ geo: new THREE.SphereGeometry(0.175, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), color: 0x2a2118, matrix: new THREE.Matrix4().setPosition(0, 1.68, 0) });
  }
  return mergeParts(parts);
}
const pedGeos = { man: personGeo('man'), woman: personGeo('woman'), child: personGeo('child') };
const pedMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 });
const peds = [];
const PED_ROUTES = [
  ['man', 'x', -5.5, -50, 50, 1.15], ['woman', 'x', 5.5, 50, -50, 0.95],
  ['child', 'x', -5.5, -20, 20, 1.3], ['man', 'x', 5.5, -55, 35, 1.05],
  ['woman', 'z', -5.5, -50, 50, 1.0], ['man', 'z', 5.5, 50, -50, 1.2],
  ['child', 'z', 5.5, -30, 30, 1.25], ['woman', 'x', -35.5, -40, 40, 0.9],
];
PED_ROUTES.forEach(([kind, axis, fixed, from, to, speed], i) => {
  const m = new THREE.Mesh(pedGeos[kind], pedMat);
  m.castShadow = true;
  const p = { mesh: m, axis, fixed, from, to, speed, t: Math.random(), dir: Math.random() > 0.5 ? 1 : -1 };
  world.add(m);
  peds.push(p);
});

/* ------------------------------------------------------------------ */
/* room                                                               */
/* ------------------------------------------------------------------ */
const roomGroup = new THREE.Group();
room.add(roomGroup);
(function buildRoom() {
  const floor = new THREE.Mesh(new THREE.BoxGeometry(10, 0.2, 9), mat(0xc79a6b));
  floor.position.y = -0.1; floor.receiveShadow = true; roomGroup.add(floor);
  const wallMat = mat(0xf0e6d2);
  const back = new THREE.Mesh(new THREE.BoxGeometry(10, 4.6, 0.2), wallMat);
  back.position.set(0, 2.3, -4.5); back.receiveShadow = true; roomGroup.add(back);
  const poster = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1.1, 0.08), mat(0x3b6ea5));
  poster.position.set(2.9, 2.7, -4.38); roomGroup.add(poster);
  const poster2 = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.8, 0.08), mat(0xc9a227));
  poster2.position.set(1.2, 2.85, -4.38); roomGroup.add(poster2);
  const left = new THREE.Mesh(new THREE.BoxGeometry(0.2, 4.6, 9), mat(0xe6dac4));
  left.position.set(-5, 1.9, 0); roomGroup.add(left);
  const right = new THREE.Mesh(new THREE.BoxGeometry(0.2, 4.6, 9), mat(0xe6dac4));
  right.position.set(5, 1.9, 0); roomGroup.add(right);
  const rug = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.06, 3), mat(0x8b3a4a));
  rug.position.set(0, 0.02, 0.6); roomGroup.add(rug);
  const win = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.6, 0.12),
    new THREE.MeshStandardMaterial({ color: 0xbfe6ff, emissive: 0x7fc2e8, emissiveIntensity: 0.6 }));
  win.position.set(-2.6, 2.2, -4.4); roomGroup.add(win);
  const bed = new THREE.Group();
  const bedBase = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.6, 1.7), mat(0x8a5a3b));
  bedBase.position.y = 0.3; bed.add(bedBase);
  const mattress = new THREE.Mesh(new THREE.BoxGeometry(2.5, 0.35, 1.6), mat(0xf6f2e8));
  mattress.position.y = 0.75; bed.add(mattress);
  const pillow = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.22, 1.1), mat(0xfdfaf2));
  pillow.position.set(-0.75, 0.95, 0); bed.add(pillow);
  bed.position.set(3.4, 0, -3.4); roomGroup.add(bed);
  const wardrobe = new THREE.Group();
  const box = new THREE.Mesh(new THREE.BoxGeometry(2.4, 3.1, 1.0), mat(0x9c6b3f));
  box.position.y = 1.55; box.castShadow = true; wardrobe.add(box);
  [-0.6, 0.6].forEach((x) => {
    const dr = new THREE.Mesh(new THREE.BoxGeometry(1.14, 2.9, 0.09), mat(0xb07c4c));
    dr.position.set(x, 1.55, 0.53); wardrobe.add(dr);
  });
  [-0.1, 0.1].forEach((x) => {
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.5, 6), mat(0xe8c76a, { metalness: 0.7, roughness: 0.3 }));
    h.position.set(x, 1.55, 0.6); wardrobe.add(h);
  });
  const glow = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.1, 6, 24),
    new THREE.MeshStandardMaterial({ color: 0xf2d472, emissive: 0xc9a227, emissiveIntensity: 1.2 }));
  glow.position.set(0, 0.35, 0.9); glow.rotation.x = -Math.PI / 2; wardrobe.add(glow);
  wardrobe.position.set(0, 0, -3.9);
  wardrobe.userData.glow = glow;
  roomGroup.add(wardrobe);
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 0.7, 10), mat(0xf2d472, { emissive: 0x8a6a12, emissiveIntensity: 0.6 }));
  lamp.position.set(-4.2, 1.4, -3.6); roomGroup.add(lamp);
  roomGroup.userData.wardrobe = wardrobe;
})();
const roomAvatar = buildAvatar();
roomAvatar.position.set(1.45, 0, -1.35);
roomAvatar.rotation.y = Math.PI - 0.25;
room.add(roomAvatar);

/* ------------------------------------------------------------------ */
/* adhkar data                                                         */
/* ------------------------------------------------------------------ */
let ADHKAR = { adhkar: [] };
const byId = {};
const learned = new Set();
let starsCollected = 0;
let points = 0;

async function loadAdhkar() {
  try {
    const res = await fetch('adhkar.json', { cache: 'no-cache' });
    ADHKAR = await res.json();
  } catch (e) {
    console.warn('adhkar.json load failed', e);
    ADHKAR = { adhkar: [] };
  }
  ADHKAR.adhkar.forEach((d) => { byId[d.id] = d; });
  updateHud();
  ADHKAR.adhkar.forEach(async (d) => {
    try {
      const r = await fetch(d.audio, { method: 'HEAD' });
      audioReady[d.id] = r.ok;
    } catch (e) { audioReady[d.id] = false; }
  });
  try {
    const cfg = await (await fetch('config.json', { cache: 'no-cache' })).json();
    if (cfg && cfg.hasAdhan) {
      const r = await fetch('audio/game-adhan.mp3', { method: 'HEAD' });
      audioReady['adhan'] = r.ok;
    } else audioReady['adhan'] = false;
  } catch (e) { audioReady['adhan'] = false; }
}

/* ------------------------------------------------------------------ */
/* audio                                                               */
/* ------------------------------------------------------------------ */
const audioReady = {};
const narrator = new Audio();
narrator.preload = 'auto';
let muted = false;
let actx = null, engineOsc = null, engineGain = null, engineFilter = null;

function initAudio() {
  if (actx) { if (actx.state === 'suspended') actx.resume(); return; }
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return;
  actx = new AC();
  engineOsc = actx.createOscillator();
  engineOsc.type = 'sawtooth';
  engineOsc.frequency.value = 48;
  engineFilter = actx.createBiquadFilter();
  engineFilter.type = 'lowpass';
  engineFilter.frequency.value = 380;
  engineGain = actx.createGain();
  engineGain.gain.value = 0;
  engineOsc.connect(engineFilter); engineFilter.connect(engineGain); engineGain.connect(actx.destination);
  engineOsc.start();
}

function beep(freq = 880, dur = 0.12, type = 'sine', vol = 0.13, when = 0) {
  if (!actx || muted) return;
  const t = actx.currentTime + when;
  const o = actx.createOscillator(), g = actx.createGain();
  o.type = type; o.frequency.value = freq;
  g.gain.setValueAtTime(0.0001, t);
  g.gain.linearRampToValueAtTime(vol, t + 0.012);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g); g.connect(actx.destination);
  o.start(t); o.stop(t + dur + 0.03);
}

function stopNarration() {
  try { narrator.pause(); narrator.currentTime = 0; } catch (e) {}
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
}

function speakFallback(text) {
  if (!('speechSynthesis' in window)) return;
  const u = new SpeechSynthesisUtterance(text);
  u.lang = 'ar-EG'; u.rate = 0.82; u.pitch = 0.85;
  const voices = window.speechSynthesis.getVoices() || [];
  const v = voices.find((x) => /^ar/i.test(x.lang));
  if (v) u.voice = v;
  window.speechSynthesis.speak(u);
}

function playDhikrAudio(d) {
  stopNarration();
  if (muted) return;
  if (audioReady[d.id]) {
    narrator.src = d.audio;
    const p = narrator.play();
    if (p && p.catch) p.catch(() => speakFallback(d.text));
  } else {
    speakFallback(d.text);
  }
}

/* ------------------------------------------------------------------ */
/* state                                                               */
/* ------------------------------------------------------------------ */
let mode = 'menu';           // menu | walk | drive | room | quiz | prayer | paused
let activeVehicle = 'car';
const VEH = {
  car: { radius: 1.35, maxFwd: 12.5, maxRev: 4.5, accel: 9.5, brake: 17, steer: 2.0, dist: 12, height: 4.9 },
  moto: { radius: 0.95, maxFwd: 15.5, maxRev: 3.5, accel: 12, brake: 16, steer: 2.7, dist: 9.5, height: 4.4 },
};
const activeMesh = () => (activeVehicle === 'car' ? car : moto);
const PRAYERS = [
  { name: 'الفجر', at: 5 * 60 + 10 },
  { name: 'الظهر', at: 12 * 60 + 20 },
  { name: 'العصر', at: 15 * 60 + 40 },
  { name: 'المغرب', at: 17 * 60 + 10 },
  { name: 'العشاء', at: 19 * 60 + 30 },
];
let clockMin = 16 * 60 + 25;
let nextPrayerIdx = 3;
let prayerDue = null;
let prayerGrace = 0;
let prayedCount = 0;
const GAME_SEC_PER_REAL = 20;
let cardOpen = false;
let actionFn = null;
const keys = { gas: false, brake: false, left: false, right: false };
const carState = { pos: new THREE.Vector3(HOME.x, 0, HOME.z + 6.5), yaw: 0, speed: 0 };
const CAR_RADIUS = 1.35;
const MAX_FWD = 12, MAX_REV = 4.5, ACCEL = 9.5, BRAKE = 17, FRICTION = 4.2;

car.position.copy(carState.pos);
function placeAvatar() {
  avatar.position.set(car.position.x + 2.7, 0, car.position.z + 1.5);
  avatar.rotation.y = -0.7;
}
placeAvatar();

/* ------------------------------------------------------------------ */
/* ui helpers                                                          */
/* ------------------------------------------------------------------ */
let toastTimer = null;
function toast(msg, ms = 1800) {
  el.toast.textContent = msg;
  el.toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.toast.classList.remove('show'), ms);
}

function setAction(label, fn) {
  if (!label) { el.actionBtn.classList.add('hidden'); actionFn = null; return; }
  el.actionBtn.textContent = label;
  el.actionBtn.classList.remove('hidden');
  actionFn = fn;
}
el.actionBtn.addEventListener('click', () => {
  initAudio();
  beep(660, 0.08, 'triangle', 0.1);
  if (actionFn) actionFn();
});

function updateHud() {
  el.starCount.textContent = ar(starsCollected);
  el.pointCount.textContent = ar(points);
  el.dhikrCount.textContent = `${ar(learned.size)}/${ar(ADHKAR.adhkar.length)}`;
}

/* card */
let cardCloseCb = null;
let currentCardId = null;
function showCard(id, onClose) {
  const d = byId[id];
  const cb = typeof onClose === 'function' ? onClose : (onClose && onClose.after) || null;
  if (!d) { if (cb) cb(); return; }
  const isNew = !learned.has(id);
  learned.add(id);
  updateHud();
  cardOpen = true;
  el.cardTitle.textContent = d.title;
  el.cardText.textContent = d.text;
  el.cardSource.textContent = d.source || '';
  el.cardTip.textContent = d.tip || '';
  document.querySelector('.cardKicker').textContent = isNew ? 'ذكر جديد' : 'افتكر الذكر';
  el.cardOk.textContent = (onClose && onClose.label) ? onClose.label : 'تمام، يلا بينا';
  el.card.classList.remove('hidden');
  cardCloseCb = cb;
  currentCardId = id;
  keys.gas = keys.brake = keys.left = keys.right = false;
  carState.speed = 0;
  beep(880, 0.14, 'sine', 0.12);
  beep(1320, 0.2, 'sine', 0.1, 0.12);
  playDhikrAudio(d);
}

function closeCard() {
  el.card.classList.add('hidden');
  cardOpen = false;
  stopNarration();
  const cb = cardCloseCb;
  cardCloseCb = null;
  if (cb) cb();
}
el.cardOk.addEventListener('click', () => { initAudio(); beep(520, 0.08, 'triangle', 0.1); closeCard(); });
el.cardReplay.addEventListener('click', () => {
  initAudio();
  const d = byId[currentCardId];
  if (d) playDhikrAudio(d);
});

el.exitBtn.addEventListener('click', () => { initAudio(); dismount(); });
el.prayerGo.addEventListener('click', () => { el.prayerBar.classList.add('hidden'); toast('الجامع قدامك على الخريطة', 2200); });
el.prayerLater.addEventListener('click', () => { el.prayerBar.classList.add('hidden'); });
el.prayerGoNow.addEventListener('click', () => { initAudio(); goPrayNow(); });
el.prayerDoneOk.addEventListener('click', () => { initAudio(); closePrayerDone(); });

el.muteBtn.addEventListener('click', () => {
  muted = !muted;
  el.muteIco.textContent = muted ? '🔇' : '🔊';
  if (muted) stopNarration();
  if (engineGain) engineGain.gain.value = 0;
});

/* ------------------------------------------------------------------ */
/* screens                                                             */
/* ------------------------------------------------------------------ */
const INTRO = {
  free: {
    title: 'الطور الحر',
    lines: [
      'اركب العربية، واقرأ دعاء الركوب معايا.',
      'دوس <b>بنزين</b> ولف بالدركسون، واجمع النجوم ⭐',
      'روح لبيتك وغيّر هدومك، واتعلم دعاء لبس الجديد.',
      'ولما تخرج من البيت، فيه دعاء تاني مستنيك.',
    ],
  },
  quiz: {
    title: 'تحدّي الأذكار',
    lines: [
      'هسألك: إيه الذكر اللي تقوله لما…؟',
      'اختار الإجابة الصح من التلاتة.',
      'كل إجابة صح = ١٠ نقاط، وتسمع الذكر بعدها 🔊',
      '٥ أسئلة، ومفيش عقاب لو غلطت — جرّب تاني.',
    ],
  },
};

function showScreen(name) {
  ['start', 'intro', 'quiz', 'result'].forEach((k) => el[k].classList.toggle('hidden', k !== name));
  if (name) el.hud.classList.remove('hidden');
}

document.querySelectorAll('.modeBtn').forEach((b) => {
  b.addEventListener('click', () => {
    initAudio();
    if (b.classList.contains('soon')) { toast('الطور ده جاي قريب', 1600); return; }
    const m = b.dataset.mode;
    const intro = INTRO[m];
    if (!intro) return;
    el.introTitle.textContent = intro.title;
    el.introList.innerHTML = intro.lines.map((l) => `<li>${l}</li>`).join('');
    el.intro.dataset.mode = m;
    showScreen('intro');
  });
});

el.introStart.addEventListener('click', () => {
  initAudio();
  beep(700, 0.1, 'triangle', 0.11);
  const m = el.intro.dataset.mode;
  if (m === 'free') startFree();
  else if (m === 'quiz') startQuiz();
});
el.introBack.addEventListener('click', () => goMenu());
el.quizExit.addEventListener('click', () => goMenu());
el.resHome.addEventListener('click', () => goMenu());
el.resAgain.addEventListener('click', () => startQuiz());
el.homeBtn.addEventListener('click', () => goMenu());

function goMenu() {
  stopNarration();
  if (el.card) el.card.classList.add('hidden');
  cardOpen = false;
  cardCloseCb = null;
  mode = 'menu';
  setAction(null);
  el.controls.classList.add('hidden');
  el.homeLabel.classList.add('hidden');
  showScreen('start');
  el.hud.classList.add('hidden');
  if (engineGain) engineGain.gain.value = 0;
}

/* ------------------------------------------------------------------ */
/* free mode                                                           */
/* ------------------------------------------------------------------ */
function startFree() {
  showScreen(null);
  updateHudClock();
  placeSun();
  el.hud.classList.remove('hidden');
  mode = 'walk';
  cardOpen = false;
  keys.gas = keys.brake = keys.left = keys.right = false;
  carState.pos.set(HOME.x, 0, HOME.z + 6.5);
  carState.yaw = 0;
  carState.speed = 0;
  car.position.copy(carState.pos);
  car.rotation.y = 0;
  avatar.visible = true;
  placeAvatar();
  setAction('اركب ' + (activeVehicle === 'car' ? 'العربية' : 'الموتوسيكل'), enterVehicle);
  toast('دوس «اركب العربية» واقرأ الدعاء', 2400);
}

function enterHome() {
  fade(() => {
    mode = 'room';
    el.controls.classList.add('hidden');
    el.homeLabel.classList.add('hidden');
    setAction('افتح الدولاب وغيّر هدومك', changeClothes);
    roomAvatar.visible = true;
  });
}

function changeClothes() {
  roomAvatar.userData.body.material = mat(0xd8452f);
  points += 5;
  updateHud();
  beep(700, 0.1, 'triangle', 0.1);
  beep(1050, 0.14, 'triangle', 0.09, 0.1);
  showCard('new-clothes', {
    label: 'اخرج من البيت',
    after: () => setAction('اخرج من البيت', leaveHome),
  });
}

function leaveHome() {
  showCard('leave-home', {
    label: 'اركب العربية',
    after: () => {
      fade(() => {
        mode = 'walk';
        avatar.visible = true;
        placeAvatar();
        setAction('اركب ' + (activeVehicle === 'car' ? 'العربية' : 'الموتوسيكل'), enterVehicle);
      });
    },
  });
}

function fade(fn) {
  el.fade.classList.add('on');
  setTimeout(() => {
    fn();
    setTimeout(() => el.fade.classList.remove('on'), 120);
  }, 320);
}

/* ------------------------------------------------------------------ */
/* vehicles                                                            */
/* ------------------------------------------------------------------ */
function swapVehicle() {
  const other = activeVehicle === 'car' ? 'moto' : 'car';
  fade(() => {
    activeMesh().visible = false;
    activeVehicle = other;
    const nm = activeMesh();
    nm.visible = true;
    nm.position.copy(carState.pos);
    nm.rotation.y = carState.yaw;
    carState.speed = 0;
    beep(520, 0.1, 'triangle', 0.1);
    beep(780, 0.12, 'triangle', 0.09, 0.1);
    toast(other === 'moto' ? 'ركبت الموتوسيكل' : 'ركبت العربية', 1600);
  });
}

function enterVehicle() {
  avatar.visible = false;
  mode = 'drive';
  el.controls.classList.remove('hidden');
  el.exitBtn.classList.remove('hidden');
  setAction(null);
  carState.pos.copy(car.position);
  if (activeVehicle === 'car' && !learned.has('ride')) showCard('ride', { label: 'يلا بينا' });
  else if (activeVehicle === 'car') toast('متنساش: سبحان الذي سخر لنا هذا…', 2200);
  else toast('خد بالك في السواقة', 1800);
}

function dismount() {
  if (mode !== 'drive') return;
  carState.speed = 0;
  mode = 'walk';
  el.controls.classList.add('hidden');
  el.exitBtn.classList.add('hidden');
  avatar.visible = true;
  placeAvatar();
  setAction('اركب ' + (activeVehicle === 'car' ? 'العربية' : 'الموتوسيكل'), enterVehicle);
}

/* ------------------------------------------------------------------ */
/* prayer                                                              */
/* ------------------------------------------------------------------ */
function two(n) { return String(n).padStart(2, '0'); }
function clockLabel(mins) {
  const m = ((Math.floor(mins) % 1440) + 1440) % 1440;
  let h = Math.floor(m / 60);
  const mm = m % 60;
  const suffix = h < 12 ? 'ص' : 'م';
  h = h % 12; if (h === 0) h = 12;
  return `${ar(h)}:${ar(two(mm))} ${suffix}`;
}
function updateHudClock() {
  el.clockText.textContent = clockLabel(clockMin);
  el.clockPill.classList.toggle('due', !!prayerDue);
}

function firePrayer() {
  try { firePrayerInner(); } catch (e) { console.warn('prayer error', e && e.message); }
}
function firePrayerInner() {
  const p = PRAYERS[nextPrayerIdx];
  prayerDue = p;
  prayerGrace = 35;                      /* 35 دقيقة داخل اللعبة = ~١٠٥ ثانية */
  el.prayerText.textContent = `حان وقت صلاة ${p.name}`;
  el.prayerBar.classList.remove('hidden');
  playAdhan(p.name);
  beep(660, 0.2, 'sine', 0.12);
  beep(990, 0.3, 'sine', 0.12, 0.22);
  updateHudClock();
  toast(`حان وقت صلاة ${p.name} — روح الجامع`, 3000);
}

function playAdhan(name) {
  stopNarration();
  if (muted) return;
  if (audioReady['adhan']) {
    narrator.src = 'audio/game-adhan.mp3';
    const pr = narrator.play();
    if (pr && pr.catch) pr.catch(() => speakFallback(`الله أكبر، حان وقت صلاة ${name}`));
  } else {
    speakFallback(`الله أكبر، الله أكبر، حان وقت صلاة ${name}`);
  }
}

function enterMosque() {
  fade(() => {
    mode = 'prayer';
    el.controls.classList.add('hidden');
    el.exitBtn.classList.add('hidden');
    setAction(null);
    el.prayerBar.classList.add('hidden');
    const name = prayerDue ? prayerDue.name : 'السنة';
    el.prayerDoneTitle.textContent = prayerDue ? `صليت ${name}` : 'صليت في الجامع';
    const reward = prayerDue ? 20 : 8;
    const starReward = prayerDue ? 3 : 1;
    points += reward;
    starsCollected = Math.min(stars.length, starsCollected + starReward);
    if (prayerDue) {
      prayedCount++;
      clockMin = prayerDue.at + 20;
      nextPrayerIdx = (nextPrayerIdx + 1) % PRAYERS.length;
      prayerDue = null;
      prayerGrace = 0;
    }
    updateHud();
    updateHudClock();
    el.prayerDoneText.innerHTML = `تقبل الله 🤲<br>+${ar(starReward)} نجوم و +${ar(reward)} نقطة`;
    el.prayerDone.classList.remove('hidden');
    if (!muted) { try { const full = new Audio('audio/game-adhan-full.mp3'); full.volume = 0.9; full.play().catch(() => {}); } catch (e) {} }
    beep(660, 0.14, 'sine', 0.12);
    beep(880, 0.14, 'sine', 0.12, 0.14);
    beep(1170, 0.24, 'sine', 0.12, 0.28);
  });
}

function closePrayerDone() {
  el.prayerDone.classList.add('hidden');
  mode = 'drive';
  el.controls.classList.remove('hidden');
  el.exitBtn.classList.remove('hidden');
  toast('يلا كمّل، ربنا يوفقك', 1800);
}

function prayerTimeUp() {
  mode = 'paused';
  carState.speed = 0;
  el.controls.classList.add('hidden');
  el.exitBtn.classList.add('hidden');
  setAction(null);
  el.prayerBar.classList.add('hidden');
  el.prayerStop.classList.remove('hidden');
  stopNarration();
}

function goPrayNow() {
  el.prayerStop.classList.add('hidden');
  fade(() => {
    carState.pos.set(MOSQUE.x, 0, MOSQUE.doorZ + 2.2);
    carState.yaw = Math.PI;
    carState.speed = 0;
    const vm = activeMesh();
    vm.position.copy(carState.pos);
    vm.rotation.y = carState.yaw;
    mode = 'drive';
    el.controls.classList.remove('hidden');
    el.exitBtn.classList.remove('hidden');
    setAction('ادخل الجامع وصلّي', enterMosque);
  });
}

function updatePrayerClock(dt) {
  if (mode !== 'drive' && mode !== 'walk') return;
  clockMin += (dt * GAME_SEC_PER_REAL) / 60;
  if (!prayerDue && nextPrayerIdx >= 0) {
    const p = PRAYERS[nextPrayerIdx];
    if (clockMin >= p.at) firePrayer();
  }
  if (prayerDue) {
    prayerGrace -= (dt * GAME_SEC_PER_REAL) / 60;
    if (prayerGrace <= 0) prayerTimeUp();
  }
  if (Math.floor(clockMin * 4) % 4 === 0) updateHudClock();
}

function updatePeds(dt) {
  for (const p of peds) {
    const span = Math.abs(p.to - p.from);
    p.t += (p.speed * dt) / span;
    if (p.t > 1) { p.t = 1; p.dir = -1; }
    if (p.t < 0) { p.t = 0; p.dir = 1; }
    const v = p.from + (p.to - p.from) * p.t;
    if (p.axis === 'x') {
      p.mesh.position.set(v, Math.abs(Math.sin(performance.now() / 260 + p.from)) * 0.05, p.fixed);
      p.mesh.rotation.y = (p.to > p.from ? 1 : -1) * p.dir > 0 ? Math.PI / 2 : -Math.PI / 2;
    } else {
      p.mesh.position.set(p.fixed, Math.abs(Math.sin(performance.now() / 260 + p.from)) * 0.05, v);
      p.mesh.rotation.y = (p.to > p.from ? 1 : -1) * p.dir > 0 ? 0 : Math.PI;
    }
  }
}

/* ------------------------------------------------------------------ */
/* quiz mode                                                           */
/* ------------------------------------------------------------------ */
const QUIZ_LEN = 5;
const quizState = { qs: [], i: 0, correct: 0, locked: false };

function startQuiz() {
  showScreen('quiz');
  el.hud.classList.remove('hidden');
  mode = 'quiz';
  setAction(null);
  el.controls.classList.add('hidden');
  el.homeLabel.classList.add('hidden');
  if (engineGain) engineGain.gain.value = 0;
  const ids = ADHKAR.adhkar.map((d) => d.id);
  const qs = [];
  while (qs.length < QUIZ_LEN) qs.push(...shuffle(ids));
  quizState.qs = qs.slice(0, QUIZ_LEN);
  quizState.i = 0;
  quizState.correct = 0;
  renderQuestion();
}

function renderQuestion() {
  const id = quizState.qs[quizState.i];
  const d = byId[id];
  quizState.locked = false;
  el.qProgress.textContent = `سؤال ${ar(quizState.i + 1)} من ${ar(QUIZ_LEN)}`;
  el.qScore.textContent = `🏆 ${ar(points)}`;
  el.qBarFill.style.width = `${(quizState.i / QUIZ_LEN) * 100}%`;
  el.qText.textContent = `إيه الذكر اللي تقوله ${d.situation}؟`;
  document.querySelector('.qSub').textContent = 'اختار الإجابة الصح';
  const others = shuffle(ADHKAR.adhkar.filter((x) => x.id !== id)).slice(0, 2);
  const opts = shuffle([d, ...others]);
  el.qOptions.innerHTML = '';
  opts.forEach((o) => {
    const b = document.createElement('button');
    b.className = 'qOpt';
    b.textContent = o.short || o.title;
    b.dataset.id = o.id;
    b.addEventListener('click', () => answer(b, o.id, id));
    el.qOptions.appendChild(b);
  });
}

function answer(btn, chosenId, correctId) {
  if (quizState.locked) return;
  initAudio();
  if (chosenId === correctId) {
    quizState.locked = true;
    btn.classList.add('right');
    [...el.qOptions.children].forEach((c) => { c.disabled = true; });
    points += 10;
    quizState.correct++;
    updateHud();
    el.qScore.textContent = `🏆 ${ar(points)}`;
    document.querySelector('.qSub').textContent = 'برافو! إجابة صح';
    beep(880, 0.1, 'sine', 0.13);
    beep(1320, 0.16, 'sine', 0.11, 0.09);
    setTimeout(() => {
      showCard(correctId, { label: quizState.i + 1 >= QUIZ_LEN ? 'شوف نتيجتك' : 'السؤال اللي بعده', after: nextQuestion });
    }, 600);
  } else {
    btn.classList.add('wrong');
    btn.disabled = true;
    document.querySelector('.qSub').textContent = 'مش مشكلة، جرّب تاني 🙂';
    beep(300, 0.18, 'sine', 0.09);
  }
}

function nextQuestion() {
  quizState.i++;
  if (quizState.i >= QUIZ_LEN) return showResult();
  renderQuestion();
}

function showResult() {
  showScreen('result');
  const pct = quizState.correct / QUIZ_LEN;
  el.resTitle.textContent = pct >= 0.8 ? 'برافو!' : pct >= 0.5 ? 'حلو أوي' : 'كمّل، هتتعلمها';
  el.resText.innerHTML = `جاوبت صح <b>${ar(quizState.correct)}</b> من <b>${ar(QUIZ_LEN)}</b><br>مجموع نقاطك: 🏆 ${ar(points)}<br>أذكار اتعلّمتها: 📖 ${ar(learned.size)} من ${ar(ADHKAR.adhkar.length)}`;
  beep(660, 0.12, 'sine', 0.12);
  beep(880, 0.12, 'sine', 0.12, 0.12);
  beep(1320, 0.2, 'sine', 0.12, 0.24);
  mode = 'menu';
}

/* ------------------------------------------------------------------ */
/* input                                                               */
/* ------------------------------------------------------------------ */
document.querySelectorAll('#controls .btn').forEach((btn) => {
  const k = btn.dataset.k;
  const on = (e) => { if (e && e.cancelable) e.preventDefault(); initAudio(); keys[k] = true; btn.classList.add('on'); };
  const off = (e) => { if (e && e.cancelable) e.preventDefault(); keys[k] = false; btn.classList.remove('on'); };
  btn.addEventListener('touchstart', on, { passive: false });
  btn.addEventListener('touchend', off, { passive: false });
  btn.addEventListener('touchcancel', off, { passive: false });
  btn.addEventListener('mousedown', on);
  btn.addEventListener('contextmenu', (e) => e.preventDefault());
  btn.addEventListener('pointercancel', () => { keys[k] = false; btn.classList.remove('on'); });
});
window.addEventListener('mouseup', () => {
  ['gas', 'brake', 'left', 'right'].forEach((k) => { keys[k] = false; });
  document.querySelectorAll('#controls .btn.on').forEach((b) => b.classList.remove('on'));
});
window.addEventListener('blur', () => {
  ['gas', 'brake', 'left', 'right'].forEach((k) => { keys[k] = false; });
  document.querySelectorAll('#controls .btn.on').forEach((b) => b.classList.remove('on'));
});

const KEYMAP = { ArrowUp: 'gas', KeyW: 'gas', ArrowDown: 'brake', KeyS: 'brake', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right' };
window.addEventListener('keydown', (e) => { const k = KEYMAP[e.code]; if (k) { e.preventDefault(); initAudio(); keys[k] = true; } });
window.addEventListener('keyup', (e) => { const k = KEYMAP[e.code]; if (k) { e.preventDefault(); keys[k] = false; } });
document.addEventListener('contextmenu', (e) => e.preventDefault());
document.addEventListener('gesturestart', (e) => e.preventDefault());

function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w, h, false);
  cam.aspect = w / h; cam.updateProjectionMatrix();
  roomCam.aspect = w / h; roomCam.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 250));
resize();

/* ------------------------------------------------------------------ */
/* physics + loop                                                      */
/* ------------------------------------------------------------------ */
const tmpV = new THREE.Vector3();
const camTarget = new THREE.Vector3();
const clock = new THREE.Clock();
let lastFps = 60, fpsAcc = 0, fpsFrames = 0, qualityChecked = HQ;

function resolveCollisions(p, radius) {
  for (const c of colliders) {
    const cx = clamp(p.x, c.minX, c.maxX);
    const cz = clamp(p.z, c.minZ, c.maxZ);
    const dx = p.x - cx, dz = p.z - cz;
    const d2 = dx * dx + dz * dz;
    if (d2 < radius * radius) {
      if (d2 > 1e-6) {
        const d = Math.sqrt(d2);
        p.x = cx + (dx / d) * radius;
        p.z = cz + (dz / d) * radius;
      } else {
        const dl = p.x - c.minX, dr = c.maxX - p.x, db = p.z - c.minZ, dt = c.maxZ - p.z;
        const m = Math.min(dl, dr, db, dt);
        if (m === dl) p.x = c.minX - radius;
        else if (m === dr) p.x = c.maxX + radius;
        else if (m === db) p.z = c.minZ - radius;
        else p.z = c.maxZ + radius;
      }
      carState.speed *= 0.3;
    }
  }
  p.x = clamp(p.x, -58, 58);
  p.z = clamp(p.z, -58, 58);
}

const camFromX = 0;
function camClearT(ax, az, bx, bz) {
  for (let i = 1; i <= 12; i++) {
    const t = i / 12, x = ax + (bx - ax) * t, z = az + (bz - az) * t;
    for (const c of colliders) {
      if (x > c.minX - 0.5 && x < c.maxX + 0.5 && z > c.minZ - 0.5 && z < c.maxZ + 0.5) return t;
    }
  }
  return 1;
}

function updateDrive(dt) {
  const V = VEH[activeVehicle];
  if (!cardOpen && mode === 'drive') {
    const throttle = (keys.gas ? 1 : 0) - (keys.brake ? 1 : 0);
    if (throttle > 0) carState.speed += V.accel * dt;
    else if (throttle < 0) carState.speed -= V.brake * dt;
    else {
      const f = FRICTION * dt;
      carState.speed = Math.abs(carState.speed) <= f ? 0 : carState.speed - Math.sign(carState.speed) * f;
    }
    carState.speed = clamp(carState.speed, -V.maxRev, V.maxFwd);
    const steer = (keys.left ? 1 : 0) - (keys.right ? 1 : 0);
    if (steer !== 0) {
      const grip = clamp(Math.abs(carState.speed) / 4, 0, 1);
      const dir = carState.speed >= 0 ? 1 : -1;
      carState.yaw += steer * V.steer * grip * dir * dt;
    }
    carState.pos.x += Math.sin(carState.yaw) * carState.speed * dt;
    carState.pos.z += Math.cos(carState.yaw) * carState.speed * dt;
    resolveCollisions(carState.pos, V.radius);
  }

  const vm = activeMesh();
  vm.position.copy(carState.pos);
  vm.rotation.y = carState.yaw;
  vm.rotation.z = -((keys.left ? 1 : 0) - (keys.right ? 1 : 0)) * clamp(carState.speed / V.maxFwd, 0, 1) * 0.07;
  (vm.userData.wheels || []).forEach((w) => { w.rotation.x -= carState.speed * dt * 1.6; });

  const dist = V.dist, height = V.height;
  const bx = carState.pos.x - Math.sin(carState.yaw) * dist;
  const bz = carState.pos.z - Math.cos(carState.yaw) * dist;
  const ct = Math.max(0.46, camClearT(carState.pos.x, carState.pos.z, bx, bz) - 0.08);
  tmpV.set(carState.pos.x + (bx - carState.pos.x) * ct, height + (1 - ct) * 5.0, carState.pos.z + (bz - carState.pos.z) * ct);
  cam.position.lerp(tmpV, 1 - Math.pow(0.0015, dt));
  camTarget.set(carState.pos.x + Math.sin(carState.yaw) * 2.2, 1.5, carState.pos.z + Math.cos(carState.yaw) * 2.2);
  cam.lookAt(camTarget);

  if (engineGain && !muted) {
    const s = Math.abs(carState.speed);
    engineGain.gain.value = cardOpen ? 0 : clamp(0.012 + s * 0.004, 0, 0.055);
    engineOsc.frequency.value = 42 + s * 6.5;
  }

  for (const s of stars) {
    if (s.userData.taken) continue;
    s.rotation.y += s.userData.spin * dt;
    s.position.y = s.userData.base + Math.sin(performance.now() / 500 + s.position.x) * 0.14;
    const dx = s.position.x - carState.pos.x, dz = s.position.z - carState.pos.z;
    if (dx * dx + dz * dz < 2.6 * 2.6) {
      s.userData.taken = true;
      s.visible = false;
      starsCollected++;
      points += 5;
      updateHud();
      beep(880, 0.1, 'sine', 0.13);
      beep(1320, 0.16, 'sine', 0.11, 0.09);
      if (starsCollected === stars.length) toast('جمعت كل النجوم!', 2600);
    }
  }

  if (cardOpen) return;
  const slow = Math.abs(carState.speed) < 1.6;
  const dHome = Math.hypot(carState.pos.x - HOME.x, carState.pos.z - (HOME.z + 4.6));
  const dMosque = Math.hypot(carState.pos.x - MOSQUE.x, carState.pos.z - (MOSQUE.doorZ - 1.4));
  const dStation = Math.hypot(carState.pos.x - STATION.x, carState.pos.z - (STATION.z + 2));
  if (slow && dMosque < 9) {
    if (actionFn !== enterMosque) setAction(prayerDue ? 'ادخل الجامع وصلّي' : 'ادخل الجامع', enterMosque);
  } else if (slow && dStation < 10) {
    if (actionFn !== swapVehicle) setAction(activeVehicle === 'car' ? 'بدّل: اركب الموتوسيكل' : 'بدّل: اركب العربية', swapVehicle);
  } else if (slow && dHome < 8.5) {
    if (actionFn !== enterHome) setAction('ادخل البيت', enterHome);
  } else if (actionFn === enterHome || actionFn === enterMosque || actionFn === swapVehicle) {
    setAction(null);
  }

  const p = tmpV.set(HOME.x, 6.4, HOME.doorZ).project(cam);
  const show = p.z < 1 && mode === 'drive';
  el.homeLabel.classList.toggle('hidden', !show);
  if (show) {
    el.homeLabel.style.left = `${(p.x * 0.5 + 0.5) * window.innerWidth}px`;
    el.homeLabel.style.top = `${(-p.y * 0.5 + 0.5) * window.innerHeight}px`;
  }
}

function updateWalk(dt) {
  const t = performance.now() / 1000;
  avatar.position.y = Math.abs(Math.sin(t * 1.4)) * 0.04;
  const wx = carState.pos.x + 8.5, wz = carState.pos.z + 12.5;
  const wt = Math.max(0.4, camClearT(carState.pos.x, carState.pos.z, wx, wz) - 0.08);
  cam.position.lerp(tmpV.set(carState.pos.x + (wx - carState.pos.x) * wt, 7.4 + (1 - wt) * 2, carState.pos.z + (wz - carState.pos.z) * wt), 1 - Math.pow(0.004, dt));
  cam.lookAt(carState.pos.x + 1.2, 1.4, carState.pos.z + 0.6);
  if (engineGain) engineGain.gain.value = 0;
}

function updateRoom() {
  const t = performance.now() / 1000;
  const glow = roomGroup.userData.wardrobe.userData.glow;
  glow.scale.setScalar(1 + Math.sin(t * 2.4) * 0.06);
  glow.material.emissiveIntensity = 0.9 + Math.sin(t * 2.4) * 0.35;
  roomAvatar.position.y = Math.abs(Math.sin(t * 1.6)) * 0.035;
  roomAvatar.rotation.y = Math.PI + Math.sin(t * 0.6) * 0.12;
}

function frame() {
  requestAnimationFrame(frame);
  try { frameBody(); } catch (e) { console.warn('frame error', e && e.message); }
}
function frameBody() {
  const dt = Math.min(clock.getDelta(), 0.05);

  updatePeds(dt);
  updatePrayerClock(dt);
  if (Math.random() < 0.05) placeSun();
  if (mode === 'drive') updateDrive(dt);
  else if (mode === 'walk') updateWalk(dt);
  else if (mode === 'room') updateRoom();

  homeRing.rotation.z += dt * 0.8;
  mosqueRing.rotation.z += dt * 0.6;
  mosqueRing.scale.setScalar(1 + Math.sin(performance.now() / 500) * (prayerDue ? 0.12 : 0.04));
  mosqueBeam.material.opacity = prayerDue ? 0.26 + Math.sin(performance.now() / 320) * 0.1 : 0.1;
  mosqueBeam.visible = prayerDue || mode === 'drive';
  homeArrow.position.y = 8.6 + Math.sin(performance.now() / 600) * 0.25;
  homeArrow.rotation.y += dt * 1.2;

  renderer.render(mode === 'room' ? room : world, mode === 'room' ? roomCam : cam);

  fpsAcc += dt; fpsFrames++;
  if (fpsAcc >= 1) {
    lastFps = fpsFrames / fpsAcc;
    fpsAcc = 0; fpsFrames = 0;
    if (LOW_Q || (!qualityChecked && lastFps < 45)) {
      qualityChecked = true;
      renderer.shadowMap.enabled = false;
      world.traverse((o) => { if (o.isMesh) o.castShadow = false; });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.2));
      renderer.setSize(window.innerWidth, window.innerHeight, false);
    }
  }
}

/* ------------------------------------------------------------------ */
/* boot                                                                */
/* ------------------------------------------------------------------ */
loadAdhkar().then(() => {
  updateHud();
  frame();
  console.log('game ready');
});

/* test hooks */
window.__game = {
  get mode() { return mode; },
  get stars() { return starsCollected; },
  get points() { return points; },
  get learned() { return [...learned]; },
  get cardOpen() { return cardOpen; },
  get fps() { return lastFps; },
  carPos: () => ({ x: carState.pos.x, z: carState.pos.z, yaw: carState.yaw, speed: carState.speed }),
  press: (k, v) => { keys[k] = v; },
  tapAction: () => { if (actionFn) actionFn(); },
  teleport: (x, z, yaw) => { carState.pos.set(x, 0, z); carState.speed = 0; if (typeof yaw === 'number') carState.yaw = yaw; },
  quizState: () => ({ i: quizState.i, correct: quizState.correct, q: quizState.qs[quizState.i] }),
  rightAnswerId: () => quizState.qs[quizState.i],
  setClock: (m) => { clockMin = m; updateHudClock(); },
  clock: () => clockMin,
  prayer: () => (prayerDue ? prayerDue.name : null),
  vehicle: () => activeVehicle,
  forcePrayer: () => { nextPrayerIdx = 3; clockMin = PRAYERS[3].at - 0.5; },
  prayed: () => prayedCount,
};
