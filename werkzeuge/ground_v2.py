"""Teile: relief | texture | trees | vines | vectors  (unabhaengig, parallel startbar)"""
import sys, json, math, base64, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from pyproj import Transformer
G, OUT, PART = sys.argv[1:4]
E0, N0 = 514600.0, 5424700.0
X0, Z0 = -1000.0, -1300.0                     # Nordwestecke Innenbereich, lokal
T = Transformer.from_crs(4326, 25832, always_xy=True)
O = json.load(open(G + '/osm.json', encoding='utf8'))['elements']
def loc(geo):
    if not geo: return []
    e, n = T.transform([p['lon'] for p in geo], [p['lat'] for p in geo]); return [(a - E0, N0 - b) for a, b in zip(e, n)]
def areas(*kv):
    out = []
    for o in O:
        t = o.get('tags', {})
        if not any(t.get(k) in v for k, v in kv): continue
        if o['type'] == 'way': out.append(([loc(o['geometry'])], []))
        elif o['type'] == 'relation':
            def rings(role):
                segs = [loc(m['geometry']) for m in o['members'] if m.get('geometry') and m.get('role') == role]; R = []
                while segs:
                    c = segs.pop(0); go = True
                    while go and math.dist(c[0], c[-1]) > .3:
                        go = False
                        for i, s in enumerate(segs):
                            if math.dist(s[0], c[-1]) < .3: c = c + s[1:]; segs.pop(i); go = True; break
                            if math.dist(s[-1], c[-1]) < .3: c = c + s[::-1][1:]; segs.pop(i); go = True; break
                    R.append(c)
                return R
            out.append((rings('outer'), rings('inner')))
    return out
def fill(size, res, A):                        # Bool-Raster, Zeile 0 = Norden
    im = Image.new('L', (size, size)); d = ImageDraw.Draw(im); f = lambda r: [((x - X0) / res, (z - Z0) / res) for x, z in r]
    for o, i in A:
        for r in o:
            if len(r) > 2: d.polygon(f(r), fill=1)
        for r in i:
            if len(r) > 2: d.polygon(f(r), fill=0)
    return np.array(im) > 0
W = {'tertiary': 6.4, 'secondary': 7, 'residential': 5.2, 'living_street': 5, 'unclassified': 5, 'service': 3.4, 'track': 3, 'footway': 1.7, 'path': 1.1, 'steps': 1.8, 'cycleway': 2.4, 'pedestrian': 4}
def roads():
    for o in O:
        t = o.get('tags', {}); h = t.get('highway')
        if o['type'] != 'way' or h not in W or t.get('area') == 'yes': continue
        try: w = float(t.get('width', W[h]).replace(',', '.').split()[0]) if 'width' in t else W[h]
        except Exception: w = W[h]
        s = t.get('surface', ''); paved = s in ('asphalt', 'concrete', 'paved', 'concrete:plates', 'concrete:lanes')
        cob = s in ('paving_stones', 'sett', 'cobblestone', 'unhewn_cobblestone')
        if h == 'track' and not s: paved = t.get('tracktype') == 'grade1'
        k = 'c' if cob or h in ('steps',) else 'a' if paved or (h in ('tertiary', 'secondary', 'residential', 'living_street', 'unclassified', 'service') and s not in ('gravel', 'fine_gravel', 'compacted', 'ground', 'dirt', 'grass', 'unpaved')) else 'g'
        if h == 'footway' and not s: k = 'c'
        if s == 'grass' or t.get('tracktype') == 'grade5': k = 'x'
        yield h, k, w, loc(o['geometry']), t
def draw(size, res, L):
    S = Image.new('L', (size, size)); d = ImageDraw.Draw(S)
    for w, p in L:
        q = [((x - X0) / res, (z - Z0) / res) for x, z in p]; ww = w / res
        d.line(q, fill=1, width=max(1, round(ww)))
        for x, y in q: d.ellipse([x - ww/2, y - ww/2, x + ww/2, y + ww/2], fill=1)
    return np.array(S) > 0
def png16(h, f, lo=150):
    v = np.clip((h - lo) * 256, 0, 65535).astype(np.uint16); Image.fromarray(np.dstack([v >> 8, v & 255, v * 0]).astype(np.uint8)).save(f, optimize=True)
def fpmask(size, res):
    im = Image.new('L', (size, size)); d = ImageDraw.Draw(im)
    for r in json.load(open(G + '/fps.json')): d.polygon([((e - E0 - X0) / res, (N0 - n - Z0) / res) for e, n in r], fill=1)
    return np.array(im) > 0
WATER = areas(('natural', ('water',)), ('waterway', ('riverbank',)))
VINE = areas(('landuse', ('vineyard',)))
def inner(name, e, n):                          # 2000x2000 @1m, Zeile 0 = Norden
    A = np.load(G + '/' + name + '.npy', mmap_mode='r'); return np.array(A[5424000-n:5426000-n, 513600-e:515600-e])[::-1]
def aerial():
    Y = np.zeros((8000, 8000, 3), np.uint8)
    for i in (0, 1):
        for j in (0, 1): Y[(1-j)*4000:(2-j)*4000, i*4000:(i+1)*4000] = np.array(Image.open(f'{G}/in_{i}_{j}.jpg'))
    return Y

if PART == 'relief':
    D = np.load(G + '/dgm.npy', mmap_mode='r'); H = inner('dgm', 511000, 5422000)
    w = fill(2000, 1, WATER)
    lab, n = nd.label(w); keep = np.isin(lab, 1 + np.flatnonzero(nd.sum(w, lab, range(1, n + 1)) > 400)) if n else w
    lev = nd.median_filter(np.where(keep, H, np.nan)[::10, ::10], 1)
    idx = nd.distance_transform_edt(~keep, return_distances=False, return_indices=True); L = nd.gaussian_filter(H[tuple(idx)], 8)
    print('Wasserstand', np.nanpercentile(lev, [0, 5, 25, 50, 75, 95, 100]))
    dist = nd.distance_transform_edt(keep); H2 = np.where(keep, np.minimum(H, L - .15 - np.minimum(dist * .35, 3)), H)
    # Hoehenpunkte auf 2-m-Gitter, Punkte liegen auf Gitterlinien
    P = np.pad(H2, 1, mode='edge'); C = (P[:-1, :-1] + P[1:, :-1] + P[:-1, 1:] + P[1:, 1:]) / 4
    png16(C[::2, ::2], OUT + '/h_in.png'); PL = np.pad(L, 1, mode='edge')[:-1, :-1]; png16(PL[::10, ::10], OUT + '/h_water.png')
    F = np.array(D[0:5500, 500:6000])[::-1]; F = nd.uniform_filter(F, 12); F = np.pad(F, ((0, 1), (0, 1)), mode='edge')[::20, ::20]
    # Rand an Innenbereich anpassen: E 513600 => Spalte 105, N 5426000 => Zeile (5427500-5426000)/20=75
    F[75:176, 105:206] = C[::20, ::20]; png16(F, OUT + '/h_out.png'); print(C.shape, F.shape, C.min(), C.max())
    # Kirchturm / Schloss im Oberflaechenmodell
    S = inner('dom', 513000, 5424000) - inner('dgm', 511000, 5422000)
    for nm, (x, z) in dict(kirche=(68, 109), schloss=(140, 170)).items():
        q = S[int(z-Z0)-22:int(z-Z0)+22, int(x-X0)-22:int(x-X0)+22]; i = np.argsort(-q.ravel())[:12]; print(nm, [(int(x)-22+int(a % 44), int(z)-22+int(a // 44), round(float(q.ravel()[a]), 1)) for a in i])

if PART == 'texture':
    n, r = 4000, .5; R = list(roads())
    a = draw(n, r, [(w, p) for h, k, w, p, t in R if k == 'a']); g = draw(n, r, [(w, p) for h, k, w, p, t in R if k == 'g'])
    c = draw(n, r, [(w, p) for h, k, w, p, t in R if k == 'c']) | fill(n, r, [([loc(o['geometry'])], []) for o in O if o['type'] == 'way' and o.get('tags', {}).get('highway') in ('pedestrian', 'footway') and o['tags'].get('area') == 'yes'])
    pk = fill(n, r, areas(('amenity', ('parking',)))); a |= pk
    res = fill(n, r, areas(('landuse', ('residential',)))); B = fpmask(n, r)
    side = draw(n, r, [(w + 3, p) for h, k, w, p, t in R if h in ('tertiary', 'residential') and k == 'a']) & res
    c = (c | side) & ~a
    def seg(L):                # exakter Abstand zu den Strassenkanten (positiv = innen)
        S = np.full((n, n), -9., np.float32)
        for w, p in L:
            for (x1, z1), (x2, z2) in zip(p[:-1], p[1:]):
                m = w / 2 + 3.5; i0, i1 = int((min(x1, x2) - m - X0) / r), int((max(x1, x2) + m - X0) / r) + 2; j0, j1 = int((min(z1, z2) - m - Z0) / r), int((max(z1, z2) + m - Z0) / r) + 2
                i0, j0 = max(0, i0), max(0, j0); i1, j1 = min(n, i1), min(n, j1)
                if i1 <= i0 or j1 <= j0: continue
                x = X0 + (np.arange(i0, i1) + .5) * r; z = (Z0 + (np.arange(j0, j1) + .5) * r)[:, None]; dx, dz = x2 - x1, z2 - z1
                t = np.clip(((x - x1) * dx + (z - z1) * dz) / (dx * dx + dz * dz + 1e-9), 0, 1); d = w / 2 - np.hypot(x - x1 - dx * t, z - z1 - dz * t); S[j0:j1, i0:i1] = np.maximum(S[j0:j1, i0:i1], d)
        return S
    edt = lambda m: nd.gaussian_filter((nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) * r, 1.3).astype(np.float32)
    sA = np.maximum(seg([(w, p) for h, k, w, p, t in R if k == 'a']), edt(pk)); sG = seg([(w, p) for h, k, w, p, t in R if k == 'g'])
    sC = seg([(w, p) for h, k, w, p, t in R if k == 'c']); sS = np.where(nd.gaussian_filter(res.astype(np.float32), 3) > .5, seg([(w + 3, p) for h, k, w, p, t in R if h in ('tertiary', 'residential') and k == 'a']), -9)
    enc = lambda q: np.clip(128 + q * 40, 0, 255).astype(np.uint8)
    sd = lambda m: np.clip(128 + (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) * r * 40, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([enc(sA), enc(sG), enc(np.maximum(sC, sS))])).save(OUT + '/mask.png', optimize=True)
    Y = aerial()
    # Klassen 2 m: 0 Wiese 1 befestigt 2 Schotter 3 Acker 4 Wein 5 Wald 6 Wasser 7 Gebaeude
    y2 = np.array(Image.fromarray(Y).resize((1000, 1000), Image.BOX)).astype(float); exg = 2*y2[..., 1] - y2[..., 0] - y2[..., 2]
    z = lambda m: m[::2, ::2]; m2 = lambda A: fill(1000, 2, A)
    K = np.where(exg > 12, 0, 3).astype(np.uint8); K[(exg <= 12) & z(z(np.kron(res[::4, ::4], np.ones((4, 4), bool)))) [:1000, :1000]] = 0
    S = inner('dom', 513000, 5424000) - inner('dgm', 511000, 5422000); K[nd.uniform_filter(S, 9)[::2, ::2] > 6] = 5
    K[m2(VINE)] = 4; K[m2(WATER)] = 6
    q = lambda m: m.reshape(1000, 4, 1000, 4).mean((1, 3)) > .4
    K[q(g)] = 2; K[q(a | c)] = 1; K[q(B)] = 7; Image.fromarray(K * 30).save(OUT + '/class.png', optimize=True)
    # Farbtextur: Grau-Schleier raus, Autos/Schatten auf Strassen uebermalt der Shader
    def grade(v):
        f = v.astype(np.float32) / 255; f = np.clip((f - .06) * 1.12, 0, 1); m = f.mean(-1, keepdims=True); f = np.clip(m + (f - m) * 1.45, 0, 1); return (f * 255).astype(np.uint8)
    Image.fromarray(grade(np.array(Image.fromarray(Y).resize((4096, 4096), Image.LANCZOS)))).save(OUT + '/g_all.jpg', quality=80)
    ox, oy = int((-450 - X0) * 4), int((-500 - Z0) * 4)     # Ortskern lokal x -450..574, z -500..524
    Image.fromarray(grade(Y[oy:oy+4096, ox:ox+4096])).save(OUT + '/g_core.jpg', quality=80)
    im = Image.open(G + '/outer.jpg').resize((2048, 2048), Image.LANCZOS); Image.fromarray(grade(np.array(im))).save(OUT + '/g_out.jpg', quality=78)

if PART == 'trees':
    H = inner('dgm', 511000, 5422000); S = inner('dom', 513000, 5424000) - H
    B = nd.binary_dilation(fpmask(2000, 1), iterations=2); V = fill(2000, 1, VINE); w = fill(2000, 1, WATER)
    R = draw(2000, 1, [(w_ , p) for h, k, w_, p, t in roads() if h in ('tertiary', 'residential')])
    y = np.array(Image.fromarray(aerial()).resize((2000, 2000), Image.BOX)).astype(float); exg = nd.uniform_filter(2*y[..., 1] - y[..., 0] - y[..., 2], (3, 3))
    N = np.where(B | w | (S > 38), 0, S); N = np.where(exg < 2, 0, N); op = nd.grey_opening(N, 2); N = np.minimum(N, op + 2.5)
    sm = nd.gaussian_filter(N, 1.0); out = []; taken = np.zeros_like(B)
    for lo, hi, rad in ((13, 60, 3), (7, 13, 2), (2.8, 7, 2)):
        mx = nd.maximum_filter(sm, 2*rad+1); pk = (sm == mx) & (sm >= lo) & (sm < hi) & ~taken
        for r, c in np.argwhere(pk): out.append((r, c, float(max(N[max(0,r-1):r+2, max(0,c-1):c+2].max(), sm[r, c]))))
    out = np.array(out); ok = ~(V[out[:, 0].astype(int), out[:, 1].astype(int)] & (out[:, 2] < 3.5)) & ~R[out[:, 0].astype(int), out[:, 1].astype(int)]; out = out[ok]
    from scipy.spatial import cKDTree
    d = cKDTree(out[:, :2]).query(out[:, :2], 2)[0][:, 1]; rng = np.random.default_rng(3); cl = []
    for (r, c, h), dd in zip(out, d):
        q = y[int(r), int(c)]; rad = min(max(dd * .62, h * .2), h * .42, 6.5) if h > 7 else min(max(dd * .6, h * .3), h * .5)
        con = int(h > 9 and q.mean() < 72 and rng.random() < .35)
        cl.append([round(c + .5 + X0, 1), round(r + .5 + Z0, 1), round(h, 1), round(rad, 1), con, *[int(v) for v in q]])
    print('Baeume', len(cl), 'davon >13m', sum(k[2] > 13 for k in cl))
    bs = []; low = (S > .7) & (S < 2.8) & ~B & ~V & ~w & (exg > 14) & (nd.uniform_filter(((S > .7) & (S < 2.8)).astype(float), 3) > .5) & ~nd.binary_dilation(draw(2000, 1, [(w_, p) for h, k, w_, p, t in roads()]))
    gy, gx = np.mgrid[0:2000:2, 0:2000:2]
    for r, c in zip(gy.ravel(), gx.ravel()):
        if low[r, c] and rng.random() < .8: bs.append([round(c + X0 + rng.random(), 1), round(r + Z0 + rng.random(), 1), round(float(S[r, c]) + .2, 1)])
    print('Buesche', len(bs))
    im = np.array(Image.open(G + '/outer.jpg').resize((550, 550), Image.BOX)).astype(float); im2 = np.array(Image.open(G + '/outer.jpg').convert('L')).astype(float); sd = np.sqrt(np.maximum(0, nd.uniform_filter(im2**2, 9) - nd.uniform_filter(im2, 9)**2))[2::5, 2::5]; far = []
    for r in range(550):
        for c in range(550):
            x, z = -3100 + c * 10 + 5, -2800 + r * 10 + 5
            if -1000 < x < 1000 and -1300 < z < 700 or max(abs(x) - 1000, z - 700, -1300 - z) > 1300: continue
            q = im[r, c]
            if q.mean() < 92 and 2*q[1] - q[0] - q[2] > 6 and sd[r, c] > 11: far.append([round(x + rng.uniform(-4, 4)), round(z + rng.uniform(-4, 4)), int(rng.uniform(9, 17))])
    print('ferne Baeume', len(far)); json.dump(dict(tree=cl, bush=bs, far=far), open(OUT + '/plants.json', 'w'), separators=(',', ':'))

if PART == 'vines':
    r = .5; n = 4000; V = fill(n, r, VINE)
    Rd = draw(n, r, [(w + 1.6, p) for h, k, w, p, t in roads()]); S = np.kron(inner('dom', 513000, 5424000) - inner('dgm', 511000, 5422000), np.ones((2, 2), np.float32))
    H = np.kron(inner('dgm', 511000, 5422000), np.ones((2, 2), np.float32)); hy, hx = np.gradient(nd.gaussian_filter(H, 3), r); steep = np.hypot(hx, hy) > 1.1
    bad = Rd | nd.binary_dilation(fpmask(n, r), iterations=3) | (S > 3.2) | nd.binary_dilation(steep, iterations=1)
    Y = np.array(Image.fromarray(aerial()).convert('L')).astype(np.float32); gy, gx = np.gradient(nd.gaussian_filter(Y, 1.0) - nd.gaussian_filter(Y, 5))
    ds = lambda q: q.reshape(1000, 8, 1000, 8).mean((1, 3)); v2 = V.reshape(1000, 4, 1000, 4).mean((1, 3)) > .5
    J = [nd.gaussian_filter(ds(q) * v2, 5) for q in (gx*gx, gy*gy, gx*gy)]
    th = .5 * np.arctan2(2*J[2], J[0] - J[1]) + math.pi/2; coh = np.hypot(J[0] - J[1], 2*J[2]) / (J[0] + J[1] + 1e-6)
    print('Kohaerenz', np.percentile(coh[v2], [10, 50, 90])); bins = (np.round((th % math.pi) / math.pi * 9) % 9).astype(int); free = v2 & ~(Rd.reshape(1000, 4, 1000, 4).mean((1, 3)) > .3)
    rows = []; tot = 0
    for b in range(9):
        lab, m = nd.label(free & (bins == b))
        for i, sl in enumerate(nd.find_objects(lab), 1):
            M = lab[sl] == i
            if M.sum() < 40: continue
            rr, cc = np.nonzero(M); rr = rr + sl[0].start; cc = cc + sl[1].start
            a = .5 * math.atan2(np.sin(2*th[rr, cc]).mean(), np.cos(2*th[rr, cc]).mean()); d = np.array([math.cos(a), math.sin(a)]); p = np.array([-d[1], d[0]])
            X = np.c_[cc * 2 + 1, rr * 2 + 1.]; u, q = X @ d, X @ p
            for off in np.arange(np.ceil(q.min() / 2) * 2, q.max(), 2.0):
                run = None
                us = np.arange(u.min(), u.max() + 1.6, 1.6)
                pt = us[:, None] * d + off * p; ci = np.clip((pt / r).astype(int), 0, n - 1)
                ok = V[ci[:, 1], ci[:, 0]] & ~bad[ci[:, 1], ci[:, 0]]; L2 = np.clip((pt / 2).astype(int), 0, 999); ok &= (lab[L2[:, 1], L2[:, 0]] == i)
                for k, o in enumerate(list(ok) + [False]):
                    if o and run is None: run = k
                    if not o and run is not None:
                        if k - run > 2: s, e = pt[run], pt[k-1]; rows.append([round(s[0] + X0, 1), round(s[1] + Z0, 1), round(e[0] + X0, 1), round(e[1] + Z0, 1)]); tot += k - run
                        run = None
    print('Rebzeilen', len(rows), 'Segmente', tot); json.dump(rows, open(OUT + '/vines.json', 'w'), separators=(',', ':'))

if PART == 'ao':                # R Naehe zu Haeusern, G Kronendach, B Abstand zum Ufer (128 = Uferlinie)
    B = fpmask(4000, .5); d = nd.distance_transform_edt(~B) * .5; r = np.exp(-d / 1.3); down = lambda a: a.reshape(2000, 2, 2000, 2).mean((1, 3))
    S = inner('dom', 513000, 5424000) - inner('dgm', 511000, 5422000); Bm = nd.binary_dilation(down(B.astype(float)) > .2, iterations=2)
    c = nd.gaussian_filter(((S > 3) & ~Bm).astype(np.float32), 1.6); w = fill(4000, .5, WATER); q = (nd.distance_transform_edt(w) - nd.distance_transform_edt(~w)) * .5
    im = Image.fromarray(np.dstack([down(r) * 255, c * 255, np.clip(128 + down(q) * 12, 0, 255)]).astype(np.uint8)); im.save(OUT + '/ao.jpg', quality=88)

if PART == 'vectors':
    inb = lambda x, z: X0 < x < -X0 and Z0 < z < 700
    st = [[t['name'], h, [[round(x, 1), round(z, 1)] for x, z in p]] for h, k, w, p, t in roads() if t.get('name') and any(inb(*q) for q in p)]
    pts = {}; lines = {}
    for o in O:
        t = o.get('tags', {})
        if o['type'] == 'node':
            x, z = loc([o])[0]
            if not inb(x, z): continue
            for k in ('bench', 'waste_basket', 'post_box', 'fountain', 'clock', 'public_bookcase'):
                if t.get('amenity') == k: pts.setdefault(k, []).append([round(x, 1), round(z, 1), float(t['direction']) if t.get('direction', '').isdigit() else None])
            if t.get('highway') == 'street_lamp': pts.setdefault('lamp', []).append([round(x, 1), round(z, 1)])
            if t.get('highway') == 'bus_stop': pts.setdefault('bus', []).append([round(x, 1), round(z, 1), t.get('name', '')])
            if t.get('traffic_sign') == 'city_limit': pts.setdefault('ort', []).append([round(x, 1), round(z, 1), t.get('name', '')])
            if t.get('natural') == 'spring' or t.get('man_made') == 'water_works': pts.setdefault('well', []).append([round(x, 1), round(z, 1), t.get('name', '')])
            if t.get('power') in ('tower', 'pole'): pts.setdefault(t['power'], []).append([round(x, 1), round(z, 1)])
        elif o['type'] == 'way':
            if t.get('waterway') == 'river' and t.get('name') == 'Neckar' and t.get('lock') != 'yes': lines.setdefault('neckar', []).append([[round(x, 1), round(z, 1)] for x, z in loc(o['geometry'])])
            k = t.get('barrier') if t.get('barrier') in ('hedge', 'wall', 'retaining_wall', 'fence', 'city_wall') else 'power' if t.get('power') in ('line', 'minor_line') else 'steps' if t.get('highway') == 'steps' else 'road' if t.get('highway') in ('residential', 'tertiary') else None
            if k:
                p = loc(o['geometry'])
                if any(inb(*q) for q in p): lines.setdefault('hv' if t.get('power') == 'line' else k, []).append([[round(x, 1), round(z, 1)] for x, z in p])
    # Strommasten: Stuetzpunkte der Leitungen
    print({k: len(v) for k, v in pts.items()}, {k: len(v) for k, v in lines.items()}, len(st)); print(pts.get('ort'), pts.get('well'), pts.get('bus'))
    for k in ('Schifflände', 'Mühle', 'Talhof', 'Schützh'):
        for o in O:
            if o['type'] == 'node' and k in o.get('tags', {}).get('name', ''): print(k, loc([o]))
    json.dump(dict(streets=st, pts=pts, lines=lines), open(OUT + '/map.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
