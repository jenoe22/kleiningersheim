"""Nordgiebel Schlossstr. 32: Foto geradegerichtet, Balken/Putz nach Helligkeit getrennt und nachgeschaerft."""
import sys; S = sys.argv[1]; sys.path.insert(0, S); SITE = sys.argv[2]; F = S + '/roh/fotos'
from fassade import *
HZ, PZ = SITE + '/tex/holz.webp', SITE + '/tex/putz.webp'
src = f01(Image.open(F + '/f_n.png')); pn = 130; U1, V0, V1 = 13.87, -.4, 15.1
w, h = int(U1 * pn), int((V1 - V0) * pn); u, v = np.meshgrid((np.arange(w) + .5) / pn, V1 - (np.arange(h) + .5) / pn)
# Giebel: Achse wandert im Foto mit der Hoehe, in Wirklichkeit steht sie bei 8.25
ax = 9.1 + (v - 7.8) * .125; s = 1.12; us = np.where(v > 6.22, ax + (u - 8.25) / s, u)
half = (14.9 - v) * .735 + .02; li = (v > 6.3) & (u < 8.25 - half + .75); um = np.where(li, ax + ((2 * 8.25 - u) - 8.25) / s, us)
def hol(uu, vv): return np.clip(np.stack([nd.map_coordinates(src[..., c], [(14 - vv) * 110, (uu + .5) * 110], order=3, mode='nearest') for c in range(3)], -1), 0, 1)
a = hol(um, np.minimum(v, 13.95))
l = a.mean(-1); sm = G(l, pn * .012)
hi = G(nd.percentile_filter(sm[::4, ::4], 88, size=int(pn * .9 / 4)), 6); lo = G(nd.percentile_filter(sm[::4, ::4], 15, size=int(pn * .9 / 4)), 6)
z = lambda q: nd.zoom(q, (h / q.shape[0], w / q.shape[1]), order=1)[:h, :w]
hi, lo = z(hi), z(lo); t = lo + (hi - lo) * .55; hell = G((sm - t) / (hi - lo + .05), pn * .018)
blau = G(a[..., 2] - a[..., 0], pn * .03) > .035             # Laeden, Scheiben
gab = v > 3.24
for q in [(85,1218,220,1384),(550,1228,665,1388),(852,1232,967,1392),(1305,1242,1400,1398),(1594,1248,1682,1402),(990,515,1140,690),(755,865,885,1025),(1270,880,1390,1040)]: gab[q[1]:q[3], q[0]:q[2]] = False
weiss = 1 / (1 + np.exp(-hell * 38)); m = weiss[..., None]
hz, pz = kachel(HZ, h, w, pn, 1.1)[..., None], kachel(PZ, h, w, pn, 1.6)[..., None]
holz = np.array([.40, .185, .155]) * (.72 + .28 * hz) * np.clip(l / (G(l, pn * .08) + .02), .75, 1.25)[..., None]; putz = np.array([.89, .875, .835]) * (.75 + .25 * pz)
neu = holz * (1 - m) + putz * m; k = .62 * (gab & ~blau); k = G(k.astype(float), 2)[..., None]; o = scharf(a, 1.5, .8) * (1 - k) + neu * k
Image.fromarray(np.uint8(np.clip(o, 0, 1) * 255)).save(F + '/t_n.png'); np.save(F + '/a_n.npy', o.astype('f4'))
