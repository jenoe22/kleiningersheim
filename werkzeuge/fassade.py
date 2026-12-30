"""Fassadentexturen: Kontrast/Kanten verbessern, Fachwerk neu schaerfen, Normalenkarte, Netz mit echter Tiefe."""
import numpy as np, json, shapely
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import Polygon, box
G = nd.gaussian_filter
f01 = lambda im: np.asarray(im, float)[..., :3] / 255
def gross(a, k): return np.clip(np.stack([nd.zoom(a[..., c], k, order=3) for c in range(3)], -1), 0, 1) if abs(k - 1) > .01 else a
def scharf(a, s=1.2, k=.7): return np.clip(a + (a - np.stack([G(a[..., c], s) for c in range(3)], -1)) * k, 0, 1)
def kachel(pfad, h, w, ppm, m):                 # Detailstruktur (Mittelwert 1) in m Metern Kachelung
    t = np.asarray(Image.open(pfad).convert('L').resize((int(m * ppm),) * 2, Image.LANCZOS), float); t = t / G(t, ppm * .12, mode='wrap'); r = np.tile(t, (h // t.shape[0] + 1, w // t.shape[1] + 1))[:h, :w]; return np.clip(r, .5, 1.6)
def fachwerk(a, ppm, foto, holz, putz, bereich, rot=.10):
    """a: Bild 0..1 schon in Zielaufloesung; foto: Rechtecke (px), die Foto bleiben; bereich: Maske der Fachwerkflaeche"""
    h, w = a.shape[:2]; r = a[..., 0] - (a[..., 1] + a[..., 2]) / 2; l = a.mean(-1); s = np.clip(r / rot, 0, 2) - np.clip((l - .62) / .1, 0, 1.5)
    s = G(s, ppm * .012); b = s > .55; b = G(b.astype(float), ppm * .013) > .5; lab, n = nd.label(~b); gr = np.bincount(lab.ravel()); b |= (gr < (ppm * .07) ** 2)[lab]; lab, n = nd.label(b); gr = np.bincount(lab.ravel()); b &= ~(gr < (ppm * .12) ** 2)[lab]
    F = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in foto: F[int(y0):int(y1), int(x0):int(x1)] = 1
    ok = bereich & ~F; bal = b & ok; geb = ~b & ok; d = nd.distance_transform_edt(~b) / ppm
    def tief(m, sg):                            # weiche Grundfarbe nur aus der eigenen Klasse
        g = G(m.astype(float), sg) + 1e-4; return np.stack([G(a[..., c] * m, sg) / g for c in range(3)], -1)
    k = nd.binary_erosion(bal, iterations=max(1, int(ppm * .015))); B = tief(k, ppm * .35); q = nd.binary_erosion(geb, iterations=max(1, int(ppm * .03))); P = tief(q, ppm * .35); mb = B[k].mean(0) if k.any() else np.array([.42, .2, .17]); mp = P[q].mean(0) if q.any() else np.array([.9, .88, .84])
    B = B * .5 + mb * .5; P = P * .35 + np.array([.90, .885, .85]) * .65; o = a.copy()
    fein = l / (G(l, ppm * .05) + .02); o[bal] = (B * np.clip(fein, .75, 1.3)[..., None] * holz[..., None])[bal]
    pp = P * (.6 + .4 * putz)[..., None]; ln = np.clip(1 - np.abs(d - .008) / .012, 0, 1) * .8 + np.clip(1 - np.abs(d - .042) / .005, 0, 1) * .6; pp = pp * (1 - ln[..., None]) + np.array([.2, .23, .27]) * ln[..., None]; o[geb] = pp[geb]
    w_ = G(ok.astype(float), 1); return np.clip(np.where(ok[..., None], o, a), 0, 1), bal
def normal(h, ppm, st=1.):                      # Hoehe in m -> Normalenkarte
    gx = nd.sobel(h, 1) / 8 * ppm * st; gy = nd.sobel(h, 0) / 8 * ppm * st; n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return Image.fromarray(np.uint8(n * 127 + 128))
def rauh(a, ppm, st=.003): l = a.mean(-1); return np.clip((l - G(l, ppm * .03)) * 6, -1, 1) * st
def netz(poly, stufen, rahmen, w):
    """poly: Umriss in (u,v); stufen: [(Polygon, Tiefe)], spaetere liegen ueber frueheren; rahmen=(u0,u1,v0,v1) der Textur; w: Wand (x0,z0)->(x1,z1), Hoehe y0 bei v=0"""
    (x0, z0), (x1, z1), y0 = w; L = np.hypot(x1 - x0, z1 - z0); dx, dz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = -dz, dx
    u0, u1, v0, v1 = rahmen; P, U, N = [], [], []
    def pt(u, v, d, n): P.append((x0 + dx * u + nx * d, y0 + v, z0 + dz * u + nz * d)); U.append(((u - u0) / (u1 - u0), (v - v0) / (v1 - v0))); N.append(n)
    R = []; rest = poly.buffer(0)
    for q, d in reversed(stufen): q = q.intersection(rest); R.append((q, d)); rest = rest.difference(q)
    R.append((rest, 0.))
    for g, d in R:
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type != 'Polygon' or p.area < 1e-4: continue
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                c = np.array(t.exterior.coords)[:3]
                if (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1]) * (c[2, 0] - c[0, 0]) < 0: c = c[::-1]
                for u, v in c: pt(u, v, d, (nx, 0, nz))
    for q, d in stufen:                          # Laibungen
        for p in getattr(q.intersection(poly), 'geoms', [q.intersection(poly)]):
            if p.geom_type != 'Polygon' or abs(d) < 1e-3: continue
            C = np.array(shapely.geometry.polygon.orient(p).exterior.coords)
            for a, b in zip(C[:-1], C[1:]):
                e = b - a; l = np.hypot(*e)
                if l < 1e-3: continue
                o = np.array([e[1], -e[0]]) / l; s = 1 if d > 0 else -1; n = (dx * o[0] * s, o[1] * s, dz * o[0] * s); i = -o * min(.03, abs(d) * .5) if d > 0 else o * .02
                V = [(a, 0), (b, 0), (b, d), (a, 0), (b, d), (a, d)]; V = V if d > 0 else V[::-1]
                for c, k in V: k_ = len(U); pt(c[0], c[1], k, n); U[k_] = ((c[0] + i[0] * (1 if k else 2) - u0) / (u1 - u0), (c[1] + i[1] * (1 if k else 2) - v0) / (v1 - v0))
    return dict(p=[round(float(v), 3) for q in P for v in q], u=[round(float(v), 5) for q in U for v in q], n=[round(float(v), 3) for q in N for v in q])
bogen = lambda cu, v0, r, vs, n=20: Polygon([(cu - r, v0)] + [(cu + r * -np.cos(t), vs + r * np.sin(t)) for t in np.linspace(0, np.pi, n)] + [(cu + r, v0)])
def viereck(a, Q, w, h):                         # Vierecks-Entzerrung: Q = Bildpunkte zu (0,0),(w,0),(w,h),(0,h) in px
    A = []; b = []
    for (x, y), (X, Y) in zip([(0, 0), (w, 0), (w, h), (0, h)], Q): A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; b += [X, Y]
    m = np.linalg.solve(np.array(A, float), np.array(b, float)); return m
def anwenden(a, m, x0, x1, y0, y1, k=1.):
    X, Y = np.meshgrid(np.arange(x0, x1, 1 / k), np.arange(y0, y1, 1 / k)); d = m[6] * X + m[7] * Y + 1; sx, sy = (m[0] * X + m[1] * Y + m[2]) / d, (m[3] * X + m[4] * Y + m[5]) / d
    return np.clip(np.stack([nd.map_coordinates(a[..., c], [sy, sx], order=3, mode='nearest') for c in range(3)], -1), 0, 1)
