"""Neue Fotofassaden: Rathaus, Nebenbau, Hauptstr. 30 + Kellerhals, Nr. 39, Backhaus. Aufruf: neu.py S SITE"""
import sys, os, pickle; S, SITE = sys.argv[1:3]; sys.path.insert(0, S); F = S + '/roh/fotos/e'
from fassade import *; from entz import *; from PIL import ImageDraw
AUS = []; PZ = SITE + '/tex/putz.webp'; rng = np.random.default_rng(7); up = lambda im: Image.fromarray(np.uint8(np.clip(im, 0, 1) * 255)); R = lambda u0, v0, u1, v1: box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))
Z = pickle.load(open(F + '/ebenen.pkl', 'rb'))
def E(k): e = Ebene.__new__(Ebene); e.__dict__.update(Z[k]); return e
def raus(name, a, rahmen, poly, stufen, wand, q=76, **k):
    im = up(a); im.save(f'{F}/x_{name}.png'); im.save(f'{SITE}/tex/foto_{name}.webp', quality=q, method=6); AUS.append(dict(name=name, w=[*wand[0], *wand[1]], **k, **netz(Polygon(poly).buffer(0), stufen, rahmen, wand))); print(name, im.size, os.path.getsize(f'{SITE}/tex/foto_{name}.webp') // 1024, 'KB', len(AUS[-1]['p']) // 9, 'Dreiecke')
def fuell(a, y0, y1, x0, x1, col, p):
    h, w = y1 - y0, x1 - x0
    if h > 0 and w > 0: a[y0:y1, x0:x1] = np.clip(np.array(col) * (.72 + .28 * kachel(PZ, y1, x1, p, 1.7)[y0:y1, x0:x1])[..., None] * (1 + G(rng.normal(0, 1, (h, w)), 30) * 1.6)[..., None], 0, 1)
def fliese(q, h, w):                             # gespiegelt gekachelter Fleck
    q = np.concatenate([q, q[::-1]]); q = np.concatenate([q, q[:, ::-1]], 1); return np.tile(q, (h // q.shape[0] + 1, w // q.shape[1] + 1, 1))[:h, :w]
def weich(a, b, m, s): m = np.clip(G(m.astype(float), s), 0, 1)[..., None]; return a * (1 - m) + b * m
med = lambda q: np.median(q.reshape(-1, 3), 0)
rat = Image.open(F + '/191971119.jpg').convert('RGB'); h30 = Image.open(F + '/h30.png').convert('RGB'); bk = Image.open(F + '/191971487.jpg').convert('RGB')
# ---------- Rathaus, Hauptstrasse 37 ----------
p = 125; K = p / 60; u0, u1, vt = -.5, 8.9, 14.45; a = f01(E('rat').karte(rat, u0, u1, 0, vt, p)); h, w = a.shape[:2]
X = lambda x: int(round((x / 60 - 3.7 - u0) * p)); Y = lambda y: int(round((vt - 14.6 + y / 60) * p)); sv = 1.03; ov = .15; V = lambda y: (14.6 - y / 60) * sv + ov; U = lambda x: x / 60 - 3.7
c = X(475); n = min(c, w - c); y = Y(127); a[:y, c - n:c] = a[:y, c:c + n][:, ::-1]          # Giebelspitze links gespiegelt
yb = Y(770); q = a[Y(706):Y(766), X(226):X(320)]
f = fliese(q[::-1], h - yb, w); f = f * (med(a[Y(745):Y(768), X(345):X(405)]) / med(f)); a[a.sum(-1) < .02] = (.66, .57, .42); m = np.zeros((h, w)); m[yb + 6:] = 1; g = a.copy(); g[yb:] = f; a = weich(a, g, m, 4); a[yb + 14:] = g[yb + 14:]
z = a[Y(735):Y(785), X(411):X(533)]; b_ = fliese(z[::-1], h - Y(785), z.shape[1] * 2)[:, :z.shape[1]]; a[Y(785):, X(411):X(533)] = b_; a[Y(778):, X(411):X(432)] = fliese(a[Y(745):Y(775), X(413):X(431)], h - Y(778), X(432) - X(411)); a[Y(778):, X(508):X(533)] = fliese(a[Y(745):Y(775), X(511):X(530)], h - Y(778), X(533) - X(508)); a[Y(778):, X(432):X(508)] = np.array([.10, .09, .085])
for x_, y_ in [(750, 253), (727, 230), (703, 206), (679, 183), (655, 160), (631, 137), (607, 114), (583, 91), (560, 69), (536, 47), (511, 13)]:
    for a_, b_c in ((x_ - 28, x_ + 3), (947 - x_, 978 - x_)): q_ = a[Y(y_ - 6):Y(y_ + 8), X(a_):X(b_c)]; q_[:] = np.array([.50, .45, .36]) * (.8 + .4 * G(rng.normal(0, 1, q_.shape[:2]), 2) * 2 + .1)[..., None].clip(.6, 1.2)
a[Y(5):Y(20), X(438):X(512)] = np.array([.50, .45, .36]); i0, i1 = X(437), X(506)
i0, i1 = X(432), X(508); fl_ = Y(828); a[fl_:, i0:i1] = (.30, .27, .23)
r = lambda x0, y0, x1, y1: R(U(x0), V(y0), U(x1), V(y1)); kreis = lambda x, y, r_: shapely.geometry.Point(U(x), V(y)).buffer(r_ / 60, 14)
RX = [(750, 253), (727, 230), (703, 206), (679, 183), (655, 160), (631, 137), (607, 114), (583, 91), (560, 69), (536, 47)]; L = [(721, 900), (721, 304), (740, 288), (749, 264)]
for (x, y_), nx in zip(RX, [q[0] for q in RX[1:]] + [511]): L += [(x, y_), (nx, y_)]
L += [(511, 13)]; L += [(950 - x, y_) for x, y_ in L[::-1]]; L = [(222 if y_ > 304 and x < 300 else x, y_) for x, y_ in L]
stu = [(min(8.45, max(-.42, U(x))) if y_ > 304 else U(x), -.25 if y_ == 900 else V(y_)) for x, y_ in L]; stu = [q for i, q in enumerate(stu) if i == 0 or q != stu[i - 1]]
kap = [r(x - 26, y_, x, y_ + 8) for x, y_ in RX] + [r(950 - x, y_, 976 - x, y_ + 8) for x, y_ in RX]
st = [(r(222, 408, 721, 421), .03), (r(222, 524, 721, 538), .03), (r(222, 607, 724, 622), .03), (r(222, 672, 728, 900), .07), (r(222, 322, 721, 336), .03)]
st += [(r(*q), .045) for q in ((294, 309, 375, 438), (417, 307, 524, 437), (566, 305, 649, 437), (294, 507, 374, 638), (431, 507, 512, 638), (568, 507, 649, 640))]
st += [(r(*q), -.16) for q in ((304, 337, 354, 426), (426, 337, 455, 424), (474, 337, 502, 424), (575, 334, 624, 424), (305, 526, 356, 626), (441, 529, 488, 627), (577, 529, 624, 627))]
st += [(r(*q), .1) for q in ((290, 267, 385, 275), (407, 264, 533, 272), (555, 262, 655, 270))] + [(r(411, 642, 531, 900), .13), (r(437, 706, 506, 859), -.6), (r(325, 700, 341, 763), -.12), (r(600, 703, 615, 768), -.12), (kreis(464, 173, 33), .06), (kreis(458, 181, 13), -.1), (kreis(470, 466, 25), .06)] + [(k, .09) for k in kap]
RH = (u0, u1, 0 * sv + ov, vt * sv + ov); mk = Image.new('L', (w, h)); ImageDraw.Draw(mk).polygon([((u - RH[0]) / (RH[1] - RH[0]) * w, (RH[3] - v) / (RH[3] - RH[2]) * h) for u, v in stu], fill=255); mk = np.asarray(mk.filter(__import__('PIL.ImageFilter', fromlist=['x']).MinFilter(7))) == 0; a[mk] = (.50, .44, .34)
bl = (a[..., 2] > a[..., 0] * 1.05) & (np.mgrid[0:h, 0:w][0] < Y(300)) & ~((np.abs(np.mgrid[0:h, 0:w][1] - X(462)) < 60) & (np.abs(np.mgrid[0:h, 0:w][0] - Y(178)) < 70)); a[bl] = (.50, .44, .34)
raus('rat', scharf(a, 1, .35), RH, stu, st, ((59.5, 74.82), (67.94, 76.03), 241.749), i=177, q=74)
def ruecken(e, stu, wand, RH, ab, t=.42):        # Giebelscheibe: Rand und Rueckseite
    (x0, z0), (x1, z1), y0 = wand; L = np.hypot(x1 - x0, z1 - z0); dx, dz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = -dz, dx; C = np.array(shapely.geometry.polygon.orient(Polygon(stu)).exterior.coords)
    def tri(T):
        for u, v, d in T: e['p'] += [x0 + dx * u + nx * d, y0 + v, z0 + dz * u + nz * d]; uu, vv = np.clip(u, .3, 8.1), v - .06; e['u'] += [(uu - RH[0]) / (RH[1] - RH[0]), (vv - RH[2]) / (RH[3] - RH[2])]
    for a_, b_ in zip(C[:-1], C[1:]):
        if max(a_[1], b_[1]) >= ab: tri([(*b_, 0), (*a_, 0), (*a_, -t), (*b_, 0), (*a_, -t), (*b_, -t)])
    for g in shapely.constrained_delaunay_triangles(Polygon(stu).buffer(0).intersection(box(-1, ab, 10, 20))).geoms:
        k = np.array(g.exterior.coords)[:3]; k = k if (k[1, 0] - k[0, 0]) * (k[2, 1] - k[0, 1]) - (k[1, 1] - k[0, 1]) * (k[2, 0] - k[0, 0]) < 0 else k[::-1]; tri([(*q, -t) for q in k])
ruecken(AUS[-1], stu, ((59.5, 74.82), (67.94, 76.03), 241.749), RH, 9.9); print('Spitze', max(v for _, v in stu))
# ---------- Nebenbau links (gelb) mit Kellertor ----------
p = 125; u0, u1, vt = -3.75, -.1, 8.0; a = f01(E('rat').karte(rat, u0, u1, 0, vt, p)); h, w = a.shape[:2]; X = lambda x: int(round((x / 60 - 3.7 - u0) * p)); Y = lambda y: int(round((vt - 14.6 + y / 60) * p))
gelb = med(a[Y(560):Y(600), X(165):X(200)]); fl = a[Y(500):Y(530), X(110):X(195)]; alt = a.copy(); q = fliese(a[Y(570):Y(660), X(165):X(202)], h, w)
m = np.zeros((h, w)); m[:Y(476)] = 1; m[:, :X(46)] = 1; m[Y(476):Y(500), :X(105)] = 1; m[Y(672):] = 0; a = weich(a, q, m, 3); a[m > 0] = q[m > 0]
a[:Y(476)] *= np.array([.60, .60, .66]); a[Y(414):Y(460), X(106):X(161)] = alt[Y(414):Y(460), X(106):X(161)]
c = X(134); n = w - c; yb = Y(756); a[yb:, c:] = fliese(a[Y(745):yb, c:][::-1], h - yb, 2 * n)[:, :n]; k = min(n, c); a[Y(672):, c - k:c] = a[Y(672):, c:c + k][:, ::-1]; ww = X(66)
a[Y(672):, :ww] = fliese(alt[Y(690):Y(752), X(188):X(197)], h - Y(672), ww); a[Y(672):, c + (c - ww):] = a[Y(672):, c + (c - ww):] * .97
so, su, vv = 3.58 / 3.05, 1.08, 3.65; U = lambda x: (x - 29.5) / 60 * so; V = lambda y: vv + (672 - y) / 60 * su; r = lambda x0, y0, x1, y1: R(U(x0), V(y0), U(x1), V(y1))
RH = (U((u0 + 3.7) * 60), U((u1 + 3.7) * 60), V((14.6 - vt) * 60 + vt * 60), V((14.6 - vt) * 60)); raus('gelb', scharf(a, 1, .3), RH, [(0, -.3), (3.58, -.3), (3.58, 8.38), (0, 8.38)], [(r(29, 672, 213, 900), .05), (bogen(U(134), -.4, 54 / 60 * so, V(746)), -.18), (r(110, 422, 157, 453), -.1), (r(111, 543, 154, 624), -.1), (r(108, 623, 157, 629), .05)], ((56.02, 73.71), (59.56, 74.26), 241.749), i=177, q=72)
# ---------- Hauptstrasse 30, Ostseite ----------
p = 110; e = E('h30'); W_ = 12.01; H_ = 8.35; h, w = int(H_ * p), int(W_ * p); y0 = 245.9; a = np.zeros((h, w, 3)); Y = lambda yw: int((y0 + H_ - yw) * p); yw = lambda v: 245.4 + 1.172 * v; fuell(a, 0, h, 0, w, (.90, .905, .90), p); fuell(a, Y(yw(1.45)), h, 0, w, (.74, .75, .76), p); y = Y(yw(3.6)); a[y - 3:y + 5] = (.33, .32, .32); a[y + 5:y + 16] *= .72
st = [(R(0, 0, W_, yw(3.6) - y0), -.05)]
def flick(u0_, v0_, u1_, v1_, tief=(), hell=1., k=1.07):       # Fensterstueck aus dem Foto, masstaeblich an die Hoehe im Modell
    q = f01(e.karte(h30, u0_, u1_, v0_, v1_, p * k)) * hell; m_ = yw((v0_ + v1_) / 2); hh, ww = q.shape[:2]; x = int((u0_ + u1_) / 2 * p - ww / 2); y = Y(m_) - hh // 2; M = np.zeros((hh, ww)); M[5:-5, 5:-5] = 1; M = np.clip(G(M, 2), 0, 1)[..., None]; a[y:y + hh, x:x + ww] = a[y:y + hh, x:x + ww] * (1 - M) + q * M
    for (a0, b0, a1, b1), d in tief: s = lambda u, v: ((x + (u - u0_) * p * k) / p, H_ - (y + (v1_ - v) * p * k) / p); A, B_ = s(a0, b0), s(a1, b1); st.append((R(*A, *B_), d))
t = lambda x0, y0, x1, y1: (x0 / 60 - .4, 8.4 - y1 / 60, x1 / 60 - .4, 8.4 - y0 / 60)
flick(*t(64, 132, 184, 221), [(t(69, 137, 97, 217), .05), (t(152, 137, 181, 216), .05), (t(110, 140, 154, 216), -.09)]); flick(*t(125, 293, 213, 351), [(t(139, 301, 163, 345), -.1), (t(184, 300, 209, 345), -.1)], 1.1); flick(*t(606, 132, 706, 201), [(t(613, 144, 647, 194), -.09), (t(662, 142, 699, 194), -.09)])
u, b = 10.35, 247.55; x0, x1 = int(u * p), int((u + .95) * p); fuell(a, Y(b + 2.02), Y(b), x0, x1, (.47, .45, .42), p); a[Y(b + 2.02):Y(b), x0:x0 + 5] *= .6; a[Y(b + 2.02):Y(b + 1.95), x0:x1] *= .6; a[Y(b + 1.08):Y(b + 1.0), x0 + 12:x0 + 18] = .85; st.append((R(u, b - y0, u + .95, b + 2.02 - y0), -.14))
raus('hs', a, (0, W_, 0, H_), [(0, 0), (W_, 0), (W_, 8.05), (0, 8.05)], st, ((-9.37, 80.79), (-9.57, 68.78), y0), i=230, q=74)
# Gauben: drei Vierecke nebeneinander
g = f01(h30); k = lambda x, y: (2 * x, 900 + 2 * y); T = []
for q in ([(180, 305), (298, 283), (298, 388), (180, 415)], [(446, 235), (590, 207), (590, 322), (446, 352)], [(727, 157), (902, 118), (902, 250), (727, 290)]): T.append(anwenden(g, viereck(g, [k(*c_) for c_ in q], 230, 200), 0, 230, 0, 200))
im = up(np.concatenate(T, 1)); im.save(F + '/x_gauben.png'); im.save(SITE + '/tex/foto_gauben.webp', quality=80, method=6)
# ---------- Kellerhals mit Tor ----------
p = 160; u0, u1, vb, vt = -.55, 3.75, -.25, 6.1; a = f01(E('h30v').karte(h30, u0, u1, vb, vt, p)); h, w = a.shape[:2]; X = lambda x: int(round((x / 110 - .8 - u0) * p)); Y = lambda y: int(round((vt - 6.6 + y / 110) * p)); U = lambda x: x / 110 - .8; V = lambda y: 6.6 - y / 110
yy, xx = np.mgrid[0:h, 0:w]; T = lambda q: (lambda im: (ImageDraw.Draw(im).polygon([(X(x), Y(y)) for x, y in q], fill=255), np.asarray(im) > 0)[1])(Image.new('L', (w, h)))
sch = T([(183, 228), (312, 428), (257, 436), (257, 760), (80, 760), (80, 392), (108, 372)])   # Schlagschatten aufhellen
sm = np.clip(G(sch.astype(float), 3), 0, 1)[..., None]; l1 = med(a[Y(400):Y(420), X(320):X(350)]); l0 = med(a[Y(400):Y(420), X(170):X(230)]); f = np.clip(l1 / l0, 1, 2.6); print('Schattenfaktor', f.round(2)); a = np.clip(a * (1 + (f - 1) * .82 * sm), 0, 1)
yb = Y(712); q = a[Y(668):yb]; a[yb:] = fliese(q[::-1], h - yb, w * 2)[:, :w]
r = lambda x0, y0, x1, y1: R(U(x0), V(y0), U(x1), V(y1)); pg = lambda L: Polygon([(U(x), V(y)) for x, y in L])
um = [(84, 760), (445, 760), (445, 392), (478, 380), (398, 318), (249, 30), (92, 318), (27, 378), (90, 398), (84, 470)]; um = [(U(x), V(y)) for x, y in um]
holz = [pg(q) for q in ([(105, 377), (443, 372), (443, 392), (105, 397)], [(259, 100), (277, 100), (277, 373), (259, 375)], [(196, 197), (330, 201), (330, 210), (196, 210)], [(168, 277), (370, 275), (370, 285), (168, 287)], [(333, 205), (341, 215), (341, 275), (333, 275)], [(212, 288), (223, 288), (184, 375), (171, 375)], [(308, 287), (319, 287), (352, 372), (338, 372)])]
ort = [pg([(249, 30), (257, 88), (120, 322), (42, 390), (27, 378), (92, 318)]), pg([(249, 30), (257, 88), (412, 345), (468, 380), (478, 376), (408, 318)])]
raus('hals', scharf(a, 1, .35), (u0, u1, vb, vt), um, [(q, .02) for q in holz] + [(bogen(U(256), -.3, 109 / 110, V(560)), -.2), (r(84, 398, 112, 470), .02), (r(358, 412, 445, 500), .02)] + [(q, .5) for q in ort], ((-5.59, 73.42), (-5.52, 70.29), 246.05), i=230, q=74)
# ---------- Hauptstrasse 39, Suedseite ----------
p = 100; e = E('nr39'); W_ = 9.44; H_ = 8.1; h, w = int(H_ * p), int(W_ * p); y0 = 241.5; a = np.zeros((h, w, 3)); Y = lambda v: int((H_ - v - .22) * p); fuell(a, 0, h, 0, w, (.90, .89, .885), p); fuell(a, Y(3.45), h, 0, w, (.60, .59, .58), p); a[Y(3.45):Y(3.45) + 4] *= .6; st = [(R(0, 3.67, W_, H_), .05)]
t = lambda x0, y0, x1, y1: (x0 / 60 - 1, 9 - y1 / 60, x1 / 60 - 1, 9 - y0 / 60)
for q in ((114, 86, 170, 149), (336, 85, 386, 149), (524, 83, 578, 149), (114, 216, 172, 281), (261, 215, 318, 284), (341, 215, 397, 284)):
    u0_, v0_, u1_, v1_ = t(*q); z = f01(e.karte(rat, u0_, u1_, v0_, v1_, p)); hh, ww = z.shape[:2]; x = max(0, int(u0_ * p)); y = Y(v1_); M = np.zeros((hh, ww)); M[4:-4, 4:-4] = 1; M = np.clip(G(M, 1.6), 0, 1)[..., None]
    if q[1] < 100: z = np.clip(z * np.where(z.mean(-1, keepdims=True) > .35, 1.18, 1.05), 0, 1)
    a[y:y + hh, x:x + ww] = a[y:y + hh, x:x + ww] * (1 - M) + z * M; s = (u0_ + .06, v0_ + .30, u0_ + .62, v1_ - .07); st += [(R(*s), -.12), (R(u0_ + .04, v0_ + .14, u1_ - .06, v0_ + .22), .05)]
u, b = 7.85, 3.45; fuell(a, Y(b + 2.05), Y(b), int(u * p), int((u + 1) * p), (.80, .82, .83), p); a[Y(b + 1.9):Y(b + .1), int((u + .1) * p):int((u + .62) * p)] = (.16, .18, .21); st.append((R(u, b + .22, u + 1, b + 2.27), -.12))
raus('n39', a, (0, W_, 0, H_), [(0, 0), (W_, 0), (W_, 7.95), (0, 8.1)], st, ((71.16, 73.41), (80.59, 73.83), y0), i=121, q=74)
# ---------- Backhaus, Muehlsteige 1 ----------
p = 135; e = E('back'); u0, u1, vb, vt = -6.05, 1.86, -.5, 2.45; a = f01(e.karte(bk, u0, u1, vb, vt, p)); h, w = a.shape[:2]; X = lambda x: int(round((x / 100 - 8 - u0) * p)); Y = lambda y: int(round((vt - 3.4 + y / 100) * p)); alt = a.copy()
q = alt[Y(125):Y(235), X(345):X(485)]; col = med(q); fuell(a, 0, h, 0, X(768), col, p); m = np.zeros((h, w)); m[Y(122):Y(240), X(335):X(488)] = 1; a = weich(a, alt, m, 8); m = np.zeros((h, w)); m[Y(282):Y(325), X(622):X(764)] = 1; a = weich(a, alt, m, 6)
for x0, y0_, x1, y1_ in ((208, 127, 332, 261), (639, 126, 769, 273)): a[Y(y0_):Y(y1_), X(x0):X(x1)] = alt[Y(y0_):Y(y1_), X(x0):X(x1)]
s = alt[Y(205):Y(252), X(300):X(328)]; a[:Y(127), :X(245)] = fliese(alt[Y(131):Y(150), X(212):X(250)], Y(127), X(245)); a[Y(258):, :X(300)] = fliese(alt[Y(208):Y(252), X(215):X(300)], h - Y(258), X(300))
x0, x1 = X(768), X(985); a[:Y(147), x0:x1] = fliese(alt[Y(170):Y(200), X(772):X(795)], Y(147), x1 - x0); a[Y(147):Y(340), x0:x1] = alt[Y(147):Y(340), x0:x1]; a[Y(340):, x0:x1] = fliese(alt[Y(300):Y(338), X(910):X(975)], h - Y(340), x1 - x0); a[Y(340):Y(352), X(797):X(905)] = np.array([.62, .58, .5])
U = lambda x: x / 100 - 8 - u0; V = lambda y: 3.4 - y / 100 - vb; r = lambda x0, y0, x1, y1: R(U(x0), V(y0), U(x1), V(y1))
B0 = np.array([82.86, 96.49]); d_ = np.array([82.86 - 80.67, 96.49 - 90.21]); d_ /= np.hypot(*d_); nn = np.array([-d_[1], d_[0]]); B1 = B0 + d_ * .35 + nn * .25; B0 = B1 - d_ * (u1 - u0); yb_ = 239.62 + vb
raus('back', scharf(a, 1, .4), (0, u1 - u0, 0, vt - vb), [(0, 0), (u1 - u0, 0), (u1 - u0, vt - vb), (0, vt - vb)], [(r(639, 126, 769, 273), .025), (r(650, 142, 751, 256), -.05), (r(803, 144, 899, 341), -.13), (r(208, 127, 332, 261), .02)], ((round(B0[0], 3), round(B0[1], 3)), (round(B1[0], 3), round(B1[1], 3)), yb_), i=192, q=74); print('Backhaus Wand', B0, B1)
z = f01(e.karte(bk, 3.0, 4.75, -.3, 1.62, 110)); z[134:, 24:112] = z[134:134 - (z.shape[0] - 134):-1, 24:112]; st = z[70:140, 132:178]; st = st * .4 + st.mean(-1, keepdims=True) * np.array([1.06, 1, .9]) * .6; hh, ww = int(2.9 * 110), int(4.4 * 110); a = fliese(st, hh, ww); a = a * 1.25; dy = hh - z.shape[0]; dx = 90; a[dy:, dx:dx + z.shape[1]] = weich(a[dy:, dx:dx + z.shape[1]], z, (lambda M: (M.__setitem__((slice(16, None), slice(27, 126)), 1), M)[1])(np.zeros(z.shape[:2])), 2)
raus('back2', scharf(a, 1, .4), (0, 4.4, 0, 2.9), [(0, 0), (4.4, 0), (4.4, 2.9), (0, 2.9)], [(R(1.06, 0, 1.86, 1.72), -.12)], ((83.0, 96.6), (84.62, 100.69), 238.75), i=185, q=72)
# ---------- zusammenfuehren ----------
for e in AUS:
    P = np.array(e['p']).reshape(-1, 3); a_, b_ = np.array(e['w'][:2]), np.array(e['w'][2:]); d_ = (b_ - a_) / np.hypot(*(b_ - a_)); y_ = P[:, 1].min(); r_ = P[:, [0, 2]] - a_; q_ = np.c_[r_ @ d_, P[:, 1] - y_, r_ @ np.array([-d_[1], d_[0]])]
    e['y'] = round(float(y_), 3); e['w'] = [round(float(v), 3) for v in e['w']]; e['p'] = np.round(q_ * 1000).astype(int).ravel().tolist(); e['u'] = np.round(np.array(e['u']) * 1e4).astype(int).tolist(); e.pop('n')
A = json.load(open(S + '/fotohaus1.json')); vorn = next(i for i, e in enumerate(A) if e['name'] == 'ratg' and e['w'][0] == 59.5); A = A[:vorn] + A[vorn + 1:]; json.dump(A + AUS, open(S + '/daten/fotohaus.json', 'w'), separators=(',', ':')); print('Eintraege', len(A), len(AUS), os.path.getsize(S + '/daten/fotohaus.json') // 1024, 'KB')

for k_ in ('back', 'h30v', 'nr39', 'rat'): print(k_, 'Kamera Abstand, u, v', E(k_).a.round(2))
