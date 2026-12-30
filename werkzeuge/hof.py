"""Befestigte Hoefe, Belagston und Rinnenlinien aus dem Luftbild. Aufruf: hof.py S SITE"""
import sys, json, numpy as np; S, SITE = sys.argv[1:3]; ALT = S + '/backup_v9'
from PIL import Image, ImageDraw
from scipy import ndimage as nd
G = S + '/geo'; X0, Z0 = -1000, -1300; E0, N0 = 514600., 5424700.
Y = np.zeros((8000, 8000, 3), np.uint8)
for i in (0, 1):
    for j in (0, 1): Y[(1 - j) * 4000:(2 - j) * 4000, i * 4000:(i + 1) * 4000] = np.asarray(Image.open(f'{G}/in_{i}_{j}.jpg'))
y = np.asarray(Image.fromarray(Y).resize((4000, 4000), Image.BOX)).astype(np.float32); r, g, b = y[..., 0], y[..., 1], y[..., 2]; lum = y.mean(-1); ex = 2 * g - r - b; sat = y.max(-1) - y.min(-1)
M = np.asarray(Image.open(ALT + '/mask.webp').convert('RGB')).copy(); sd = lambda c: (M[..., c].astype(np.float32) - 128) / 40; K = np.round(np.asarray(Image.open(ALT + '/class.webp').convert('L')) / 30.).astype(np.uint8)
def inner(n, e, no): A = np.load(f'{G}/{n}.npy', mmap_mode='r'); return np.asarray(A[5424000 - no:5426000 - no, 513600 - e:515600 - e])[::-1].astype(np.float32)
H = np.kron(inner('dom', 513000, 5424000) - inner('dgm', 511000, 5422000), np.ones((2, 2), np.float32))
im = Image.new('L', (4000, 4000)); d = ImageDraw.Draw(im)
for q in json.load(open(G + '/fps.json')): d.polygon([((e - E0 - X0) * 2, (N0 - n - Z0) * 2) for e, n in q], fill=1)
B = np.asarray(im) > 0; dH = nd.distance_transform_edt(~B) / 2
da = (sd(0) > 0) | (sd(1) > 0) | (sd(2) > 0)
nah = nd.gaussian_filter(B.astype(np.float32), 24) > .035                                   # Siedlung
grau = (ex < 9) & (sat < 34) & (lum > 98) & (lum < 236); schatten = (lum <= 98) & (ex < 14) & (b >= r - 4)
hart = nah & ~B & (H < .9) & grau & ~da; hart = nd.binary_opening(hart, iterations=2)
beide = hart | (nah & ~B & (H < .9) & schatten & nd.binary_dilation(hart | (sd(2) > 0) | (sd(0) > 0), iterations=5)); f = nd.binary_closing(beide, iterations=3) & ~B & ~da; f = nd.binary_opening(f, iterations=2)
lab, n = nd.label(f); gr = nd.sum(f, lab, range(1, n + 1)); f = np.isin(lab, 1 + np.flatnonzero(gr > 60)); k3 = np.isin(K, (4, 5, 6)); f &= ~np.kron(k3, np.ones((4, 4), bool))
Q = Image.new('L', (4000, 4000)); d = ImageDraw.Draw(Q); d.polygon([((x - X0) * 2, (z - Z0) * 2) for x, z in [(-9.5, 68.6), (4, 67.5), (3.5, 82), (-9.5, 82)]], fill=1); d.polygon([((x - X0) * 2, (z - Z0) * 2) for x, z in [(34, 64), (47, 64), (47, 77), (34, 77)]], fill=1); f |= (np.asarray(Q) > 0) & ~B & (sd(0) <= 0)   # Vorplatz Hauptstr. 30 (Foto)
print('neue befestigte Flaeche m2', int(f.sum() / 4), 'bisher', int((sd(2) > 0).sum() / 4))
C = np.where(f & (sd(2) <= 0), 1, 0) > 0; ges = C | (sd(2) > 0); e = (nd.distance_transform_edt(ges) - nd.distance_transform_edt(~ges)) / 2; e = nd.gaussian_filter(np.clip(e, -3.2, 3.2), .8)
neu = np.where(nd.binary_dilation(C, iterations=7), np.maximum(e, sd(2)), sd(2)); M[..., 2] = np.clip(128 + neu * 40, 0, 255).astype(np.uint8)
Image.fromarray(M).save(SITE + '/mask.webp', lossless=True, method=6, quality=100)
q = (f.reshape(1000, 4, 1000, 4).mean((1, 3)) > .45) & np.isin(K, (0, 3)); K[q] = 1; Image.fromarray(K * 30).save(SITE + '/class.webp', lossless=True, method=6); print('Klassen geaendert', int(q.sum()))
# Farbton des Belags: oertlicher Mittelwert schattenfreier Flaechen, bezogen auf den Gesamtmittelwert
fest = ((sd(0) > .3) | (neu > .3) | (sd(1) > .2)) & ~B & (H < .8) & (lum > 112) & (sat < 46) & (ex < 12); w = nd.gaussian_filter(fest.astype(np.float32), 6)[::4, ::4]; T = []
mitt = y[fest].mean(0); print('mittlerer Belag', mitt.round(1), int(fest.sum() / 4))
for c in range(3): T.append((nd.gaussian_filter(np.where(fest, y[..., c], 0).astype(np.float32), 6)[::4, ::4] + mitt[c] * .02) / (w + .02) / mitt[c])
T = np.stack(T, -1); print('Spannweite', np.percentile(T[w > .1], [2, 50, 98]).round(3)); Image.fromarray(np.uint8(np.clip(T * 128, 0, 255))).save(SITE + '/ton.webp', quality=78, method=6)
# Rinne: Nulllinie des Fahrbahnabstands im alten Ortskern
s = nd.gaussian_filter(sd(0), 1.0); cx, cz, R = 40, 85, 190; Seg = {}
def ip(a, b): return a / (a - b)
i0, i1, j0, j1 = [int(v * 2) for v in (cz - R - Z0, cz + R - Z0, cx - R - X0, cx + R - X0)]; W = s[i0:i1, j0:j1] > 0; X = np.argwhere((W[:-1, :-1] ^ W[1:, 1:]) | (W[1:, :-1] ^ W[:-1, 1:]) | (W[:-1, :-1] ^ W[1:, :-1]))
for a, c in X:
    i, j = a + i0, c + j0; v = [s[i, j], s[i, j + 1], s[i + 1, j + 1], s[i + 1, j]]; P = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; E = []
    for k in range(4):
        u, w2 = v[k], v[(k + 1) % 4]
        if (u > 0) != (w2 > 0): p, r2 = P[k], P[(k + 1) % 4]; t = ip(u, w2); E.append((tuple(sorted((p, r2))), (p[1] + (r2[1] - p[1]) * t, p[0] + (r2[0] - p[0]) * t), u > 0))
    for k in range(0, len(E) - 1, 2):
        A, D = E[k], E[k + 1]
        if not A[2]: A, D = D, A                                                              # Fahrbahn liegt immer auf derselben Seite
        Seg[A[0]] = (D[0], A[1], D[1])
L = []; start = set(Seg) - {v[0] for v in Seg.values()}
while Seg:
    k = next((q for q in start if q in Seg), None) or next(iter(Seg)); p = []
    while k in Seg: n2, a, b2 = Seg.pop(k); p.append(a); k = n2; l = b2
    p.append(l); L.append(np.array(p))
aus = []; tot = 0
for p in L:
    p = (p + .5) / 2 + [X0, Z0]; zu = np.hypot(*(p[0] - p[-1])) < 1
    if len(p) < 16: continue
    p = nd.gaussian_filter1d(p, 3, axis=0, mode='wrap' if zu else 'nearest'); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; m = max(2, int(d_[-1] / .8)); t = np.linspace(0, d_[-1], m); p = np.c_[np.interp(t, d_, p[:, 0]), np.interp(t, d_, p[:, 1])]; ok = np.hypot(p[:, 0] - cx, p[:, 1] - cz) < R - 2
    if ok.sum() > 4: q = np.round(p * 100).astype(int); aus.append([int(q[0, 0]), int(q[0, 1]), *np.diff(q, axis=0).ravel().tolist()]); tot += d_[-1]
json.dump(aus, open(S + '/daten/rinne.json', 'w'), separators=(',', ':')); print('Rinnen', len(aus), 'Laenge m', int(tot))
x0, z0, x1, z1 = -60, 20, 180, 180; c = Image.fromarray(Y).crop(((x0 + 1000) * 4, (z0 + 1300) * 4, (x1 + 1000) * 4, (z1 + 1300) * 4)).resize((1440, 960), 3); a = np.asarray(c).astype(float); mm = M[(z0 + 1300) * 2:(z1 + 1300) * 2, (x0 + 1000) * 2:(x1 + 1000) * 2]; mm = np.kron(mm, np.ones((3, 3, 1)))
A = mm[..., 0] > 128; C = (mm[..., 2] > 128) & ~A; a[A] = a[A] * .6 + np.array([60, 90, 255]) * .4; a[C] = a[C] * .6 + np.array([255, 200, 0]) * .4; o = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(o)
for q in aus: P = np.cumsum(np.array(q).reshape(-1, 2), 0) / 100; d.line([((x - x0) * 6, (z - z0) * 6) for x, z in P], fill=(255, 0, 0), width=2)
o.save(S + '/luftneu.jpg', quality=88)
