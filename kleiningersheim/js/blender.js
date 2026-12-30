// In Blender modellierte Objekte: Kanten gebrochen, Umgebungsschatten in den Eckfarben
import * as THREE from 'three';
let Q = null; const fertig = {};
export const lade = d => { Q = d; };
const roh = (s, T) => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return new T(a.buffer); };
export function bau(name, uv = 0) {              // uv: Texturwiederholung je Meter, nach Hauptrichtung gelegt
  if (fertig[name]) return fertig[name]; const r = Q[name], p = roh(r.p, Int16Array), n = roh(r.nn, Int8Array), c = roh(r.c, Uint8Array), P = new Float32Array(p.length), N = new Float32Array(p.length), C = new Float32Array(p.length), g = new THREE.BufferGeometry();
  for (let i = 0; i < p.length; i++) { P[i] = p[i] / 32767 * r.g; N[i] = n[i] / 127; C[i] = (c[i] / 255) ** 2; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setIndex(new THREE.BufferAttribute(roh(r.i, r.n < 65536 ? Uint16Array : Uint32Array), 1));
  const U = new Float32Array(r.n * 2); if (uv) for (let i = 0; i < r.n; i++) { const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], a = Math.abs(N[i * 3]), b = Math.abs(N[i * 3 + 1]), d = Math.abs(N[i * 3 + 2]); U[i * 2] = (a > b && a > d ? z : x) * uv; U[i * 2 + 1] = (b >= a && b >= d ? z : y) * uv; } g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
  return fertig[name] = g;
}
// Volle Modelle nur für die nächsten Stücke, deren Vorderseite zur Kamera zeigt; dahinter bleiben die flachen
export function nah(scene, W, name, mat, L, set, max, weit) {
  const I = new THREE.InstancedMesh(bau(name), mat, max), m = new THREE.Matrix4, c = new THREE.Color, Z = {}, z = 20; I.count = 0; I.frustumCulled = false; I.receiveShadow = true; I.instanceMatrix.setUsage(THREE.DynamicDrawUsage); I.setColorAt(0, c.set(0xffffff)); scene.add(I);
  for (const o of L) (Z[Math.floor(o[0] / z) + ',' + Math.floor(o[2] / z)] ||= []).push(o); let px = 1e9, pz = 0;
  W.update.push(k => {
    if (Math.hypot(k.x - px, k.z - pz) < 1.5) return; px = k.x; pz = k.z; const T = [], r = Math.ceil(weit / z), i0 = Math.floor(px / z), j0 = Math.floor(pz / z);
    for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) for (const o of Z[(i0 + i) + ',' + (j0 + j)] || []) { const dx = px - o[0], dz = pz - o[2], d = Math.hypot(dx, dz, k.y - o[1]); if (d < weit && dx * Math.sin(o[3]) + dz * Math.cos(o[3]) > -1.5) T.push([d, o]); }
    T.sort((a, b) => a[0] - b[0]); I.count = Math.min(max, T.length); I.visible = I.count > 0;
    for (let i = 0; i < I.count; i++) { c.set(0xffffff); set(T[i][1], m, c); I.setMatrixAt(i, m); I.setColorAt(i, c); } I.instanceMatrix.needsUpdate = I.instanceColor.needsUpdate = true;
  }); return I;
}
