// Verkehr im ganzen Ort: Fahrnetz mit rechten Spuren, Vorrang an Kreuzungen und Wenden auf der Wendeplatte.
import * as THREE from 'three';
import { merge, rnd } from './details.js';
import { Fuhrpark, wagenMasse } from './modelle.js';
import { W, ground, inside, road } from './world.js';
const TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), hyp = Math.hypot, B = (a, b, c) => new THREE.BoxGeometry(a, b, c);
export function netz(D) {
  const N = new Map, node = p => { const k = p[0] + ',' + p[1]; if (!N.has(k)) N.set(k, { x: p[0], z: p[1], e: [], by: null }); return N.get(k); }, E = [];
  for (const raw of D.map.net) {
    let p = raw; for (let k = 0; k < 2; k++) { const q = [p[0]]; for (let i = 1; i < p.length; i++) { const a = p[i - 1], b = p[i]; q.push([0, 1, 2].map(j => a[j] * .75 + b[j] * .25), [0, 1, 2].map(j => a[j] * .25 + b[j] * .75)); } q.push(p[p.length - 1]); p = q; }
    const c = []; let l = 0; for (let i = 1; i < p.length; i++) { const a = p[i - 1], b = p[i], d = hyp(b[0] - a[0], b[1] - a[1]); while (l < d) { const t = l / d; c.push([0, 1, 2].map(j => a[j] + (b[j] - a[j]) * t)); l += 1; } l -= d; } c.push(p[p.length - 1]);
    const e = { a: node(raw[0]), b: node(raw[raw.length - 1]), c, n: 0, by: null, eng: Math.min(...c.map(q => q[2])) < 4.1, mitte: c[c.length >> 1] }; E.push(e); e.a.e.push(e); if (e.b !== e.a) e.b.e.push(e);
  }
  // dicht benachbarte Kreuzungen gelten als eine
  for (let i = E.length - 1; i >= 0; i--) { const e = E[i]; if (e.a === e.b || e.c.length > 11 || e.a.e.length < 3 || e.b.e.length < 3) continue; E.splice(i, 1); const q = e.a, r = e.b; q.x = (q.x + r.x) / 2; q.z = (q.z + r.z) / 2; q.gr = 1; q.e = [...q.e, ...r.e].filter(f => f !== e); for (const f of r.e) { if (f.a === r) f.a = q; if (f.b === r) f.b = q; } for (const [k, v] of N) if (v === r) N.delete(k); }
  // spitze Einmündungen: Spuren überlappen sich weiter als der Kreuzungsbogen
  for (const q of N.values()) { q.spitz = 0; if (q.e.length < 3) continue; const A = []; for (const e of q.e) for (const v of e.a === e.b ? [1, 0] : [e.a === q]) { const p = v ? e.c[Math.min(9, e.c.length - 1)] : e.c[Math.max(0, e.c.length - 10)]; A.push(Math.atan2(p[0] - q.x, p[1] - q.z)); } let m = 9; for (let i = 0; i < A.length; i++) for (let j = 0; j < i; j++) m = Math.min(m, Math.abs(Math.atan2(Math.sin(A[i] - A[j]), Math.cos(A[i] - A[j])))); if (m < 1.1) q.spitz = Math.min(17, 5.2 / Math.sin(Math.max(.3, m)) + 3); }
  return { N: [...N.values()], E };
}
// Spur einer Kante in Fahrtrichtung, an beiden Enden für den Kreuzungsbogen gekürzt
function spur(e, vor) {
  const c = vor ? e.c : [...e.c].reverse(), n = c.length, cut = q => q.e.length === 1 ? Math.min(7, n * .4) : Math.min(q.gr ? 4 : 5.5, n * .38), i0 = Math.round(cut(vor ? e.a : e.b)), i1 = n - 1 - Math.round(cut(vor ? e.b : e.a)), P = [];
  for (let i = i0; i <= i1; i++) { const a = c[Math.max(0, i - 2)], b = c[Math.min(n - 1, i + 2)], l = hyp(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l; let w = 0, m = 0; for (let k = -4; k < 5; k++) if (c[i + k]) { w += c[i + k][2]; m++; } const o = clamp(w / m / 2 - 1.12, .12, 1.5); let q = o; if (road(c[i][0], c[i][1]) > .9) while (q > .1 && road(c[i][0] - uz * q, c[i][1] + ux * q) < 1.05) q -= .1; P.push({ x: c[i][0] - uz * q, z: c[i][1] + ux * q, ux, uz, e: e.eng ? e : null, w: w / m }); }
  for (let k = 0; k < 3; k++) for (let i = 1; i < P.length - 1; i++) { P[i].x = (P[i - 1].x + P[i].x * 2 + P[i + 1].x) / 4; P[i].z = (P[i - 1].z + P[i].z * 2 + P[i + 1].z) / 4; }
  return P;
}
function bogen(A, Z, q, wende) {              // weicher Bogen von Spurende A zu Spuranfang Z über Knoten q
  const d = hyp(Z.x - A.x, Z.z - A.z), k = wende ? 9 : d * .42, s = wende ? 2.6 : 0, P = [A.x + A.ux * k - A.uz * s, A.z + A.uz * k + A.ux * s], Q = [Z.x - Z.ux * k - Z.uz * s, Z.z - Z.uz * k + Z.ux * s], n = Math.max(3, Math.round(wende ? 20 : d * 1.05)), R = []; for (let i = 1; i < n; i++) { const t = i / n, u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, g = t * t * t; R.push({ x: a * A.x + b * P[0] + c * Q[0] + g * Z.x, z: a * A.z + b * P[1] + c * Q[1] + g * Z.z, q: q.e.length > 2 ? q : null, w: 5 }); }
  if (!wende && road(A.x, A.z) > .5 && road(Z.x, Z.z) > .5) for (let k = 0; k < 14; k++) { for (const p of R) if (road(p.x, p.z) < 1.1) { const l = hyp(q.x - p.x, q.z - p.z) || 1, m = Math.min(.45, l); p.x += (q.x - p.x) / l * m; p.z += (q.z - p.z) / l * m; } const S = [A, ...R, Z]; for (let i = 1; i < S.length - 1; i++) { S[i].x = (S[i - 1].x + S[i].x * 2 + S[i + 1].x) / 4; S[i].z = (S[i - 1].z + S[i].z * 2 + S[i + 1].z) / 4; } }
  return R;
}
export function pruefe(D) {                    // alle Spuren und Bögen für Tests
  const G = netz(D), L = []; for (const e of G.E) for (const v of [true, false]) { const S = spur(e, v); L.push(...S); const q = v ? e.b : e.a; for (const f of q.e) for (const r of [true, false]) { if ((r ? f.a : f.b) !== q || f === e && r !== v && q.e.length > 1) continue; L.push(...bogen(S[S.length - 1], spur(f, r)[0], q, f === e)); } } return L;
}
export function traffic(scene, D) {
  const G = netz(D); if (!G.E.length) return; const n = 16, MA = wagenMasse(W.modelle), park = new Fuhrpark(scene, W.modelle, n, true), mk = (g, m) => { const q = new THREE.InstancedMesh(g, m, n); q.frustumCulled = false; q.castShadow = true; q.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(q); return q; };
  const T = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z), LV = mk(merge([[B(.3, .09, .02), 0xffffff, T(-.66, .66, 0)], [B(.3, .09, .02), 0xffffff, T(.66, .66, 0)]]), new THREE.MeshBasicMaterial({ vertexColors: true })), LH = mk(merge([[B(.26, .07, .02), 0xff2010, T(-.62, .85, 0)], [B(.26, .07, .02), 0xff2010, T(.62, .85, 0)]]), LV.material), BR = mk(merge([[B(.3, .1, .02), 0xff1505, T(-.62, .85, -.008)], [B(.3, .1, .02), 0xff1505, T(.62, .85, -.008)]]), LV.material); LV.visible = LH.visible = false; LV.castShadow = LH.castShadow = BR.castShadow = false;
  const FA = [0x1c1f24, 0xd4d8da, 0x8b1a1c, 0x1d4a86, 0xf0f0ec, 0x4a5258, 0x2f6b46, 0xb9b2a2, 0x5d6f82, 0xc9a21e], innen = q => hyp(q[0] - 30, q[1] - 10) < 300, orts = G.E.filter(e => innen(e.mitte));
  const wahl = (c, q, e) => { let O = q.e.filter(f => f !== e || f.a === f.b); if (!O.length) O = [e]; if (c.ort) { const k = O.filter(f => innen(f.mitte)); if (k.length) O = k; } return O.sort((a, b) => a.n + a._r - b.n - b._r)[0]; };
  const fuege = (c, L) => { for (const p of L) { const q = c.t[c.t.length - 1]; if (q && hyp(p.x - q.x, p.z - q.z) < .05) continue; p.s = q ? q.s + hyp(p.x - q.x, p.z - q.z) : 0; c.t.push(p); } };
  const weiter = c => { for (const e of G.E) e._r = rnd() * 1.5; const q = c.vor ? c.e.b : c.e.a, f = wahl(c, q, c.e), vor = f === c.e && f.a !== f.b ? !c.vor : f.a === q, S = spur(f, vor), A = c.t[c.t.length - 1], q2 = vor ? f.b : f.a; for (const p of S) for (const k of [q2, q]) if (k.spitz && hyp(p.x - k.x, p.z - k.z) < k.spitz) p.q = k; fuege(c, [...bogen(A, S[0], q, f === c.e), ...S]); f.n++; c.e = f; c.vor = vor; };
  const tempo = c => { for (let i = c.vi || 1; i < c.t.length - 3; i++) { const a = c.t[Math.max(0, i - 2)], b = c.t[i], d = c.t[i + 3], h1 = Math.atan2(b.x - a.x, b.z - a.z), h2 = Math.atan2(d.x - b.x, d.z - b.z), k = Math.abs(Math.atan2(Math.sin(h2 - h1), Math.cos(h2 - h1))) / Math.max(1, (d.s - a.s) / 2), town = hyp(b.x - 30, b.z - 10) < 420; b.v = Math.min(town ? b.w < 4.7 ? 5.2 : 8.3 : 14, Math.sqrt(1.9 / Math.max(.004, k))); } c.vi = Math.max(1, c.t.length - 3); };
  const start = (c, e) => { for (const r of [...G.N, ...G.E]) if (r.by === c) r.by = null; c.e = e; c.vor = rnd() < .5; c.t = []; c.vi = 1; fuege(c, spur(e, c.vor)); e.n++; while (c.t[c.t.length - 1].s < 90) weiter(c); tempo(c); c.s = 3; c.i = 0; c.v = 4; c.halt = 0; };
  const L = Array.from({ length: n }, (_, i) => { const c = { ort: i < 12, o: {}, a: i % 4, m: new THREE.Matrix4, w: 0, c: new THREE.Color(FA[i % FA.length]) }; const Q = c.ort ? orts : G.E; start(c, Q[(i * 7 + 3) % Q.length]); return c; }); W.cars = L; W.netz = G;
  const at = (c, s, o) => { let i = c.i; while (i < c.t.length - 2 && c.t[i + 1].s < s) i++; while (i > 0 && c.t[i].s > s) i--; const a = c.t[i], b = c.t[i + 1], t = clamp((s - a.s) / (b.s - a.s || 1), 0, 1); o.x = a.x + (b.x - a.x) * t; o.z = a.z + (b.z - a.z) * t; return i; };
  const neu = c => { const Q = c.ort ? orts : G.E; for (let k = 0; k < 20; k++) { start(c, Q[rnd() * Q.length | 0]); const p = c.t[3]; if ((!W.player || hyp(p.x - W.player.x, p.z - W.player.z) > 60) && L.every(e => e === c || e.o.x === undefined || hyp(e.o.x - p.x, e.o.z - p.z) > 14)) break; } };
  const m4 = new THREE.Matrix4, p3 = new THREE.Vector3, sc = new THREE.Vector3, q4 = new THREE.Quaternion, e3 = new THREE.Euler, f = {}, r = {}, NUL = new THREE.Matrix4().makeScale(0, 0, 0), tv = new THREE.Matrix4;
  W.update.push(cam => { const dt = W.dt, P = W.player; L.forEach((c, ci) => {
    while (c.t[c.t.length - 1].s - c.s < 60) { weiter(c); tempo(c); } if (c.i > 60) { c.t.splice(0, 40); c.i -= 40; c.vi = Math.max(1, c.vi - 40); }
    let v = 15, steht = null; const bis = c.s + 4 + c.v * c.v / 4 + 6, brems = (d, g = 0) => { v = Math.min(v, d <= 0 ? g : Math.sqrt(g * g + 2 * 2.6 * d)); };
    for (let i = c.i + 1; i < c.t.length && c.t[i].s < c.s + 34; i++) {
      const p = c.t[i], d = p.s - c.s; if (p.v) brems(d - 1, p.v); if (p.s > bis + 14) continue;
      for (const k of [p.q, p.e]) if (k && k.by !== c && d > 1) { if (!k.by && d < 9 + c.v) k.by = c; else if (k.by && k.by !== c) { brems(d - 3.6); steht ||= k; } }
      if (P && hyp(P.x - p.x, P.z - p.z) < 1.7) { brems(d - 5); steht = P; }
      if (!(c.geist > 0)) for (const e of L) if (e !== c && e.o.x !== undefined && Math.abs(e.o.x - p.x) < 2 && Math.abs(e.o.z - p.z) < 2 && hyp(e.o.x - p.x, e.o.z - p.z) < 1.9 && d > .5) { const g = Math.cos((e.o.a || 0) - (c.o.a || 0)); brems(d - 5.6, g > .5 ? Math.min(e.v, 8) * .9 : 0); steht ||= e; } else if (e !== c && e.o.x !== undefined && d > 2.2 && d < 14 && Math.abs(e.o.x - p.x) < 3.6 && Math.abs(e.o.z - p.z) < 3.6) { const g = Math.cos(e.o.a - c.o.a), sx = Math.sin(e.o.a) * 1.45, sz = Math.cos(e.o.a) * 1.45; if (g > -.85 && Math.min(hyp(e.o.x + sx - p.x, e.o.z + sz - p.z), hyp(e.o.x - sx - p.x, e.o.z - sz - p.z)) < 1.7) { brems(d - 3.7, g > .5 ? Math.min(e.v, 8) * .9 : 0); steht ||= e; } }
      for (const e of W.people || []) if (e.x !== undefined && Math.abs(e.x - p.x) < 1.3 && Math.abs(e.z - p.z) < 1.3 && hyp(e.x - p.x, e.z - p.z) < 1.2) { brems(d - 4); steht ||= e; }
    }
    c.v += clamp(v - c.v, -8 * dt, 2 * dt); if (c.v < .04 && v < .1) c.v = 0; c.s += c.v * dt; c.brems = v < c.v - .15 || c.v < .1; if (c.geist > 0) c.geist -= dt;
    if (c.v < .3) { c.halt += dt; if (steht && steht !== P && c.halt > 9) { if (hyp(cam.x - c.o.x, cam.z - c.o.z) > 130) neu(c); else { if ('by' in steht && steht.by && steht.by.v < .3) steht.by = c; c.stau = (c.stau || 0) + 1; if (c.stau > 2) { const h = W.player?.yaw ?? 0, dx = c.o.x - cam.x, dz = c.o.z - cam.z, l = hyp(dx, dz); if (l > 60 || l > 12 && (-Math.sin(h) * dx - Math.cos(h) * dz) / l < .3) neu(c); else c.geist = 3; c.stau = 0; } c.halt = 0; } } } else { c.halt = 0; if (c.v > 3) c.stau = 0; }
    c.i = at(c, c.s, f); at(c, c.s + 1.35, f); at(c, c.s - 1.35, r); const o = c.o; o.x = (f.x + r.x) / 2; o.z = (f.z + r.z) / 2; o.a = Math.atan2(f.x - r.x, f.z - r.z);
    // Kreuzung freigeben, sobald das Heck durch ist
    for (const k of [...G.N, ...G.E]) if (k.by === c) { let da = false; for (let i = Math.max(0, c.i - 4); i < c.t.length && c.t[i].s < c.s + 12 + c.v; i++) if (c.t[i].q === k || c.t[i].e === k) { da = true; break; } if (!da) k.by = null; }
    const y = ground(o.x, o.z), pi = Math.atan2(ground(r.x, r.z) - ground(f.x, f.z), 2.7); m4.compose(p3.set(o.x, y + .01, o.z), q4.setFromEuler(e3.set(pi, o.a, 0, 'YXZ')), sc.set(1, 1, 1)); c.m.copy(m4); c.w += c.v * dt / .345; const k = MA[c.a], hoch = c.a === 3 ? .1 : 0; LV.setMatrixAt(ci, m4.multiply(tv.makeTranslation(0, hoch, k.v))); m4.copy(c.m).multiply(tv.makeTranslation(0, hoch, k.h - .004)); LH.setMatrixAt(ci, m4); BR.setMatrixAt(ci, c.brems ? m4 : NUL);
  }); park.zeige(L, cam); for (const q of [LV, LH, BR]) q.instanceMatrix.needsUpdate = true; LV.visible = LH.visible = W.night.value > .2; });
}
