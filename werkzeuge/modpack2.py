import sys,json,io,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
S,o=sys.argv[1:3];b=np.fromfile(S+'/modelle.raw','u1');W=600;n=-(-len(b)//3);H=-(-n//W);q=np.zeros(W*H*3,'u1');q[:len(b)]=b;im=q.reshape(H,W,3);Image.fromarray(im).save(o+'/modelle.webp',lossless=True,quality=100,method=5);assert(np.array(Image.open(o+'/modelle.webp').convert('RGB'))==im).all()
K=json.load(open(S+'/modelle.json'));K['len']=len(b);json.dump(K,open(o+'/modelle.json','w'),separators=(',',':'))
def rand(a,t=100):   # Farbe unter durchsichtigen Stellen auffuellen
    ix=nd.distance_transform_edt(a[...,3]<t,return_distances=False,return_indices=True);a[...,:3]=a[...,:3][tuple(ix)];return a
L=['modelle.webp','modelle.json']
for n in K:
    p=f'{S}/figur/{n}.png'
    if os.path.exists(p): a=rand(np.array(Image.open(p)));Image.fromarray(a,'RGBA').save(f'{o}/tex/f_{n}.webp',quality=74,alpha_quality=60,method=5,exact=True);L.append(f'tex/f_{n}.webp')
a=np.array(Image.open(S+'/auto/atlas.png'));mk=a[:768,:768,3]<128;lb,nn=nd.label(mk);gr=np.bincount(lb.ravel());kl=(gr<260)[lb]&mk;kl=nd.binary_dilation(kl,iterations=2);a[:768,:768][kl]=[238,238,238,255];a[640:670,112:144]=[252,252,252,255];a[116:140,558:584]=[250,250,250,255];Image.fromarray(a,'RGBA').save(o+'/tex/auto.webp',quality=80,alpha_quality=80,method=5,exact=True);L.append('tex/auto.webp')
for n in('laub','tanne'):
    a=rand(np.array(Image.open(f'{S}/back/{n}.png').convert('RGBA')),200);l=(a[...,:3]/255.)**2.2*np.array([6.0,4.3,8.0] if n=='laub' else [4.5,5.7,9.0]);g=l@[.3,.6,.1];br=np.clip((a[...,0]*1.-a[...,1]+3)/8.,0,1)[...,None];l=l*(1-br)+br*(g[...,None]*np.array([.62,.5,.4]));a[...,:3]=np.uint8(np.clip(l,0,1)**(1/2.2)*255);print(n,'Deckung',(a[...,3]>128).mean((0,1)),'Farbe',a[a[...,3]>128][:,:3].mean(0));Image.fromarray(a,'RGBA').save(f'{o}/tex/{n}.webp',quality=66,alpha_quality=50,method=5,exact=True);L.append(f'tex/{n}.webp')
for f in L: print(f,os.path.getsize(o+'/'+f))




