import sys; S = sys.argv[1]; sys.path.insert(0, S); SITE = sys.argv[2]; F = S + '/roh/fotos'
from fassade import *
bild = lambda n: f01(Image.open(f'{F}/{n}.png')); HZ, PZ = SITE + '/tex/holz.webp', SITE + '/tex/putz.webp'
# ---------- Nordgiebel: f_n hat 110 px/m, u=x/110-.5, v=14-y/110 ----------
import importlib
exec(open(S + '/fach1.py').read().split("Image.fromarray(N.karte")[0].replace('sys.argv[1]', 'S'))
pn = 140; a = f01(Image.fromarray(N.karte(im, 0, 13.87, -.4, 15.1, pn))); h, w = a.shape[:2]; X = lambda u: u * pn; Y = lambda v: (15.1 - v) * pn
u_, v_ = np.meshgrid((np.arange(w) + .5) / pn, 15.1 - (np.arange(h) + .5) / pn)
r = lambda x0, y0, x1, y1: (x0 / 110 - .5, 14 - y1 / 110, x1 / 110 - .5, 14 - y0 / 110)   # f_n-Pixel -> Meter
WN = [r(125,908,240,1050), r(515,915,618,1055), r(775,918,870,1058), r(1150,925,1240,1062), r(1392,932,1478,1067), r(812,608,908,745), r(1210,620,1290,760), r(1040,312,1140,462)]
LN = [r(60,902,126,1048), r(262,902,327,1050), r(448,908,513,1052), r(645,910,712,1055), r(712,910,775,1056), r(903,915,960,1060), r(1085,920,1150,1060), r(1272,920,1333,1062), r(1333,925,1395,1065), r(1508,930,1568,1068), r(745,597,812,745), r(938,603,1000,750), r(1138,607,1207,757), r(1322,615,1382,765)]
# verdeckter Streifen am linken Ortgang und hinter dem Erkerdach: vom rechten, spiegelgleichen Teil uebernehmen
MI = 8.25; li = lambda v: 3.35 + (v - 6.75) * (9.35 - 3.35) / (14 - 6.75); hid = (v_ > 6.35) & (u_ < li(v_) + .22); sp = np.clip(((2 * MI - u_) * pn).astype(int), 0, w - 1); a[hid] = a[(np.clip(((15.1 - v_) * pn), 0, h - 1)).astype(int), sp][hid]
re = lambda v: 8.36 + (14.8 - v) * .735; soff = (v_ > 7.2) & (u_ > re(v_) - .02); a[soff] = np.array([.40, .19, .16])
# Fallrohr links entfernen: Spiegelung um u=.16
rohr = (u_ < .14); a[rohr] = a[:, ::1][(np.clip((15.1 - v_) * pn, 0, h - 1)).astype(int), np.clip(((.30 - u_) * pn).astype(int), 0, w - 1)][rohr]
# Rosenstock, Buesche, Boden: Erdgeschoss unten neu
g = v_ < 1.95; zeile = lambda v: int((15.1 - v) * pn)
def streck(ul, ur, vq, v0, v1, breit=6): z = a[zeile(vq) - breit:zeile(vq) + breit, int(X(ul)):int(X(ur))].mean(0); a[zeile(v1):zeile(v0), int(X(ul)):int(X(ur))] = z
rng = np.random.default_rng(3); so0 = .5; wandf = np.median(a[zeile(2.2):zeile(1.4), int(X(3)):int(X(5))].reshape(-1, 3), 0); sockf = np.median(a[zeile(.35):zeile(.1), int(X(2.2)):int(X(3))].reshape(-1, 3), 0)
q = (v_ < 1.98) & (v_ > so0) & ((u_ < 2.1) | (u_ > 5.3)); alt = a.copy(); a[q] = wandf
for u0, u1, vq in ((5.75, 7.75, 1.42), (8.2, 10.1, 1.6)): a[:, int(X(u0)):int(X(u1))] = alt[:, int(X(u0)):int(X(u1))]; streck(u0, u1, vq, so0 if u0 < 6 else 1.32, vq)
a[(v_ < so0)] = sockf; z0, z1 = zeile(1.9), zeile(1.42); xs, xe = int(X(10.8)), int(X(13.4)); m_ = alt[z0:z1, xs:xe]        # Torflügel nach unten wiederholen
for i in range(6): y0 = z1 + i * (z1 - z0); e = min(h, y0 + z1 - z0); a[y0:e, xs:xe] = m_[:max(0, e - y0)] if e > y0 else a[y0:e, xs:xe]
a[zeile(1.98):, int(X(13.3)):] = alt[zeile(1.98):, int(X(13.3)):]; a[zeile(so0):, int(X(6.05)):int(X(7.2))] = a[zeile(.6), int(X(6.05)):int(X(7.2))][None]
ber = (v_ > 3.22) & ~soff; px = lambda L: [(X(q[0]) - 3, Y(q[3]) - 3, X(q[2]) + 3, Y(q[1]) + 3) for q in L]
o, bal = fachwerk(a, pn, px(WN + LN), kachel(HZ, h, w, pn, 1.1), kachel(PZ, h, w, pn, 1.6), ber); eg = v_ <= 3.22; o[eg] = (scharf(a) * (.55 + .45 * kachel(PZ, h, w, pn, 1.3))[..., None])[eg]
Image.fromarray(np.uint8(o * 255)).save(F + '/t_n.png'); np.save(F + '/bal_n.npy', bal)
# ---------- Erker Ost: aus f_e (160 px/m) ueber das Viereck des Fachwerkgeschosses ----------
pe = 170; a = bild('f_e'); W_, H_ = 4.10 * pe, 2.87 * pe; m = viereck(a, [(88, 838), (738, 787), (757, 1332), (106, 1347)], W_, H_); a = anwenden(a, m, 0, 4.10 * pe, -4.75 * pe, 6.15 * pe)   # v = 6.1 - y/pe  (y=0 bei 6.1)
np.save(F + '/a_e.npy', a.astype('f4')); Image.fromarray(np.uint8(a * 255)).save(F + '/t_e0.png'); print('E', a.shape)
pm = 150; a = bild('f_m'); m = viereck(a, [(72, 168), (1372, 98), (1420, 738), (104, 760)], 6.8 * pm, 2.75 * pm); a = anwenden(a, m, 0, 6.8 * pm, -2.2 * pm, 5.95 * pm); np.save(F + '/a_m.npy', a.astype('f4')); Image.fromarray(np.uint8(a * 255)).save(F + '/t_m0.png'); print('M', a.shape)
