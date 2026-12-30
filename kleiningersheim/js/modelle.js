// Fertige 3D-Modelle: Autos (Tesla Model 3 © Cyberbotics, CC BY 4.0, bearbeitet), Menschen (MakeHuman, CC0), Bäume (Poly Haven, CC0).
import * as THREE from 'three';
const V3 = THREE.Vector3, Q4 = THREE.Quaternion, TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ONE = new V3(1, 1, 1);

// ---------- Auspacken ----------
export function bild(img, col = true, rep = false, an = 4) { const t = new THREE.Texture(img); t.flipY = false; t.premultiplyAlpha = false; t.anisotropy = an; if (col) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t; }
export function modelle(D, pixels) {
  const K = D.modelle.k, px = pixels(D.modelle.img), b = new Uint8Array(K.len + 1), G = {}, X = {}, MT = {};
  for (let i = 0; i < K.len; i++) b[i] = px[(i / 3 | 0) * 4 + i % 3];
  const summe = (o, n) => { const d = new Int16Array(b.buffer.slice(o, o + n * 2)); let l = 0; for (let i = 0; i < n; i++) d[i] = l = (l + d[i]) << 16 >> 16; return d; };
  const attr = name => G[name] ||= (() => {
    const r = K[name], n = r.n, z = n + (n & 1), A = {}, sp = (o, s, k, f) => { const a = new Float32Array(n * k); for (let c = 0; c < k; c++) { const q = s === 2 ? summe(o + c * n * 2, n) : s === 1 ? new Int8Array(b.buffer, o + c * z, n) : new Uint8Array(b.buffer, o + c * z, n); for (let i = 0; i < n; i++) a[i * k + c] = q[i] * f; } return a; };
    A.position = new THREE.BufferAttribute(sp(r.p, 2, 3, r.s), 3); A.normal = new THREE.BufferAttribute(sp(r.no, 1, 3, 1 / 127), 3); A.uv = new THREE.BufferAttribute(sp(r.u, 2, 2, r.uvm / 32767), 2);
    if (r.k !== undefined) A.art = new THREE.BufferAttribute(sp(r.k, 0, 1, 1), 1);
    if (r.w !== undefined) { A.skinIndex = new THREE.BufferAttribute(Uint16Array.from(sp(r.j, 0, 4, 1)), 4); const w = sp(r.w, 0, 4, 1); for (let i = 0; i < n; i++) { const s = w[i * 4] + w[i * 4 + 1] + w[i * 4 + 2] + w[i * 4 + 3] || 1; for (let c = 0; c < 4; c++) w[i * 4 + c] /= s; } A.skinWeight = new THREE.BufferAttribute(w, 4); }
    return { A, I: r.i.map(([o, m]) => Uint16Array.from(summe(o, m))), r };
  })();
  const geo = (name, lod, wahl, was) => X[name + lod + (wahl || '')] ||= (() => { const { A, I } = attr(name), g = new THREE.BufferGeometry(); for (const k in A) g.setAttribute(k, A[k]); let ix = I[lod]; if (was) { const o = []; for (let i = 0; i < ix.length; i += 3) if (was(A, ix[i], ix[i + 1], ix[i + 2])) o.push(ix[i], ix[i + 1], ix[i + 2]); ix = Uint16Array.from(o); } g.setIndex(new THREE.BufferAttribute(ix, 1)); g.computeBoundingSphere(); return g; })();
  const M = { K, D, geo, attr };
  M.autoMat = (() => { let m; return () => m ||= autoMat(bild(D.tex.auto)); })();
  M.menschMat = (name, ton) => MT[name + ton] ||= (() => {
    const m = new THREE.MeshStandardMaterial({ map: MT['t' + name] ||= bild(D.tex['f_' + name]), roughness: .82, alphaTest: .45, side: THREE.DoubleSide }), c = { value: new THREE.Color(ton) };
    m.onBeforeCompile = s => { s.uniforms.uTon = c; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTon;').replace('#include <map_fragment>', '#include <map_fragment>\nif(vMapUv.x<.5&&vMapUv.y<.6667)diffuseColor.rgb*=uTon;'); }; m.customProgramCacheKey = () => 'mensch'; return m;
  })();
  return M;
}

// ---------- Autos ----------
function autoMat(map) {                          // art: 0 Lack und Anbauteile, 1 Zubehör, 2 Glas, 3 Rad, 4 Scheinwerfer, 5 Kennzeichen
  const m = new THREE.MeshStandardMaterial({ map, roughness: .3, metalness: .3, side: THREE.DoubleSide });
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float art;varying float vArt;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvArt=art;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vArt;float rau=.5,met=0.;').replace('#include <color_fragment>', `float la=vArt<.5?smoothstep(.35,.75,texture2D(map,vMapUv).a):0.;diffuseColor.a=1.;
#ifdef USE_COLOR
diffuseColor.rgb*=mix(vec3(1.),vColor,la);
#endif
if(vArt<.5){rau=mix(.55,.24,la);met=.32*la;}else if(vArt<1.5)rau=.6;else if(vArt<2.5){rau=.05;met=.4;}else if(vArt<3.5){float l=dot(diffuseColor.rgb,vec3(.33));rau=mix(.85,.35,smoothstep(.05,.3,l));met=.5*smoothstep(.05,.3,l);}else if(vArt<4.5){rau=.08;met=.25;}else rau=.4;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=rau;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=met;');
  }; m.customProgramCacheKey = () => 'auto'; return m;
}
export const WAGEN = [{ n: 'limo', zh: -1.367, br: 1, r: 1 }, { n: 'kompakt', zh: -1.3225, br: 1, r: 1 }, { n: 'kombi', zh: -1.358, br: 1.01, r: 1 }, { n: 'suv', zh: -1.332, br: 1.02, r: 1.07 }];
const radM = (w, k, dreh = 0) => { const s = k & 1 ? 1 : -1, m = new THREE.Matrix4().compose(new V3(s * .8 * w.br, .344 * w.r, k & 2 ? 1.367 : w.zh), new Q4().setFromEuler(new THREE.Euler(s * dreh, s > 0 ? 0 : Math.PI, 0, 'YXZ')), new V3(1, w.r, w.r)); return m; };
export function wagenMasse(M) { return WAGEN.map(w => { const p = M.attr(w.n).A.position; let v = -9, h = 9; for (let i = 0; i < p.count; i++) { const x = Math.abs(p.getX(i)), y = p.getY(i), z = p.getZ(i); if (x > .5 && x < .78 && y > .6 && y < .95) { v = Math.max(v, z); h = Math.min(h, z); } } return { v, h }; }); }
export class Fuhrpark {                          // zeichnet eine Liste von Autos in zwei Detailstufen
  constructor(scene, M, n, raeder) {
    this.raeder = raeder; const mat = M.autoMat(), mk = (g, k) => { const I = new THREE.InstancedMesh(g, mat, k); I.setColorAt(0, new THREE.Color); I.count = 0; I.frustumCulled = false; I.castShadow = I.receiveShadow = true; I.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(I); return I; };
    this.L = WAGEN.map(w => [0, 1].map(l => mk(this.mitRad(M, w, l), n))); if (raeder) this.R = [0, 1].map(l => mk(M.geo('rad', l), n * 4)); this.m = new THREE.Matrix4;
  }
  mitRad(M, w, l) { const g0 = M.geo(w.n, l); if (this.raeder) return g0; const r = M.geo('rad', l), P = { position: [], normal: [], uv: [], art: [] }, ix = [...g0.index.array]; for (const k in P) for (const v of g0.attributes[k].array) P[k].push(v); for (let k = 0; k < 4; k++) { const g = r.clone().applyMatrix4(radM(w, k)), b = P.art.length; for (const q in P) for (const v of g.attributes[q].array) P[q].push(v); for (const i of g.index.array) ix.push(i + b); } const g = new THREE.BufferGeometry(); for (const [k, s] of [['position', 3], ['normal', 3], ['uv', 2], ['art', 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(P[k], s)); g.setIndex(ix); return g; }
  zeige(L, cam, nah = 42, fern = 420) {          // L: { m: Matrix, a: Bauart, c: Farbe, w: Raddrehung }
    for (const p of this.L) for (const I of p) I.count = 0; if (this.R) for (const I of this.R) I.count = 0;
    for (const o of L) { const e = o.m.elements, d = Math.hypot(e[12] - cam.x, e[14] - cam.z); if (d > fern) continue; const l = d < nah ? 0 : 1, I = this.L[o.a][l]; I.setMatrixAt(I.count, o.m); I.setColorAt(I.count++, o.c); if (this.R) for (let k = 0; k < 4; k++) { const R = this.R[l]; R.setMatrixAt(R.count++, this.m.multiplyMatrices(o.m, radM(WAGEN[o.a], k, o.w || 0))); } }
    for (const I of [...this.L.flat(), ...(this.R || [])]) { I.visible = I.count > 0; I.instanceMatrix.needsUpdate = true; if (I.instanceColor) I.instanceColor.needsUpdate = true; }
  }
}

// ---------- Menschen ----------
const KN = ['hips', 'spine', 'chest', 'neck', 'head', ...['L', 'R'].flatMap(s => ['ua', 'la', 'ha', 'th', 'sh', 'fo'].map(k => k + s))];
const a1 = new V3, a2 = new V3, a3 = new V3, mb = new THREE.Matrix4, eu = new THREE.Euler, weich = t => t * t * (3 - 2 * t), mix = (a, b, t) => a + (b - a) * t;
const basis = (d, h) => { a1.copy(d).normalize(); a2.copy(h).addScaledVector(a1, -h.dot(a1)).normalize(); a3.crossVectors(a1, a2); return new Q4().setFromRotationMatrix(mb.makeBasis(a2, a3, a1)); };
const dreh = (x, y = 0, z = 0) => new Q4().setFromEuler(eu.set(x, y, z, 'YXZ')), v = (x, y, z) => new V3(x, y, z);
export const zyklus = tempo => Math.min(2.7, .75 + .48 * tempo);         // Meter je Doppelschritt
export class Figur {
  constructor(M, name, o = {}) {
    const J = M.attr(name).r.J; this.J = KN.map(k => v(...J[k])); this.oben = v(...J.kopf); const j = this.J;
    this.mitte = j[8].clone().add(j[14]).multiplyScalar(.5); this.bein = j[8].distanceTo(j[9]) + j[9].distanceTo(j[10]); this.s = this.bein / .86;
    this.g = (wahl, l) => wahl === 'arme' ? M.geo(name, 0, 'arme', (A, a) => { const w = A.skinIndex; return [6, 7, 12, 13].includes(w.getX(a)); }) : wahl === 'helm' ? M.geo(name, l, 'helm', (A, a) => !(A.uv.getX(a) < .25 && A.uv.getY(a) > .667)) : M.geo(name, l);
    this.B = KN.map(() => new THREE.Bone); this.mesh = new THREE.SkinnedMesh(this.g(o.wahl, 0), M.menschMat(name, o.ton ?? 0xffffff)); this.wahl = o.wahl; this.mesh.bindMode = 'detached'; this.mesh.bind(new THREE.Skeleton(this.B, j.map(p => new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z))), new THREE.Matrix4); this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.boundingSphere = new THREE.Sphere(v(0, .9, 0), 1.4);
    this.ruhe = [0, 1].map(i => { const b = 5 + i * 6, el = j[b + 1].clone().sub(j[b]), li = j[b + 2].clone().sub(j[b]).normalize(), h = el.clone().addScaledVector(li, -el.dot(li)).normalize(), z = v(0, 0, 1); return { h, ua: basis(j[b + 1].clone().sub(j[b]), h).invert(), la: basis(j[b + 2].clone().sub(j[b + 1]), h).invert(), th: basis(j[b + 4].clone().sub(j[b + 3]), z).invert(), sh: basis(j[b + 5].clone().sub(j[b + 4]), z).invert() }; });
    this.kopfP = v(0, 0, 0); this.kopfQ = new Q4;
  }
  stufe(d) { const g = this.g(this.wahl, d < 22 ? 0 : 1); if (this.mesh.geometry !== g) this.mesh.geometry = g; }
  knochen(i, p, q) { this.B[i].matrixWorld.compose(p, q, ONE); }
  glied(iu, il, ie, A, Z, h, r1, r2, qe) {       // zwei Knochen von A nach Z, h zeigt zum Knie oder Ellenbogen
    const j = this.J, l1 = j[iu].distanceTo(j[il]), l2 = j[il].distanceTo(j[ie]), d = Z.clone().sub(A), L = clamp(d.length(), Math.abs(l1 - l2) + .01, l1 + l2 - .002), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), y = Math.sqrt(Math.max(0, l1 * l1 - x * x)); d.normalize(); const n = h.clone().addScaledVector(d, -h.dot(d)).normalize(), K = A.clone().addScaledVector(d, x).addScaledVector(n, y), E = A.clone().addScaledVector(d, L), q1 = basis(K.clone().sub(A), n).multiply(r1), q2 = basis(E.clone().sub(K), n).multiply(r2);
    this.knochen(iu, A, q1); this.knochen(il, K, q2); this.knochen(ie, E, qe || q2);
  }
  stelle(o) {
    const j = this.J, qh = o.becken, qs = o.bauch, qc = o.brust, p = o.huefte.clone().add(j[0].clone().sub(this.mitte).applyQuaternion(qh)), an = (P, a, b, q) => P.clone().add(j[b].clone().sub(j[a]).applyQuaternion(q)), p1 = an(p, 0, 1, qh), p2 = an(p1, 1, 2, qs), p3 = an(p2, 2, 3, qc), qk = o.kopf, qn = qc.clone().slerp(qk, .5), p4 = an(p3, 3, 4, qn);
    this.knochen(0, p, qh); this.knochen(1, p1, qs); this.knochen(2, p2, qc); this.knochen(3, p3, qn); this.knochen(4, p4, qk); this.kopfP.copy(p4).add(this.oben.clone().sub(j[4]).multiplyScalar(.55).applyQuaternion(qk)); this.kopfQ.copy(qk);
    for (const i of [0, 1]) { const b = 5 + i * 6, r = this.ruhe[i], s = i ? -1 : 1, S = an(p2, 2, b, qc), f = o.fuss[i]; let Z = o.hand?.[i], h = o.ellbogen?.[i] || v(s * .3, -.2, -1);
      if (!Z) { const [w, e, ab] = o.arm[i], l1 = j[b].distanceTo(j[b + 1]), l2 = j[b + 1].distanceTo(j[b + 2]); Z = v(s * (ab ?? .16), -Math.cos(w), Math.sin(w)).normalize().multiplyScalar(l1).add(v(s * .02, -Math.cos(w + e), Math.sin(w + e)).normalize().multiplyScalar(l2)).applyQuaternion(dreh(0, o.dreh || 0)).add(S); h = v(s * .35, 0, -1); }
      this.glied(b, b + 1, b + 2, S, Z, h, r.ua, r.la); this.glied(b + 3, b + 4, b + 5, an(p, 0, b + 3, qh), f.p, f.knie || v(s * .06, 0, 1), r.th, r.sh, f.q); }
  }
  gehen(ph, tempo, k = 1, t = 0, gestik = 0) {   // k blendet zwischen Stehen und Gehen, Füße bleiben beim Auftreten am Ort
    const lauf = clamp((tempo - 2.3) / 2, 0, 1), st = mix(.61, .36, lauf), S = zyklus(tempo) * st / 2 * k * Math.min(1.1, this.s), y0 = this.J[10].y, fuss = [], z = []; const atem = Math.sin(t * 1.6) * .012;
    for (const i of [0, 1]) { const u = ((ph / TAU + i * .5) % 1 + 1) % 1; let Z, y = 0, a; if (u < st) { Z = S - 2 * S * u / st; a = u < .1 ? -.32 * (1 - u / .1) : u > st - .2 ? .62 * weich((u - st + .2) / .2) : 0; } else { const w = (u - st) / (1 - st); Z = -S + 2 * S * weich(w); y = Math.sin(Math.PI * w) * mix(.05, .17, lauf); a = mix(.75, -.32, Math.min(1, w * 1.15)); } a *= k; y = y * k + Math.max(0, Math.sin(a)) * .13 * this.s; z.push(S ? Z / S : 0); fuss.push({ p: v((i ? -1 : 1) * mix(.1, .075, k) * this.s, y0 + y, Z), q: dreh(a, (i ? -1 : 1) * .1) }); }
    const by = y0 + Math.sqrt(Math.max(.1, this.bein ** 2 - (.8 * S) ** 2)) * .992 - lauf * .035 + Math.cos(ph * 2) * -.014 * k, dr = z[0] * .11 * k, sw = mix(.34, .62, lauf), eb = mix(.22, 1.35, lauf), vor = .03 + lauf * .13;
    const G = gestik ? [[.35 + Math.sin(t * 1.9) * .16, 1.25 + Math.sin(t * 2.7) * .22, .2], [.05, .25]] : [0, 1].map(i => [-z[i] * sw * k + .02 + lauf * .1, eb + Math.max(0, -z[i]) * .22 * k]);
    this.stelle({ huefte: v(Math.sin(ph) * .012 * k, by, -.0), becken: dreh(vor * .5, -dr, Math.sin(ph) * .025 * k), bauch: dreh(vor, 0), brust: dreh(vor + atem, dr * 1.1), kopf: dreh(gestik ? Math.sin(t * 1.3) * .05 : .02, gestik ? Math.sin(t * .7) * .16 : k ? 0 : Math.sin(t * .4) * .35), dreh: dr, arm: G, fuss, hand: this.hand });
  }
  sitzen(t) { const s = this.s; this.stelle({ huefte: v(0, .545, -.05), becken: dreh(-.2), bauch: dreh(-.16), brust: dreh(-.04 + Math.sin(t * 1.6) * .012), kopf: dreh(.03, Math.sin(t * .3) * .4), hand: [v(.13, .61, .2), v(-.13, .61, .2)], ellbogen: [v(.8, -.2, -.6), v(-.8, -.2, -.6)], fuss: [0, 1].map(i => ({ p: v((i ? -1 : 1) * .12, this.J[10].y - .0, .4 * s), q: dreh(0, (i ? -1 : 1) * .12) })) }); }
  radeln(k, griff, bl = 0) {                     // k Kurbelwinkel, griff [links, rechts]
    this.stelle({ huefte: v(0, .985, -.2), becken: dreh(.32), bauch: dreh(.52), brust: dreh(.62), kopf: dreh(.1, bl), hand: griff, ellbogen: [v(.6, -1, -.2), v(-.6, -1, -.2)], fuss: [0, 1].map(i => { const s = i ? -1 : 1, a = k + (i ? 0 : Math.PI); return { p: v(s * .115, .3 - Math.sin(a) * .17 + .115, -.06 + Math.cos(a) * .17 - .1), q: dreh(.18 + Math.cos(a - .6) * .16), knie: v(s * .05, .3, 1) }; }) });
  }
}
export function helm(farbe) {                    // Fahrradhelm mit Lüftungsschlitzen
  const g = new THREE.Group, m = new THREE.MeshStandardMaterial({ color: farbe, roughness: .35 }), d = new THREE.MeshStandardMaterial({ color: 0x17191b, roughness: .8 }), a = new THREE.Mesh(new THREE.SphereGeometry(1, 22, 12, 0, TAU, 0, 1.72).scale(.106, .118, .137), m); a.castShadow = true; g.add(a); for (const x of [-.055, 0, .055]) { const k = Math.sqrt(1 - (x / .106) ** 2), s = new THREE.Mesh(new THREE.TorusGeometry(1, .055, 5, 18, 1.9).rotateZ(Math.PI / 2 - .95).rotateY(Math.PI / 2).scale(.12, .114 * k, .133 * k), d); s.position.x = x; g.add(s); } const r = new THREE.Mesh(new THREE.TorusGeometry(1, .06, 6, 24).rotateX(Math.PI / 2).scale(.106, .13, .138), d); r.position.y = -.016; g.add(r); return g;
}

// ---------- Bäume: Zweigkarten an den echten Aststellen ----------
export function krone(M, name, fern, seite) {
  let seed = 91 + fern * 7 + seite * 13; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, r = M.K[name], fir = name === 'tanne', L = fern ? r.fern : r.nah, P = [], N = [], U = [], C = [], q = r.R / r.H, X = new V3, Y = new V3, n = new V3, c = new V3, o = new V3; let my = 0; for (const p of L) my += p[1]; my /= L.length;
  L.forEach((p, i) => {
    c.set(p[0] * (seite ? -1 : 1), p[1] / q, p[2]); const a = Math.atan2(c.x, c.z), t = p[1]; let s;
    if (fir) { s = (fern ? .62 : .47) * (1.12 - t * .75); const ne = .3 + rnd() * .5; Y.set(-Math.sin(a) * Math.cos(ne), Math.sin(ne), -Math.cos(a) * Math.cos(ne)); X.set(Math.cos(a), (rnd() - .5) * .5, -Math.sin(a)).normalize(); c.addScaledVector(Y, -s * .1); }
    else { s = (fern ? .74 : .5) * (.88 + rnd() * .3); n.set(c.x, (p[1] - my) / q * 1.1, c.z).normalize().multiplyScalar(.75).add(o.set(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(1.5)).normalize(); X.crossVectors(o.set(0, 1, 0), n).normalize(); Y.crossVectors(n, X); const w = (rnd() - .5) * 1.4, cw = Math.cos(w), sw = Math.sin(w), x = X.clone(); X.multiplyScalar(cw).addScaledVector(Y, sw); Y.multiplyScalar(cw).addScaledVector(x, -sw); }
    const k = i % 4, fx = rnd() < .5 && !fir ? 1 : 0; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { o.copy(c).addScaledVector(X, x * s).addScaledVector(Y, y * s); P.push(o.x, o.y * q, o.z); n.set(o.x, (o.y * q - my) * 2.6 + .6, o.z).normalize(); N.push(n.x, n.y, n.z); U.push(((fx ? -x : x) * .485 + .5 + k % 2) / 2, (-y * .485 + .5 + (k >> 1)) / 2); const h = Math.hypot(o.x, o.z), ao = clamp(fir ? .5 + h * .45 + t * .25 : .55 + h * .32 + (t - my) * .7, .46, 1.12); C.push(ao, ao, ao); }
  });
  const g = new THREE.BufferGeometry(); for (const [k, a, s] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['color', C, 3]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, s)); return g;
}
