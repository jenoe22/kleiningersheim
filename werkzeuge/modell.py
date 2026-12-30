# Blender: modelliert die Objekte, bricht Kanten, rechnet Umgebungsschatten in die Eckfarben und exportiert kompakt.
import bpy, bmesh, sys, json, math, base64, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
S, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; TAU = math.tau; R = random.Random(5)
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)) if isinstance(h, int) else tuple(h)

class Obj:
    def __init__(s): s.P = []; s.N = []; s.C = []
    def add(s, me_or_bm, col, bev=0, seg=2, mat=None, sharp=35, teil=0, stoer=0):
        bm = me_or_bm; me = bpy.data.meshes.new('t'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if teil:
            for _ in range(6):
                E = [e for e in bm.edges if e.calc_length() > teil]
                if not E: break
                bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=True)
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o)
        me.shade_smooth()
        if bev:
            m = o.modifiers.new('b', 'BEVEL'); m.width = bev; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(sharp); m.harden_normals = True; m.use_clamp_overlap = True
        else: me.set_sharp_from_angle(angle=math.radians(sharp))
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = ev.to_mesh(); e.calc_loop_triangles(); cn = e.corner_normals
        V = [v.co.copy() for v in e.vertices]
        if stoer:
            V = [v + Vector((noise.noise(v * 6), noise.noise(v * 6 + Vector((9, 3, 1))), noise.noise(v * 6 + Vector((2, 7, 5))))) * stoer for v in V]
        c = lin(col); nm = mat.to_3x3().inverted().transposed() if mat else None
        for t in e.loop_triangles:
            for l, v in zip(t.loops, t.vertices):
                p = V[v]; n = cn[l].vector.copy()
                if mat: p = mat @ p; n = (nm @ n).normalized()
                s.P.append(p.copy()); s.N.append(n); s.C.append(c)
        ev.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return s
    def box(s, w, h, d, x, y, z, col, rot=(0, 0, 0), bev=.008, seg=2, teil=0, stoer=0):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((w, h, d, 1))); return s.add(bm, col, min(bev, w * .45, h * .45, d * .45), seg, Matrix.Translation((x, y, z)) @ Euler(rot).to_matrix().to_4x4(), teil=teil, stoer=stoer)
    def lathe(s, pr, n, col, x=0, y=0, z=0, sharp=35, rad=None, rot=None):
        bm = bmesh.new(); rings = []
        for r, h in pr:
            if r < 1e-5: rings.append([bm.verts.new((0, h, 0))])
            else: rings.append([bm.verts.new((math.sin(k * TAU / n) * r * (rad(k, h) if rad else 1), h, math.cos(k * TAU / n) * r * (rad(k, h) if rad else 1))) for k in range(n)])
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                q = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]; q = list(dict.fromkeys(q))
                if len(q) > 2: bm.faces.new(q)
        return s.add(bm, col, 0, mat=Matrix.Translation((x, y, z)) @ (Euler(rot).to_matrix().to_4x4() if rot else Matrix()), sharp=sharp)
    def rohr(s, pts, r, col, n=8, glatt=6, x=0, y=0, z=0):
        P = [Vector(p) for p in pts]; Q = []
        if glatt and len(P) > 2:                # Catmull-Rom
            E = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
            for i in range(1, len(E) - 2):
                for k in range(glatt): t = k / glatt; a, b, c, d = E[i - 1:i + 3]; Q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            Q.append(P[-1])
        else: Q = P
        bm = bmesh.new(); up = None; rings = []
        for i, p in enumerate(Q):
            t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); up = (up - t * up.dot(t)).normalized() if up else t.orthogonal().normalized(); b = t.cross(up); rr = r(i / (len(Q) - 1)) if callable(r) else r
            rings.append([bm.verts.new(p + (up * math.cos(k * TAU / n) + b * math.sin(k * TAU / n)) * rr) for k in range(n)])
        for a, b in zip(rings, rings[1:]):
            for k in range(n): bm.faces.new([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
        bm.faces.new(rings[0]); bm.faces.new(rings[-1]); return s.add(bm, col, 0, mat=Matrix.Translation((x, y, z)), sharp=50)
    def ext(s, poly, d, col, bev=.008, mat=None, teil=0, seg=2, stoer=0):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, 0)) for a, b in poly]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, d)); return s.add(bm, col, bev, seg, mat, teil=teil, stoer=stoer)
    def ohne(s, f):                               # verdeckte Dreiecke weglassen
        K = [i for i in range(0, len(s.P), 3) if not f((s.P[i] + s.P[i + 1] + s.P[i + 2]) / 3, (s.N[i] + s.N[i + 1] + s.N[i + 2]).normalized())]
        s.P, s.N, s.C = [[X[i + j] for i in K for j in range(3)] for X in (s.P, s.N, s.C)]; return s

def halb(n):
    o = []
    for i in range(n):
        u = (i + .5) / n; p = i * 2.399963; r = math.sqrt(u); o.append((r * math.cos(p), r * math.sin(p), math.sqrt(1 - u)))
    return o
def schatten(o, weit, n=72, k=1., boden=None, wand=None, extra=(), tief=.15):
    V = [tuple(p) for p in o.P]; F = [(i, i + 1, i + 2) for i in range(0, len(V), 3)]
    def flaeche(q): j = len(V); V.extend(q); F.extend([(j, j + 1, j + 2), (j, j + 2, j + 3)])
    if boden is not None: flaeche([(-9, boden, -9), (-9, boden, 9), (9, boden, 9), (9, boden, -9)])
    if wand is not None: flaeche([(-9, -9, wand), (9, -9, wand), (9, 9, wand), (-9, 9, wand)])
    for p, ix in extra:
        j = len(V); V.extend(tuple(p[a:a + 3]) for a in range(0, len(p), 3)); I = ix or range(len(p) // 3); I = list(I); F.extend((j + I[a], j + I[a + 1], j + I[a + 2]) for a in range(0, len(I), 3))
    B = BVHTree.FromPolygons(V, F, epsilon=0); H = halb(n); mem = {}; C = []
    for p, nn, c in zip(o.P, o.N, o.C):
        key = (round(p.x, 3), round(p.y, 3), round(p.z, 3), round(nn.x, 1), round(nn.y, 1), round(nn.z, 1)); a = mem.get(key)
        if a is None:
            t = nn.orthogonal().normalized(); b = nn.cross(t); q = p + nn * .003; a = 0
            for x, y, z in H:
                hit = B.ray_cast(q, t * x + b * y + nn * z, weit)[3]; a += 1 if hit is None else min(1, hit / weit) ** .8 * .85
            a = mem[key] = max(tief, 1 - (1 - a / n) * k)
        C.append(tuple(v * a for v in c))
    o.C = C; return o
RES = {}
def raus(name, o, norm=(1, 1, 1), uv=0):
    seen = {}; I = []; P = []; N = []; C = []
    for p, n, c in zip(o.P, o.N, o.C):
        q = (p.x / norm[0], p.y / norm[1], p.z / norm[2]); m = Vector((n.x * norm[0], n.y * norm[1], n.z * norm[2])).normalized()
        k = tuple(round(v * 1000) for v in q) + tuple(round(v * 24) for v in m) + tuple(round(math.sqrt(max(0, min(1, v))) * 100) for v in c)
        if k not in seen: seen[k] = len(P); P.append(q); N.append(m); C.append(c)
        I.append(seen[k])
    A = np.array(P, float); g = float(np.abs(A).max()); T = np.array(I).reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    e = lambda a: base64.b64encode(a.tobytes()).decode()
    RES[name] = dict(g=g, n=len(P), p=e(np.round(A / g * 32767).astype('<i2')), nn=e(np.round(np.array([tuple(v) for v in N]) * 127).astype('i1')), c=e(np.round(np.sqrt(np.clip(np.array(C), 0, 1)) * 255).astype('u1')), i=e(T.astype('<u2' if len(P) < 65536 else '<u4').ravel()))
    print(f'{name}: {len(T)} Dreiecke, {len(P)} Ecken', flush=True)

WE = 0xf4f2ec; hinten = lambda p, n: n.z < -.7 and p.z < .03
# ---------- Fenster 1,0 x 1,3 m ----------
def fenster():
    o = Obj(); Hh = 1.3
    for y in (.5 * Hh - .0, -.5 * Hh): o.box(1.13, .085, .1, 0, y, .055, WE, bev=.012)
    for x in (-.525, .525): o.box(.085, Hh, .1, x, 0, .055, WE, bev=.012)
    for s in (-1, 1):                              # zwei Flügel mit Sprossen
        for y in (.5 * Hh - .075, -.5 * Hh + .075): o.box(.47, .055, .05, s * .245, y, .066, WE, bev=.008, seg=1)
        for x in (.037, .455): o.box(.05, Hh - .12, .05, s * x, 0, .066, WE, bev=.008, seg=1)
    o.box(.05, Hh - .1, .03, 0, 0, .092, WE, bev=.012); o.box(.94, .03, .045, 0, .2 * Hh, .068, WE, bev=.008)
    o.box(.014, .09, .02, .03, -.05, .112, 0x9a9c9c, bev=.004)
    o.box(1.27, .045, .24, 0, -.56 * Hh, .1, 0xb9b4a8, rot=(.07, 0, 0), bev=.012); return schatten(o.ohne(hinten), .28, wand=.028, k=.95)
raus('fenster', fenster(), (1, 1.3, 1))
def gewaende():
    o = Obj(); st = 0xc9bda6; Hh = 1.3; o.box(1.38, .17, .1, 0, .62 * Hh, .03, st, bev=.014, stoer=.004);
    for x in (-.64, .64):
        for k in range(4): o.box(.18 if k % 2 else .165, Hh * 1.07 / 4 - .006, .1, x, (-.5 + (k + .5) / 4) * Hh * 1.07 + .01, .03, st, bev=.012, stoer=.004)
    o.box(1.48, .14, .24, 0, -.6 * Hh, .05, st, bev=.018, stoer=.004); return schatten(o.ohne(hinten), .3, wand=0., k=.9)
raus('gewaende', gewaende(), (1, 1.3, 1))
def laden():
    o = Obj(); Hh = 1.365; w = 0xffffff
    for s in (-.77, .77):
        for x in (-.2, .2): o.box(.062, Hh, .045, s + x, 0, .108, w, bev=.007)
        for y in (.5 * Hh - .04, .02, -.5 * Hh + .04): o.box(.36, .08, .04, s, y, .107, w, bev=.006)
        for a, b in ((.065, .5 * Hh - .08), (-.5 * Hh + .08, -.025)):
            n = 8
            for k in range(n): o.box(.35, .062, .012, s, a + (k + .5) / n * (b - a), .103, 0xe6e6e6, rot=(.62, 0, 0), bev=0)
        o.box(.36, Hh - .1, .008, s, 0, .083, 0x8a8a8a, bev=0)
        for y in (-.42, .42): o.box(.2, .03, .012, s + (.11 if s < 0 else -.11), y, .134, 0x3a3a3a, bev=.003, seg=1)
    return schatten(o.ohne(lambda p, n: n.z < -.6), .16, wand=.0, k=1.)
raus('laden', laden(), (1, 1.3, 1))
# ---------- Türen und Tore, Höhe 2,1 m ----------
def tuer():
    o = Obj(); T = 2.1; st = 0xe8e2d4; g = 0x777777
    for x in (-.52, .52): o.box(.13, T, .16, x, T / 2, .05, st, bev=.014)
    o.box(1.2, .14, .18, 0, T - .06, .055, st, bev=.014); o.box(.92, 1.98, .06, 0, 1.0, .075, 0x6c6c6c, bev=0)
    for x in (-.4, .4): o.box(.12, 1.96, .05, x, 1.0, .115, g, bev=.007)
    for y, h in ((.11, .2), (.92, .13), (1.3, .1), (1.92, .12)): o.box(.72, h, .05, 0, y, .115, g, bev=.007)
    for x in (-.17, .17): o.box(.26, .58, .035, x, .53, .108, g, bev=.022, seg=2)
    o.box(.05, .7, .05, 0, .54, .115, g, bev=.007); o.box(.7, .5, .012, 0, 1.6, .108, 0x20282e, bev=0)
    for x in (-.115, .115): o.box(.022, .5, .02, x, 1.6, .12, g, bev=.004)
    o.box(.05, .24, .012, .4, 1.05, .143, 0xd8d8d8, bev=.005); o.rohr([(.4, 1.1, .14), (.4, 1.1, .19), (.33, 1.1, .2), (.26, 1.1, .195)], .012, 0xdddddd, 8, 4); o.box(.74, .16, .006, 0, .1, .142, 0xb8b8b8, bev=0)
    return schatten(o.ohne(hinten), .3, boden=-.01, wand=.0, k=1.)
raus('tuer', tuer(), (1, 2.1, 1))
def tor():
    o = Obj(); g = 0x999999; o.box(2.52, 2.1, .05, 0, 1.05, .075, 0x6a6a6a, bev=0)
    for k in range(4):
        o.box(2.46, .515, .03, 0, .262 + k * .525, .108, g, bev=.012)
        for i in range(5): o.box(.4, .33, .02, (i - 2) * .485, .262 + k * .525, .12, g, bev=.012, seg=1)
    for x in (-1.25, 1.25): o.box(.06, 2.1, .09, x, 1.05, .09, 0xb5b5b5, bev=.006)
    o.box(2.56, .06, .1, 0, 2.08, .09, 0xb5b5b5, bev=.006); o.box(.14, .03, .035, 0, .42, .145, 0x3a3a3a, bev=.008); return schatten(o.ohne(hinten), .3, boden=-.01, k=1.)
raus('tor', tor(), (2.5, 2.1, 1))
def scheune():
    o = Obj(); T = 2.6; W = 3.0; o.box(W, T, .04, 0, T / 2, .08, 0x3a3a3a, bev=0); n = 16
    for k in range(n):
        x = (-.5 + (k + .5) / n) * W; h = T - R.uniform(0, .02); g = int(0x99 * R.uniform(.84, 1.1)); o.box(W / n - .012, h, .03, x, h / 2, .112 + R.uniform(-.003, .003), g * 0x10101, bev=.004, seg=1)
    for s in (-1, 1):
        for y in (.35, 2.2): o.box(W / 2 - .1, .15, .035, s * W / 4, y, .143, 0x808080, bev=.006); o.box(.62, .045, .012, s * (W / 2 - .34), y, .166, 0x222222, bev=.004)
        l = math.hypot(W / 2 - .3, 1.7); o.box(l, .13, .034, s * W / 4, 1.275, .142, 0x808080, rot=(0, 0, s * math.atan2(1.7, W / 2 - .3)), bev=.006)
    o.box(.02, T, .02, 0, T / 2, .13, 0x111111, bev=0); o.rohr([(.09, 1.15, .15), (.09, 1.18, .19), (.09, 1.32, .19), (.09, 1.35, .15)], .011, 0x222222, 8, 4); return schatten(o.ohne(hinten), .3, boden=-.01, k=1.)
raus('scheune', scheune(), (3.0, 2.6, 1))
# ---------- Laterne ----------
def laterne():
    o = Obj(); E = 0x24282a; K = [(.17, 0), (.17, .05), (.155, .07), (.155, .3), (.165, .32), (.165, .36), (.13, .4), (.1, .46), (.115, .5), (.115, .53), (.085, .58)]
    o.lathe(K, 16, E); o.lathe([(.075, .56), (.062, 1.1), (.05, 2.55)], 20, E, rad=lambda k, h: 1 if k % 2 else .84, sharp=20)
    for y in (1.15, 2.5): o.lathe([(.05, y - .05), (.08, y - .03), (.088, y), (.08, y + .03), (.05, y + .05)], 16, E)
    o.lathe([(.048, 2.55), (.036, 2.72), (.034, 2.95), (.05, 3.0), (.062, 3.03), (.05, 3.06), (.1, 3.1), (.15, 3.13), (.155, 3.155), (.0, 3.16)], 16, E)
    o.rohr([(-.27, 2.78, 0), (.27, 2.78, 0)], .013, E, 8, 0)
    for s in (-1, 1): o.lathe([(0, -.028), (.02, -.02), (.028, 0), (.02, .02), (0, .028)], 8, E, s * .28, 2.78, 0); o.rohr([(s * .04, 2.6, 0), (s * .13, 2.62, 0), (s * .15, 2.72, 0), (s * .09, 2.76, 0)], .008, E, 6, 5)
    for k in range(6):
        a = k * TAU / 6; s, c = math.sin(a), math.cos(a); o.rohr([(s * .13, 3.15, c * .13), (s * .185, 3.56, c * .185)], .0085, E, 6, 0)
        b = (k + 1) * TAU / 6
        for r, y in ((.13, 3.16), (.185, 3.56)): o.rohr([(s * r, y, c * r), (math.sin(b) * r, y, math.cos(b) * r)], .009, E, 6, 0)
    o.lathe([(.235, 3.55), (.24, 3.565), (.19, 3.62), (.13, 3.72), (.085, 3.78), (.085, 3.81), (.095, 3.82), (.07, 3.86), (.03, 3.88), (.022, 3.92), (.038, 3.95), (.022, 3.98), (.008, 4.03), (0, 4.08)], 6, E, sharp=25); return schatten(o, .5, boden=0., k=.9)
raus('laterne', laterne())
# ---------- Bank ----------
def bank():
    o = Obj(); G = 0x2f3336; H = [0x8f6238, 0x86592f, 0x94683e, 0x895d34, 0x90643b, 0x835730, 0x8c6036]
    for k, z in enumerate((.17, .075, -.02, -.115)): o.box(1.74, .034, .085, 0, .455 - (.012 if k in (1, 2) else 0), z, H[k], bev=.011, stoer=.0015, teil=.45)
    for k, (y, z) in enumerate(((.58, -.185), (.69, -.212), (.8, -.243))): o.box(1.74, .085, .03, 0, y, z, H[4 + k], rot=(-.25, 0, 0), bev=.011, stoer=.0015, teil=.45)
    for x in (-.66, .66):
        o.rohr([(x, 0, .2), (x, .16, .17), (x, .34, .2), (x, .43, .17)], .02, G, 6, 5); o.rohr([(x, 0, -.27), (x, .2, -.17), (x, .43, -.15), (x, .62, -.215), (x, .87, -.285)], .02, G, 6, 5)
        o.rohr([(x, .425, .2), (x, .428, .0), (x, .425, -.16)], .016, G, 8, 4); o.rohr([(x, .16, .165), (x, .24, .0), (x, .2, -.17)], .012, G, 6, 5)
        o.rohr([(x, .44, .2), (x, .56, .235), (x, .65, .2), (x, .665, .05), (x, .66, -.1), (x, .7, -.23)], .017, G, 6, 5)
        for z in (.2, -.27): o.lathe([(.035, 0), (.035, .012), (.022, .02)], 10, G, x, 0, z)
        for z in (.17, -.115): o.lathe([(.009, 0), (.006, .004), (0, .005)], 6, 0x9a9a9a, x, .472, z)
    return schatten(o, .4, boden=0., k=1.)
raus('bank', bank())
def kuebel():
    o = Obj(); T = 0xb06a48; o.lathe([(.3, 0), (.315, .015), (.325, .06), (.375, .3), (.392, .4), (.4, .41), (.402, .43), (.394, .445), (.41, .5), (.455, .505), (.468, .52), (.468, .575), (.455, .59), (.415, .59), (.4, .575), (.395, .52)], 32, T, sharp=50)
    for a in range(8): b = a * TAU / 8; o.lathe([(0, -.03), (.03, -.02), (.04, 0), (.03, .02), (0, .03)], 8, T, math.sin(b) * .372, .3, math.cos(b) * .372)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=24, radius=.4); o.add(bm, 0x3b2a1c, mat=Matrix.Translation((0, .55, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')); return schatten(o, .35, boden=0., k=.95)
raus('kuebel', kuebel())
# ---------- Steintrog Hauptstraße: 4,2 x 0,95 m ----------
def trog():
    bm = bmesh.new(); w, d, H, U, t = 2.1, .475, .59, .5, .14
    def ring(a, b, r, y, n=5):
        P = []
        for cx, cz, q in ((a - r, b - r, 0), (r - a, b - r, 1), (r - a, r - b, 2), (a - r, r - b, 3)):
            for i in range(n + 1): v = (q + i / n) * TAU / 4; P.append((cx + math.cos(v) * r, y, cz + math.sin(v) * r))
        L = []                                     # lange Seiten unterteilen
        for i, p in enumerate(P):
            q = P[(i + 1) % len(P)]; m = 1 if i % (n + 1) != n else 44 if i // (n + 1) in (0, 2) else 8; L += [tuple(a + (b - a) * k / m for a, b in zip(p, q)) for k in range(m)]
        return [bm.verts.new(p) for p in L]
    A = [ring(w - e, d - e, .09, y) for e, y in ((.0, -U), (.0, -.1), (.0, .05), (.0, .18), (.0, .32), (.0, .44), (.004, H - .045), (.016, H - .015), (.04, H))]
    for a, b in zip(A, A[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new([a[i], a[j], b[j], b[i]])
    B = [ring(w - t + e, d - t + e, .07, y) for e, y in ((.03, H), (.008, H - .012), (0, H - .04), (-.01, .4), (-.03, .25), (-.06, .13))]
    for a, b in zip(B, B[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(B[-1])
    for i in range(len(B[0])): j = (i + 1) % len(B[0]); bm.faces.new([A[-1][i], A[-1][j], B[0][j], B[0][i]])
    for v in bm.verts:                             # von Hand behauen, Rand ausgetreten
        p = v.co.copy(); n = noise.noise(p * 3.1) * .009 + noise.noise(p * 11) * .0045
        o_ = Vector((p.x / w, 0, p.z / d)); k = Vector((0, 0, 1 if p.z > 0 else -1)) if abs(p.x) < w - .1 else Vector((1 if p.x > 0 else -1, 0, 0)); v.co += k * n
        if p.y > .5: v.co.y += noise.noise(Vector((p.x * 1.7, 3, p.z * 2))) * .011 - .012 * math.exp(-(p.x / .5) ** 2) * (p.z > 0)
    o = Obj(); o.add(bm, 0xffffff, sharp=60)
    # Brunnenstock mit Sockel, Gesims und Auslauf-Rosette
    z0 = -d - .33; P = [(-.2, .0), (-.2, 1.1)] + [(-.2 * math.cos(a), 1.1 + .24 * math.sin(a)) for a in [i * math.pi / 14 for i in range(1, 14)]] + [(.2, 1.1), (.2, 0)]
    o.ext(P[::-1], .3, 0xffffff, .02, Matrix.Translation((0, -.1, z0)), teil=.16, seg=3, stoer=.007); o.box(.56, .55, .42, 0, -.12, z0 + .13, 0xffffff, bev=.025, seg=3, teil=.16, stoer=.008); o.box(.46, .07, .36, 0, .98, z0 + .15, 0xffffff, bev=.02, seg=3, stoer=.005)
    return schatten(o, .7, n=110, boden=0., k=1.)
raus('trog', trog())
# ---------- Kirchturm und Weinberghaus: vorhandene Teile veredeln ----------
D = json.load(open(S + '/teile.json'))
for name, teil in (('kirchturm', .8), ('weinberghaus', .4)):
    o = Obj()
    for q in D[name]['L']:
        bm = bmesh.new(); V = [bm.verts.new(q['p'][i:i + 3]) for i in range(0, len(q['p']), 3)]; I = q['i'] or list(range(len(V)))
        for i in range(0, len(I), 3):
            try: bm.faces.new([V[j] for j in I[i:i + 3]])
            except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts, edges=bm.edges)
        co = np.array([v.co for v in bm.verts]); dim = sorted(e.calc_length() for e in bm.edges)[0]; gr = np.ptp(co, 0).max(); stein = q['c'][0] > .3 and q['c'][2] < .35 and len(D[name]['L']) > 200
        o.add(bm, q['c'], bev=min(.02 if stein else .01, dim * .3), seg=1 if dim < .1 or gr < .3 else 2, teil=(.17 if name == 'weinberghaus' and sum(q['c']) > 1.8 and gr > 2.5 else teil) if gr > teil else 0)
    schatten(o, .9, n=56, boden=0., extra=[(q['p'], q['i']) for q in D[name]['occ']], k=.95); raus(name, o)
json.dump(RES, open(OUT, 'w'), separators=(',', ':')); print('Datei', len(json.dumps(RES)))
# Kontrollbild
import os
sc = bpy.context.scene
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
pos = dict(fenster=(0, 2.6, 0), gewaende=(0, 2.6, 0), laden=(0, 2.6, 0), tuer=(1.9, 1.7, 0), tor=(3.9, 1.7, 0), scheune=(6.8, 1.7, 0), laterne=(5.2, -3.1, 0), bank=(3.6, -1, 0), kuebel=(1.7, -1, 0), trog=(.2, .15, 1.2), weinberghaus=(-3.8, -.6, -2)); sk = dict(fenster=(1, 1.3, 1), gewaende=(1, 1.3, 1), laden=(1, 1.3, 1), tuer=(1, 2.1, 1), tor=(2.5, 2.1, 1), scheune=(3, 2.6, 1))
ma = bpy.data.materials.new('m'); ma.use_nodes = True; nt = ma.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
for n, p in pos.items():
    r = RES[n]; A = np.frombuffer(base64.b64decode(r['p']), '<i2').reshape(-1, 3) / 32767 * r['g'] * np.array(sk.get(n, (1, 1, 1))); I = np.frombuffer(base64.b64decode(r['i']), '<u2' if r['n'] < 65536 else '<u4').reshape(-1, 3); C = (np.frombuffer(base64.b64decode(r['c']), 'u1').reshape(-1, 3) / 255) ** 2
    me = bpy.data.meshes.new(n); me.from_pydata([(a[0], -a[2], a[1]) for a in A.tolist()], [], I.tolist()); k = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); k.data.foreach_set('color', np.c_[C, np.ones(len(C))].ravel()); me.normals_split_custom_set_from_vertices([(a[0], -a[2], a[1]) for a in (np.frombuffer(base64.b64decode(r['nn']), 'i1').reshape(-1, 3) / 127).tolist()]); me.materials.append(ma); q = bpy.data.objects.new(n, me); q.location = (p[0], -p[2], p[1]); sc.collection.objects.link(q)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 14.5; cam.location = (2.2 + 4, -20, 6.5); cam.rotation_euler = (Vector((2, 0, 1.4)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(cam); sc.camera = cam
l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3; l.rotation_euler = (.8, .3, .5); sc.collection.objects.link(l); sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .75, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 900; sc.render.resolution_y = 540; sc.render.filepath = S + '/modell.png'; bpy.ops.render.render(write_still=True)
