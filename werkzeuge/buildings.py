"""LoD2 -> Waende, Daecher mit Ueberstand, Fenster, Tueren."""
import sys, glob, re, json, base64, math, numpy as np
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import shapely
from PIL import Image
from pyproj import Transformer
G, OUT = sys.argv[1], sys.argv[2]
E0, N0 = 514600.0, 5424700.0
NS = {'b': 'http://www.opengis.net/citygml/building/1.0', 'g': 'http://www.opengis.net/gml'}
def parse(f):
    out = []
    for b in ET.parse(f).getroot().iter('{%s}Building' % NS['b']):
        r = {'id': b.get('{%s}id' % NS['g'])}
        fn = b.find('.//b:function', NS); r['fn'] = fn.text if fn is not None else ''
        rt = b.find('.//b:roofType', NS); r['rt'] = rt.text if rt is not None else ''
        for k in ('Wall', 'Roof', 'Ground'):
            L = []
            for s in b.iter('{%s}%sSurface' % (NS['b'], k)):
                ps = []
                for p in s.iter('{%s}Polygon' % NS['g']):
                    rings = [np.array(q.text.split(), float).reshape(-1, 3) for q in p.iter('{%s}posList' % NS['g'])]
                    ps.append(rings)
                if ps: L.append(ps)
            r[k] = L
        if r['Ground'] or r['Roof']: out.append(r)
    return out
def newell(p):
    q = np.roll(p, -1, 0); c = np.cross(p - p[0], q - p[0]).sum(0); n = np.linalg.norm(c)
    return c / n if n > 1e-9 else None
def polys(g):
    if g.is_empty: return []
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .02]
def tris(p):
    try: return [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms]
    except Exception: return []
def b64(a, t): return base64.b64encode(np.asarray(a, t).tobytes()).decode()

if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex:
        B = [b for l in ex.map(parse, glob.glob(G + '/LoD2_*/**/*.gml', recursive=True)) for b in l]
    seen = set(); B = [b for b in B if not (b['id'] in seen or seen.add(b['id']))]
    print('Gebaeude', len(B))
    D = np.load(G + '/dgm.npy')
    gh = lambda e, n: float(D[min(5999, max(0, int(n - 5422000))), min(5999, max(0, int(e - 511000)))])
    img = [[np.array(Image.open(f'{G}/in_{i}_{j}.jpg')) for j in (0, 1)] for i in (0, 1)]
    def air(e, n):
        x, y = e - 513600, n - 5424000
        if not (0 <= x < 2000 and 0 <= y < 2000): return None
        return img[int(x // 1000)][int(y // 1000)][3999 - int((y % 1000) * 4), int((x % 1000) * 4)]
    T = Transformer.from_crs(4326, 25832, always_xy=True)
    roads = []
    for o in json.load(open(G + '/osm.json', encoding='utf8'))['elements']:
        if o['type'] == 'way' and o.get('tags', {}).get('highway') in ('residential', 'tertiary', 'service', 'living_street', 'unclassified', 'pedestrian', 'track', 'footway'):
            roads.append(LineString([T.transform(p['lon'], p['lat']) for p in o['geometry']]))
    RT = STRtree(roads); carr = []
    for o in json.load(open(G + '/osm.json', encoding='utf8'))['elements']:
        if o['type'] == 'way' and o.get('tags', {}).get('highway') in ('residential', 'tertiary', 'service', 'living_street', 'unclassified'): carr.append(LineString([T.transform(p['lon'], p['lat']) for p in o['geometry']]))
    CT = STRtree(carr)
    for b in B:
        src = b['Ground'] or b['Roof']
        b['fp'] = unary_union([Polygon(r[0][:, :2]).buffer(.01) for s in src for r in s if len(r[0]) > 3]).buffer(0)
    B = [b for b in B if not b['fp'].is_empty and b['fp'].area > 3]
    FT = STRtree([b['fp'] for b in B])
    core = Point(514650, 5424620)
    rng0 = np.random.default_rng(7)
    PAL = [(244,240,230),(238,230,212),(250,248,243),(233,222,196),(240,226,190),(226,214,200),(235,216,196),(222,226,222),(246,236,214),(228,200,170),(214,222,228),(240,238,234)]
    recs = []; wins = []; doors = []; nt = 0; det = dict(gut=[], pipe=[], ridge=[], chim=[], pv=[])
    addr = []
    for o in json.load(open(G + '/osm.json', encoding='utf8'))['elements']:
        t = o.get('tags', {})
        if t.get('addr:housenumber') and t.get('addr:street'):
            g_ = o.get('geometry') or ([o] if 'lat' in o else None)
            if g_: q_ = [T.transform(p['lon'], p['lat']) for p in g_]; addr.append((Point(np.mean([a[0] for a in q_]), np.mean([a[1] for a in q_])), t['addr:housenumber']))
    AT = STRtree([a[0] for a in addr])
    for bi, b in enumerate(B):
        fp = b['fp']; c = fp.representative_point(); ce, cn = c.x, c.y
        rng = np.random.default_rng(int(ce * 7 + cn * 13)); hit_ = [addr[i][1] for i in AT.query(fp) if fp.contains(addr[i][0])]; num = hit_[0] if hit_ else ''
        inner = 513600 < ce < 515600 and 5424000 < cn < 5426000
        fn = b['fn'].split('_')[-1]
        allz = np.concatenate([r[0][:, 2] for s in b['Wall'] + b['Roof'] for r in s]); zb, zt = allz.min(), allz.max(); H = zt - zb
        dcore = c.distance(core); old = dcore < 165 and fp.area > 55
        castle = fn == '3031'; rampart = fn == '1510'
        church = b['fn'].endswith('3041') and dcore < 120
        garage = fn in ('2463',) or (H < 3.6 and fp.area < 70)
        barn = fn[:2] == '27' or fn in ('2140', '2120', '2112', '2501', '2523') or (H < 5 and not garage and fn[:2] != '10')
        kind = 'castle' if castle else 'wall' if rampart else 'church' if church else 'garage' if garage else 'barn' if barn else 'house'
        if castle: wt, col = 1, (232, 218, 186)
        elif church: wt, col = 0, (248, 246, 240)
        elif rampart: wt, col = 2, (214, 200, 170)
        elif kind == 'barn': wt = int(rng.choice([0, 2, 3], p=[.4, .15, .45])) if fp.area < 700 else 0; col = (222, 214, 198)
        elif kind == 'garage': wt, col = 0, PAL[rng.integers(len(PAL))]
        else: wt, col = (1 if old and rng.random() < .5 else 0), PAL[rng.integers(len(PAL))]
        if kind == 'house' and fp.distance(Point(E0 + 32, N0 - 96)) < 1: wt = 1
        if wt == 1 and not castle: col = (246, 242, 232)
        if church:             # Schiff und Anbau neu: LoD2 zieht das Dach bis zur Turmspitze hoch
            u_, v_ = np.array([.962, .273]), np.array([.273, -.962]); A_ = np.array([E0 + 58.29, N0 - 105.3]); zt = zb + 13.3; H = 13.3
            pt_ = lambda s_, t_, h_: (*(A_ + u_ * s_ + v_ * t_), zb + h_)
            def fl_(P_, nn_):
                q_ = np.array([pt_(*p_) for p_ in P_] + [pt_(*P_[0])]); k_ = newell(q_[:-1]); return [[q_ if k_ @ np.array(nn_) > 0 else q_[::-1]]]
            uu, vv_ = (*u_, 0), (*v_, 0); L_, B_, e_, f_ = 13.37, 10.3, 6.9, 13.3; neg = lambda q_: tuple(-c_ for c_ in q_)
            b['Wall'] = [fl_([(0,0,0),(L_,0,0),(L_,0,e_),(0,0,e_)], neg(vv_)), fl_([(0,B_,0),(L_,B_,0),(L_,B_,e_),(0,B_,e_)], vv_), fl_([(0,0,0),(0,B_,0),(0,B_,e_),(0,B_/2,f_),(0,0,e_)], neg(uu)), fl_([(L_,0,0),(L_,B_,0),(L_,B_,e_),(L_,B_/2,f_),(L_,0,e_)], uu),
                fl_([(L_,B_,0),(16.4,B_,0),(16.4,B_,4.3),(L_,B_,5.7)], vv_), fl_([(16.4,7.35,0),(16.4,B_,0),(16.4,B_,4.3),(16.4,7.35,4.3)], uu)]
            b['Roof'] = [fl_([(0,0,e_),(L_,0,e_),(L_,B_/2,f_),(0,B_/2,f_)], (0,0,1)), fl_([(0,B_,e_),(L_,B_,e_),(L_,B_/2,f_),(0,B_/2,f_)], (0,0,1)), fl_([(L_,7.35,5.7),(16.4,7.35,4.3),(16.4,B_,4.3),(L_,B_,5.7)], (0,0,1))]
        # Dachfarbe aus dem Luftbild
        cs = []
        if inner:
            x0, y0, x1, y1 = fp.buffer(-1).bounds if not fp.buffer(-1).is_empty else fp.bounds
            for _ in range(60):
                e, n = rng.uniform(x0, x1), rng.uniform(y0, y1)
                if fp.contains(Point(e, n)):
                    q = air(e, n)
                    if q is not None: cs.append(q)
        flat = b['rt'] == '1000'
        if len(cs) > 6:
            rc = np.median(np.array(cs, float), 0); m = rc.mean(); rc = m + (rc - m) * 1.55
            rc = np.clip(rc * (.92 if m < 150 else .8), 30, 215)
        else: rc = np.array([[128,72,54],[98,64,54],[86,82,80]][rng.integers(3)], float)
        if castle: rc = np.array([124, 74, 56.])
        if church: rc = np.array([140, 78, 58.])
        if rampart:            # Mauerkrone knapp ueber dem hoeheren Gelaende statt Standardhoehe 6 m
            top = lambda e, n: max(gh(e + i, n + j) for i in (-1.5, 0, 1.5) for j in (-1.5, 0, 1.5)) + .7
            for k_ in ('Wall', 'Roof'):
                for s_ in b[k_]:
                    for r_ in s_:
                        for q_ in r_:
                            for v_ in q_:
                                if v_[2] > zb + .5: v_[2] = max(zb + .3, min(v_[2], top(v_[0], v_[1])))
        if castle:
            for s_ in b['Wall']:
                for r_ in s_:
                    for q_ in r_: q_[:, 2] = np.minimum(q_[:, 2], zb + 9.7)
        W, WU, R, RS = [], [], [], []          # Dreiecke
        near = [B[i] for i in FT.query(fp.buffer(.6)) if B[i] is not b]
        nearU = unary_union([x['fp'] for x in near]) if near else Polygon()
        walls = []
        for s in b['Wall']:
            pts = np.concatenate([r[0] for r in s]); a = None; best = 0
            for r in s:
                k = newell(r[0][:-1])
                if k is not None and len(r[0]) > 3:
                    ar = np.linalg.norm(np.cross(r[0][1] - r[0][0], r[0][2] - r[0][0]))
                    if ar > best: best, a = ar, k
            if a is None or abs(a[2]) > .3: continue
            nn = np.array([a[0], a[1]]); nn /= np.linalg.norm(nn); d = np.array([-nn[1], nn[0]])
            u = pts[:, :2] @ d; u0, u1 = u.min(), u.max(); L = u1 - u0
            if L < .05: continue
            off = float(pts[0, :2] @ nn)
            P = unary_union([Polygon(np.c_[r[0][:, :2] @ d - u0, r[0][:, 2]]).buffer(.004) for r in s if len(r[0]) > 3]).buffer(0)
            mid = d * (u0 + L / 2) + nn * off
            hidden = nearU.contains(Point(*(mid + nn * .5))) if not nearU.is_empty else False
            g = gh(*(mid + nn * .6)) if inner else zb
            n = max(1, int((L - .5) // (2.4 if wt == 1 else 2.9)))
            walls.append(dict(P=P, d=d, nn=nn, u0=u0, L=L, off=off, g=max(g, zb - .5), n=n, hid=hidden, mid=mid))
            for p in polys(P.union(box(0, zb - .8, L, zb + .05)) if P.bounds[1] < zb + .1 else P):
                for t in tris(p.simplify(.01)):
                    q = [(*(d * (u0 + a_) + nn * off), z_) for a_, z_ in t]
                    if np.dot(newell(np.array(q)) if newell(np.array(q)) is not None else [0, 0, 0], [*nn, 0]) < 0: q = q[::-1]; t = t[::-1]
                    for (e, n_, z), (uu, vv) in zip(q, t):
                        W.append((e - ce, z - zb, -(n_ - cn))); WU.append((uu / L * n if wt == 1 else uu, vv - max(g, zb - .5)))
        # Fenster
        if inner and walls and kind not in ('garage', 'wall') and b['Roof']:
            fh = 2.8
            vis = [w for w in walls if not w['hid'] and w['L'] > 2.2]
            dw = None
            if vis and kind in ('house', 'barn', 'castle'):
                ri = RT.nearest(c); rp = roads[ri].interpolate(roads[ri].project(c)); v = np.array([rp.x - ce, rp.y - cn])
                v /= np.linalg.norm(v) + 1e-6; dw = max(vis, key=lambda w: w['nn'] @ v * 6 + min(w['L'], 12))
            for w in vis:
                inn = w['P'].buffer(-.28)
                if inn.is_empty: continue
                ww, wh = (.95, 1.25) if old else (1.15, 1.25)
                if church: ww, wh = 1.1, 2.9
                cell = w['L'] / w['n']
                dc = w['n'] // 2 if w is dw else -1
                for f in range(1 if church else 5):
                    for i in range(w['n']):
                        x = (i + .5) * cell; z = w['g'] + (1.6 if church else .95 + f * fh)
                        if f == 0 and i == dc:
                            q = d_ = w['d'] * (w['u0'] + x) + w['nn'] * w['off']
                            big = kind == 'barn'; dwid, dh = (2.8, 2.9) if big else (1.1, 2.1)
                            if w['P'].buffer(-.05).contains(box(x - dwid/2, w['g'] + .1, x + dwid/2, w['g'] + dh)):
                                doors.append((q[0] - E0, w['g'], -(q[1] - N0), math.atan2(w['nn'][0], -w['nn'][1]), 1 if big else 0, dwid, dh, int(rng.integers(5)), '' if big else num)); continue
                        if church and w['L'] < 5: continue
                        if kind == 'barn' and (f > 1 or i % 2 or wt == 3 and f == 0): continue
                        if kind == 'house' and rng.random() < .07: continue
                        if not inn.contains(box(x - ww/2, z, x + ww/2, z + wh)): continue
                        q = w['d'] * (w['u0'] + x) + w['nn'] * w['off']
                        if near and nearU.contains(Point(*(q + w['nn'] * .5))): continue
                        sh = 0
                        if castle: sh = 0
                        elif kind == 'house' and ww + .9 < cell and (bi * 31 % 10) < (8 if old else 5): sh = 1 + bi % 4
                        wins.append((q[0] - E0, z + wh / 2, -(q[1] - N0), math.atan2(w['nn'][0], -w['nn'][1]), ww, wh, sh))
        if kind == 'garage' and inner:
            vis = [w for w in walls if not w['hid'] and w['L'] > 2.4]
            if vis:
                ri = CT.nearest(c); rp = carr[ri].interpolate(carr[ri].project(c)); v = np.array([rp.x - ce, rp.y - cn]); v /= np.linalg.norm(v) + 1e-6
                w = max(vis, key=lambda w: w['nn'] @ v)
                k = max(1, int(w['L'] // 3.1)); hh = min(2.1, w['P'].bounds[3] - w['g'] - .25)
                if hh > 1.5:
                    for i in range(k):
                        q = w['d'] * (w['u0'] + (i + .5) * w['L'] / k) + w['nn'] * w['off']
                        doors.append((q[0] - E0, w['g'], -(q[1] - N0), math.atan2(w['nn'][0], -w['nn'][1]), 2, min(2.5, w['L'] / k - .3), hh, int(rng.integers(5))))
        # Daecher: je Ebene zusammenfassen, Ueberstand anbauen
        planes = []
        for s in ([] if castle or rampart else b['Roof']):
            for r in s:
                n = newell(r[0][:-1])
                if n is None: continue
                if n[2] < 0: n = -n
                if n[2] < .05: continue
                p = Polygon(r[0][:, :2]).buffer(0)
                if p.is_empty or p.area < .01: continue
                q = r[0][0]; k = (-n[0] / n[2], -n[1] / n[2]); z0 = q[2] - k[0] * (q[0] - ce) - k[1] * (q[1] - cn)
                for pl in planes:
                    if abs(pl[0] - k[0]) < .04 and abs(pl[1] - k[1]) < .04 and abs(pl[2] - z0) < .12: pl[3].append(p); break
                else: planes.append([*k, z0, [p]])
        for pl in planes: pl[3] = unary_union([q.buffer(.006) for q in pl[3]]).buffer(-.004)
        for i, (kx, ky, z0, P) in enumerate(planes):
            sl = math.hypot(kx, ky); Q = P
            if inner and .12 < sl < 2.2 and H > 2.2:
                Q = P.buffer(.45, join_style='mitre', mitre_limit=2)
                Ex = Q.difference(unary_union([q[3] for q in planes]))
                if near: Ex = Ex.difference(nearU)
                for j, (a_, b_, c_, Pj) in enumerate(planes):
                    if j == i or Ex.is_empty: continue
                    reg = Ex.intersection(Pj.buffer(.5, join_style='mitre', mitre_limit=2))
                    if reg.is_empty: continue
                    gx, gy, gc = kx - a_, ky - b_, z0 - c_; rp_ = reg.representative_point(); dz_ = gx * (rp_.x - ce) + gy * (rp_.y - cn) + gc; gg = math.hypot(gx, gy)
                    if abs(dz_) > 1.2: continue
                    if gg < .02:
                        if dz_ > 0 or j < i: Ex = Ex.difference(reg)
                        continue
                    ux, uy = gx / gg, gy / gg; px, py = ce - ux * gc / gg, cn - uy * gc / gg
                    Ex = Ex.difference(reg.intersection(Polygon([(px - uy*90, py + ux*90), (px + uy*90, py - ux*90), (px + uy*90 + ux*90, py - ux*90 + uy*90), (px - uy*90 + ux*90, py + ux*90 + uy*90)])))
                Q = unary_union([P, Ex.buffer(.01)])
            th = .16 if inner else 0
            for p in polys(Q.simplify(.02)):
                z = lambda e, n: z0 + kx * (e - ce) + ky * (n - cn) + .06
                ln = math.sqrt(1 + sl * sl); fall = np.array([-kx, -ky]) / sl if sl > .02 else np.array([0, 1.]); ax = np.array([-fall[1], fall[0]])
                for t in tris(p):
                    if np.cross(np.r_[t[1] - t[0], 0], np.r_[t[2] - t[0], 0])[2] < 0: t = t[::-1]
                    for e, n in t[:, :2]:
                        R.append((e - ce, z(e, n) - zb, -(n - cn))); RS.append((ax @ (e, n) % 1000, (fall @ (e, n)) * ln % 1000))
                    if th and sl > .12:
                        for e, n in t[::-1, :2]: R.append((e - ce, z(e, n) - th - zb, -(n - cn))); RS.append((-1, -1))
                if th:
                    for ring in [p.exterior, *p.interiors]:
                        C = list(ring.coords)
                        if ring.is_ccw is False: C = C[::-1]
                        if ring is not p.exterior: C = C[::-1]
                        for (e1, n1), (e2, n2) in zip(C[:-1], C[1:]):
                            q = [(e1, n1, th), (e2, n2, th), (e2, n2, 0), (e1, n1, th), (e2, n2, 0), (e1, n1, 0)]
                            for e, n, k in q: R.append((e - ce, z(e, n) - k - zb, -(n - cn))); RS.append((-1, -1))
        # Dachdetails: Rinnen, Fallrohre, Firstziegel, Kamin, Solar
        if inner and kind in ('house', 'barn', 'church', 'garage') and H > 2.2:
            rid = []
            for kx, ky, z0, P in planes:
                sl = math.hypot(kx, ky)
                if not .12 < sl < 2.2: continue
                zf = lambda e, n: z0 + kx * (e - ce) + ky * (n - cn); fall = np.array([-kx, -ky]) / sl
                Qx = P.buffer(.45, join_style='mitre', mitre_limit=2)
                for src, eave in ((Qx, 1), (P, 0)):
                    for p in polys(src.simplify(.05)):
                        C = list(p.exterior.coords); C = C if p.exterior.is_ccw else C[::-1]
                        for (e1, n1), (e2, n2) in zip(C[:-1], C[1:]):
                            l_ = math.hypot(e2 - e1, n2 - n1)
                            if l_ < 1.2 or abs(zf(e1, n1) - zf(e2, n2)) > .06 * l_: continue
                            out_ = np.array([n2 - n1, e1 - e2]) / l_; m_ = np.array([(e1 + e2) / 2, (n1 + n2) / 2]); f_ = fall @ out_
                            if eave and f_ > .9:
                                a_ = Point(*(m_ - out_ * .2)); b_ = Point(*(m_ - out_ * .8))
                                if fp.contains(a_) or not fp.contains(b_) or nearU.contains(a_): continue
                                zg = (zf(e1, n1) + zf(e2, n2)) / 2 - .06; det['gut'].append((e1 - E0, N0 - n1, e2 - E0, N0 - n2, zg))
                                if l_ > 3.5 and kind != 'garage':
                                    t_ = np.array([e2 - e1, n2 - n1]) / l_; q_ = np.array([e1, n1]) + t_ * .75 - out_ * .36
                                    if not fp.contains(Point(*q_)) and not nearU.contains(Point(*q_)): det['pipe'].append((q_[0] - E0, N0 - q_[1], zg, gh(*q_)))
                            if not eave and f_ < -.9 and fp.buffer(-.4).contains(Point(*m_)):
                                if all(math.hypot(m_[0] - r_[5], m_[1] - r_[6]) > .5 for r_ in rid): rid.append((e1 - E0, N0 - n1, e2 - E0, N0 - n2, zf(*m_) + .1, m_[0], m_[1], l_, *fall))
                if kind in ('house', 'barn') and not old and fall[1] < -.45 and P.area > 24 and rng.random() < .3:
                    c_ = P.centroid; ax = np.array([-fall[1], fall[0]])
                    for nw, nh in ((8, 3), (6, 3), (6, 2), (4, 2), (3, 2)):
                        w_, h_ = nw * 1.02, nh * 1.7 / math.sqrt(1 + sl * sl); cr = [np.array([c_.x, c_.y]) + ax * i * w_ / 2 + fall * j * h_ / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        if P.buffer(-.35).contains(Polygon(cr)): det['pv'].append((c_.x - E0, zf(c_.x, c_.y) + .16, N0 - c_.y, math.atan2(fall[0], -fall[1]), math.atan(sl), nw, nh)); break
            for r_ in rid: det['ridge'].append((*r_[:5], *[v / 255 for v in rc]))
            if kind == 'house' and rid:
                r_ = max(rid, key=lambda q: q[7]); t_ = .22 + .5 * rng.random(); e_ = r_[0] + (r_[2] - r_[0]) * t_ + r_[8] * .55; z_ = r_[1] + (r_[3] - r_[1]) * t_ - r_[9] * .55
                det['chim'].append((e_, z_, r_[4], math.atan2(-(r_[3] - r_[1]), r_[2] - r_[0]), rng.integers(3)))
        if rampart:            # Mauer direkt aus dem Grundriss, Krone folgt dem Gelaende
            W, WU = [], []; q_ = fp.simplify(.08)
            for p in polys(shapely.segmentize(q_, 2.0)):
                for t in tris(p):
                    if np.cross(np.r_[t[1] - t[0], 0], np.r_[t[2] - t[0], 0])[2] < 0: t = t[::-1]
                    for e, n in t[:, :2]: W.append((e - ce, top(e, n) - zb, -(n - cn))); WU.append((e % 50, n % 50))
                for ring in [p.exterior, *p.interiors]:
                    C = list(ring.coords); C = C if ring.is_ccw == (ring is p.exterior) else C[::-1]; run = 0
                    for (e1, n1), (e2, n2) in zip(C[:-1], C[1:]):
                        l_ = math.hypot(e2 - e1, n2 - n1); z1, z2 = top(e1, n1), top(e2, n2); g1 = min(gh(e1 + i, n1 + j) for i in (-2, 0, 2) for j in (-2, 0, 2)) - .5; g2 = min(gh(e2 + i, n2 + j) for i in (-2, 0, 2) for j in (-2, 0, 2)) - .5
                        for e, n, z, u in [(e1, n1, g1, run), (e2, n2, g2, run + l_), (e2, n2, z2, run + l_), (e1, n1, g1, run), (e2, n2, z2, run + l_), (e1, n1, z1, run)]: W.append((e - ce, z - zb, -(n - cn))); WU.append((u, z - zb + 10))
                        run += l_
        if castle:             # Walmdach: Hoehe = Abstand zur Traufe mal Neigung (Firsthoehe laut DOM rund 14 m)
            from scipy.spatial import Delaunay
            K_ = fp.simplify(.9).buffer(.6, join_style='mitre', mitre_limit=2); K_ = max(polys(K_), key=lambda p: p.area); edge = K_.boundary
            Pn = [edge.interpolate(t_).coords[0] for t_ in np.arange(0, edge.length, .8)] if edge.geom_type == 'LineString' else [l_.interpolate(t_).coords[0] for l_ in edge.geoms for t_ in np.arange(0, l_.length, .8)]
            x0, y0, x1, y1 = K_.bounds; Pn += [(x_, y_) for x_ in np.arange(x0, x1, .7) for y_ in np.arange(y0, y1, .7) if K_.contains(Point(x_, y_)) and edge.distance(Point(x_, y_)) > .3]
            Pn = np.array(Pn); hd = np.array([min(edge.distance(Point(*p_)), 5.6) for p_ in Pn])
            for t_ in Delaunay(Pn - Pn.mean(0)).simplices:
                p3 = Pn[t_]; cc_ = Point(*p3.mean(0))
                if not K_.contains(cc_): continue
                if np.cross(np.r_[p3[1] - p3[0], 0], np.r_[p3[2] - p3[0], 0])[2] < 0: t_ = t_[::-1]; p3 = Pn[t_]
                nr = edge.interpolate(edge.project(cc_)); f_ = np.array([cc_.x - nr.x, cc_.y - nr.y]); f_ /= np.linalg.norm(f_) + 1e-6; ax = np.array([-f_[1], f_[0]])
                for (e, n), h_ in zip(p3, hd[t_]): R.append((e - ce, 9.45 + h_ * .92, -(n - cn))); RS.append((ax @ (e, n) % 1000 if False else float(ax @ (e - ce, n - cn)) + 200, float(-h_ * 1.36) + 200))
        if not W and not R: continue
        nt += (len(W) + len(R)) // 3
        ring = []
        for p in polys(fp.simplify(.12)): ring.append([[round(e - E0, 2), round(N0 - n, 2)] for e, n in p.exterior.coords[:-1]])
        recs.append(dict(x=round(ce - E0, 3), y=round(float(zb), 3), z=round(N0 - cn, 3), k=kind, t=wt, c=list(col), r=[int(v) for v in rc], h=round(float(H), 1), f=int(flat),
            w=b64(np.round(np.array(W or [(0,0,0)]) * 100), '<i2') if W else '', wu=b64(np.round(np.array(WU) * 100), '<i2') if W else '',
            d=b64(np.round(np.array(R) * 100), '<i2') if R else '', du=b64(np.round(np.array(RS) * 30), '<i2') if R else '', p=ring))
    print('Dreiecke', nt, 'Fenster', len(wins), 'Tueren', len(doors), Counter(r['k'] for r in recs), Counter(r['t'] for r in recs))
    with open(OUT + '/buildings.json', 'w') as f: f.write('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in recs) + '\n]')
    det = {k: [[round(float(v), 2) for v in q] for q in L] for k, L in det.items()}; print({k: len(v) for k, v in det.items()}, 'Hausnummern', sum(1 for d in doors if len(d) > 8 and d[8]))
    json.dump(dict(win=[[round(float(v), 2) for v in w] for w in wins], det=det, door=[[v if isinstance(v, str) else round(float(v), 2) for v in w] for w in doors]), open(OUT + '/openings.json', 'w'), separators=(',', ':'))
    fps = [list(map(list, p.exterior.coords)) for b in B for p in polys(b['fp'])]
    json.dump(fps, open(G + '/fps.json', 'w'))
    for r in recs:
        if r['k'] in ('castle', 'church'): print(r['k'], r['x'], r['y'], r['z'], r['h'], r['p'])


