import json, sys, numpy as np; from PIL import Image
O = sys.argv[1]; B = json.load(open(O + '/buildings.json', encoding='utf8')); a = np.asarray(Image.open(O + '/gitter.webp').convert('RGBA')).reshape(-1, 4).astype(int); v = (a[:, 0] | a[:, 1] << 8).astype(np.uint16).astype(np.int16); o = 0; T = {}
for k, n in (('w', 'nw'), ('wu', 'nwu'), ('d', 'nd'), ('du', 'ndu')):
    for i, b in enumerate(B): T[i, k] = v[o:o + (b.get(n) or 0)]; o += b.get(n) or 0
for i in map(int, sys.argv[2:]):
    b = B[i]; c = np.array([b['x'], b['y'], b['z']]); w = T[i, 'w'].reshape(-1, 3) / 100 + c; d = T[i, 'd'].reshape(-1, 3) / 100 + c; print('==', i, 'y', b['y'], 'Dach', d.min(0).round(2), d.max(0).round(2))
    P = b['p'][0]
    for q, r in zip(P, P[1:] + P[:1]):
        q, r = np.array(q), np.array(r); l = np.hypot(*(r - q)); e = (r - q) / l; m = w[:, [0, 2]] - q; s = m @ e; t = np.abs(m @ np.array([-e[1], e[0]])); k = (t < .12) & (s > -.1) & (s < l + .1)
        k = np.repeat(k.reshape(-1, 3).all(1), 3)
        print(q, r, 'L %.2f' % l, sorted({(round(float(x), 1), round(float(y) - b['y'], 2)) for x, y in zip(s[k], w[k, 1])}))
    if len(d) < 500: print('Dachecken', sorted({tuple(x) for x in d.round(1).tolist()})[:60])
o = json.load(open(O + '/openings.json'))['det']
for n in ('ridge', 'chim'): print(n, [q for q in o[n] if (-20 < q[0] < -4 and 66 < q[1] < 83) or (55 < q[0] < 82 and 64 < q[1] < 77)])
