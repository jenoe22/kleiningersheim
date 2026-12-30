// Holt die Einzelteile von Kirchturm und Weinberghaus aus orte.js für Blender
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const [, , S, site] = process.argv, d = S + '/teile'; fs.mkdirSync(d, { recursive: true });
const three = pathToFileURL(path.resolve(S + '/lib/package/build/three.module.js')).href;
fs.writeFileSync(d + '/details.mjs', `import * as THREE from '${three}';export const merge=L=>{const g=new THREE.BufferGeometry;g._L=L;return g;};export const relief=m=>m;let s=1;export const rnd=()=>(s=s*16807%2147483647)/2147483647;`);
let t = fs.readFileSync(site + '/js/orte.js', 'utf8').replace("from 'three'", `from '${three}'`).replace("'./details.js'", "'./details.mjs'"); fs.writeFileSync(d + '/orte.mjs', t);
const THREE = await import(three), O = await import(pathToFileURL(path.resolve(d + '/orte.mjs')).href);
const vc = new THREE.MeshStandardMaterial(), W = { putz: new THREE.MeshStandardMaterial(), pav: [177.6, 91] }, h = { W, ground: () => 0, addSolid() { }, vc, canvas: () => new THREE.Texture() }; vc.dunkel = new THREE.MeshStandardMaterial();
const out = {};
for (const n of ['kirchturm', 'weinberghaus']) {
  const M = []; O[n]({ add: m => M.push(m) }, { stone: null }, h);
  const q = M.find(m => m.geometry._L), L = q.geometry._L.map(([g, c, m]) => { const k = g.clone(); if (m) k.applyMatrix4(m); const C = new THREE.Color(c); return { p: [...k.attributes.position.array].map(v => +v.toFixed(4)), i: k.index ? [...k.index.array] : null, c: [C.r, C.g, C.b] }; });
  // alle übrigen Körper derselben Drehung dienen nur als Schattengeber
  const inv = new THREE.Matrix4().compose(q.position, q.quaternion, q.scale).invert(), occ = M.filter(m => m !== q && m.isMesh).map(m => { m.updateMatrixWorld(); const k = m.geometry.clone().applyMatrix4(m.matrixWorld).applyMatrix4(inv); return { p: [...k.attributes.position.array].map(v => +v.toFixed(3)), i: k.index ? [...k.index.array] : null }; });
  out[n] = { L, occ }; console.log(n, L.length, 'Teile', occ.length, 'Schattengeber');
}
fs.writeFileSync(S + '/teile.json', JSON.stringify(out));
