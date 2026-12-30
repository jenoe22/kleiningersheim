"""Rasterdaten laden und als .npy cachen (Hoehen, nDSM, OSM-Vektoren)."""
import sys, glob, json, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
G = sys.argv[1]
def tile(f):
    a = np.fromfile(f, sep=' ').reshape(-1, 3)
    e0 = int(a[:, 0].min() // 1000 * 1000); n0 = int(a[:, 1].min() // 1000 * 1000)
    h = np.full((1000, 1000), np.nan, np.float32)
    h[(a[:, 1] - n0).astype(int), (a[:, 0] - e0).astype(int)] = a[:, 2]
    return e0, n0, h            # Zeile 0 = Sueden
if __name__ == '__main__':
    fs = glob.glob(G + '/dgm1_*/**/*.xyz', recursive=True)
    D = np.full((6000, 6000), np.nan, np.float32)      # E 511000.. N 5422000..
    with ProcessPoolExecutor(6) as ex:
        for e, n, h in ex.map(tile, fs):
            D[n-5422000:n-5421000, e-511000:e-510000] = h
    print('dgm nan', np.isnan(D).mean(), np.nanmin(D), np.nanmax(D))
    np.save(G + '/dgm.npy', D)
    S = np.full((2000, 4000), np.nan, np.float32)      # E 513000.. N 5424000..
    for f in glob.glob(G + '/dom1_*/**/*.tif', recursive=True):
        p = os.path.basename(f).split('_'); e, n = int(p[2])*1000, int(p[3])*1000
        S[n-5424000:n-5423000, e-513000:e-512000] = np.array(Image.open(f))[::-1]
    np.save(G + '/dom.npy', S); print('dom nan', np.isnan(S).mean())
