// Vorberechnetes Himmelslicht: Ein Raumgitter sagt an jeder Stelle im Ort, wie viel Himmel dort zu sehen ist.
// Gassen, Hauswinkel und Flächen unter Bäumen werden dadurch weich dunkler, ohne dass zur Laufzeit gerechnet wird.
import * as THREE from 'three';
const X = -400, Z = -390, B = 768, N = 512, S = 12, HB = 190;
const fest = t => { t.clone = () => t; return t; };                      // Uniform-Kopien sollen dieselbe Textur nutzen
export const LICHT = { an: { value: 1 }, vol: null, boden: null };
export function lichtgitter(D, pixels, ground) {
  const p = pixels(D.licht), d = new Uint8Array(N * N * S), w = D.licht.width; for (let k = 0; k < S; k++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) d[(k * N + j) * N + i] = p[(((k >> 2) * N + j) * w + (k % 4) * N + i) * 4];
  const v = new THREE.Data3DTexture(d, N, N, S); v.format = THREE.RedFormat; v.minFilter = v.magFilter = THREE.LinearFilter; v.unpackAlignment = 1; v.needsUpdate = true;
  const h = new Uint16Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) h[j * N + i] = THREE.DataUtils.toHalfFloat(ground(X + (i + .5) * 1.5, Z + (j + .5) * 1.5) - HB);
  const b = new THREE.DataTexture(h, N, N, THREE.RedFormat, THREE.HalfFloatType); b.minFilter = b.magFilter = THREE.LinearFilter; b.needsUpdate = true;
  const L = THREE.ShaderLib, C = THREE.ShaderChunk; LICHT.vol = fest(v); LICHT.boden = fest(b); for (const k of ['lambert', 'standard', 'physical']) Object.assign(L[k].uniforms, { tVol: { value: v }, tBod: { value: b } });
  const wo = '#if (defined(STANDARD)||defined(LAMBERT))&&defined(USE_FOG)&&!defined(OHNE_LICHT)\n';
  C.aomap_pars_fragment += `\n${wo}uniform mediump sampler3D tVol;uniform highp sampler2D tBod;\n#endif`;
  C.aomap_fragment += `\n${wo}{vec3 lp=cameraPosition+vFogV*mat3(viewMatrix),ln=normal*mat3(viewMatrix);lp+=ln*1.05;vec2 lu=(lp.xz-vec2(${X}.,${Z}.))/${B}.;vec2 le=min(lu,1.-lu);float lr=smoothstep(0.,.03,min(le.x,le.y));
if(lr>0.){float lh=max(0.,lp.y-${HB}.-texture2D(tBod,lu).r);float lw=(pow(min(1.,lh/20.),.625)*${S - 1}.+.5)/${S}.;float lv=texture(tVol,vec3(lu,lw)).r;lv=mix(1.,lv,lr*(1.-smoothstep(17.,20.,lh)));
float la=clamp(lv/mix(.5,.82,clamp(ln.y,0.,1.)),0.,1.);la=mix(la*la,la,.6);reflectedLight.indirectDiffuse*=mix(vec3(.36,.33,.3),vec3(1.),la);reflectedLight.indirectSpecular*=mix(.25,1.,la);reflectedLight.directDiffuse*=mix(.82,1.,la);}}
#endif`;
}
