import sys, numpy as np; S = sys.argv[1]; sys.path.insert(0, S); D = np.load(S + '/geo/dgm.npy', mmap_mode='r'); M = np.load(S + '/geo/dom.npy', mmap_mode='r'); H = lambda x, z: float(D[int(5424700 - z - 5422000), int(x + 3600)])
for n, xs, zs in (('H30', range(-12, 3, 2), range(64, 84, 2)), ('Rat/39', range(54, 84, 3), range(72, 82, 1)), ('Back', range(74, 92, 2), range(86, 104, 1))):
    print(n, 'x', list(xs)); [print(z, ' '.join('%.1f' % H(x, z) for x in xs)) for z in zs]
import pickle; from entz import *; Z = pickle.load(open(S + '/roh/fotos/e/ebenen.pkl', 'rb')); b = lambda x, y: (600 + 1.5 * x, 1600 + 1.5 * y)
def E(k): e = Ebene.__new__(Ebene); e.__dict__.update(Z[k]); return e
for k in ('h30', 'h30v'): print(k, {n: E(k).uv([b(*p)])[0].round(2).tolist() for n, p in dict(tuer_unten=(905, 800), tuer_ol=(885, 490), tuer_or=(1005, 480), eckunten=(1095, 940), stufe_ul=(680, 1060), stufe_ol=(765, 820), stufe_or=(1010, 830), stufe_ur=(960, 1085), dachnase=(490, 170), dachtraufe=(1060, 440)).items()})
print('DOM Form', M.shape)
