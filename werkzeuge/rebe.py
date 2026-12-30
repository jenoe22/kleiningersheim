# Rebstock-Karte aus Blattfotos (ambientCG LeafSet029, CC0): Pfahl, Drähte, Stamm, Laub, Trauben
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from scipy import ndimage as nd
d, out = sys.argv[1:3]; rng = np.random.default_rng(4); R = lambda a, b: rng.uniform(a, b); W = 1024
c = np.asarray(Image.open(d + '/LeafSet029_1K-JPG_Color.jpg').convert('RGB'), float) / 255; a = np.asarray(Image.open(d + '/LeafSet029_1K-JPG_Opacity.jpg').convert('L'))
l = c ** 2.2; g = l @ [.3, .6, .1]; l = (l * .7 + g[..., None] * .3) * [1.9, 1.75, 2.1]; c = np.uint8(np.clip(l, 0, 1) ** (1 / 2.2) * 255); L = Image.fromarray(np.dstack([c, a]), 'RGBA')
lb, n = nd.label(a > 128); B = [s for i, s in enumerate(nd.find_objects(lb)) if (lb[s] == i + 1).sum() > 3000]
blatt = [L.crop((s[1].start - 4, s[0].start - 4, s[1].stop + 4, s[0].stop + 4)) for s in B]; blatt.sort(key=lambda q:-(lambda p:(p[...,1]-p[...,0])[p[...,3]>200].mean())(np.asarray(q,float))); print(len(blatt))
im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); dr.rectangle((500, 50, 526, W), fill=(132, 116, 94, 255))
for k in range(9): x = 501 + k * 3; dr.line((x, 50, x, W), fill=tuple(int(v * R(.75, 1.1)) for v in (132, 116, 94)) + (255,))
for y in (240, 460, 660): dr.line((0, y, W, y), fill=(140, 143, 140, 255), width=5)
P = [(572, W), (548, 930), (590, 850), (564, 690)]; T = np.linspace(0, 1, 40)
Q = [tuple(sum(b * np.array(p) for b, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), P))) for t in T]; dr.line(Q, fill=(78, 62, 46, 255), width=30, joint='curve'); dr.line([(q[0] - 7, q[1]) for q in Q], fill=(108, 88, 66, 255), width=8)
for e in (-1, 1): dr.line([(564, 700), (564 + e * 180, 650), (564 + e * 460, 668)], fill=(84, 68, 50, 255), width=13, joint='curve')
def leg(s, x, y):
    for X in (x - W, x, x + W):
        if X < W and X + s.width > 0: im.alpha_composite(s.crop((max(0, -X), max(0, -y), min(s.width, W - X), min(s.height, W - y))), (max(0, X), max(0, y)))
def beere(x, y):
    n = 44; t = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(*t); h = np.clip(1 - np.hypot(t[0] + .35, t[1] + .35) * 1.1, 0, 1); k = np.array([42, 32, 74]) * (1.05 - .5 * r[..., None]) + h[..., None] ** 2 * [120, 118, 140]
    s = Image.fromarray(np.uint8(np.clip(np.dstack([k, (r < .94) * 255]), 0, 255)), 'RGBA').resize((23, 23), Image.LANCZOS); leg(s, int(x), int(y))
N = 380
for i in range(N):
    t = i / N; q = blatt[int(rng.integers(7))] if rng.random() < .94 else blatt[-1 - int(rng.integers(2))]; s = R(66, 112); y = 62 + rng.random() ** .85 * 640
    q = q.resize((int(s * .95), int(s * 1.12)), Image.LANCZOS).rotate(-90 + R(-70, 70) if rng.random() < .8 else R(0, 360), expand=True, resample=Image.BICUBIC); f = .42 + .68 * t * R(.85, 1.12)
    p = np.asarray(q, float).copy(); p[..., :3] *= [f * R(.9, 1.12), f, f * R(.7, 1)]; q = Image.fromarray(np.uint8(np.clip(p, 0, 255)), 'RGBA')
    x = int(R(0, W)); sh = Image.new('RGBA', q.size, (12, 20, 6, 0)); sh.putalpha(q.getchannel('A').point(lambda v: v * .45)); y = int(y - s / 2)
    if i > 40:                                   # Schatten nur auf vorhandenes Laub
        m = im.copy(); leg(sh, x + 5, y + 8); A = m.getchannel('A'); im.putalpha(A)
    leg(q, x, y)
    if i == int(N * .72):
        for k in range(10):
            X, Y = R(20, W - 20), R(600, 710)
            for b in range(34): u = b / 34; beere(X + R(-30, 30) * (1 - u * .75), Y + u * 100)
a = np.array(im); ix = nd.distance_transform_edt(a[..., 3] < 200, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][tuple(ix)]
v = Image.new('RGB', (W, W), (120, 160, 210)); v.paste(Image.fromarray(a, 'RGBA'), mask=Image.fromarray(a[..., 3])); v.resize((640, 640)).save(sys.argv[3])
Image.fromarray(a[::-1].copy(), 'RGBA').save(out, quality=66, alpha_quality=50, method=5, exact=True)
