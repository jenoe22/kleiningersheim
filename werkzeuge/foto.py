# Fototexturen: Farbe normiert, Hoehe als Graubild
import sys,os,glob,io,numpy as np
from PIL import Image,ImageFilter
from concurrent.futures import ThreadPoolExecutor
r,o=sys.argv[1:3];os.makedirs(o+'/tex',exist_ok=True)
L=lambda a:(a/255.)**2.2
S=lambda a:np.clip(a,0,1)**(1/2.2)*255
def rd(d,n):
    p=glob.glob(f'{r}/tex/{d}/{n}.jpg')+glob.glob(f'{r}/tex/{d}/*{dict(diff="Color",disp="Displacement",ao="AmbientOcclusion")[n]}.jpg')
    return Image.open(p[0])
def hoehe(d,sz):
    h=np.asarray(rd(d,'disp').convert('L').resize((sz,sz),Image.LANCZOS),float);a,b=np.percentile(h,[.5,99.5]);return np.clip((h-a)/(b-a+1e-6),0,1)*255
def farbe(d,sz,ao=.6,norm=None,hue=1,flat=.0):
    c=L(np.asarray(rd(d,'diff').convert('RGB').resize((sz,sz),Image.LANCZOS),float));A=np.asarray(rd(d,'ao').convert('L').resize((sz,sz),Image.LANCZOS),float)/255
    c*=(1-ao+ao*A)[...,None]
    if flat:      # grossflaechige Helligkeitsflecken daempfen, damit die Kachelung nicht auffaellt
        l=c.mean(2);f=np.fft.fft2(l);y=np.fft.fftfreq(sz)[:,None]*sz;x=np.fft.fftfreq(sz)[None]*sz;g=np.real(np.fft.ifft2(f*np.exp(-(x*x+y*y)/18.)));c*=(1-flat+flat*l.mean()/np.maximum(g,1e-3))[...,None]
    if norm:
        m=c.mean((0,1));l=c@[.3,.6,.1];c=(c/m*hue+(l/l.mean())[...,None]*(1-hue))*norm
    return S(c)
def sv(n,a,q): Image.fromarray(np.uint8(np.round(a))).save(f'{o}/tex/{n}.webp',quality=q,method=5);return n,os.path.getsize(f'{o}/tex/{n}.webp')
J=[]
B=['asphalt_04','cobblestone_floor_08','pavement_03','gravel_floor_02','Grass004','brown_mud_dry','leaves_forest_ground']
def boden(i):
    d=B[i];return [sv(f'b{i}',farbe(d,1024,.7,flat=.75),[62,66,64,50,50,56,58][i]),sv(f'b{i}h',hoehe(d,512),70)]
def mauer(_): return [sv('mauer',farbe('castle_wall_slates',1024,.8,flat=.6),70),sv('mauerh',hoehe('castle_wall_slates',512),72)]
def dach(_):
    return [sv('pfanne',farbe('roof_09',1024,.8,.42,.5,.6),66),sv('pfanneh',hoehe('roof_09',512),76),sv('biber',farbe('clay_roof_tiles_03',1024,.8,.42,.45,.5),66),sv('biberh',hoehe('clay_roof_tiles_03',512),76)]
def rest(_):
    p=farbe('painted_plaster_wall',1024,.5,.45,0)[...,0];g=farbe('grey_plaster_02',1024,.3,.45,0)[...,0];h=hoehe('painted_plaster_wall',1024);print('putz std',p.std(),g.std(),h.std())
    h2=hoehe('grey_plaster_02',1024)
    return [sv('holz',farbe('brown_planks_03',512,.8,.4,.4),70),sv('holzh',hoehe('brown_planks_03',512),72),sv('rinde',farbe('bark_brown_02',512,.8,flat=.4),68),sv('rindeh',hoehe('bark_brown_02',512),72),
            sv('putz',np.stack([p,g,h*.5+h2*.5],2),72)]
with ThreadPoolExecutor(4) as ex:
    R=[ex.submit(boden,i) for i in range(7)]+[ex.submit(f,0) for f in (mauer,dach,rest)]
    t=0
    for x in R:
        for n,b in x.result(): print(n,b);t+=b
print('Summe',t)
