// Spielablauf: Himmel, Figur und Rad, Steuerung, Karte, Ton.
import * as THREE from 'three';
import { merge } from './details.js';
import { himmel, luftverkehr } from './himmel.js';
import { Figur, helm } from './modelle.js';
import { Physik, rand } from './physik.js';
import { Ton } from './ton.js';
import { nessi } from './geheim.js';
import { W, load, build, ground, waterAt, cls, collide, X0, Z0, SIZE } from './world.js';
const $ = i => document.getElementById(i), V3 = THREE.Vector3, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), TAU = Math.PI * 2;
const touch = matchMedia('(pointer:coarse)').matches, cv = $('c');
const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
let ratio = Math.min(devicePixelRatio, touch ? 1.2 : 1.25); { const g = R.getContext(), x = g.getExtension('WEBGL_debug_renderer_info'); if (x && /Intel|SwiftShader/.test(g.getParameter(x.UNMASKED_RENDERER_WEBGL))) ratio = Math.min(ratio, 1); } R.setPixelRatio(ratio); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene, cam = new THREE.PerspectiveCamera(68, 1, .12, 6000);
const fit = () => { R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); }; addEventListener('resize', fit); fit();

// ---------- Himmel und Tageszeit ----------
const sun = new THREE.DirectionalLight(0xffffff, 3), hemi = new THREE.HemisphereLight(0xbfd6f2, 0x6f6a4c, 1); sun.castShadow = true; R.shadowMap.autoUpdate = false; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0004; sun.shadow.normalBias = .06; Object.assign(sun.shadow.camera, { left: -85, right: 85, top: 85, bottom: -85, near: 10, far: 900 }); scene.add(sun, sun.target, hemi);
scene.fog = new THREE.FogExp2(0xffffff, .0002); const HI = himmel(R, scene, W.time), sky = HI.mesh; luftverkehr(scene, W);
// el, az Sonne oder Mond · s, sc Licht · h, e Umgebung · x Belichtung · lh Helligkeit am Horizont · du Dunst · wd Bewölkung · wl, wa Wolkenlicht · ci Schleierwolken · ws Wolkenschatten · tn Talnebel · fd Fernsicht
const ZEIT = [{ n: 'Mittag', el: 48, az: 165, s: 3.5, sc: 0xfff1dc, h: 1.3, e: .55, x: .88, ni: 0, lh: .68, du: 4, wd: .36, wl: 2, wa: 1.3, ci: .3, ws: .62, tn: 0, fd: .00019 }, { n: 'Abend', el: 9, az: 262, s: 3.3, sc: 0xffa050, h: 1, e: .5, x: .95, ni: .3, lh: .42, du: 9, wd: .38, wl: 1.7, wa: .9, ci: .5, ws: .35, tn: .0004, fd: .00024 }, { n: 'Nacht', el: 38, az: 200, s: .3, sc: 0x9fb8e6, h: .22, e: .4, x: 1.35, ni: 1.6, lh: .03, du: 5, wd: .33, wl: .055, wa: .7, ci: .15, ws: .3, tn: .0006, fd: .0002 }, { n: 'Morgen', el: 12, az: 98, s: 3, sc: 0xffc48a, h: 1, e: .55, x: .92, ni: .1, lh: .5, du: 11, wd: .34, wl: 1.6, wa: 1, ci: .4, ws: .3, tn: .0045, fd: .0003 }];
let zeit = 0; const sdir = new V3;
function setTime(i) {
  zeit = i; audioT?.tag(i); const z = ZEIT[i], e = z.el * Math.PI / 180, a = z.az * Math.PI / 180; sdir.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); sun.color.set(z.sc); sun.intensity = z.s; hemi.intensity = z.h; const F = HI.setze(z, sdir, i === 2), hell = Math.max(F.rand.r, F.rand.g, F.rand.b); hemi.color.copy(F.rand).lerp(F.oben, .4).multiplyScalar(1 / hell).lerp(new THREE.Color(0xfff0dc), i === 2 ? 0 : .3);
  scene.fog.density = z.fd; R.toneMappingExposure = z.x; W.night.value = z.ni; if (W.lamp) W.lamp.emissiveIntensity = z.ni * 2.5; for (const l of W.lamps) l.emissiveIntensity = z.ni * 1.6; W.light.value.set(z.sc).lerp(F.rand.clone().multiplyScalar(1 / hell), .5).multiplyScalar(i === 2 ? .16 : i === 1 ? .8 : 1); head.intensity = i === 2 ? 60 : 0;
  scene.environment = HI.env; scene.environmentIntensity = z.e; $('bZeit').textContent = z.n;
}
const head = new THREE.SpotLight(0xfff0d0, 0, 45, .5, .6, 1.4); scene.add(head, head.target);

// ---------- Figur und Fahrrad ----------
const mat = (c, r = .8, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
const paint = mat(0xb3202a, .3, .3), black = mat(0x16181a, .6), steel = mat(0xb9bec2, .3, .8);
const cyl = new THREE.CylinderGeometry(1, 1, 1, 10), upv = new V3(0, 1, 0), td = new V3;
const rod = (g, m, r, a, b) => { const q = new THREE.Mesh(cyl, m); q.castShadow = true; g.add(q); q.r = r; if (a) span(q, a, b); return q; };
function span(q, a, b) { td.subVectors(b, a); const l = td.length(); q.scale.set(q.r, l, q.r); q.position.addVectors(a, b).multiplyScalar(.5); q.quaternion.setFromUnitVectors(upv, td.divideScalar(l || 1)); }
const v = (x, y, z) => new V3(x, y, z);                       // Blickrichtung der Modelle: +z
const bike = new THREE.Group, fork = new THREE.Group, wheels = [];
function wheel(g, z) { const w = new THREE.Group; w.position.set(0, .345, z); const t = new THREE.Mesh(new THREE.TorusGeometry(.325, .02, 8, 36).rotateY(Math.PI / 2), black), f = new THREE.Mesh(new THREE.TorusGeometry(.3, .011, 6, 36).rotateY(Math.PI / 2), steel); t.castShadow = true; w.add(t, f); for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; rod(w, steel, .0016, v(i % 2 ? .025 : -.025, 0, 0), v(0, Math.sin(a) * .3, Math.cos(a) * .3)); } g.add(w); wheels.push(w); return w; }
const BB = v(0, .3, -.06), SE = v(0, .92, -.24), HT = v(0, .86, .4), HB = v(0, .68, .45), RA = v(0, .345, -.5);
rod(bike, paint, .019, BB, SE.clone().setY(.8)); rod(bike, steel, .013, v(0, .78, -.2), SE); rod(bike, paint, .019, v(0, .76, -.195), HT); rod(bike, paint, .023, BB, HB); for (const s of [-.05, .05]) { rod(bike, paint, .009, BB, v(s, .345, -.5)); rod(bike, paint, .008, v(0, .76, -.195), v(s, .345, -.5)); } rod(bike, paint, .024, HB, HT); wheel(bike, -.5);
{ const s = new THREE.Mesh(new THREE.BoxGeometry(.15, .05, .26), black); s.position.copy(SE).add(v(0, .02, 0)); bike.add(s); const r = new THREE.Mesh(new THREE.TorusGeometry(.09, .006, 6, 24).rotateY(Math.PI / 2), steel); r.position.copy(BB).setX(.05); bike.add(r); }
fork.position.set(0, 0, .43); bike.add(fork); wheel(fork, .13); for (const s of [-.045, .045]) rod(fork, paint, .01, v(s, .68, .02), v(s, .345, .13)); rod(fork, steel, .014, v(0, .86, -.03), v(0, .98, -.05)); for (const s of [-1, 1]) { rod(fork, steel, .012, v(0, .98, -.05), v(s * .27, 1.0, -.02)); rod(fork, black, .017, v(s * .27, 1.0, -.02), v(s * .33, .995, -.13)); } { const b = new THREE.Mesh(new THREE.SphereGeometry(.028, 12, 8), steel); b.position.set(-.17, 1.02, -.03); fork.add(b); const l = new THREE.Mesh(new THREE.SphereGeometry(.035, 12, 8), mat(0xf5f5e8, .2)); l.position.set(0, .93, .05); fork.add(l); }
const crank = [rod(bike, steel, .01), rod(bike, steel, .01)], ped = [0, 1].map(() => { const p = new THREE.Mesh(new THREE.BoxGeometry(.09, .02, .08), black); bike.add(p); return p; });
let man, hut; scene.add(bike);
function bikeGeometry() { const L = []; bike.updateMatrixWorld(true); bike.traverse(o => { if (o.isMesh && o.r !== .0016 && o.visible) { o.updateWorldMatrix(true, false); L.push([o.geometry, o.material === paint ? 0x1f5f7a : o.material.color.getHex(), o.matrixWorld.clone()]); } }); return merge(L); }
let phase = 0, crankA = 0;
function kurbel() { for (const i of [0, 1]) { const s = i ? 1 : -1, a = crankA + i * Math.PI, p = v(s * .1, BB.y - Math.sin(a) * .17, BB.z + Math.cos(a) * .17); span(crank[i], v(s * .07, BB.y, BB.z), p); ped[i].position.copy(p).setX(s * .14); } }
let gang = 0;
function pose(riding, sp, dt) {
  man.wahl = riding ? S.third ? 'helm' : 'arme' : undefined; man.stufe(0); hut.visible = riding && S.third;
  if (riding) { kurbel(); const st = fork.rotation.y; man.radeln(crankA + Math.PI, [1, -1].map(s => v(s * .3, 1.0, -.1).applyAxisAngle(upv, st).add(v(0, 0, .43)))); hut.position.copy(man.kopfP).add(td.set(0, -.004, -.004).applyQuaternion(man.kopfQ)); hut.quaternion.copy(man.kopfQ); }
  else { gang += ((sp > .15 ? 1 : 0) - gang) * Math.min(1, dt * 8); man.gehen(phase, Math.max(.6, sp), gang, W.time.value); }
}

// ---------- Zustand und Eingabe ----------
const S = { x: 60, z: 78, y: 0, vy: 0, h: 0, v: 0, st: 0, lean: 0, yaw: 0, pitch: -.03, rad: false, third: false, km: 0, on: false, map: false }, key = {}, joy = { x: 0, y: 0 }; let manualLook = 0, slope = 0;
const FAST = () => key.ShiftLeft || key.ShiftRight || joy.fast;
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (!S.on) return; if (e.target.tagName === 'BUTTON' && ['Space', 'Enter'].includes(e.code)) return; key[e.code] = 1; if (/Arrow|Space/.test(e.code)) e.preventDefault(); if (e.repeat) return; ({ KeyE: mode, KeyV: view, KeyM: () => map(!S.map), KeyT: () => setTime((zeit + 1) % 4), Escape: () => map(false), Space: () => { if (S.map) return; if (S.rad) bell(); else P.sprung(); NE.zeichen(); } })[e.code]?.(); });
addEventListener('keyup', e => { key[e.code] = 0; }); addEventListener('blur', () => { for (const k in key) key[k] = 0; });
const look = (dx, dy, k) => { S.yaw -= dx * k; S.pitch = clamp(S.pitch - dy * k, -1.35, 1.25); manualLook = 1.6; };
const ptr = {}; cv.addEventListener('pointerdown', e => { cv.focus(); audio(); cv.setPointerCapture(e.pointerId); const left = e.pointerType === 'touch' && e.clientX < innerWidth * .45; if (S.on && e.pointerType === 'touch' && !left) NE.zeichen(); ptr[e.pointerId] = { x: e.clientX, y: e.clientY, left, ox: e.clientX, oy: e.clientY }; if (e.pointerType === 'mouse' && S.on) { try { const p = cv.requestPointerLock?.(); p?.catch?.(() => { }); } catch { } } });
cv.addEventListener('pointermove', e => { const p = ptr[e.pointerId]; if (document.pointerLockElement === cv) return look(clamp(e.movementX, -200, 200), clamp(e.movementY, -200, 200), .0022); if (!p) return; if (p.left) { const dx = clamp((e.clientX - p.ox) / 55, -1, 1), dy = clamp((e.clientY - p.oy) / 55, -1.6, 1); joy.x = Math.abs(dx) < .12 ? 0 : dx; joy.y = -clamp(dy, -1, 1); joy.fast = dy < -1.3; $('stick').firstElementChild.style.transform = `translate(${dx * 35}px,${clamp(dy, -1, 1) * 35}px)`; } else look(e.clientX - p.x, e.clientY - p.y, .0045); p.x = e.clientX; p.y = e.clientY; });
for (const t of ['pointerup', 'pointercancel']) cv.addEventListener(t, e => { if (ptr[e.pointerId]?.left) { joy.x = joy.y = 0; joy.fast = false; $('stick').firstElementChild.style.transform = ''; } delete ptr[e.pointerId]; });
function mode() { S.rad = !S.rad; S.v = 0; P.ruhig(); if (S.rad) { S.h = S.yaw; S.yaw = 0; } else { S.yaw = S.h + S.yaw; } $('bModus').textContent = S.rad ? 'Absteigen' : 'Aufs Rad'; }
function view() { S.third = !S.third; }

// ---------- Bewegung ----------
const pos = v(0, 0, 0); let P = null, audioT = null, NE = null; const blocked = rand, E = { vor: 0, quer: 0, schnell: false };
function step(dt) {
  E.vor = clamp((key.KeyW || key.ArrowUp ? 1 : 0) - (key.KeyS || key.ArrowDown ? 1 : 0) + joy.y, -1, 1); E.quer = clamp((key.KeyD || key.ArrowRight ? 1 : 0) - (key.KeyA || key.ArrowLeft ? 1 : 0) + joy.x, -1, 1); E.schnell = !!FAST(); P.schritt(dt, E); phase = P.phase; crankA = P.kurbel; slope = P.steig;
  if (S.rad) { for (const w of wheels) w.rotation.x += S.v * dt / .345; if (manualLook > 0) manualLook -= dt; else if (S.v > 1) { S.yaw *= Math.exp(-dt * 2.2); if (!touch && document.pointerLockElement !== cv) S.pitch += (-.06 - S.pitch) * Math.min(1, dt); } }
}
const look3 = v(0, 0, 0), eye = v(0, 0, 0); let sl = 0, gy = 0, bobA = 0, shN = 9, shX = 0, shZ = 0;
function render(dt) {
  gy += (S.y - gy) * (Math.abs(S.y - gy) > 3 || S.luft > .05 ? 1 : 1 - Math.exp(-dt * 18)); sl += (Math.atan(slope) - sl) * Math.min(1, dt * 8);
  bike.visible = S.rad; const hoch = gy + (S.rad ? S.ruettel + S.feder * .3 : 0); bike.position.set(S.x, hoch, S.z); bike.rotation.set(-sl + (S.rad ? S.nick : 0), S.h + Math.PI, 0, 'YXZ'); bike.rotation.z = -S.lean; fork.rotation.y = S.st; const mq = man.mesh; mq.position.copy(bike.position); mq.rotation.copy(bike.rotation); if (!S.rad) mq.rotation.set(0, S.h + Math.PI, 0); mq.visible = S.third || S.rad; if (mq.visible) pose(S.rad, S.v, dt);

  const a = S.rad ? S.h + S.yaw : S.yaw, cx = Math.cos(S.pitch), dx = -Math.sin(a) * cx, dy = Math.sin(S.pitch), dz = -Math.cos(a) * cx;
  if (S.third) { const D = S.rad ? 4.6 : 3.4, t = v(S.x, gy + 1.45, S.z); let d = D; for (let i = 1; i <= 10; i++) { pos.set(S.x - dx * D * i / 10, 0, S.z - dz * D * i / 10); const px = pos.x, pz = pos.z; if (collide(pos, .2) || Math.hypot(px - pos.x, pz - pos.z) > .01) { d = Math.max(.7, D * (i - 1) / 10); break; } } eye.set(t.x - dx * d, t.y - dy * d + .35, t.z - dz * d); eye.y = Math.max(eye.y, ground(eye.x, eye.z) + .3); }
  else { bobA = S.rad ? 0 : Math.abs(Math.sin(phase)) * .035 * Math.min(1, S.v / 1.5); const f = S.rad ? .02 : 0, hx = -Math.sin(S.h) * f, hz = -Math.cos(S.h) * f; eye.set(S.x + hx - Math.cos(S.h) * Math.sin(S.lean) * 1.3 * (S.rad ? 1 : 0), gy + (S.rad ? 1.62 + S.ruettel * .6 : 1.68) + S.feder + bobA, S.z + hz + Math.sin(S.h) * Math.sin(S.lean) * 1.3 * (S.rad ? 1 : 0)); }
  cam.position.copy(eye); cam.up.set(0, 1, 0); cam.lookAt(look3.set(eye.x + dx, eye.y + dy, eye.z + dz)); if (S.rad && !S.third) cam.rotateZ(S.lean * .55); if (Math.abs(S.nick) > .0005 && !S.third) cam.rotateX(-S.nick * .7); const fv = 68 + (S.rad ? clamp(S.v - 5, 0, 12) * .8 : 0); if (Math.abs(cam.fov - fv) > .05) { cam.fov += (fv - cam.fov) * Math.min(1, dt * 3); cam.updateProjectionMatrix(); }
  sky.position.copy(eye); HI.tick(); const q = 85 * 2 / 2048 * 8, ax = eye.x - Math.sin(a) * 35, az = eye.z - Math.cos(a) * 35; sun.target.position.set(Math.round(ax / q) * q, Math.round(gy), Math.round(az / q) * q); sun.position.copy(sun.target.position).addScaledVector(sdir, 400);
  if (head.intensity) { head.position.set(S.x, gy + (S.rad ? .95 : 1.3), S.z); const b = S.rad ? S.h : S.yaw; head.target.position.set(S.x - Math.sin(b) * 14, ground(S.x - Math.sin(b) * 14, S.z - Math.cos(b) * 14) + .1, S.z - Math.cos(b) * 14); }
  for (const f of W.update) f(cam.position); if (++shN > 5 || Math.hypot(sun.target.position.x - shX, sun.target.position.z - shZ) > 3) { shN = 0; shX = sun.target.position.x; shZ = sun.target.position.z; R.shadowMap.needsUpdate = true; } R.render(scene, cam);
}

// ---------- Karte und Anzeige ----------
let D, streets = [], base; const mc = $('mini').getContext('2d');
const ORTE = [['Ortsmitte am Kelterbrunnen', 54.3, 85.3, 46.5, 76.3], ['Georgskirche', 74, 104, 81, 88], ['Schloss Kleiningersheim', 113, 165, 74, 160], ['Weinberghaus am Schönblick', 177.6, 91, 192, 80], ['Wendeplatte Gartenstraße', -214, -11, -196, -11], ['Schifflände am Neckar', 345, 246, 334, 229], ['Kleiningersheimer Mühle', 60.5, 344, 56.5, 357.2], ['Ortseingang von Großingersheim', -340, 219], ['Ortsausgang nach Hessigheim', -27, -360], ['Talhof', 716, -553], ['Rathaus, Hauptstraße 37', 63.6, 75.4, 65.5, 83.5], ['Backhaus an der Mühlsteige', 82, 95.3, 77.6, 97.2], ['Hauptstraße 30', -8, 73, 4.5, 68.2], ['Weinbergschützenhütte', -186.6, 387.07], ['Brunnen in der Hauptstraße', -76.3, 60, -74.8, 63.8], ['Wasserfassung Epplebrunnen', 621.4, -55.8, 607, -68], ['Dorffest am Schönblick', 241, 30, 245.5, 40.5], ['Vereinsheim Schönblick', 226, 50, 243, 55], ['Bücherschrank in der Bushütte', 149.5, 39.6, 150.9, 35.6], ['Bolzplatz an der Anlegestelle', 379, 158.6, 356, 176], ['Spielplatz am Saugraben', 258, -594, 248, -588], ['Spielplatz Heckenstraße', 200, -139, 209, -133.5], ['Spielplatz am Weidenweg', -147, -71, -137.5, -65], ['Spielplatz in den Linden', -116, 217, -108, 229], ['BMX-Bahn', -203, 630, -225, 664.5], ['Schönblickkindergarten', 197, 71, 190.5, 80.5], ['Gaststätte Linde, geschlossen', 229.3, -3.5, 223.5, -10.5], ['Terrasse der Linde', 236, 9, 239.8, 10.4], ['Gasthaus Rössle, geschlossen', 41, 90.6, 48.5, 88.2], ['Anglerheim', 495.6, -663.3, 498.6, -653.5], ['MSC-Vereinsheim', -272.8, 666.4, -262, 673]];
function snap(x, z) { let b = [1e9]; for (const [, h, p] of streets) if (h !== 'steps') for (let i = 1; i < p.length; i++) { const ex = p[i][0] - p[i - 1][0], ez = p[i][1] - p[i - 1][1], t = clamp(((x - p[i - 1][0]) * ex + (z - p[i - 1][1]) * ez) / (ex * ex + ez * ez || 1), 0, 1), qx = p[i - 1][0] + ex * t, qz = p[i - 1][1] + ez * t, d = Math.hypot(x - qx, z - qz); if (d < b[0]) b = [d, qx, qz, Math.atan2(-ex, -ez)]; } return b; }
function go(x, z, named, sx, sz) { let nx = x, nz = z, a = S.rad ? S.h : S.yaw; const s = snap(x, z); if (named || cls(x, z) === 7 || blocked(x, z)) { if (named ? s[0] < 90 : true) { nx = s[1]; nz = s[2]; } } a = s[0] > 5 && named ? Math.atan2(-(x - nx), -(z - nz)) : named ? s[3] + (-Math.sin(s[3]) * (60 - nx) - Math.cos(s[3]) * (80 - nz) < 0 ? Math.PI : 0) : a; if (sx !== undefined) { nx = sx; nz = sz; a = Math.atan2(-(x - sx), -(z - sz)); } S.x = nx; S.z = nz; S.y = gy = ground(nx, nz); S.v = S.vy = 0; P.ruhig(); S.pitch = z === 106 ? .22 : 0; if (S.rad) { S.h = a; S.yaw = 0; } else { S.yaw = S.h = a; } map(false); }
const planS = 1400 / SIZE; function map(on) { S.map = on; $('karte').hidden = !on; if (!on) return cv.focus(); document.exitPointerLock?.(); const g = $('plan').getContext('2d'); g.drawImage(base, 0, 0, 1400, 1400); const X = x => (x - X0) * planS, Z = z => (z - Z0) * planS; g.lineJoin = 'round'; g.textAlign = 'center'; const frei = []; for (const [n, x, z] of ORTE) { g.font = '600 24px "Barlow Semi Condensed",Arial'; const w = g.measureText(n).width + 20, px = clamp(X(x), w / 2 + 6, 1394 - w / 2), hi = /Kirche|Orts|kirche/.test(n) && !/eingang|ausgang/.test(n) ? n[0] === 'O' ? -34 : -62 : 14; g.fillStyle = '#12498f'; g.beginPath(); g.arc(X(x), Z(z), 7, 0, TAU); g.fill(); const lx = n[0] === 'O' && hi < 0 ? px - w / 2 - 6 : n[0] === 'G' ? px - w / 2 : px + (n[0] === 'W' || n[0] === 'S' ? w / 2 - 4 : 0), ly = n[0] === 'O' && hi < 0 ? Z(z) - 16 : n[0] === 'W' ? Z(z) - 40 : n[0] === 'G' ? Z(z) + 14 : Z(z) + 12; let ty = Math.min(ly, 1362); const eng = () => frei.some(q => Math.abs(q[0] - lx) < (q[2] + w) / 2 + 4 && Math.abs(q[1] - ty) < 35); if (eng()) ty = Z(z) - 46; if (eng()) continue; frei.push([lx, ty, w]); g.fillRect(lx - w / 2, ty, w, 32); g.fillStyle = '#fff'; g.fillText(n, lx, ty + 24); } g.save(); g.translate(X(S.x), Z(S.z)); g.rotate(-(S.rad ? S.h : S.yaw)); arrow(g, 20); g.restore(); $('zu').focus(); }
function arrow(g, r) { g.fillStyle = '#e2231a'; g.strokeStyle = '#fff'; g.lineWidth = r / 6; g.beginPath(); g.moveTo(0, -r); g.lineTo(r * .7, r * .8); g.lineTo(0, r * .4); g.lineTo(-r * .7, r * .8); g.closePath(); g.fill(); g.stroke(); }
$('plan').onclick = e => { const r = $('plan').getBoundingClientRect(); go(X0 + (e.clientX - r.left) / r.width * SIZE, Z0 + (e.clientY - r.top) / r.height * SIZE); };
for (const [n, x, z, sx, sz] of ORTE) { const b = document.createElement('button'); b.textContent = n; b.onclick = () => go(x, z, true, sx, sz); $('orte').append(b); }
function hud() {
  let n = '', b = 9; for (const [t, , p] of D.map.streets) for (let i = 1; i < p.length; i++) { const ex = p[i][0] - p[i - 1][0], ez = p[i][1] - p[i - 1][1], q = clamp(((S.x - p[i - 1][0]) * ex + (S.z - p[i - 1][1]) * ez) / (ex * ex + ez * ez || 1), 0, 1), d = Math.hypot(S.x - p[i - 1][0] - ex * q, S.z - p[i - 1][1] - ez * q); if (d < b) { b = d; n = t; } }
  $('strasse').textContent = W.nessi && Math.hypot(S.x - 353, S.z - 253) < 90 ? 'Neckar-Nessi!' : n || ({ 4: 'Im Weinberg', 5: 'Unter Bäumen', 3: 'Auf dem Acker', 2: 'Feldweg', 1: 'Weg' })[cls(S.x, S.z)] || 'Auf der Wiese'; $('tempo').textContent = Math.abs(S.v * 3.6).toFixed(0); $('hoehe').textContent = `${S.y.toFixed(0)} m ü. NHN` + (S.rad && Math.abs(slope) > .015 ? `, ${slope > 0 ? 'Steigung' : 'Gefälle'} ${Math.abs(slope * 100).toFixed(0)} %` : ''); $('strecke').textContent = S.km < 1000 ? `${S.km.toFixed(0)} m unterwegs` : `${(S.km / 1000).toFixed(2).replace('.', ',')} km unterwegs`;
  const c = 336, z = 1.5; mc.save(); mc.fillStyle = '#9fb08a'; mc.fillRect(0, 0, c, c); mc.translate(c / 2, c / 2); mc.rotate(S.rad ? S.h : S.yaw); mc.scale(z, z); mc.translate(-S.x, -S.z); mc.drawImage(base, X0, Z0, SIZE, SIZE); mc.restore(); mc.save(); mc.translate(c / 2, c / 2); arrow(mc, 18); mc.restore();
}
function drawBase() { base = document.createElement('canvas'); base.width = base.height = 2000; const g = base.getContext('2d'); g.drawImage(D.g_all, 0, 0, 2000, 2000); g.fillStyle = '#fff3'; g.fillRect(0, 0, 2000, 2000); g.translate(-X0, -Z0); g.lineCap = g.lineJoin = 'round'; for (const [w, c] of [[9, '#0006'], [6, '#fff']]) for (const p of D.map.lines.road) { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](...q)); g.stroke(); } }

// ---------- Ton ----------
let on = true, bv = v(0, 0, 0);
function audio() { if (!on) return; if (audioT) return audioT.C.state === 'suspended' && audioT.C.resume(); try { audioT = new Ton(new AudioContext, S, D); audioT.tag(zeit); audioT.C.resume(); } catch (e) { console.warn('Ton nicht verfügbar', e); audioT = null; on = false; } }
function bell() { audio(); audioT?.klingel(); }
function sound(dt) { if (!audioT || !on) return; cam.getWorldDirection(bv); const l = Math.hypot(bv.x, bv.z) || 1; audioT.takt(dt, cam.position, bv.x / l, bv.z / l); }
document.addEventListener('visibilitychange', () => { if (audioT) document.hidden ? audioT.C.suspend() : on && audioT.C.resume(); });

// ---------- Start ----------
$('bModus').onclick = () => { mode(); cv.focus(); }; $('bSicht').onclick = () => { view(); cv.focus(); }; $('bZeit').onclick = () => { setTime((zeit + 1) % 4); cv.focus(); }; $('bKarte').onclick = $('mini').onclick = () => map(true); $('zu').onclick = () => map(false); $('bTon').onclick = () => { on = !on; $('bTon').textContent = on ? 'Ton aus' : 'Ton an'; if (on) audio(); audioT?.aus(on); cv.focus(); };
function start(rad) { S.on = true; $('start').hidden = true; $('hud').hidden = false; $('stick').hidden = !touch; if (rad !== S.rad) mode(); if (rad) S.third = true; audio(); cv.focus(); }
$('sFuss').onclick = () => start(false); $('sRad').onclick = () => start(true);
let last = 0, ht = 0, slow = 0, nf = 0, intro = 0;
function frame(t) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (t - last) / 1000 || .016), raw = t - last; last = t; if (document.hidden) return; W.time.value += dt; W.dt = dt; W.player = S.on ? S : null; if (S.map) return;
  if (S.on) { const n = Math.ceil(dt / .017); for (let i = 0; i < n; i++) step(dt / n); render(dt); sound(dt); if ((ht -= dt) < 0) { ht = .1; hud(); } } else { intro += dt * .03; const a = 2.2 + Math.sin(intro) * .5; showcase(a); }
  if (raw < 120) { slow += raw; if (++nf === 60) { const f = slow / nf; slow = nf = 0; if (f > 30 && ratio > .75) { ratio *= .85; R.setPixelRatio(ratio); fit(); } else if (f > 34 && W.q > .5) W.q -= .15; } }
}
function showcase(a) { const c = W.castle, x = c.x + Math.sin(a) * 190, z = c.z + Math.cos(a) * -190; cam.position.set(x, Math.max(c.y + 22, ground(x, z) + 14), z); cam.lookAt(c.x - 20, c.y + 4, c.z - 40); sky.position.copy(cam.position); HI.tick(); sun.target.position.copy(c); sun.position.copy(c).addScaledVector(sdir, 400); bike.visible = man.mesh.visible = false; for (const f of W.update) f(cam.position); R.shadowMap.needsUpdate = true; R.render(scene, cam); }
async function boot(saved) {
  try {
    const wait = () => new Promise(r => setTimeout(r, 20)); await document.fonts?.load('600 40px "Barlow Semi Condensed"').catch(() => { });
    D = await load(p => { $('balken').style.width = p * 80 + '%'; }); let i = 0; kurbel(); for (const [n, f] of build(scene, D, bikeGeometry())) { $('ladetext').textContent = n; $('balken').style.width = 80 + ++i * 2.8 + '%'; await wait(); f(); } man = new Figur(W.modelle, 'jung_m'); hut = helm(0xf2f2ee); man.mesh.add(hut); scene.add(man.mesh); P = new Physik(S, scene, D, (a, o) => audioT?.ereignis(a, o)); NE = nessi(scene, S, (a, x, y, z) => audioT?.nessi(a, x, y, z));
    streets = [...D.map.streets, ...D.map.lines.road.map(p => ['', 'road', p])]; drawBase(); setTime(saved?.zeit ?? 0); S.y = gy = ground(S.x, S.z); S.x = 27; S.z = 71; S.y = gy = ground(27, 71); S.yaw = S.h = Math.atan2(-33, -17);
    W.eager = true; showcase(2.2); W.eager = false; $('lade').hidden = true; $('wahl').hidden = false; if (saved?.on) { start(saved.rad); for (const k of ['x', 'z', 'h', 'yaw', 'pitch', 'third', 'km']) S[k] = saved[k]; S.y = gy = ground(S.x, S.z); } requestAnimationFrame(frame);
  } catch (e) { console.error(e); $('ladetext').textContent = 'Die Welt konnte nicht geladen werden: ' + e.message; }
}
window.claude?.hot?.snapshot?.(() => ({ ...S, zeit })); if (window.claude?.hot?.ready) window.claude.hot.ready(boot); else boot(window.claude?.hot?.data);
window.K = { Ton, get NE() { return NE; }, get P() { return P; }, get D() { return D; }, get ton() { return audioT; },  THREE, get man() { return man; }, HI, ZEIT, S, W, R, cam, scene, go, step, render, setTime, start, hud, key, map, ground, cls };
