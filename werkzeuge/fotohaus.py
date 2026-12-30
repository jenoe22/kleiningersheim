"""Erzeugt foto_*.webp und fotohaus.json aus den entzerrten Fotos. Aufruf: fotohaus.py S SITE"""
import sys, os; S, SITE = sys.argv[1:3]; sys.path.insert(0, S); F = S + '/roh/fotos'
from fassade import *; from PIL import ImageOps, ImageDraw, ImageFont
AUS = []; PZ = SITE + '/tex/putz.webp'; rng = np.random.default_rng(5); up = lambda im: Image.fromarray(np.uint8(np.clip(im, 0, 1) * 255))
def raus(name, a, rahmen, poly, stufen, wand, q=76, **k):
    im = up(a); im.save(f'{F}/x_{name}.png'); im.save(f'{SITE}/tex/foto_{name}.webp', quality=q, method=6); AUS.append(dict(name=name, w=[*wand[0], *wand[1]], **k, **netz(Polygon(poly), stufen, rahmen, wand))); print(name, im.size, os.path.getsize(f'{SITE}/tex/foto_{name}.webp') // 1024, 'KB', len(AUS[-1]['p']) // 9, 'Dreiecke')
R = lambda u0, v0, u1, v1: box(u0, v0, u1, v1)
lade = lambda n: ImageOps.exif_transpose(Image.open(f'{F}/d/{n}.jpg')).convert('RGB')
def fuell(a, y0, y1, x0, x1, quelle):               # Flaeche mit gespiegelten Stuecken eines sauberen Fleckens fuellen
    h, w = y1 - y0, x1 - x0; m = np.median(quelle.reshape(-1, 3), 0); a[y0:y1, x0:x1] = np.clip(m * (.6 + .4 * kachel(PZ, h, w, 140, 1.6))[..., None] * (1 + G(rng.normal(0, 1, (h, w)), 40) * 3)[..., None], 0, 1)
# ---------- Kelter, Kirchplatz 10 ----------
exec(open(S + '/kelter1.py').read().split('for n, p in')[0].replace('sys.argv[1]', 'S'))
p = 125; a = f01(E.karte(im, 0, 14.55, -1.5, 4.45, p)); h, w = a.shape[:2]; Y = lambda v: int((4.45 - v) * p)
for x in range(w):                                  # unterhalb des Pflasterrands Sockel fortsetzen
    u = x / p; g = np.interp(u, [0, 6, 7.7, 10.7, 14.55], [-.93, -.70, -.57, -.57, .05]); y = Y(g); n = h - y; a[y:, x] = a[y - 1 - (np.arange(n) % 9), x] * .8
raus('kelter', scharf(a, 1, .4), (0, 14.55, -1.5, 4.45), [(0, -1.5), (14.55, -1.5), (14.55, 4.22), (0, 4.22)],
     [(R(0, 4.09, 14.55, 4.5), .06), (R(.74, -.5, 2.78, 1.72), .025), (R(.95, -.24, 2.55, 1.55), -.05), (R(.95, .98, 2.55, 1.05), .012), (R(.95, .12, 2.55, .19), .012), (bogen(9.2, -.62, 1.74, 1.5), .02), (bogen(9.22, -.6, 1.46, 1.55), -.22), (R(7.8, 1.95, 10.62, 2.13), -.17), (R(9.02, -.6, 9.18, 3.0), -.18), (R(9.42, 1.15, 10.29, 1.67), -.06)], ((70.8, 98.7), (66.9, 84.7), 241.59), i=195)
# ---------- Schlossstrasse 32, Nordgiebel ----------
p = 130; a = np.load(F + '/a_n.npy').astype(float); h, w = a.shape[:2]; X = lambda u: int(u * p); Y = lambda v: int((15.1 - v) * p); alt = a.copy(); pl = alt[1716:1870, 377:690]; so = alt[1888:1925, 140:370]
fuell(a, Y(1.9), h, 0, X(5.9), pl); fuell(a, Y(1.35), h, X(5.9), X(13.35), pl); fuell(a, Y(.62), h, 0, X(13.35), so)
def spalte(u0, u1, v0, v1, bis): z = alt[Y(v1):Y(v0), X(u0):X(u1)]; z = np.concatenate([z, z[::-1]]); n = Y(bis) - Y(v0); a[Y(v0):Y(bis), X(u0):X(u1)] = np.tile(z, (n // len(z) + 1, 1, 1))[:n]
spalte(5.8, 7.62, 1.36, 1.72, -.4); spalte(8.2, 9.95, 1.47, 1.53, 1.3); spalte(13.3, 13.87, 1.5, 1.9, -.4); spalte(10.75, 13.3, 1.52, 1.9, .1)
a[:, :X(.13)] = a[:, X(.27):X(.14):-1][:, :X(.13)]; a[Y(3.2):, :X(.45)] = a[Y(3.2):, X(.95):X(.5):-1][:, :X(.45)]; a[Y(3.15):, X(13.62):] = a[Y(3.15):, 2 * X(13.62) - w:X(13.62)][:, ::-1]; a[:Y(13.7)] = np.array([.40, .19, .16])
r = lambda x0, y0, x1, y1: R(x0 / p, 15.1 - y1 / p, x1 / p, 15.1 - y0 / p)
L = [r(12, 1212, 82, 1382), r(250, 1215, 316, 1382), r(474, 1218, 545, 1385), r(703, 1222, 776, 1388), r(779, 1222, 850, 1388), r(1004, 1230, 1068, 1390), r(1226, 1235, 1303, 1392), r(1447, 1238, 1515, 1396), r(1517, 1238, 1592, 1396), r(1727, 1245, 1790, 1398)]
Wi = [r(85, 1218, 220, 1384), r(550, 1228, 665, 1388), r(852, 1232, 967, 1392), r(1305, 1242, 1400, 1398), r(1594, 1248, 1682, 1402)]
raus('fachn', a, (0, 13.87, -.4, 15.1), [(0, -.4), (13.87, -.4), (13.87, 7.2), (8.25, 14.85), (2.7, 7.25), (0, 7.05)],
     [(R(0, 3.17, 13.87, 3.62), .05), (R(0, 6.18, 13.87, 6.5), .06), (R(2.5, 8.72, 13, 9.0), .08), (R(5, 11.42, 11, 11.7), .1), (R(.8, 2.1, 2.72, 2.97), .03), (R(3.38, 2.1, 5.28, 2.97), .03), (R(5.86, 2.15, 7.72, 2.97), .035), (R(8.3, 1.33, 10.05, 2.97), .03), (R(1.18, 2.35, 1.95, 2.78), -.12), (R(3.76, 2.35, 4.5, 2.77), -.12), (R(6.25, -.4, 6.9, 2.05), -.2), (R(8.72, 1.55, 9.25, 2.75), -.14), (bogen(12.05, -.4, 1.05, 1.75), -.25), *[(q, -.05) for q in Wi], *[(q, .055) for q in L]], ((73.69, 140.41), (59.92, 142.09), 235.12), i=305, q=74)
# ---------- Schlossstrasse 32, Erker Ost ----------
p = 170; a = np.load(F + '/a_e.npy').astype(float); h, w = a.shape[:2]; a[1290:1745, :22] = a[1290:1745, 44:22:-1]; r = lambda x0, y0, x1, y1: R(x0 / p, 3.18 + (1295 - y1) / p, x1 / p, 3.18 + (1295 - y0) / p)
raus('facho', scharf(a, 1.3, .6), (0, w / p, 3.18 + (1295 - h) / p, 3.18 + 1295 / p), [(0, -.09), (3.98, -.09), (3.98, 6.4), (1.95, 10.6), (0, 6.4)],
     [(r(0, 1218, 697, 1300), .05), (r(0, 738, 697, 796), .06), (r(156, 858, 242, 1090), .055), (r(438, 858, 524, 1090), .055), (r(268, 868, 432, 1086), -.05), (r(203, 1335, 496, 1490), .03), (r(288, 1378, 438, 1452), -.12), (r(135, 1512, 568, 1700), .02), (r(178, 1530, 556, 1690), -.06), (Polygon([(q[0] / p, 3.18 + (1295 - q[1]) / p) for q in [(290, 497), (342, 404), (390, 497), (338, 595)]]), .03)], ((74.18, 144.34), (73.69, 140.41), 235.12), i=305, q=80)
# ---------- Schlossstrasse 32, Ostfront ----------
p = 150; q0 = np.load(F + '/a_m.npy').astype(float); k = 7.7 / 6.8; n = int(10.15 * p); h = q0.shape[0]; a = np.zeros((h, n, 3)); b = np.stack([nd.zoom(q0[..., c], (1, k), order=3) for c in range(3)], -1)[:, :int(7.6 * p)]; m = b.shape[1]; Y = lambda v: int(742 - (v - 3.18) * p)
b[:Y(5.88)] = b[Y(5.8):Y(5.8) + 1]; pl = b[770:830, 390:560].copy(); a[:, :m] = b; f = b[:745, 814:934]; f = np.concatenate([f, f[:, ::-1], f, f[:, ::-1]], 1); a[:745, m:] = f[:, :n - m]; fuell(a, 745, h, m, n, pl)
alt = a.copy(); fuell(a, 1000, h, 0, n, pl); so = np.array([.60, .54, .42]); a[Y(.5):] = so * (.7 + .3 * kachel(PZ, h - Y(.5), n, p, 1.5))[..., None]
for x0, x1 in ((0, 78), (int(.60 * p * k), int(2.24 * p * k)), (int(3.92 * p * k), int(5.45 * p * k))): z = alt[930:1000, x0:x1]; z = np.concatenate([z[::-1], z]); a[1000:, x0:x1] = np.tile(z, (4, 1, 1))[:h - 1000]
r = lambda x0, y0, x1, y1: R(x0 * k / p, 3.18 + (742 - y1) / p, x1 * k / p, 3.18 + (742 - y0) / p)
a = a * np.array([1.28, 1.14, 1.0]) * 1.05; a[:Y(5.86)] = np.array([.24, .12, .09]) * (.6 + .4 * kachel(SITE + '/tex/holz.webp', Y(5.86), n, p, 1.2))[..., None]
raus('fachm', scharf(a, 1.3, .5), (0, 10.15, 3.18 + (742 - h) / p, 3.18 + 742 / p), [(0, 0), (10.15, 0), (10.15, 7.1), (0, 7.1)],
     [(r(0, 690, 900, 745), .05), (r(38, 372, 115, 565), .055), (r(265, 370, 338, 562), .055), (r(425, 370, 490, 562), .055), (r(645, 364, 714, 560), .055), (r(142, 378, 262, 556), -.05), (r(516, 374, 642, 556), -.05), (bogen(1.63, 0, .78, 2.0), -.2), (r(642, 852, 754, 1230), -.18)], ((72.72, 154.76), (71.47, 144.69), 235.2), i=305)
# ---------- Pfarrhaus, Westseite (Roman Eisele) ----------
p = 105; g = f01(lade('pfarrhaus')); W_ = 10.87; k = 1.92; hh = 2.77; m = viereck(g, [(142 * k, 692 * k), (872 * k, 700 * k), (875 * k, 884 * k), (147 * k, 876 * k)], W_ * p, hh * p); a = anwenden(g, m, 0, W_ * p, -3.6 * p, 6.7 * p); h, w = a.shape[:2]   # Gurtgesims bei y=(3.6+2.77)p -> v=3.0
y0 = int(6.37 * p); v = lambda y: 3.0 + (y0 - y) / p; Y = lambda v_: int(y0 - (v_ - 3.0) * p); np.save(F + '/a_p.npy', a.astype('f4')); up(a).save(F + '/x_pf0.png')
PF = (a, p, h, w)
# ---------- Tor 1794, Hauptstrasse 46 (Sukram7) ----------
t = f01(lade('h46').crop((0, 0, 1920, 2700))); k = 1920 / 900; a = np.stack([nd.zoom(t[..., c], .36, order=1) for c in range(3)], -1); p = 1920 * .36 / 2.45; SK = .84; h, w = a.shape[:2]; vb = lambda y: (2700 - y * k) * .36 / p
torb = [(.02, vb(1190)), (840 / 900 * 2.45, vb(1200)), (878 / 900 * 2.45, vb(580)), (840 / 900 * 2.45, vb(430)), (760 / 900 * 2.45, vb(340)), (650 / 900 * 2.45, vb(265)), (540 / 900 * 2.45, vb(222)), (430 / 900 * 2.45, vb(203)), (330 / 900 * 2.45, vb(208)), (220 / 900 * 2.45, vb(245)), (100 / 900 * 2.45, vb(345)), (30 / 900 * 2.45, vb(470)), (.02, vb(560))]
stein = [(x / 900 * 2.45, vb(y)) for x, y in [(138, 125), (180, 250), (260, 215), (430, 196), (560, 215), (670, 262), (733, 130), (600, 75), (450, 52), (300, 62)]]
g0 = vb(1262); raus('tor46', a, (0, 2.45, 0, h / p), list(shapely.union(Polygon(stein).buffer(.01), Polygon(torb).buffer(.07).intersection(box(0, 0, 2.45, 9))).exterior.coords)[:-1], [(Polygon(stein), .03), (Polygon(torb), -.045)], ((105.365, 76.588), (107.735, 75.958), 242.6 - g0 * SK), i=218, q=74)
for k_ in ('p',): AUS[-1]['sk'] = SK
# ---------- Scheune Schlossstrasse (Sukram7): Bruchstein, Fachwerk ----------
g = f01(lade('georg')); c = lambda x, y: (1514.7 + (x * 1.077 - 1344) / 2, 85.3 + y * 1.077 / 2); p = 90; m = viereck(g, [c(1338, 868), c(2001, 612), c(1950, 1800), c(1600, 1705)], 4.2 * p, 6.1 * p); a = anwenden(g, m, 0, 4.2 * p, 0, 6.2 * p); up(a).save(F + '/x_sch0.png'); np.save(F + '/a_s.npy', a.astype('f4'))
exec(open(S + '/fh2.py', encoding='utf8').read())
for e in AUS:                                     # Punkte als (u, v, Tiefe) in mm, Normalen rechnet der Browser
    P = np.array(e['p']).reshape(-1, 3); a_, b_ = np.array(e['w'][:2]), np.array(e['w'][2:]); d_ = (b_ - a_) / np.hypot(*(b_ - a_)); y_ = P[:, 1].min(); r_ = P[:, [0, 2]] - a_; q_ = np.c_[r_ @ d_, P[:, 1] - y_, r_ @ np.array([-d_[1], d_[0]])]
    if 'sk' in e: q_[:, :2] *= e['sk']; y_ = 242.62
    e['y'] = round(float(y_), 3); e['p'] = np.round(q_ * 1000).astype(int).ravel().tolist(); e['u'] = np.round(np.array(e['u']) * 1e4).astype(int).tolist(); del e['n']
json.dump(AUS, open(S + '/fotohaus1.json', 'w'), separators=(',', ':'))
