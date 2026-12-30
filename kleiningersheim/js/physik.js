// Bewegung: Gehen, Radfahren, Zusammenstöße, Trampolin und ein Fußball. Rechnet in festen kleinen Schritten.
import * as THREE from 'three';
import { BELAG, belag } from './boden.js';
import { W, ground, waterAt, cls, collide, Z0, SIZE } from './world.js';
import { zyklus } from './modelle.js';
const G = 9.81, TAU = Math.PI * 2, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), hyp = Math.hypot, dreh = a => Math.atan2(Math.sin(a), Math.cos(a));
const gitter = (L, r) => { const M = new Map; for (const o of L) { const k = (o[0] + 4000 >> 3) * 4096 + (o[1] + 4000 >> 3); M.has(k) ? M.get(k).push(o) : M.set(k, [o]); } return (x, z, f) => { const i = x + 4000 >> 3, j = z + 4000 >> 3; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const o of M.get((i + a) * 4096 + j + b) || []) f(o); }; };
const rausch = x => { const i = Math.floor(x), f = x - i, h = n => { const s = Math.sin(n * 127.1) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; }, u = f * f * (3 - 2 * f); return h(i) * (1 - u) + h(i + 1) * u; };
export function rand(x, z) { return Math.abs(x) > 985 || z < Z0 + 15 || z > Z0 + SIZE - 15 || cls(x, z) === 6 && waterAt(x, z) - ground(x, z) > .55; }

export class Physik {
  constructor(S, scene, D, laut) {
    this.S = S; this.laut = laut; this.phase = 0; this.kurbel = 0; this.steig = 0; this.zeit = 0; this.p = { x: 0, z: 0 }; this.ruhe = matchMedia('(prefers-reduced-motion:reduce)').matches;
    Object.assign(S, { wx: 0, wz: 0, k: 0, rutsch: 0, bremst: 0, tritt: 0, luft: 0, feder: 0, fv: 0, nick: 0, nv: 0, taub: 0, kap: 0, busch: 0 });
    this.baum = gitter([...D.plants.tree.map(o => [o[0], o[1], clamp(o[2] * .017, .1, .38)]), ...(W.pfosten || []).map(o => [o[0], o[1], .1])]); this.strauch = gitter(D.plants.bush.map(o => [o[0], o[1], clamp((o[2] || 1.5) * .4, .4, .9)]));
    this.podest = [{ x: -180.5, z: -29, r: 1.45, h: .77, feder: 1 }, { x: -192.2, z: -32.7, r: 2.0, h: 1.06, voll: 1 }, ...(W.podest || [])].filter(o => cls(o.x, o.z) !== 7); for (const o of this.podest) o.y = ground(o.x, o.z) + o.h;
    this.baelle = [[-203, -10], ...(W.baelle || [])].map(b => new Ball(scene, this, ...b));
  }
  boden(x, z, y) { let g = ground(x, z); for (const o of this.podest) if (!o.voll && hyp(x - o.x, z - o.z) < o.r && y > o.y - .42) g = Math.max(g, o.y); return g; }
  // verschiebt um (dx, dz), liefert den Stoß: Normale und ob etwas im Weg war
  weiter(dx, dz, r) {
    const S = this.S, x = S.x, z = S.z, g0 = ground(x, z), p = this.p, wx = x + dx, wz = z + dz; p.x = wx; p.z = wz; let art = collide(p, r) ? 'wand' : '';
    this.baum(p.x, p.z, o => { const ex = p.x - o[0], ez = p.z - o[1], d = hyp(ex, ez), m = r * .8 + o[2]; if (d < m && d > 1e-4) { p.x = o[0] + ex / d * m; p.z = o[1] + ez / d * m; art ||= 'baum'; } });
    for (const o of this.podest) { const ex = p.x - o.x, ez = p.z - o.z, d = hyp(ex, ez); if (d < o.r + r * .6 && d > 1e-4 && (o.voll || S.y < o.y - .42)) { p.x = o.x + ex / d * (o.r + r * .6); p.z = o.z + ez / d * (o.r + r * .6); art ||= 'wand'; } }
    if (S.y - g0 < 1.3) for (const c of W.cars || []) { const o = c.o; if (o.x === undefined || Math.abs(o.x - p.x) > 4 || Math.abs(o.z - p.z) > 4) continue; const s = Math.sin(o.a), k = Math.cos(o.a), ex = p.x - o.x, ez = p.z - o.z, l = ex * s + ez * k, q = ex * k - ez * s, L = 2.3 + r, B = .93 + r; if (Math.abs(l) < L && Math.abs(q) < B) { const a = L - Math.abs(l), b = B - Math.abs(q); if (a < b) { p.x += s * a * Math.sign(l); p.z += k * a * Math.sign(l); } else { p.x += k * b * Math.sign(q); p.z -= s * b * Math.sign(q); } art = 'auto'; this.auto = c; } }
    if (S.y - g0 < 1.3) for (const o of W.people || []) { if (o.x === undefined) continue; const ex = p.x - o.x, ez = p.z - o.z, m = r * .75 + .26, d = hyp(ex, ez); if (d < m && d > 1e-4) { p.x = o.x + ex / d * m; p.z = o.z + ez / d * m; art ||= 'mensch'; if (o.p) o.wait = Math.max(o.wait || 0, 1.6); } }
    if (art) collide(p, r); const ex = p.x - wx, ez = p.z - wz, e = hyp(ex, ez), d = hyp(p.x - x, p.z - z), up = ground(p.x, p.z) - Math.max(g0, S.y); let n = null; if (e > 1e-4) n = { x: ex / e, z: ez / e, art };
    if (rand(p.x, p.z) && !rand(x, z) || d > .001 && up / d > 1.9 && up > .06) { const l = hyp(dx, dz) || 1; return { x: -dx / l, z: -dz / l, art: 'rand' }; }
    if (d > r + .4) return { x: -dx, z: -dz, art: 'rand' }; S.x = p.x; S.z = p.z; S.km += Math.min(d, hyp(dx, dz) + .01); return n;
  }
  schritt(dt, e) {
    const S = this.S; this.zeit += dt; S.k = belag(S.x, S.z); if (S.taub > 0) S.taub -= dt; S.busch = 0; this.strauch(S.x, S.z, o => { if (hyp(S.x - o[0], S.z - o[1]) < o[2]) S.busch = 1; });
    S.rad ? this.fahren(dt, e) : this.gehen(dt, e); for (const b of this.baelle) if (hyp(b.x - S.x, b.z - S.z) < 90) b.schritt(dt);
    S.fv += (-900 * S.feder - 34 * S.fv) * dt; S.feder = clamp(S.feder + S.fv * dt, -.28, .1); S.nv += (-140 * (S.nick - (this.nz || 0)) - 15 * S.nv) * dt; S.nick += S.nv * dt;
  }
  fahren(dt, e) {
    const S = this.S, b = BELAG[S.k], m = 85, hx = -Math.sin(S.h), hz = -Math.cos(S.h), st = (ground(S.x + hx * .9, S.z + hz * .9) - ground(S.x - hx * .9, S.z - hz * .9)) / 1.8, cs = 1 / hyp(1, st), sn = clamp(st, -.75, .75) * cs, auf = S.luft < .05, N = m * G * cs; this.steig = st;
    const v0 = S.v; let brems = 0; S.tritt = 0;
    if (auf) {
      if (e.vor > 0 && S.taub <= 0) { const P = (e.schnell ? 750 : 260) * e.vor, F = Math.min(P * .96 / Math.max(S.v, 1), 330, b.mu * N * .62); S.v += F / m * dt; S.tritt = 1; if (S.v < .7) S.v = .7; }
      S.v -= G * sn * dt; const roll = b.rr * N / m * dt * (1 + S.busch * 9); S.v -= Math.sign(S.v) * Math.min(Math.abs(S.v), roll);
      if (e.vor < 0 && S.v > .05) { brems = Math.min(b.mu * G * .9, e.schnell ? 6.4 : 4.6) * -e.vor; S.v = Math.max(0, S.v - brems * dt); if (e.schnell && brems > b.mu * G * .7 && S.v > 1.5) S.rutsch = Math.min(1, S.rutsch + dt * 6); } else if (e.vor < 0) { S.v = Math.max(-.9, S.v - 2 * dt); }
      if (e.vor >= 0 && S.v < 0 && st < .02) S.v = Math.min(0, S.v + 3 * dt); if (!e.vor && Math.abs(S.v) < .7 && Math.abs(sn) < .5) S.v -= Math.sign(S.v) * Math.min(Math.abs(S.v), 3.4 * dt + Math.abs(G * sn) * dt);
    }
    S.v -= .27 / m * S.v * Math.abs(S.v) * dt; S.v = clamp(S.v, -1.5, 21); S.bremst = brems;
    // Kurve: Krümmung ist durch Lenkeinschlag, Haftung und Schräglage begrenzt; das Rad legt sich erst, dann dreht es
    const v2 = Math.max(.8, S.v * S.v), halt = Math.min(5.4, b.mu * G * .72) * (brems ? .8 : 1) * (S.rutsch > .3 ? .6 : 1), wunsch = -e.quer * Math.tan(.62) / 1.05, km = halt / v2; const ziel = clamp(wunsch, -km, km); if (auf) S.kap += (ziel - S.kap) * Math.min(1, dt * (S.v > 6 ? 4.2 : S.v > 3 ? 5.5 : 7.5));
    const lose = S.k > 2 && Math.abs(S.kap) * v2 > halt * .93 && S.v > 5; S.rutsch = clamp(S.rutsch + (lose ? 3 : e.schnell && brems ? 0 : -4) * dt, 0, 1); if (S.rutsch > .4 && lose) S.v -= .9 * dt;
    S.st = Math.atan(S.kap * 1.05); const gier = S.v * S.kap * (1 - .25 * S.rutsch); if (auf) S.h += gier * dt; S.lean += (clamp(Math.atan(S.v * gier / G), -.62, .62) + (S.rutsch > .4 ? Math.sin(this.zeit * 11) * .02 : 0) - S.lean) * Math.min(1, dt * 9);
    const n = this.weiter(-Math.sin(S.h) * S.v * dt, -Math.cos(S.h) * S.v * dt, .42);
    if (n) {
      const fx = -Math.sin(S.h) * Math.sign(S.v || 1), fz = -Math.cos(S.h) * Math.sign(S.v || 1), vn = -(fx * n.x + fz * n.z) * Math.abs(S.v), schraeg = 1 - vn / (Math.abs(S.v) + 1e-6);
      if (vn > .4) {
        if (vn > 1 && S.taub <= 0) { this.laut('stoss', { k: vn, art: n.art }); S.nv += Math.min(5, vn * .55); S.fv -= Math.min(1.2, vn * .12); }
        if (schraeg > .3) { const q = -n.z * fx + n.x * fz, w = Math.atan2(n.z * Math.sign(q), -n.x * Math.sign(q)) - Math.PI / 2; const zi = S.v < 0 ? S.h : Math.atan2(-(-n.z) * Math.sign(q), -(n.x) * Math.sign(q)); S.h += clamp(dreh(zi - S.h), -.5, .5) * Math.min(1, dt * 14 + .08); S.v *= 1 - .5 * (1 - schraeg) * Math.min(1, dt * 12 + (vn > 1 ? .3 : 0)); }
        else { S.v = -Math.sign(S.v) * Math.min(1.4, vn * .2); S.kap = 0; if (vn > 1) S.taub = .45; }
      }
    }
    this.senkrecht(dt, auf); if (S.tritt) this.kurbel += dt * clamp(S.v / (S.v > 8 ? 1.05 : S.v > 4.5 ? .78 : S.v > 2.2 ? .52 : .3), 3, 10.5);
    const a = (S.v - v0) / dt; this.nz = clamp(-a * .012, -.05, .09); const f = Math.min(Math.abs(S.v) / b.l, 8.5); this.weg = (this.weg || 0) + f * dt; S.ruettel = auf && !this.ruhe ? rausch(this.weg) * b.rau * Math.min(1.5, Math.abs(S.v) / 3) : 0; S.wx = hx * S.v; S.wz = hz * S.v;
  }
  gehen(dt, e) {
    const S = this.S, b = BELAG[S.k], l = hyp(e.vor, e.quer), auf = S.luft < .05; let zx = 0, zz = 0; const x0 = S.x, z0 = S.z; this.steig = 0; S.rutsch = S.bremst = S.tritt = S.ruettel = 0; S.lean *= .8; S.st = S.kap = 0; this.nz = 0;
    if (l > .05) { const c = Math.cos(S.yaw), n = Math.sin(S.yaw), dx = (e.quer * c - e.vor * n) / l, dz = (-e.quer * n - e.vor * c) / l, st = (ground(x0 + dx * .6, z0 + dz * .6) - ground(x0 - dx * .6, z0 - dz * .6)) / 1.2, hang = clamp(Math.exp(-2.3 * Math.abs(st + .05)) / .891, .3, 1.06), sp = (e.schnell ? 4.7 : 1.75) * Math.min(1, l) * hang * b.geh * (S.busch ? .55 : 1); zx = dx * sp; zz = dz * sp; S.wd = Math.atan2(-dx, -dz); this.steig = st; }
    const gx = (ground(x0 + .8, z0) - ground(x0 - .8, z0)) / 1.6, gz = (ground(x0, z0 + .8) - ground(x0, z0 - .8)) / 1.6, gr = hyp(gx, gz); const ex = zx - S.wx, ez = zz - S.wz, d = hyp(ex, ez), mx = (auf ? (l > .05 ? 11 : 13) * Math.min(1, b.mu * 1.4) : 2.2) * dt; if (d > 1e-5) { const q = Math.min(1, mx / d); S.wx += ex * q; S.wz += ez * q; }
    if (auf && gr > 1.15) { const s = (G * gr / (1 + gr * gr) - b.mu * .8 * G / hyp(1, gr)) * dt; if (s > 0) { S.wx -= gx / gr * s * 6; S.wz -= gz / gr * s * 6; S.rutsch = .6; } }
    const v = hyp(S.wx, S.wz); if (v > .01) { const n = this.weiter(S.wx * dt, S.wz * dt, .3); if (n) { const vn = S.wx * n.x + S.wz * n.z; if (vn < 0) { if (-vn > 2.6 && S.taub <= 0) { this.laut('stoss', { k: -vn * .5, art: n.art, fuss: 1 }); S.taub = .5; S.nv += .8; } S.wx -= vn * n.x; S.wz -= vn * n.z; } if (n.art === 'auto' && this.auto.v > .5) { S.wx += n.x * this.auto.v * .5; S.wz += n.z * this.auto.v * .5; } } }
    const w = hyp(S.x - x0, S.z - z0) / dt; S.v = Math.min(6, S.v + (w - S.v) * Math.min(1, dt * 14)); if (S.v < .02) S.v = 0; this.senkrecht(dt, auf);
    if (auf) { const p0 = Math.floor(this.phase / Math.PI); this.phase += dt * S.v / zyklus(Math.max(.6, S.v)) * TAU; if (S.v > .35 && Math.floor(this.phase / Math.PI) !== p0) this.laut('schritt', { k: S.k, v: S.v, f: p0 & 1, busch: S.busch }); }
    if (l > .05) S.h += dreh(S.wd - S.h) * Math.min(1, dt * 10);
  }
  sprung() { const S = this.S; if (S.rad || S.luft > .08) return; const t = this.podest.find(o => o.feder && hyp(S.x - o.x, S.z - o.z) < o.r && S.y >= o.y - .05); S.vy = t ? 5.2 : 3.5; S.y += .06; S.luft = .06; this.laut(t ? 'feder' : 'absprung', { k: S.k }); }
  senkrecht(dt) {
    const S = this.S, g = this.boden(S.x, S.z, S.y), alt = this.gA ?? g; S.vy -= G * dt; S.y += S.vy * dt;
    if (S.y <= g || !S.rad && S.vy <= 0 && S.y - g < .12) {
      const auf = (g - alt) / dt, stoss = auf - S.vy, war = S.luft; S.y = g; const t = this.podest.find(o => o.feder && Math.abs(g - o.y) < .01 && hyp(S.x - o.x, S.z - o.z) < o.r);
      if (t && S.vy < -1.6) { S.vy = Math.min(6, -S.vy * .86); S.y += .06; this.laut('feder', {}); } else { if (war > .05 && stoss > 1.4) { S.fv -= Math.min(2.6, stoss * .42); this.laut('landung', { k: S.k, v: stoss, rad: S.rad }); } S.vy = Math.abs(g - alt) < .6 ? clamp(auf, -9, 9) : 0; }
    }
    this.gA = g; S.luft = S.y - g;
  }
  ruhig() { const S = this.S; S.wx = S.wz = S.vy = S.kap = S.st = S.rutsch = S.luft = S.taub = 0; this.gA = undefined; }
}

class Ball {
  constructor(scene, P, x, z) {
    this.P = P; this.h = [x, z]; const c = document.createElement('canvas'); c.width = 256; c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#f2f0ea'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#1b1c1e'; for (const [u, v, n] of [[0, 64, 5], [51, 38, 1], [102, 64, 5], [153, 38, 1], [204, 64, 5], [26, 92, 1], [77, 92, 1], [128, 92, 1], [179, 92, 1], [230, 92, 1], [128, 4, 9], [128, 124, 9]]) { g.beginPath(); for (let i = 0; i < 5; i++) g.lineTo(u + Math.cos(i * TAU / 5) * 13 * (n === 9 ? 9 : 1), v + Math.sin(i * TAU / 5) * 13); g.fill(); if (u === 0) { g.beginPath(); for (let i = 0; i < 5; i++) g.lineTo(256 + Math.cos(i * TAU / 5) * 13, v + Math.sin(i * TAU / 5) * 13); g.fill(); } }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; this.m = new THREE.Mesh(new THREE.SphereGeometry(.11, 24, 16), new THREE.MeshStandardMaterial({ map: t, roughness: .45 })); this.m.castShadow = true; scene.add(this.m); this.q = new THREE.Quaternion; this.a = new THREE.Vector3; this.heim();
  }
  heim() { this.x = this.h[0]; this.z = this.h[1]; this.y = ground(this.x, this.z) + .11; this.vx = this.vy = this.vz = 0; this.zeig(); }
  zeig() { this.m.position.set(this.x, this.y, this.z); }
  schritt(dt) {
    const S = this.P.S, d = hyp(S.x - this.x, S.z - this.z), v = hyp(this.vx, this.vz); if (d > 60) { if (d > 90 && hyp(this.x - this.h[0], this.z - this.h[1]) > 3) this.heim(); return; }
    if (d < .46 && this.y - S.y < 1.2 && d > 1e-3) { const nx = (this.x - S.x) / d, nz = (this.z - S.z) / d, vn = (S.wx - this.vx) * nx + (S.wz - this.vz) * nz; if (vn > 0) { const j = vn * 1.4 + .3; this.vx += nx * j; this.vz += nz * j; if (vn > 1.2) { this.vy += vn * .42; this.P.laut('ball', { k: vn, x: this.x, z: this.z }); } } this.x = S.x + nx * .461; this.z = S.z + nz * .461; }
    for (const c of W.cars || []) if (c.o.x !== undefined && c.v > .3 && hyp(c.o.x - this.x, c.o.z - this.z) < 2.2) { this.vx += (this.x - c.o.x) * c.v * dt * 4; this.vz += (this.z - c.o.z) * c.v * dt * 4; this.vy += dt * 4; }
    if (v < .02 && Math.abs(this.vy) < .02 && this.y - ground(this.x, this.z) < .115 && d > .5) return;
    this.vy -= G * dt; const ox = this.x, oz = this.z, p = { x: ox + this.vx * dt, z: oz + this.vz * dt }, wx = p.x, wz = p.z; if (this.y - ground(ox, oz) < 2.2) collide(p, .11); this.P.baum(p.x, p.z, o => { const ex = p.x - o[0], ez = p.z - o[1], q = hyp(ex, ez), m = .11 + o[2]; if (q < m && q > 1e-4) { p.x = o[0] + ex / q * m; p.z = o[1] + ez / q * m; } });
    const ex = p.x - wx, ez = p.z - wz, e = hyp(ex, ez); if (e > 1e-5) { const nx = ex / e, nz = ez / e, vn = this.vx * nx + this.vz * nz; if (vn < 0) { this.vx -= 1.62 * vn * nx; this.vz -= 1.62 * vn * nz; if (vn < -1.5) this.P.laut('ball', { k: -vn, x: p.x, z: p.z }); } } this.x = p.x; this.z = p.z; this.y += this.vy * dt;
    const g = ground(this.x, this.z) + .11, b = BELAG[belag(this.x, this.z)]; if (this.y <= g) {
      const gx = (ground(this.x + .4, this.z) - ground(this.x - .4, this.z)) / .8, gz = (ground(this.x, this.z + .4) - ground(this.x, this.z - .4)) / .8, l = hyp(gx, 1, gz), vn = (this.vy - this.vx * gx - this.vz * gz) / l; this.y = g; if (vn < 0) { const s = vn < -.8 ? 1.58 : 1; this.vx += s * vn * gx / l; this.vz += s * vn * gz / l; this.vy -= s * vn / l; if (vn < -1.6) this.P.laut('ball', { k: -vn, x: this.x, z: this.z }); }
      const w = hyp(this.vx, this.vz), r = (.35 + b.rr * 26) * dt; if (w <= r && hyp(gx, gz) < .05 + b.rr * 2.6) this.vx = this.vz = 0; else { const f = Math.max(0, 1 - r / (w || 1)); this.vx *= f; this.vz *= f; }
    }
    const w = hyp(this.vx, this.vz); if (w > .01) { this.a.set(this.vz / w, 0, -this.vx / w); this.q.setFromAxisAngle(this.a, w * dt / .11); this.m.quaternion.premultiply(this.q); } if (cls(this.x, this.z) === 6) this.heim(); this.zeig();
  }
}
