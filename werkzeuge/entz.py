"""Entzerrt eine ebene Fassade: Kamera (Brennweite, Drehung, Verzeichnung) aus waagrechten und senkrechten Kanten."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import map_coordinates
class Ebene:
    def __init__(s, W, H, hor, ver, f0=1.0, start=(0, 0, 0), dist=True, mitte=(.5, .5), fix_f=None):
        s.W, s.H = W, H; s.c = np.array([W * mitte[0], H * mitte[1]]); s.n = max(W, H)
        A = [np.array(l, float) for l in hor]; B = [np.array(l, float) for l in ver]
        def res(q):
            s.setz(q if fix_f is None else np.r_[fix_f, q[1:]]); r = []
            for L, ax in ((A, s.U), (B, s.V)):
                for l in L:
                    p = s.strahl(l); k = np.cross(p[0], p[-1]); k /= np.linalg.norm(k); r.append(k @ ax * 100)
            return np.r_[r, q[4] * (4 if dist else 1e4), (q[0] - f0) * .3]
        g = least_squares(res, [f0, *start, 0], x_scale=[1, .3, .3, .3, .05]); s.q = g.x if fix_f is None else np.r_[fix_f, g.x[1:]]; s.setz(s.q); s.rest = res(g.x)[:-2]; s.a = np.array([1., 0, 0])   # Massstab, u0, v0
    def setz(s, q): s.f, s.k = q[0], q[4]; M = Ro.from_rotvec(q[1:4]).as_matrix(); s.U, s.V, s.N = M[:, 0], M[:, 1], M[:, 2]
    def strahl(s, p):                                # Bild -> Blickstrahl (y nach oben)
        q = (np.atleast_2d(p) - s.c) / s.n; r2 = (q ** 2).sum(1, keepdims=True); q = q * (1 + s.k * r2); return np.c_[q[:, 0], -q[:, 1], np.full(len(q), -s.f)]
    def uv(s, p): r = s.strahl(p); X = r / -(r @ s.N)[:, None]; return np.c_[X @ s.U, X @ s.V] * s.a[0] + s.a[1:]
    def anker(s, p1, w1, p2=None, w2=None, mass=None):
        """p1 -> (u,v); Massstab aus p2->(u,v) oder mass=(pa,pb,Laenge)"""
        s.a = np.array([1., 0, 0])
        if mass: a, b = s.uv([mass[0], mass[1]]); s.a[0] = mass[2] / np.linalg.norm(a - b)
        elif w2 is not None: a, b = s.uv([p1, p2]); s.a[0] = np.linalg.norm(np.subtract(w1, w2)) / np.linalg.norm(a - b)
        s.a[1:] = np.array(w1) - s.uv([p1])[0]; return s
    def bild(s, uv):
        X = (np.asarray(uv) - s.a[1:]) / s.a[0]; P = X[:, :1] * s.U + X[:, 1:] * s.V - s.N; q = np.c_[P[:, 0], -P[:, 1]] / -P[:, 2:] * s.f; z = q.copy()
        for _ in range(6): z = q / (1 + s.k * (z ** 2).sum(1, keepdims=True))
        return z * s.n + s.c
    def karte(s, im, u0, u1, v0, v1, ppm):
        w, h = round((u1 - u0) * ppm), round((v1 - v0) * ppm); U, V = np.meshgrid(u0 + (np.arange(w) + .5) / ppm, v1 - (np.arange(h) + .5) / ppm); p = s.bild(np.c_[U.ravel(), V.ravel()])
        a = np.asarray(im, float); o = np.stack([map_coordinates(a[..., k], [p[:, 1], p[:, 0]], order=1, mode='constant', cval=0) for k in range(3)], -1).reshape(h, w, 3); return np.uint8(np.clip(o, 0, 255))
def sort_kanten(E):  # Kontrollausgabe
    print('f %.2f  k %.3f  Rest' % (E.f, E.k), np.round(E.rest, 2), 'Neigung', np.round(np.degrees(np.arctan2(E.N[0], E.N[2])), 1))
class Paar(Ebene):
    """Zwei rechtwinklige Fassaden einer Aufnahme; links: u nach rechts = U, rechts: u nach rechts = -N_links"""
    def __init__(s, W, H, hl, hr, ver, f0=.9, yaw=-.8, mitte=(.5, .5), kfest=True, ffest=0):
        s.W, s.H, s.n = W, H, max(W, H); s.c = np.array([W * mitte[0], H * mitte[1]]); s.a = np.array([1., 0, 0])
        def res(q):
            s.setz(np.r_[ffest or q[0], q[1:]]); r = []
            for L, ax in ((hl, s.U), (hr, s.N), (ver, s.V)):
                for l in L: p = s.strahl(np.array(l, float)); k = np.cross(p[0], p[-1]); r.append(k @ ax / np.linalg.norm(k) * 100)
            return np.r_[r, (q[0] - f0) * .5, q[4] * (1e4 if kfest else 4)]
        best = None
        for y in (yaw, yaw - .3, yaw + .3):
            g = least_squares(res, [f0, 0, y, 0, 0], x_scale=[1, .3, .3, .3, .05])
            if best is None or g.cost < best.cost: best = g
        s.q = np.r_[ffest or best.x[0], best.x[1:]]; s.setz(s.q); s.rest = res(best.x)[:-2]
    def seite(s, rechts=False):
        e = Ebene.__new__(Ebene); e.__dict__.update({k: v for k, v in s.__dict__.items()}); e.a = np.array([1., 0, 0])
        if rechts: e.U, e.N = -s.N, s.U
        return e
