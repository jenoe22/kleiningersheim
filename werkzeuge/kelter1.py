import sys; sys.path.insert(0, sys.argv[1]); F = sys.argv[1] + '/roh/fotos'
from entz import *; from PIL import Image
im = Image.open(F + '/d/kelter.jpg').convert('RGB'); k = lambda x, y: (400 + x * 1.3354, 1650 + y * 1.3354); g = lambda x, y: (x * 1.736, y * 1.736)
hor = [(k(137,118), k(611,160)), (k(177,165), k(558,195)), (k(120,603), k(517,613)), (k(580,590), k(1200,600)), (k(2103,617), k(2480,628)), (k(1560,708), k(2030,716)), (g(0,567), g(2150,905)), (k(1590,200), k(2018,240))]
ver = [(k(137,118), k(60,600)), (k(611,160), k(574,590)), (k(177,165), k(120,603)), (k(558,195), k(517,613)), (k(1788,30), k(1800,712)), (k(2083,330), k(2095,600)), (k(2540,80), k(2560,600))]
E = Ebene(3840, 2880, hor, ver, f0=.8, start=(.2, 0, 0)); sort_kanten(E)
# Wandlaenge 14,55 m; rechte Ecke u=14.55. Massstab: Traufe-Boden
E.anker(k(2552,620), (14.55, 0), mass=(k(2552,620), g(2150,905), 4.1))
for n, p in dict(torl=k(1560,708), torr=k(2030,716), torob=k(1788,20), fl=k(120,603), fr=k(517,613), fo=k(177,165), traufeL=g(0,567), traufeR=g(2150,905), sock=k(580,590)).items(): print(n, np.round(E.uv([p])[0], 2))
Image.fromarray(E.karte(im, 0, 15, -2, 5.6, 100)).save(F + '/kelter_e.png')
