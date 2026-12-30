"""Nahtlose Bodentexturen aus den Ortsfotos. Aufruf: bodentex.py S SITE teil(asphalt|pflaster|bogen|rinne)"""
import sys, pickle, os; S, SITE, TEIL = sys.argv[1:4]; sys.path.insert(0, S); F = S + '/roh/fotos'
import numpy as np
from fassade import G
from entz import Ebene
from PIL import Image, ImageOps
from scipy.ndimage import map_coordinates, zoom
from scipy.signal import fftconvolve
rng = np.random.default_rng(5)
def lade(f): return np.asarray(ImageOps.exif_transpose(Image.open(F + '/' + f)).convert('RGB'), np.float32) / 255
def abt(a, x, y): return np.stack([map_coordinates(a[..., c], [y, x], order=1, cval=0) for c in range(3)], -1)
def weichzeichnen(a, s): return np.stack([G(a[..., c], s) for c in range(3)], -1)
def glatt(a, s, k=1.):                            # grosse Helligkeitsflecken herausnehmen
    b = weichzeichnen(a, s); return a * (a.mean((0, 1)) / np.maximum(b, .02)) ** k
def naht(e):                                      # kostenguenstigster Schnitt von oben nach unten, True = rechts der Naht
    c = e.copy()
    for i in range(1, len(c)): q = np.pad(c[i - 1], 1, constant_values=1e9); c[i] += np.minimum(np.minimum(q[:-2], q[1:-1]), q[2:])
    j = int(np.argmin(c[-1])); m = np.zeros(e.shape, np.float32)
    for i in range(len(c) - 1, -1, -1):
        m[i, j:] = 1
        if i: lo = max(0, j - 1); j = lo + int(np.argmin(c[i - 1, lo:j + 2]))
    return m
def quilt(q, N, P, O, top=3):                     # Kachel N x N aus Quelle q, Stuecke P, Ueberlappung O, rundum nahtlos
    out = np.zeros((N, N, 3), np.float32); da = np.zeros((N, N), bool); k = 4; ql = q[:q.shape[0] // k * k, :q.shape[1] // k * k].reshape(q.shape[0] // k, k, q.shape[1] // k, k, 3).mean((1, 3)); st = P - O; n = N // st; ql2 = ql ** 2
    for a in range(n):
        for b in range(n):
            ys = (np.arange(P) + a * st) % N; xs = (np.arange(P) + b * st) % N; t = out[np.ix_(ys, xs)]; d = da[np.ix_(ys, xs)]
            tl = t[::k, ::k] * 1.; ml = d[::k, ::k].astype(np.float32); E = 0
            if ml.any():
                for c in range(3): E = E + fftconvolve(ql2[..., c], ml[::-1, ::-1], 'valid') - 2 * fftconvolve(ql[..., c], (ml * tl[..., c])[::-1, ::-1], 'valid')
                E = E[:(q.shape[0] - P) // k, :(q.shape[1] - P) // k]; i = np.argsort(E.ravel())[:top]; i = np.unravel_index(rng.choice(i), E.shape); y, x = i[0] * k, i[1] * k
            else: y, x = rng.integers(0, q.shape[0] - P), rng.integers(0, q.shape[1] - P)
            s = q[y:y + P, x:x + P]; e = ((s - t) ** 2).sum(-1); m = np.ones((P, P), np.float32)
            if d[P // 2, :O // 2].all(): m[:, :O] *= naht(e[:, :O])
            if d[P // 2, -O // 2:].all(): m[:, -O:] *= naht(e[:, -O:][:, ::-1])[:, ::-1]
            if d[:O // 2, P // 2].all(): m[:O] *= naht(e[:O].T).T
            if d[-O // 2:, P // 2].all(): m[-O:] *= naht(e[-O:][::-1].T).T[::-1]
            m = np.where(d, np.clip(G(m, 1.2), 0, 1), 1)[..., None]; out[np.ix_(ys, xs)] = t * (1 - m) + s * m; da[np.ix_(ys, xs)] = True
    return out
def raus(n, a, h, q=80, hq=70):
    Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).save(f'{S}/neu_{n}.png'); Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).save(f'{SITE}/tex/{n}.webp', quality=q, method=6)
    h = (h - np.percentile(h, .5)) / (np.percentile(h, 99.5) - np.percentile(h, .5)); Image.fromarray(np.uint8(np.clip(h, 0, 1) * 255)).save(f'{SITE}/tex/{n}h.webp', quality=hq, method=6); print(n, a.shape, [os.path.getsize(f'{SITE}/tex/{n}{e}.webp') // 1024 for e in ('', 'h')], 'KB', a.mean((0, 1)).round(3))
def fugen(a, s1, s2): l = a.mean(-1); d = l - G(l, s2); d = np.clip(d / (np.abs(d).mean() * 2.2), -1.6, .5); return G(d, s1) + .12 * np.clip((l - G(l, 3)) * 8, -1, 1)
def h30(ppm, u0, u1, d0, d1, punkte=None):
    Z = pickle.load(open(F + '/e/ebenen.pkl', 'rb')); e = Ebene.__new__(Ebene); e.__dict__.update(Z['h30v']); a = np.asarray(Image.open(F + '/e/h30.png').convert('RGB'), np.float32) / 255
    U, D = np.meshgrid(np.arange(u0, u1, 1 / ppm), np.arange(d0, d1, 1 / ppm)) if punkte is None else punkte
    X = (U - e.a[1]) / e.a[0]; Y = (-.12 - e.a[2]) / e.a[0]; P = X[..., None] * e.U + Y * e.V - e.N + (D / e.a[0])[..., None] * e.N; q = np.stack([P[..., 0], -P[..., 1]], -1) / -P[..., 2:] * e.f; z = q.copy()
    for _ in range(6): z = q / (1 + e.k * (z ** 2).sum(-1, keepdims=True))
    z = z * e.n + e.c; return abt(a, z[..., 0], z[..., 1])
MS = 1.265                                        # ein Bildmeter der h30-Entzerrung in echten Metern: Steine 20 x 10 cm
if TEIL == 'asphalt':
    b = lade('e/191971487.jpg'); k = 2300 / 1500; q = [(700 + x * k, 1750 + y * k) for x, y in ((1150, 172), (1378, 224), (1352, 307), (1100, 250))]; A = []
    for (x, y), (X, Y) in zip([(0, 0), (.8, 0), (.8, .8), (0, .8)], q): A += [[x, y, 1, 0, 0, 0, -X * x, -X * y, -X], [0, 0, 0, x, y, 1, -Y * x, -Y * y, -Y]]
    H = np.linalg.svd(np.array(A))[2][-1].reshape(3, 3)
    def plan(x0, x1, y0, y1, ppm): X, Y = np.meshgrid(np.arange(x0, x1, 1 / ppm), np.arange(y0, y1, 1 / ppm)); P = np.stack([X, Y, np.ones_like(X)], -1) @ H.T; return abt(b, P[..., 0] / P[..., 2], P[..., 1] / P[..., 2])
    f = lambda px, py: (px / 150 - 4.2, py / 150 - 1.2); (x0, y0), (x1, y1) = f(510, 445), f(828, 612); s1 = plan(x0, x1, y0, y1, 256); (x0, y0), (x1, y1) = f(395, 312), f(828, 412); s2 = plan(x0, x1, y0, y1, 256); print(s1.shape, s2.shape, s1.min())
    w = min(s1.shape[1], s2.shape[1]); g = [glatt(s, 26, .85) for s in (s1, s2)]; g = [x * (np.array([.55, .53, .5]) / x.mean((0, 1))) for x in g]; hh = min(x.shape[0] for x in g); q = np.concatenate([x[:hh] for x in g], 1).astype(np.float32); q = np.concatenate([q, q[:, ::-1]], 0) if hh < 170 else q
    t = quilt(q, 1024, 144, 16, 12); t = glatt(np.tile(t, (3, 3, 1)), 40, .7)[1024:2048, 1024:2048]; l = t.mean(-1); raus('b0', t, G(l, 1.3), 66, 34)
    d = plan(-.03, .83, -.03, .83, 300); Image.fromarray(np.uint8(np.clip(d, 0, 1) * 255)).resize((224, 224), 1).save(SITE + '/tex/deckel.webp', quality=82, method=6)
if TEIL == 'pflaster':
    ppm = 512 * MS; t0, t1 = .35, 3.1; # Fugen laufen leicht schraeg: Koordinaten entlang der Rinne
    L, Q = np.meshgrid(np.arange(0, 3.05, 1 / ppm), np.arange(0, 1.62, 1 / ppm)); dx, dy = -50 / 650, 1.; n = np.hypot(dx, dy); dx, dy = dx / n, dy / n   # L laengs, Q quer nach links
    U = -2.5 + 965 / 150 + L * dx - Q * dy - .05; D = .1 + L * dy + Q * dx * -1 * -1 - .0; q = h30(0, 0, 0, 0, 0, (U, D)); Image.fromarray(np.uint8(np.clip(q, 0, 1) * 255)).save(S + '/q_pflaster.png'); print(q.shape)
    q = q[:, :int(2.85 * ppm)]; v = (q.min(-1) > .02).all(0); q = q[:, v]; g = glatt(q, 90, .9).astype(np.float32); g *= (np.array([.52, .5, .455]) / g.mean((0, 1))); g = weichzeichnen(g, .7); l = g.mean(-1); m = G((G(l, 4) > .60).astype(np.float32), 5) > .03; g = np.where(np.clip(G(m.astype(np.float32), 5), 0, 1)[..., None] > .4, np.roll(g, 260, 1), g); t = quilt(g, 1024, 320, 64, 1); raus('b2', t, fugen(t, 1.5, 22), 78)
if TEIL == 'bogen':
    a = lade('d/trog.jpg'); kk = 1920 / 1500; yh = -812; HZ = 2630; ppm = 1.2 * 1600 / 1800 * 1062
    X = np.arange(-650 / 1062, 330 / 1062, 1 / ppm); Y = np.arange(HZ / (342 - yh), HZ / (92 - yh), 1 / ppm)[::-1]; X, Y = np.meshgrid(X, Y); yy = HZ / Y + yh; xx = 750 + X * (yy - yh); q = abt(a, xx * kk, 640 + yy * kk); Image.fromarray(np.uint8(np.clip(q, 0, 1) * 255)).save(S + '/q_bogen.png'); print(q.shape)
    n = q.shape[0]; q = q[int(n * .28):]; g = glatt(q, 70, .9); g *= np.array([.47, .46, .435]) / g.mean((0, 1)); g = g.astype(np.float32); t = quilt(g, 1024, 320, 64, 1); raus('b1', t, fugen(t, 1.6, 26), 78)
if TEIL == 'rinne':
    # Streifen entlang der Rinne neben Hauptstrasse 30: v quer 0 (Platz) .. 1 (Fahrbahn)
    B, H_ = 1400, 176; t, v = np.meshgrid((np.arange(B) + .5) / B, (np.arange(H_) + .5) / H_); py = 8 + t * 575; li = 973 - (py) * 47 / 620; re = 1062 - py * 43 / 590; px = li + (re - li) * v
    q = h30(0, 0, 0, 0, 0, (-2.5 + px / 150, .1 + py / 150)); laenge = 575 / 150 * MS; g = glatt(q, 60, .8); g *= np.array([.53, .53, .52]) / g.mean((0, 1)); O = 200; e = ((g[:, :O] - g[:, -O:]) ** 2).sum(-1); m = G(naht(e), 1.2)[..., None]; k = g[:, O:].copy(); k[:, -O:] = g[:, -O:] * (1 - m) + g[:, :O] * m
    laenge *= (B - O) / B; k = np.stack([zoom(k[..., c], (160 / H_, 1024 / k.shape[1]), order=1) for c in range(3)], -1); raus('rinne', k, fugen(k, 1.2, 16), 82); print('Laenge m', round(laenge, 3), 'Breite', round(88 / 150 * MS, 3))
