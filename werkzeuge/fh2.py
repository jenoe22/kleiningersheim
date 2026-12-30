# wird von fotohaus.py ausgefuehrt: Pfarrhaus, Scheune, Backsteinhaus
fl = lambda col, h, w, p, st=.5: np.clip(np.array(col) * ((1 - st) + st * kachel(PZ, h, w, p, 1.7))[..., None] * (1 + G(rng.normal(0, 1, (h, w)), p * .4) * p * .05)[..., None], 0, 1)
# ---------- Pfarrhaus ----------
a, p, h, w = PF; alt = a.copy(); c = lambda x: x                                # Bildpunkte wie in x_pf0
wand = np.median(alt[720:800, 330:400].reshape(-1, 3), 0); y1 = 800
put = alt[694:794, 306:396]; q = np.concatenate([put, put[::-1]]); q = np.concatenate([q, q[:, ::-1]], 1); a[y1:, :] = np.tile(q, (h // 200 + 2, w // 180 + 2, 1))[:h - y1, :w]
a[690:y1, :60] = q[:y1 - 690, :60]; ys = int(y0 + 3.0 * p) - 45 + 0
for x0, x1, yq in ((152, 303, 800), (500, 648, 850), (828, 975, 875)):           # Erdgeschossfenster bis zur Bank verlaengern
    a[y1:yq, x0:x1] = alt[y1:yq, x0:x1]; z = alt[yq - 18:yq, x0:x1]; n = 893 - yq; a[yq:893, x0:x1] = np.tile(np.concatenate([z, z[::-1]]), (n // 36 + 2, 1, 1))[:n]; a[893:908, x0 - 8:x1 + 8] = np.array([.62, .54, .42]) * fl((1, 1, 1), 15, x1 - x0 + 16, p); a[905:908, x0 - 8:x1 + 8] *= .5
a[976:] = fl((.60, .54, .46), h - 976, w, p)
im = up(a); d = ImageDraw.Draw(im)
for L, b in (([(466, 795), (480, 860), (484, 990), (488, h)], 17), ([(645, 790), (607, 850), (575, 915), (552, h)], 20), ([(850, 825), (765, 848), (700, 885), (640, 935), (596, 990), (572, h)], 17)): d.line(L, fill=(72, 60, 46), width=b, joint='curve'); d.line([(x - 4, y) for x, y in L], fill=(104, 90, 70), width=4)
a = f01(im); a[:62, :] = np.array([.52, .42, .32]); r = lambda x0, y0_, x1, y1_: R(x0 / p, 3 + (y0 - y1_) / p, x1 / p, 3 + (y0 - y0_) / p); V = lambda y: 3 + (y0 - y) / p
lad = [(110, 406, 175, 567), (303, 405, 357, 566), (456, 406, 516, 567), (643, 405, 697, 565), (783, 406, 841, 566), (967, 405, 1021, 565), (306, 110, 401, 257), (482, 111, 532, 256), (637, 111, 683, 256), (713, 112, 762, 257), (866, 111, 911, 256)]
fen = [(184, 408, 294, 566), (524, 408, 632, 566), (848, 408, 958, 566), (540, 118, 628, 256), (769, 118, 856, 256), (176, 728, 284, 893), (521, 726, 626, 893), (847, 722, 949, 893)]
sims = [(152, 567, 316, 582), (497, 566, 655, 582), (828, 566, 982, 582), (280, 256, 418, 272), (515, 256, 650, 272), (747, 256, 882, 272)]
raus('pfarr', scharf(a, 1, .3), (0, w / p, V(h), V(0)), [(0, V(h)), (10.87, V(h)), (10.87, 6.0), (8.75, V(70)), (2.35, V(70)), (0, 6.0)],
     [(r(0, 656, w, 680), .06), *[(r(*q), -.09) for q in fen], *[(r(*q), .05) for q in lad], *[(r(*q), .1) for q in sims], (r(240, 62, 912, 82), .12)], ((119.51, 73.06), (120.16, 83.91), 242.3), i=180, q=78)
# ---------- Scheune Schlossstrasse, Suedwand ----------
a = np.load(F + '/a_s.npy').astype(float); h, w = a.shape[:2]; b = a.copy(); a[322:556, 128:266] = np.concatenate([a[322:556, 8:77][:, ::-1], a[322:556, 8:77]], 1); a = np.where(G((np.abs(a - b).sum(-1) > 0).astype(float), 6)[..., None] > 0, a * 1., a)
T_ = np.zeros((int(6.1 * p0) if (p0 := 90) else 0, w, 3)); H = T_.shape[0]; YL = int(1.95 * p0)
for x in range(w):
    s = np.interp(x, [14, w], [181, 151]); y = np.arange(H); q = np.where(y < YL, 8 + y * (s - 8) / YL, s + (y - YL) * (h - 1 - s) / (H - YL)); T_[:, x] = np.stack([np.interp(q, np.arange(h), a[:, x, c]) for c in range(3)], -1)
z = T_[:, 22:w - 4]; z = np.concatenate([z, z[:, ::-1], z], 1); n = int(11.97 * 90); z = np.concatenate([T_[:, :22], z], 1)[:, :n]; H, n = z.shape[:2]
Q = T_[YL + 14:YL + 146, 22:w - 4]; Q = np.concatenate([Q, Q[:, ::-1]], 1); Q = np.tile(Q, (1, n // Q.shape[1] + 2, 1)); y = YL + 14; j = 0
while y < H:
    e = min(H, y + 132); T2 = np.roll(Q, int(j * 251), 1)[:e - y, :n]; al = np.clip(np.arange(e - y) / 14, 0, 1)[:, None, None] if j else 1; z[y:e] = z[y:e] * (1 - al) + T2 * al; y += 118; j += 1
z = z * np.array([.93, .92, .93])
raus('scheune', scharf(z, 1.2, .5), (0, n / 90, 0, H / 90), [(0, 0), (11.9, 0), (11.9, 6.1), (0, 6.1)], [(R(0, 4.05, 11.9, 4.22), .04), (R(0, 0, 11.9, 4.05), .02)], ((85.8, 101.8), (97.6, 103.8), 238.7), i=185, q=70)
# ---------- Backsteinhaus am Kirchplatz: nach Foto gezeichnet ----------
def ziegel(W_, H_, pp=80):
    w, h = int(W_ * pp), int(H_ * pp); v, u = np.mgrid[0:h, 0:w] / pp; v = H_ - v; k = np.floor(v / .077).astype(int); s = u + (k % 2) * .125; l = np.floor(s / .25).astype(int); Z = rng.normal(0, 1, (k.max() + 2, l.max() + 2)); t = Z[k, l]
    fug = np.minimum(np.abs((v / .077) % 1 - .5) * 2, 1) > .82; fug |= np.abs((s / .25) % 1 - .5) * 2 > .95
    a = np.array([.70, .37, .24]) * (1 + .10 * t)[..., None] + np.array([.05, .02, 0]) * (t > 1.1)[..., None]; a[fug] = np.array([.62, .50, .40]); a *= (1 + G(rng.normal(0, 1, (h, w)), 25) * 1.6)[..., None]; return np.clip(a, 0, 1), pp
SA = (.71, .62, .46)
def bauteil(W_, H_, art):
    a, pp = ziegel(W_, H_); h, w = a.shape[:2]; Y = lambda v: int((H_ - v) * pp); X = lambda u: int(u * pp); st = []
    def stein(u0, v0, u1, v1, t=.03, col=SA): u0, u1 = max(0, u0), min(W_, u1); s = a[Y(v1):Y(v0), X(u0):X(u1)]; s[:] = fl(col, *s.shape[:2], pp); s[-1:] *= .6; st.append((R(u0, v0, u1, v1), t))
    def fenster(u0, v0, u1, v1, teil=1):
        stein(u0 - .16, v0 - .16, u1 + .16, v1 + .3, .045); n = (u1 - u0 - (teil - 1) * .16) / teil
        for i in range(teil):
            x = u0 + i * (n + .16); g = a[Y(v1):Y(v0), X(x):X(x + n)]; hh, ww = g.shape[:2]; gy = np.linspace(0, 1, hh)[:, None, None]; g[:] = np.array([.80, .82, .83]) * (1 - gy * .1) if v0 > 3.5 else np.array([.10, .12, .14]); g[int(hh * .62):] = np.array([.14, .17, .20])
            b = max(3, int(.06 * pp)); we = np.array([.93, .93, .91]); g[:b] = we; g[-b:] = we; g[:, :b] = we; g[:, -b:] = we; g[:, ww // 2 - 2:ww // 2 + 2] = we; st.append((R(x, v0, x + n, v1), -.12))
    sk = 3.25; n = a[Y(sk):, :]; n[:] = fl((.68, .59, .43), *n.shape[:2], pp)
    for j, v in enumerate(np.arange(.05, sk, .4)): a[Y(v):Y(v) + 2] *= .72; [a.__setitem__((slice(Y(v + .4), Y(v)), slice(X(u), X(u) + 2)), a[Y(v + .4):Y(v), X(u):X(u) + 2] * .75) for u in np.arange((j % 2) * .45 + .05, W_, .9)]
    stein(0, sk, W_, sk + .16, .07); [stein(0, v, W_, v + .15, .02) for v in ((6.55, 9.15) if art else (6.55,))]; [stein(0, v, W_, v + .1, .02) for v in (4.75, 7.9)]
    for v in np.arange(3.45, 10.1, .62): stein(0, v, .42, v + .31, .03); stein(W_ - .42, v, W_, v + .31, .03)
    if art:                                         # Giebelseite
        for u0, u1, t in ((1.25, 2.25, 1), (3.25, 5.2, 2), (6.2, 7.2, 1)): fenster(u0, 7.55, u1, 9.35, t)
        for u in (1.25, 3.72, 6.2): fenster(u, 4.1, u + 1.0, 5.9)
        for u in (1.2, 6.3): fenster(u, 1.1, u + .95, 2.5)
        g = Polygon(bogen(4.25, 0, .85, 1.75)); im = up(a); d = ImageDraw.Draw(im); P_ = lambda pol: [(x * pp, (H_ - y) * pp) for x, y in pol.exterior.coords]; d.polygon(P_(bogen(4.25, 0, 1.08, 1.75)), fill=(196, 172, 128)); d.polygon(P_(g), fill=(74, 46, 32))
        for i in range(8): d.line([((3.5 + i * .2) * pp, (H_ - 2.5) * pp), ((3.5 + i * .2) * pp, H_ * pp)], fill=(48, 30, 22), width=2)
        d.ellipse([(4.25 - .6) * pp, (H_ - 12.45) * pp, (4.25 + .6) * pp, (H_ - 11.25) * pp], fill=(200, 178, 134)); d.ellipse([(4.25 - .33) * pp, (H_ - 12.18) * pp, (4.25 + .33) * pp, (H_ - 11.52) * pp], fill=(24, 28, 32)); d.ellipse([(4.25 - .38) * pp, (H_ - 7.35) * pp, (4.25 + .38) * pp, (H_ - 6.68) * pp], outline=(196, 172, 128), width=8)
        z = lambda L: d.line([(x * pp, (H_ - y) * pp) for x, y in L], fill=(112, 58, 40), width=6)
        z([(3.2, 10.55), (3.2, 13.0)]); z([(5.3, 10.55), (5.3, 13.0)]); z([(3.2, 10.55), (5.3, 10.55)])
        for s in (-1, 1):
            L = [(4.25 + s * 1.35, 10.55)] ; q = [(4.25 + s * 3.0, 10.55)]
            for i in range(9): q += [(4.25 + s * (3.0 - i * .19), 10.55 + (i + 1) * .24), (4.25 + s * (3.0 - (i + 1) * .19), 10.55 + (i + 1) * .24)]
            z(L + q + [(4.25 + s * 1.35, 10.55)])
        a = f01(im); st += [(bogen(4.25, 0, 1.08, 1.75), .05), (g, -.2), (shapely.geometry.Point(4.25, 11.85).buffer(.6, 8), .05), (shapely.geometry.Point(4.25, 11.85).buffer(.33, 8), -.08)]
    else:
        fenster(1.7, 4.1, 2.7, 5.9); fenster(6.0, 4.1, 7.0, 5.9); fenster(6.0, 7.55, 7.0, 9.35); fenster(2.0, .95, 2.9, 2.6); fenster(6.0, .95, 6.9, 2.6); stein(1.2, 7.7, 2.1, 8.6, .03, (.74, .55, .40))
        stein(0, 10.0, W_, 10.3, .12)
        for u in np.arange(.1, W_ - .1, .3): a[Y(10.0):Y(9.8), X(u):X(u + .15)] = (.62, .32, .21); st.append((R(u, 9.8, u + .15, 10.0), .1))
    return a, st
W_ = 8.49; H_ = 15.6; a, st = bauteil(W_, H_, 1); stu = [(0, 0), (W_, 0), (W_, 10.5)]; n = 11; s0 = W_ / 2 - .55
for i in range(n): x = W_ - i * s0 / n; y = 10.5 + (i + 1) * 4.55 / n; stu += [(x, y), (x - s0 / n, y)]
stu += [(W_ - x, y) for x, y in stu[::-1]]; stu = [q for i, q in enumerate(stu) if i == 0 or q != stu[i - 1]]
raus('ratg', a, (0, W_, 0, H_), stu, st, ((59.5, 74.8), (67.9, 76.0), 241.75), i=177, q=72)
def ruecken(e, stu, wand, W_, H_, ab=9.8, t=.42):
    (x0, z0), (x1, z1), y0 = wand; L = np.hypot(x1 - x0, z1 - z0); dx, dz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = -dz, dx; q = lambda u, v, d: (x0 + dx * u + nx * d, y0 + v, z0 + dz * u + nz * d); C = np.array(shapely.geometry.polygon.orient(Polygon(stu)).exterior.coords)
    def tri(V, n):
        for u, v, d in V: e['p'] += [round(float(c), 3) for c in q(u, v, d)]; e['u'] += [round(u / W_, 4), round((v - .05 * (d < 0)) / H_, 4)]; e['n'] += [round(float(c), 3) for c in n]
    for a_, b_ in zip(C[:-1], C[1:]):
        if max(a_[1], b_[1]) < ab: continue
        d_ = b_ - a_; o_ = np.array([d_[1], -d_[0]]) / np.hypot(*d_); tri([(*b_, 0), (*a_, 0), (*a_, -t), (*b_, 0), (*a_, -t), (*b_, -t)], (dx * o_[0], o_[1], dz * o_[0]))
    for g in shapely.constrained_delaunay_triangles(Polygon(stu).intersection(box(0, ab, W_, H_))).geoms:
        c = np.array(g.exterior.coords)[:3]; c = c if (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) < 0 else c[::-1]; tri([(*k, -t) for k in c], (-nx, 0, -nz))
ruecken(AUS[-1], stu, ((59.5, 74.8), (67.9, 76.0), 241.75), W_, H_)
AUS.append(dict(name='ratg', w=[69.2, 66.9, 60.8, 65.6], i=177, **netz(Polygon(stu), [], (0, W_, 0, H_), ((69.2, 66.9), (60.8, 65.6), 241.75))))
ruecken(AUS[-1], stu, ((69.2, 66.9), (60.8, 65.6), 241.75), W_, H_)
W_ = 9.19; H_ = 10.35; a, st = bauteil(W_, H_, 0); raus('rats', a, (0, W_, 0, H_), [(0, 0), (W_, 0), (W_, H_), (0, H_)], st, ((67.9, 76.0), (69.2, 66.9), 241.75), i=177, q=72)
AUS.append(dict(name='rats', w=[60.8, 65.6, 59.5, 74.8], i=177, **netz(box(0, 0, W_, H_), [], (0, W_, 0, H_), ((60.8, 65.6), (59.5, 74.8), 241.75))))
