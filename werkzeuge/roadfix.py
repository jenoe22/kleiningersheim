"""Strassennetz an die exakten Hausgrundrisse anpassen."""
import json, math, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
SHIFT = (.5, .7)                    # mittlerer Versatz OSM -> Vermessung
NEED = {'tertiary': 3.9, 'residential': 3.4, 'service': 2.2, 'track': 1.9, 'footway': 1.0, 'path': .8, 'steps': 1.0}
PAV = [177.6, 91.0]
def rect(x, z, w, d, a):
    c, s = math.cos(a), math.sin(a); return [(x + i*w/2*c + j*d/2*s, z - i*w/2*s + j*d/2*c) for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]
def key(p): return (round(p[0], 2), round(p[1], 2))
def fix(R, buildings):
    """R: Liste (h,k,w,p,t) lokal; liefert gleiche Liste mit verschobenen, verdichteten Linien und Freiraum je Punkt"""
    out = []
    for h, k, w, p, t in R:
        if t.get('name') == 'Kirchplatz' and any(math.dist(q, (47, 110.9)) < 1 for q in p):
            e = p[-1]; a = p[0]     # Gasse zwischen Kelter und Kirche wird Fussweg, der Platz bleibt befahrbar
            out.append((h, k, 4.4, [e, (44.6, 84.3), (45.4, 92), (46.2, 99), (47.2, 106.2)], t))
            out.append(('footway', 'c', 2.2, [a, (73.3, 99.3), (65, 102.2), (57.2, 104.4), (51.5, 106.3), (46.7, 105.5)], {**t, 'name': ''})); continue
        if t.get('name') == 'Schönblick' and math.dist(p[0], (174.6, 86.6)) < 1: p = [p[0], (178.2, 86.4), *p[2:]]
        out.append((h, k, w, p, t))
    K, P, H = {}, [], []; ways = []
    def node(p, h, uniq=False):
        k = key(p)
        if uniq or k not in K:
            P.append(p); H.append(h); i = len(P) - 1
            if not uniq: K[k] = i
            return i
        i = K[k]
        if NEED.get(h, 1) > NEED.get(H[i], 1): H[i] = h
        return i
    for h, k, w, p, t in out:
        ids = []
        for i, q in enumerate(p):
            if i:
                a = p[i-1]; n = max(1, math.ceil(math.dist(a, q) / 3)) if max(abs(q[0]), abs(q[1])) < 1400 else 1
                for j in range(1, n): ids.append(node((a[0] + (q[0]-a[0])*j/n, a[1] + (q[1]-a[1])*j/n), h, True))
            ids.append(node(q, h))
        ways.append(ids)
    P = np.array(P) + SHIFT; D = np.zeros_like(P); need = np.array([NEED.get(h, 1.2) for h in H]); foot = np.array([h in ('footway', 'path', 'steps') for h in H])
    polys = [(Polygon(r).buffer(0), b['k']) for b in buildings for r in b['p'] if len(r) > 2] + [(Polygon(rect(*PAV, 3.4, 3.4, .48)), 'pav')]
    G = [q for q, _ in polys]; tree = STRtree(G); wall = np.array([k == 'wall' for _, k in polys])
    nb = [set() for _ in P]
    for ids in ways:
        for a, b in zip(ids[:-1], ids[1:]): nb[a].add(b); nb[b].add(a)
    pt = shapely.points(P); act = np.zeros(len(P), bool); i, _ = tree.query(pt, predicate='dwithin', distance=9); act[i] = True; act = np.flatnonzero(act)
    A = np.zeros((len(P), 2))
    for it in range(90):
        for _ in range(2):          # Verschiebung entlang der Linie glaetten
            D2 = D.copy()
            for i in range(len(P)):
                if nb[i] and (D[i].any() or any(D[j].any() for j in nb[i])): D2[i] = .55 * D[i] + .45 * np.mean([D[j] for j in nb[i]], 0)
            D = D2
        X = P + D; a = np.repeat(act, 1); q = shapely.points(X[a]); ii, jj = tree.query(q, predicate='dwithin', distance=4)
        F = np.zeros_like(P)
        sl = shapely.shortest_line(q[ii], shapely.boundary(np.array(G, object)[jj])); c = shapely.get_coordinates(sl).reshape(-1, 2, 2); ins = shapely.contains(np.array(G, object)[jj], q[ii])
        for i, j, (u, v), s in zip(a[ii], jj, c, ins):
            if wall[j] and foot[i]: continue
            d = math.dist(u, v); e = (u - v) if not s else (v - u); l = math.hypot(*e) or 1; g = need[i] - d if not s else need[i] + d
            if g > 0: F[i] += e / l * g
        D += .5 * F
        if it == 0: print('zu nah vorher', int((np.abs(F).sum(1) > .05).sum()))
        D = np.where(np.linalg.norm(D, axis=1)[:, None] > 6, D * .9, D)
    print('groesste Verschiebung', np.linalg.norm(D, axis=1).max())
    X = P + D; solid = shapely.union_all([q for q, k in polys]); free = shapely.distance(shapely.points(X), solid)
    res = []
    for (h, k, w, p, t), ids in zip(out, ways): res.append((h, k, w, [tuple(X[i]) for i in ids], t, [float(free[i]) for i in ids]))
    return res, solid
