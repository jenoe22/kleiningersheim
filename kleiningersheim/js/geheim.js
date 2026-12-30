// Graffiti am weißen Haus gegenüber vom Festplatz und das Neckar-Ungeheuer an der Schifflände.
import * as THREE from 'three';
import { merge } from './details.js';
import { W, ground, waterAt } from './world.js';
const V3 = THREE.Vector3, TAU = Math.PI * 2, hyp = Math.hypot;

// ---------- Graffiti ----------
const WAND = { x: 254.13, z: 5.51, y: 247.0, a: -.89, b: 5.0, h: 2.35 };   // freie Wandfläche links vom Scheunentor
export function graffitiVor(D) { D.openings.win = D.openings.win.filter(q => hyp(q[0] - 254.44, q[2] - 5.89) > .5 || q[1] > 248); }
export function graffiti(scene) {
  const c = document.createElement('canvas'); c.width = 1536; c.height = 722; const g = c.getContext('2d'); let k = 22; const Z = () => (k = k * 16807 % 2147483647) / 2147483647;
  // Buchstaben als Linienzüge in einem Kasten von etwa 100 x 140
  const A = { j: [['M', 62, 42], ['L', 62, 122], ['Q', 60, 158, 16, 150]], e: [['M', 18, 82], ['L', 84, 76], ['Q', 78, 36, 48, 38], ['Q', 12, 42, 14, 84], ['Q', 18, 128, 82, 114]], n: [['M', 18, 124], ['L', 18, 44], ['M', 18, 66], ['Q', 50, 24, 78, 54], ['L', 82, 124]], o: [['M', 50, 40], ['Q', 90, 40, 88, 82], ['Q', 86, 124, 50, 124], ['Q', 12, 124, 12, 82], ['Q', 12, 40, 50, 40]], 2: [['M', 14, 40], ['Q', 22, 2, 58, 8], ['Q', 96, 20, 74, 58], ['L', 18, 122], ['L', 90, 118]] };
  const T = [['j', 95, 188, -.1, 2.35], ['e', 235, 205, .05, 2.2], ['n', 455, 178, -.05, 2.3], ['o', 680, 196, .06, 2.25], ['e', 890, 182, -.07, 2.25], ['2', 1105, 176, .05, 2.35], ['2', 1290, 196, -.06, 2.3]];
  const zug = (f, w, dx = 0, dy = 0, nur) => { for (const [b, x, y, r, m] of T) { if (nur && nur !== b) continue; g.save(); g.translate(x + dx, y + dy); g.rotate(r); g.scale(m, m); g.lineWidth = w; g.strokeStyle = f; g.beginPath(); for (const [q, ...p] of A[b]) q === 'M' ? g.moveTo(...p) : q === 'L' ? g.lineTo(...p) : g.quadraticCurveTo(...p); g.stroke(); if (b === 'j') { g.beginPath(); g.moveTo(63, 4); g.lineTo(64, 5); g.stroke(); } g.restore(); } };
  g.lineCap = g.lineJoin = 'round';
  // Sprühwolke dahinter
  for (let i = 0; i < 46; i++) { const x = 90 + Z() * 1360, y = 230 + Z() * 290, r = 70 + Z() * 110, q = g.createRadialGradient(x, y, 0, x, y, r), f = ['255,196,40', '255,120,60', '40,190,200'][i % 3]; q.addColorStop(0, `rgba(${f},.42)`); q.addColorStop(1, `rgba(${f},0)`); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  zug('rgba(255,255,255,.95)', 62); for (let i = 16; i > 0; i -= 2) zug('#14235c', 47, i, i * 1.1); zug('#0c0d12', 47);
  const v = g.createLinearGradient(0, 0, 0, 145); for (const [t, f] of [[0, '#ffe14a'], [.38, '#ff8a2a'], [.7, '#f0306e'], [1, '#8a2bd0']]) v.addColorStop(t, f); zug(v, 34);
  zug('rgba(255,255,255,.55)', 5, -14, -18); g.globalCompositeOperation = 'source-over';
  // Laufnasen, Sterne, Krone über dem o, Kürzel
  for (let i = 0; i < 17; i++) { const x = 120 + Z() * 1320, y = 455 + Z() * 45, l = 40 + Z() * 130, w = 4 + Z() * 5; g.strokeStyle = ['#0c0d12', '#f0306e', '#8a2bd0'][i % 3]; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + l); g.stroke(); g.fillStyle = g.strokeStyle; g.beginPath(); g.arc(x, y + l, w * .85, 0, TAU); g.fill(); }
  g.lineWidth = 13; g.strokeStyle = '#0c0d12'; g.fillStyle = '#ffd52e'; g.beginPath(); [[715, 214], [700, 120], [748, 166], [795, 100], [838, 166], [890, 122], [872, 214]].forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.stroke(); g.fill();
  for (const [x, y, r] of [[60, 130, 34], [1085, 110, 26], [1478, 120, 38], [640, 610, 24]]) { g.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, q = i % 2 ? r * .3 : r; g.lineTo(x + Math.sin(a) * q, y - Math.cos(a) * q); } g.closePath(); g.lineWidth = 9; g.stroke(); g.fillStyle = '#fff'; g.fill(); }
  // Sprühnebel, dann Putzkörnung ausradieren
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${['240,48,110', '20,35,92', '255,150,40'][i % 3]},${.15 + Z() * .4})`; g.fillRect(40 + Z() * 1450, 90 + Z() * 540, 1 + Z() * 2.5, 1 + Z() * 2.5); }
  g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 15000; i++) { g.fillStyle = `rgba(0,0,0,${Z() * .4})`; g.fillRect(Z() * 1536, Z() * 722, 1 + Z() * 4, 1 + Z() * 3); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(WAND.b, WAND.h), new THREE.MeshStandardMaterial({ map: t, transparent: true, depthWrite: false, roughness: .75, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
  m.position.set(WAND.x + Math.sin(WAND.a) * .025, WAND.y, WAND.z + Math.cos(WAND.a) * .025); m.rotation.y = WAND.a; m.receiveShadow = true; scene.add(m);
}

// ---------- Neckar-Ungeheuer: dreimal hüpfen oder klingeln an der Schifflände, am Handy dreimal tippen ----------
const NX = 353, NZ = 253, DAUER = 26;
const schlauch = (P, R, n = 34, k = 14) => {      // Rohr mit wechselndem Radius
  const L = new THREE.CatmullRomCurve3(P.map(p => new V3(...p))), F = L.computeFrenetFrames(n), p = [], I = []; for (let i = 0; i <= n; i++) { const t = i / n, c = L.getPoint(t), q = t * (R.length - 1), j = Math.min(R.length - 2, q | 0), r = R[j] + (R[j + 1] - R[j]) * (q - j); for (let a = 0; a <= k; a++) { const w = a / k * TAU; p.push(...c.clone().addScaledVector(F.normals[Math.min(i, n)], Math.cos(w) * r).addScaledVector(F.binormals[Math.min(i, n)], Math.sin(w) * r).toArray()); if (i < n && a < k) { const o = i * (k + 1) + a; I.push(o, o + 1, o + k + 1, o + 1, o + k + 2, o + k + 1); } } }
  const g = new THREE.BufferGeometry; g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
};
export function nessi(scene, S, melde) {
  const K = (r, a = 18, b = 14) => new THREE.SphereGeometry(r, a, b), M = (x, y, z, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z), GR = 0x2f7a5a, HE = 0xb9cf8a, DU = 0x1f5542, TE = 0xb8692c;
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .32, side: THREE.DoubleSide }), y0 = waterAt(NX, NZ), G = new THREE.Group, teil = (L, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(merge(L), mat); q.position.set(x, y, z); q.castShadow = true; G.add(q); return q; };
  // Hals mit Rückenzacken und einer Brezel darum
  const H = [[0, -1.6, -1.6], [0, .1, -.75], [0, 1.5, -.1], [0, 2.9, -.25], [0, 3.75, .1]], hals = [[schlauch(H, [.85, .72, .5, .38, .34]), GR]]; { const L = new THREE.CatmullRomCurve3(H.map(p => new V3(...p))), R = [.85, .72, .5, .38, .34]; for (let i = 4; i < 15; i++) { const t = i / 15, c = L.getPoint(t), d = L.getTangent(t), q = t * 4, r = R[q | 0] + (R[Math.min(4, (q | 0) + 1)] - R[q | 0]) * (q % 1); hals.push([new THREE.ConeGeometry(.13, .34, 4).scale(.4, 1, 1), DU, new THREE.Matrix4().compose(c.clone().add(new V3(0, d.z, -d.y).multiplyScalar(r + .1)), new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), new V3(0, d.z, -d.y)), new V3(1, 1, 1))]); } }
  hals.push([schlauch([[-.12, 1.35, .62], [.5, 1.05, .6], [.62, 1.75, .45], [.1, 1.72, .56], [-.3, 1.05, .66]], [.05, .1, .12, .09, .05]), TE], [schlauch([[.12, 1.35, .68], [-.5, 1.05, .6], [-.62, 1.75, .45], [-.1, 1.72, .56], [.3, 1.05, .66]], [.05, .1, .12, .09, .05]), TE]); const vorn = teil(hals);
  // Kopf blickt nach +z
  const kopf = teil([[K(.5).scale(.92, .82, 1.1), GR, M(0, .1, .1)], [K(.4).scale(.95, .62, 1.15), GR, M(0, -.04, .66)], [K(.36).scale(.9, .3, 1.1), HE, M(0, -.2, .66)], ...[-1, 1].flatMap(s => [[K(.1), 0x101418, M(s * .33, .45, .46)], [K(.045, 8, 6), DU, M(s * .14, .16, 1.06)], [new THREE.ConeGeometry(.09, .38, 8), HE, M(s * .2, .66, -.12, -.3, 0, -s * .25)]]), [new THREE.TorusGeometry(.27, .022, 6, 20, Math.PI), DU, M(0, -.08, .86, Math.PI / 2 + .25, 0, Math.PI)]], 0, 3.85, .12);
  const auge = new THREE.Mesh(merge([-1, 1].map(s => [K(.19), 0xffffff, M(s * .3, .42, .32)])), new THREE.MeshStandardMaterial({ roughness: .2, emissive: 0xffd870, emissiveIntensity: 0 })); kopf.add(auge);
  const buckel = [[-3.0, 1.15], [-5.6, .95], [-7.9, .7]].map(([z, r]) => teil([[K(1, 22, 14).scale(r * .72, r, r * 1.25), GR], ...[-2, -1, 0, 1, 2].map(i => [new THREE.ConeGeometry(.15, .4, 4).scale(.4, 1, 1), DU, M(0, r * Math.cos(i * .36) + .1, r * 1.25 * Math.sin(i * .36), i * .36)])], 0, 0, z)), schwanz = teil([[schlauch([[0, -1.2, 0], [0, .3, -.5], [0, 1.1, -1.2], [0, 1.5, -.9]], [.34, .26, .16, .05]), GR], [new THREE.ConeGeometry(.34, .6, 4).scale(1, 1, .25), DU, M(0, 1.62, -.82, .5)]], 0, 0, -9.2);
  const ring = new THREE.Mesh(new THREE.RingGeometry(.82, 1, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xdfeef0, transparent: true, opacity: 0, depthWrite: false })), ringe = [0, 1, 2].map(() => { const q = ring.clone(); q.material = ring.material.clone(); q.renderOrder = 41; scene.add(q); q.visible = false; return q; });
  G.position.set(NX, y0, NZ); G.visible = false; G.rotation.order = 'YXZ'; scene.add(G); const N = { t: -1 }; let Z = [], a = 0, laut = 0;
  const weich = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
  W.update.push(() => {
    if (N.t < 0) return; N.t += W.dt; const t = N.t, T = W.time.value; if (t > DAUER) { N.t = -1; W.nessi = G.visible = false; for (const q of ringe) q.visible = false; return; }
    const auf = weich((t - 1.4) / 3) * weich((DAUER - t) / 3); W.nessi = auf > .5; G.visible = t > 1.2; const zu = Math.atan2(S.x - NX, S.z - NZ); G.rotation.y = zu + 1.05; G.position.y = y0 - (1 - auf) * 5.4;
    vorn.rotation.z = Math.sin(T * .9) * .05; vorn.rotation.x = Math.sin(T * .7) * .04; kopf.position.set(-Math.sin(vorn.rotation.z) * 3.85, 3.85, .12 + Math.sin(vorn.rotation.x) * 3.85); kopf.rotation.set(.12 + Math.sin(T * 1.3) * .07 - (t > laut && t < laut + 1.6 ? .35 : 0), -1.05 + Math.sin(T * .5) * .12, Math.sin(T * 1.1) * .08); buckel.forEach((q, i) => { q.position.y = -.28 + Math.sin(T * 1.5 - i * 1.1) * .3; }); schwanz.position.y = Math.sin(T * 1.5 - 3.6) * .3; schwanz.rotation.z = Math.sin(T * 2) * .25;
    auge.material.emissiveIntensity = W.night.value * 1.3; ringe.forEach((q, i) => { q.material.color.setRGB(.87, .93, .94).multiply(W.light.value); const u = (T * .33 + i / 3) % 1; q.visible = true; q.position.set(NX, y0 + .06, NZ); q.scale.setScalar(1 + u * 7); q.material.opacity = (1 - u) * .4 * weich(t) * weich((DAUER - t) / 2); });
    if (a === 0) { a = 1; melde('blubb', NX, y0, NZ); } if (a === 1 && t > 4.4) { a = 2; laut = t; melde('ruf', NX, y0 + 4, NZ); } if (a === 2 && t > 14) { a = 3; laut = t; melde('ruf', NX, y0 + 4, NZ); } if (a === 3 && t > DAUER - 2.5) { a = 4; melde('blubb', NX, y0, NZ); }
  });
  const komm = () => { if (N.t < 0) { N.t = 0; a = 0; laut = 99; } };
  N.zeichen = () => { if (hyp(S.x - NX, S.z - NZ) > 75) return; const j = performance.now(); Z = [...Z.filter(q => j - q < 5000), j]; if (Z.length > 2) { Z = []; komm(); } }; N.komm = komm; return N;
}