// Himmel: Lichtstreuung der Luft, Wolken als Volumen, Sterne, Mond, Dunst, Talnebel und Wolkenschatten.
// Die Wolken werden zeilenweise in eine Kuppeltextur gerechnet, pro Bild nur ein schmaler Streifen.
import * as THREE from 'three';
const V3 = THREE.Vector3, TAU = Math.PI * 2, N = 1280, STREIFEN = 320;

// ---------- Dunst, Talnebel und Wolkenschatten für alle Materialien ----------
// Einfache Objekte werden von three.js als Verweis übernommen, dadurch teilen sich alle Materialien diese Werte.
export const LUFT = { wk: { x: 0, y: .5, z: 0, w: 0 }, nb: { x: .5, y: .6, z: .8 }, ns: { x: 0, y: 0, z: 0 } };
{
  const C = THREE.ShaderChunk, uni = 'uniform vec4 uWk;uniform vec3 uNb,uNs;';
  for (const k of ['basic', 'lambert', 'phong', 'standard', 'physical', 'points', 'dashed', 'sprite']) Object.assign(THREE.ShaderLib[k].uniforms, { uWk: { value: LUFT.wk }, uNb: { value: LUFT.nb }, uNs: { value: LUFT.ns } });
  C.fog_pars_vertex = `#ifdef USE_FOG\nvarying vec3 vFogV;varying float vWolke;uniform vec4 uWk;\n#endif`;
  C.fog_vertex = `#ifdef USE_FOG
vFogV=mvPosition.xyz;vec3 fw=cameraPosition+mvPosition.xyz*mat3(viewMatrix);vec2 wq=fw.xz*.0046+vec2(uWk.x*.03,uWk.x*.011);
float wa=sin(wq.x+1.7*sin(wq.y*.63+1.3))*sin(wq.y+1.4*sin(wq.x*.71)),wb=sin(wq.x*2.3+2.*sin(wq.y*1.9))*sin(wq.y*2.1+1.3);vWolke=1.-uWk.y*smoothstep(.12,.62,wa+.35*wb);
#endif`;
  C.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vFogV;varying float vWolke;uniform float fogDensity;${uni}\n#endif`;
  C.fog_fragment = '';
  C.opaque_fragment += `
#ifdef USE_FOG
{float fd=length(vFogV);vec3 fr=vFogV/max(fd,.001);float fy=dot(fr,vec3(viewMatrix[1][0],viewMatrix[1][1],viewMatrix[1][2]))*fd;
float ff=fd*fogDensity,fa=1.-exp(-ff*ff-ff*.22);vec3 fc=uNb;
#if NUM_DIR_LIGHTS>0 && (defined(STANDARD)||defined(LAMBERT)||defined(PHONG))
fc+=uNs*pow(max(dot(fr,directionalLights[0].direction),0.),7.);
#endif
if(uWk.w>0.){float h0=(cameraPosition.y-184.)/15.,h1=h0+fy/15.,dh=h1-h0;float ig=abs(dh)<.01?exp(-h0):(exp(-h0)-exp(-h1))/dh;fa=1.-(1.-fa)*exp(-uWk.w*fd*min(ig,4.));}
gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,fa);}
#endif`;
  C.lights_fragment_begin = C.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n#ifdef USE_FOG\ndirectLight.color*=vWolke;\n#endif\n');
}

// ---------- Rauschen für die Wolken ----------
function rauschen(n = 64) {
  let s = 97; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, d = new Uint8Array(n * n * n * 2);
  const worley = f => {                                  // 1 = Zellmitte, 0 = Rand, an den Kanten nahtlos
    const P = Float32Array.from({ length: f * f * f * 3 }, rnd), o = new Float32Array(n * n * n), q = f / n;
    for (let z = 0, k = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, k++) { const u = x * q, v = y * q, w = z * q, i = u | 0, j = v | 0, l = w | 0; let b = 9; for (let c = -1; c < 2; c++) for (let e = -1; e < 2; e++) for (let a = -1; a < 2; a++) { const m = (((l + c + f) % f) * f * f + ((j + e + f) % f) * f + (i + a + f) % f) * 3, dx = i + a + P[m] - u, dy = j + e + P[m + 1] - v, dz = l + c + P[m + 2] - w, r = dx * dx + dy * dy + dz * dz; if (r < b) b = r; } o[k] = Math.max(0, 1 - Math.sqrt(b)); }
    return o;
  };
  const wert = f => { const P = Float32Array.from({ length: f * f * f }, rnd), g = t => t * t * (3 - 2 * t); return (x, y, z) => { x *= f / n; y *= f / n; z *= f / n; const i = x | 0, j = y | 0, k = z | 0, a = g(x - i), b = g(y - j), c = g(z - k), G = (p, q, r) => P[(((k + r) % f) * f + (j + q) % f) * f + (i + p) % f], L = (p, q, t) => p + (q - p) * t; return L(L(L(G(0, 0, 0), G(1, 0, 0), a), L(G(0, 1, 0), G(1, 1, 0), a), b), L(L(G(0, 0, 1), G(1, 0, 1), a), L(G(0, 1, 1), G(1, 1, 1), a), b), c); }; };
  const A = worley(4), B = worley(8), C = worley(16), p1 = wert(4), p2 = wert(8), p3 = wert(16);
  for (let z = 0, k = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, k++) { const p = p1(x, y, z) * .55 + p2(x, y, z) * .3 + p3(x, y, z) * .15, w = A[k] * .6 + B[k] * .28 + C[k] * .12; d[k * 2] = 255 * Math.min(1, Math.max(0, p * .45 + w * .72 - .08)); d[k * 2 + 1] = 255 * Math.min(1, B[k] * .5 + C[k] * .55); }
  const t = new THREE.Data3DTexture(d, n, n, n); t.format = THREE.RGFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}

const GEM = `precision highp float;precision highp sampler3D;
const float RE=6371000.;
float schale(float y,float H){float b=RE*y;return (2.*RE*H+H*H)/(b+sqrt(b*b+2.*RE*H+H*H));}
vec2 kuppel(vec3 v){return .5+.485*v.xz/(1.+max(v.y,0.));}
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
`;
const LUFTF = GEM + `in vec2 u;out vec4 o;uniform vec3 sd;uniform float dunst;
const vec3 bR=vec3(5.8,13.5,33.1)*1e-6,bO=vec3(.65,1.88,.085)*1e-6;
vec3 dicht(float h){return vec3(exp(-h/8000.),exp(-h/1300.),max(0.,1.-abs(h-25000.)/15000.));}
void main(){vec2 p=(u-.5)/.485;float r2=min(dot(p,p),1.);if(dot(p,p)>1.)p=normalize(p);vec3 v=normalize(vec3(2.*p.x,1.-r2,2.*p.y));v.y=max(v.y,.004);v=normalize(v);
float L=schale(v.y,90000.),bM=dunst*1e-6;vec3 od=vec3(0.),sR=vec3(0.),sM=vec3(0.);float t0=0.;
for(int i=0;i<24;i++){float t1=L*pow(float(i+1)/24.,2.2),t=.5*(t0+t1),dt=t1-t0;t0=t1;vec3 q=v*t;float h=q.y+dot(q.xz,q.xz)/(2.*RE);vec3 d=dicht(h)*dt;od+=d;
vec3 ol=vec3(0.);float sl=schale(max(sd.y,.01),90000.-h),a0=0.;for(int j=0;j<8;j++){float a1=sl*pow(float(j+1)/8.,2.);vec3 s=q+sd*(.5*(a0+a1));ol+=dicht(s.y+dot(s.xz,s.xz)/(2.*RE))*(a1-a0);a0=a1;}
vec3 a=exp(-(bR*(od.x+ol.x)+bM*1.1*(od.y+ol.y)+bO*(od.z+ol.z)));vec3 mehr=exp(-(bR*(od.x+ol.x)+bM*(od.y+ol.y))*.35)*.22;sR+=d.x*(a+mehr);sM+=d.y*(a+mehr*.6);}
float m=dot(v,sd),g=.77,pR=.0597*(1.+m*m),pM=.1194*(1.-g*g)*(1.+m*m)/((2.+g*g)*pow(1.+g*g-2.*g*m,1.5));
o=vec4(20.*(sR*bR*(pR+.03)+sM*bM*(pM+.012)),1.);}`;
const WOLKF = GEM + `in vec2 u;out vec4 o;uniform sampler3D tV;uniform sampler2D tL;uniform vec3 sd,sc,aT,aH;uniform float uT,deck,cirr,kL,saat;uniform vec2 wind;
float dichte(vec3 p,float h,bool fein){vec3 q=p+vec3(wind.x,0.,wind.y)*uT;float w=texture(tV,vec3(q.xz/11000.,.31)).r*.62+texture(tV,vec3(q.zx/4700.,.77)).r*.38;
float prof=smoothstep(0.,.1,h)*smoothstep(1.,.25,h);float b=texture(tV,q/vec3(3100.,2500.,3100.)).r;float d=b*.55+w*.75-(1.-deck)-(1.-prof)*.42;if(d<=0.)return 0.;
if(fein){float e=texture(tV,q/760.+vec3(0.,uT*.0006,0.)).g*.65+texture(tV,q/255.).g*.35;d-=(1.-e)*.26*(1.-d);}return clamp(d*3.2,0.,1.);}
float hg(float m,float g){return .0796*(1.-g*g)/pow(1.+g*g-2.*g*m,1.5);}
void main(){vec2 p=(u-.5)/.485;float r2=dot(p,p);if(r2>1.02){o=vec4(0.,0.,0.,1.);return;}r2=min(r2,1.);vec3 v=normalize(vec3(2.*p.x,1.-r2,2.*p.y));
vec3 L=texture(tL,u).rgb*kL,S=vec3(0.);float T=1.,m=dot(v,sd);
const float H0=1150.,H1=2450.;float t0=schale(v.y,H0),t1=schale(v.y,H1);
if(v.y>.012){float n=mix(76.,40.,smoothstep(.05,.5,v.y)),dt=(t1-t0)/n,t=t0+dt*hash(gl_FragCoord.xy+saat);float ph=mix(hg(m,.72),hg(m,-.18),.45)*9.+.25,weit=0.,gew=0.;
for(int i=0;i<76;i++){if(float(i)>=n||T<.02)break;vec3 q=v*t;float a=q.y+dot(q.xz,q.xz)/(2.*RE),h=(a-H0)/(H1-H0);float d=dichte(q,h,true);
if(d>0.){float od=0.,s=45.;vec3 l=q;for(int j=0;j<5;j++){l+=sd*s;float hl=(l.y+dot(l.xz,l.xz)/(2.*RE)-H0)/(H1-H0);if(hl>1.)break;od+=dichte(l,hl,false)*s;s*=1.75;}
od*=.02;float li=exp(-od)+.42*exp(-od*.22)*(.6+.4*h);float pu=1.-.65*exp(-d*3.5);vec3 e=sc*li*ph*pu*1.25+mix(aH,aT,h)*(.38+.62*h);float x=exp(-d*.024*dt);S+=T*(1.-x)*e;gew+=T*(1.-x);weit+=T*(1.-x)*t;T*=x;}
t+=dt;}
if(gew>.001){float f=1.-exp(-pow(weit/gew/24000.,1.3));S=mix(S,L*(1.-T),f);}T=mix(1.,T,smoothstep(.012,.05,v.y));S*=smoothstep(.012,.05,v.y);}
if(cirr>0.&&v.y>.03){float t=schale(v.y,8500.);vec2 q=v.xz*t+wind*uT*2.;mat2 R=mat2(.82,.57,-.57,.82);q=R*q;float w=texture(tV,vec3(q/52000.,.15)).r;q+=vec2(w*9000.,w*2600.);
float f=texture(tV,vec3(q.x/43000.,q.y/15000.,.5)).r*.55+texture(tV,vec3(q.x/13000.,q.y/5200.,.2)).r*.3+texture(tV,vec3(q.x/4600.,q.y/1700.,.8)).r*.15;
float c=cirr*smoothstep(.4,.78,f*.62+w*.5)*smoothstep(.36,.6,texture(tV,vec3(q/90000.,.6)).r)*smoothstep(.03,.22,v.y);vec3 e=sc*(.55+hg(m,.7)*2.2)+aT*.35;S+=T*c*e;T*=1.-c;}
o=vec4(S,T);}`;
const KUPPELF = `varying vec3 d;uniform sampler2D tL,tA,tB;uniform mediump sampler3D tV;uniform vec3 sd,sc,nb,ns,boden,pol;uniform vec4 zt;uniform vec2 wind;uniform float kL,st,env;
` + GEM.replace(/precision[^;]*;/g, '').trim() + `
vec4 wolke(sampler2D t,vec3 v,float dT){float s=schale(v.y,1500.);vec3 q=v*s;q.xz+=wind*dT;return texture2D(t,kuppel(normalize(q)));}
void main(){vec3 v=normalize(d);float y=max(v.y,.0),m=dot(v,sd);vec3 c=texture2D(tL,kuppel(v)).rgb*kL;vec4 w=mix(wolke(tA,vec3(v.x,max(v.y,.004),v.z),zt.x-zt.y),wolke(tB,vec3(v.x,max(v.y,.004),v.z),zt.x-zt.z),zt.w);
if(st>0.){float b=dot(v,pol);float mw=exp(-b*b*11.)*(.35+.65*texture(tV,v*.9).r)*smoothstep(.75,.25,texture(tV,v*1.7+.3).r*exp(-b*b*60.)*1.15);c+=st*mw*vec3(.032,.036,.05)*smoothstep(.02,.35,v.y);
float r=acos(clamp(m,-1.,1.))/.0135;if(r<1.){vec3 a=normalize(cross(sd,vec3(0.,1.,0.))),e=cross(a,sd);vec2 q=vec2(dot(v,a),dot(v,e))/.0135;float f=texture(tV,vec3(q*.17+.4,.35)).r*.7+texture(tV,vec3(q*.4,.6)).r*.3;float n=sqrt(1.-r*r);c=mix(c,vec3(1.,.97,.88)*(.42+1.25*smoothstep(.3,.62,f))*(.6+.4*n),smoothstep(1.,.93,r));}
c+=sc*(.05*exp(-r*.16)+.02*exp(-r*.035));}
else{c+=sc*(smoothstep(.99988,.99993,m)*24.+.55*exp(-(1.-m)*2600.)+.16*exp(-(1.-m)*160.));}
c=c*w.a+w.rgb;if(st==0.)c+=sc*.05*exp(-(1.-m)*60.);
vec3 f=nb+ns*pow(max(m,0.),7.);c=mix(c,f,(1.-smoothstep(-.004,.075,v.y))*.92);if(env>0.&&v.y<0.)c=mix(f,boden,smoothstep(0.,-.12,v.y));
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
gl_FragColor.rgb+=(hash(gl_FragCoord.xy)-.5)/255.;}`;

// Helle Sterne: Rektaszension (h), Deklination (°), Helligkeit
const STERNE = [[18.62, 38.78, 0], [20.69, 45.28, 1.25], [19.85, 8.87, .8], [20.37, 40.26, 2.2], [20.77, 33.97, 2.5], [19.75, 45.13, 2.9], [19.51, 27.96, 3.1], [14.26, 19.18, 0], [11.06, 61.75, 1.8], [11.03, 56.38, 2.4], [11.9, 53.69, 2.4], [12.26, 57.03, 3.3], [12.9, 55.96, 1.8], [13.4, 54.93, 2.1], [13.79, 49.31, 1.9], [2.53, 89.26, 2], [14.85, 74.16, 2.1], [15.35, 71.83, 3], [.15, 59.15, 2.3], [.675, 56.54, 2.2], [.945, 60.72, 2.4], [1.43, 60.24, 2.7], [1.91, 63.67, 3.4], [.14, 29.09, 2.1], [1.16, 35.62, 2.1], [2.06, 42.33, 2.1], [23.06, 28.08, 2.4], [23.08, 15.21, 2.5], [.22, 15.18, 2.8], [21.74, 9.88, 2.4], [5.28, 46, .1], [3.41, 49.86, 1.8], [3.14, 40.96, 2.1], [2.12, 23.46, 2], [22.96, -29.62, 1.2], [15.58, 26.71, 2.2], [17.58, 12.56, 2.1], [17.94, 51.49, 2.2], [17.51, 52.3, 2.8], [21.31, 62.59, 2.5], [18.83, 33.36, 3.5], [18.98, 32.69, 3.3], [19.77, 10.61, 2.7], [19.92, 6.41, 3.7], [20.66, 15.91, 3.8], [20.63, 14.6, 3.6], [20.78, 16.12, 3.9], [20.72, 15.07, 4.2], [16.5, 21.49, 2.8], [16.69, 31.6, 2.8]];
const STZ = 20.7, BR = 48.96 * Math.PI / 180;            // Sternzeit eines Septemberabends gegen 22 Uhr, Breite des Orts
const richtung = (ra, de) => { const H = (STZ - ra) / 24 * TAU, e = de * Math.PI / 180, y = Math.sin(BR) * Math.sin(e) + Math.cos(BR) * Math.cos(e) * Math.cos(H), n = Math.cos(BR) * Math.sin(e) - Math.sin(BR) * Math.cos(e) * Math.cos(H), w = Math.cos(e) * Math.sin(H); return new V3(-w, y, -n); };

export function himmel(R, scene, zeit) {
  const rt = n => new THREE.WebGLRenderTarget(n, n, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
  const tV = rauschen(), luft = rt(256), W3 = [rt(N), rt(N), rt(N)], stand = [0, 0, 0]; let a = 0, b = 1, c = 2, zeile = 0, fertig = false;
  const v = n => ({ value: n }), sd = v(new V3(0, 1, 0)), sc = v(new THREE.Color), wind = v(new THREE.Vector2(9, 3.4)), kL = v(1), nb = v(new THREE.Color), ns = v(new THREE.Color);
  const quad = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3))), qs = new THREE.Scene, qc = new THREE.Camera; quad.frustumCulled = false; qs.add(quad);
  const voll = (f, uniforms) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms, vertexShader: 'out vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: f });
  const lM = voll(LUFTF, { sd, dunst: v(5) }), wU = { tV: v(tV), tL: v(luft.texture), sd, sc: v(new THREE.Color), aT: v(new THREE.Color), aH: v(new THREE.Color), uT: v(0), deck: v(.5), cirr: v(.4), kL, wind, saat: v(0) }, wM = voll(WOLKF, wU);
  const kU = { tL: v(luft.texture), tA: v(W3[0].texture), tB: v(W3[1].texture), tV: v(tV), sd, sc, nb, ns, boden: v(new THREE.Color(.12, .13, .07)), pol: v(richtung(12.86, 27.13)), zt: v(new THREE.Vector4), wind, kL, st: v(0), env: v(0) };
  const kM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: kU, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}', fragmentShader: KUPPELF });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(4500, 48, 32), kM); mesh.frustumCulled = false; mesh.renderOrder = 50; scene.add(mesh);
  // Sterne
  { const p = [], g = [], f = []; let s = 5; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, add = (d, m, r) => { if (d.y < .02) return; p.push(d.x * 4300, d.y * 4300, d.z * 4300); g.push(m); f.push(...r); }; for (const [ra, de, m] of STERNE) add(richtung(ra, de), Math.pow(2.512, -.62 * (m - 1)) * 1.5, m < .5 && ra > 14 && ra < 15 ? [1, .72, .45] : m < 1 ? [.82, .9, 1] : [1, .98, .94]); const pol = kU.pol.value; for (let i = 0; i < 3400; i++) { const y = rnd() * 2 - 1, r = Math.sqrt(1 - y * y), w = rnd() * TAU, d = new V3(Math.cos(w) * r, y, Math.sin(w) * r); if (i > 1300 && Math.abs(d.dot(pol)) > .22) continue; const t = rnd(); add(d, .1 + .34 * Math.pow(rnd(), 5), t < .2 ? [1, .8, .62] : t < .5 ? [.78, .87, 1] : [1, 1, 1]); }
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); G.setAttribute('g', new THREE.Float32BufferAttribute(g, 1)); G.setAttribute('f', new THREE.Float32BufferAttribute(f, 3));
    const S = new THREE.Points(G, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { tA: kU.tB, uT: zeit, px: v(1) }, vertexShader: `attribute float g;attribute vec3 f;uniform sampler2D tA;uniform float uT,px;varying vec3 c;void main(){vec3 v=normalize(position);float w=texture2D(tA,.5+.485*v.xz/(1.+v.y)).a;float fl=1.+.28*sin(uT*(5.+fract(g*91.)*6.)+position.x)*(1.-v.y);c=f*g*1.5*fl*w*smoothstep(.02,.3,v.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99998;gl_PointSize=px*(2.+2.3*sqrt(g));}`, fragmentShader: 'varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*smoothstep(1.,.1,r),1.);}' })); S.frustumCulled = false; S.renderOrder = 51; mesh.add(S); mesh.sterne = S; }
  const pm = new THREE.PMREMGenerator(R), eS = new THREE.Scene; eS.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 20), kM)); let env;
  const male = (m, t, z0, n) => { const alt = R.getRenderTarget(), ac = R.autoClear; R.autoClear = false; quad.material = m; t.scissorTest = true; t.scissor.set(0, z0, t.width, n); R.setRenderTarget(t); R.render(qs, qc); R.setRenderTarget(alt); R.autoClear = ac; };
  const lies = (x, y) => { const o = new Uint16Array(4); R.readRenderTargetPixels(luft, Math.min(255, x * 256 | 0), Math.min(255, y * 256 | 0), 1, 1, o); return new THREE.Color(...[0, 1, 2].map(i => THREE.DataUtils.fromHalfFloat(o[i]))); };
  const hol = d => { const k = .485 / (1 + d.y); return lies(.5 + d.x * k, .5 + d.z * k); }, hell = q => q.r * .25 + q.g * .65 + q.b * .1;
  const zeigen = t => { kU.tA.value = W3[a].texture; kU.tB.value = W3[b].texture; kU.zt.value.set(t, stand[a], stand[b], zeile / STREIFEN); };
  return {
    mesh, get env() { return env.texture; },
    setze(z, dir, nacht) {
      const t = zeit.value; sd.value.copy(dir); lM.uniforms.dunst.value = z.du; male(lM, luft, 0, 256);
      const rund = e => { const m = new THREE.Color(0, 0, 0), y = Math.sin(e), r = Math.cos(e); for (let i = 0; i < 12; i++) m.add(hol(new V3(Math.cos(i / 12 * TAU) * r, y, Math.sin(i / 12 * TAU) * r))); return m.multiplyScalar(1 / 12); };
      const H = rund(.07); kL.value = z.lh / hell(H); const T = hol(new V3(0, .92, -.39).normalize()).multiplyScalar(kL.value); H.multiplyScalar(kL.value); const q = Math.hypot(dir.x, dir.z), sH = hol(new V3(dir.x / q * .995, .09, dir.z / q * .995)).multiplyScalar(kL.value);
      if (nacht) { H.lerp(new THREE.Color(.03, .036, .055), .5); T.lerp(new THREE.Color(.006, .011, .026), .5); }
      nb.value.copy(H); ns.value.copy(sH).sub(H); for (const k of 'rgb') ns.value[k] = Math.max(0, ns.value[k]) * .8; sc.value.set(z.sc).multiplyScalar(nacht ? .3 : 1); wU.sc.value.set(z.sc).multiplyScalar(z.wl); wU.aT.value.copy(T).multiplyScalar(.75).lerp(H, .35); wU.aH.value.copy(H).multiplyScalar(z.wa); wU.deck.value = z.wd; wU.cirr.value = z.ci; kU.st.value = nacht ? 1 : 0; mesh.sterne.visible = !!nacht;
      kU.boden.value.setRGB(.13, .135, .075).multiplyScalar(z.lh * 1.4);
      Object.assign(LUFT.nb, { x: H.r, y: H.g, z: H.b }); Object.assign(LUFT.ns, { x: ns.value.r, y: ns.value.g, z: ns.value.b }); LUFT.wk.y = z.ws; LUFT.wk.w = z.tn;
      wU.uT.value = t; for (const i of [a, b]) { stand[i] = t; wU.saat.value = i * 17; male(wM, W3[i], 0, N); } zeile = 0; zeigen(t);
      kU.env.value = 1; env?.dispose(); env = pm.fromScene(eS, 0, .1, 200); kU.env.value = 0; fertig = true; return { oben: T, rand: H };
    },
    tick() {
      const t = zeit.value; LUFT.wk.x = t; if (!fertig) return; if (!zeile) { stand[c] = wU.uT.value = t; wU.saat.value = (wU.saat.value + 31) % 997; }
      const n = N / STREIFEN; male(wM, W3[c], zeile * n, n); if (++zeile >= STREIFEN) { zeile = 0;[a, b, c] = [b, c, a]; } zeigen(t); mesh.sterne.material.uniforms.px.value = R.getPixelRatio();
    }
  };
}

// ---------- Heißluftballon und Flugzeug mit Kondensstreifen ----------
export function luftverkehr(scene, W) {
  const pr = []; for (let i = 0; i <= 26; i++) { const t = i / 26, w = t * Math.PI * .86; pr.push(new THREE.Vector2(Math.max(.02, Math.sin(w) * 8.6 * (t < .5 ? 1 : 1 - .25 * Math.pow((t - .5) * 2, 2))), 9.2 * Math.cos(w) + 13.4)); }
  const g = new THREE.LatheGeometry(pr.reverse(), 48), p = g.attributes.position, C = [], F = [0xd8281e, 0xf6c21c, 0xf4efe2, 0x1f4f9c].map(x => new THREE.Color(x)); for (let i = 0; i < p.count; i++) { const k = Math.round((Math.atan2(p.getX(i), p.getZ(i)) / TAU + 1) * 48) % 48, y = p.getY(i), q = y > 12.3 && y < 14.6 ? F[2] : F[(k / 4 | 0) % 4 === 3 ? 3 : (k / 4 | 0) % 2]; C.push(q.r, q.g, q.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); const hm = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, emissive: 0xff9a40, emissiveIntensity: 0 }), B = new THREE.Group; B.add(new THREE.Mesh(g, hm)); const korb = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.15, 1.4), new THREE.MeshLambertMaterial({ color: 0x7a5230 })); korb.position.y = .6; B.add(korb);
  const seil = []; for (const [x, z] of [[-.8, -.65], [.8, -.65], [.8, .65], [-.8, .65]]) seil.push(x, 1.1, z, x * 1.7, 5.6, z * 1.7); B.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(seil, 3)), new THREE.LineBasicMaterial({ color: 0x2a2a2a }))); B.traverse(o => { o.frustumCulled = false; }); scene.add(B);
  const fm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uL: W.light }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=min(gl_Position.z,gl_Position.w*.9999);}', fragmentShader: 'varying vec2 u;uniform vec3 uL;void main(){float s=abs(u.x-.5)*2.;float w=.25+.75*pow(1.-u.y,.6);float a=smoothstep(w,w*.3,s)*pow(u.y,.8)*smoothstep(1.,.985,u.y)*.75;gl_FragColor=vec4(uL*1.05,a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const kon = new THREE.Mesh(new THREE.PlaneGeometry(34, 1500).rotateX(-Math.PI / 2).translate(0, 0, 750), fm), jet = new THREE.Mesh(new THREE.ConeGeometry(4, 34, 5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xe8ecf0, fog: false })), J = new THREE.Group; J.add(kon, jet); jet.position.z = -8; J.traverse(o => { o.frustumCulled = false; o.renderOrder = 52; }); scene.add(J);
  W.update.push(c => { const t = W.time.value, n = W.night.value > 1; B.visible = !n; J.visible = !n; const s = (t * 1.6 + 260) % 2600; B.position.set(-1000 + s, 395 + Math.sin(t * .021) * 26, 700 - s * .35 + Math.sin(t * .013) * 60); B.rotation.y = t * .03; hm.emissiveIntensity = Math.sin(t * .37) > .72 ? .55 : .04; const q = (t * 26 + 2600) % 7000 - 3500; J.position.set(c.x + q * .8, c.y + 2300, c.z - 1500 - q * .45); J.rotation.y = Math.atan2(-.8, .45); });
}
