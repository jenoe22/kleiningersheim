// Bodenbeläge: Eigenschaften für Physik und Ton, Belagsabfrage und die gepflasterten Rinnen im alten Ort.
import * as THREE from 'three';
import { relief } from './details.js';
import { road, pave, cls, ground, X0, Z0, SIZE } from './world.js';
const hyp = Math.hypot;
// rr Rollwiderstand, mu Haftung, rau Unebenheit in m, l Wellenlänge in m, geh Gehtempo
export const BELAG = [
  { n: 'Asphalt', rr: .006, mu: .85, rau: .0010, l: .5, geh: 1 }, { n: 'Kopfstein', rr: .013, mu: .6, rau: .0065, l: .11, geh: .98 }, { n: 'Pflaster', rr: .008, mu: .74, rau: .0022, l: .2, geh: 1 },
  { n: 'Schotter', rr: .017, mu: .5, rau: .0045, l: .25, geh: .97 }, { n: 'Wiese', rr: .034, mu: .46, rau: .007, l: .7, geh: .94 }, { n: 'Acker', rr: .075, mu: .4, rau: .016, l: .5, geh: .74 },
  { n: 'Weinberg', rr: .045, mu: .43, rau: .010, l: .6, geh: .85 }, { n: 'Waldboden', rr: .04, mu: .42, rau: .010, l: .5, geh: .88 }, { n: 'Wasser', rr: .13, mu: .35, rau: .006, l: .4, geh: .5 }];
// dieselben Zonen wie im Geländeshader
const trog = (x, z) => hyp(x + 75, z - 61) < 8.5, kelter = (x, z) => hyp(x - 56, z - 90) < 30, h30 = (x, z) => x > -10 && x < 4 && z > 67 && z < 82.5, gasse = (x, z) => hyp(x - 78, z - 112) < 19;
export function belag(x, z) {
  const r = road(x, z); if (r > 0) return 0; const alt = hyp(x - 40, z - 85) < 183; if (alt && r > -.62) return 1;
  if (pave(x, z) > 0) return trog(x, z) || gasse(x, z) ? 1 : alt && r > -1.7 && !kelter(x, z) && !h30(x, z) ? 0 : 2;
  return [4, 2, 3, 5, 6, 7, 8, 2][cls(x, z)];
}
export const BODENGLSL = {
  uni: 'uniform sampler2D tTon;',
  zonen: `float alo=smoothstep(190.,176.,length(g-vec2(40.,85.))),kz=smoothstep(31.,29.,length(g-vec2(56.,90.))),tz=smoothstep(9.,8.,length(g-vec2(-75.,61.))),hz=step(-10.,g.x)*step(g.x,4.)*step(67.,g.y)*step(g.y,82.5);
float alt=max(tz,smoothstep(19.6,18.6,length(g-vec2(78.,112.))));vec3 tn=clamp(pow(texture2D(tTon,ua).rgb*1.992,vec3(1.9)),.62,1.3);float vorf=alo*step(-1.72,md.r)*(1.-max(max(kz,hz),alt));`
};
export function rinnen(scene, D, T, W) {
  const L = {}, B = [-.05, .16, .4, .64], H = [.012, .014, .02, .046];
  for (const q of D.rinne || []) {
    const P = []; let x = 0, z = 0; for (let i = 0; i < q.length; i += 2) { x += q[i]; z += q[i + 1]; P.push([x / 100, z / 100]); } if (P.length < 3) continue; const N = P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], l = hyp(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; });
    let s = 0; P.forEach((p, i) => { s += Math.sign(road(p[0] + N[i][0] * .9, p[1] + N[i][1] * .9) - road(p[0] - N[i][0] * .9, p[1] - N[i][1] * .9)); }); const v = s > 0 ? -1 : 1; let d = 0;
    for (let i = 1; i < P.length; i++) {
      const a = P[i - 1], b = P[i], l = hyp(b[0] - a[0], b[1] - a[1]), k = (a[0] / 50 | 0) + ',' + (a[1] / 50 | 0), g = L[k] ||= { p: [], u: [], i: [] }, n = g.p.length / 3;
      for (const [q2, m, t] of [[a, N[i - 1], d], [b, N[i], d + l]]) B.forEach((o, c) => { const X = q2[0] + m[0] * v * o, Z = q2[1] + m[1] * v * o; g.p.push(X, ground(X, Z) + H[c], Z); g.u.push(t / 4.156, 1 - (o + .05) / .69); });
      for (let c = 0; c < 3; c++) { const e = n + c, f = n + 4 + c; const q3 = g.p, kr = (q3[e * 3 + 5] - q3[e * 3 + 2]) * (q3[f * 3] - q3[e * 3]) - (q3[e * 3 + 3] - q3[e * 3]) * (q3[f * 3 + 2] - q3[e * 3 + 2]); kr > 0 ? g.i.push(e, e + 1, f, f, e + 1, f + 1) : g.i.push(e, f, e + 1, e + 1, f, f + 1); } d += l;
    }
  }
  const m = new THREE.MeshStandardMaterial({ map: T.rinne, roughness: .86, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { tAO: { value: T.ao }, tLi: { value: W.licht }, tTon: { value: T.ton }, uNa: W.night }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;uniform sampler2D tAO,tLi,tTon;uniform float uNa;').replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\nif(uNa>.2)totalEmissiveRadiance+=(diffuseColor.rgb+.012)*vec3(1.,.66,.33)*texture2D(tLi,(vW.xz-vec2(${X0}.,${Z0}.))/${SIZE}.).r*(uNa-.2)*2.3;`);
  };
  relief(m, .03, `{vec2 ua=(vW.xz-vec2(${X0}.,${Z0}.))/${SIZE}.;diffuseColor.rgb*=1.12*(1.-.5*texture2D(tAO,ua).r)*clamp(pow(texture2D(tTon,ua).rgb*1.992,vec3(1.9)),.62,1.3);}`);
  const O = Object.values(L).map(q => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(q.u, 2)); g.setIndex(q.i); g.computeVertexNormals(); { const n = g.attributes.normal; for (let i = 0; i < n.count; i++) if (n.getY(i) < 0) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); } g.computeBoundingSphere(); const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.renderOrder = 5; scene.add(o); return o; });
  W.rinnen = O; W.update.push(c => { for (const o of O) { const s = o.geometry.boundingSphere; o.visible = hyp(c.x - s.center.x, c.z - s.center.z) - s.radius < 75; } });
}
