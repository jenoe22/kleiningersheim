# Himmelslicht: wie viel Himmel sieht jeder Punkt zwischen den Haeusern? 512x512x12 Zellen, 1,5 m Raster
import sys,json,base64,numpy as np,time
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S,o=sys.argv[1:3];t0=time.time()
X0,Z0,N,C=-400.,-390.,512,1.5;LV=12;HH=[20*(k/11)**1.6 for k in range(LV)]
g=np.array(Image.open(o+'/h_in.webp').convert('RGB')).astype(float);G=150+g[...,0]+g[...,1]/256
B=json.load(open(S+'/backup_v4/buildings.json'));P=json.load(open(o+'/plants.json'))
F=2;M=N*F;c=C/F;xs=X0+(np.arange(M)+.5)*c;zs=Z0+(np.arange(M)+.5)*c
gr=nd.map_coordinates(G,np.meshgrid((zs+1300)/2,(xs+1000)/2,indexing='ij'),order=1)
top=gr.copy();n=0
for b in B:
    if not b.get('d') or not(X0-30<b['x']<X0+N*C+30 and Z0-30<b['z']<Z0+N*C+30): continue
    p=np.frombuffer(base64.b64decode(b['d']),'<i2').reshape(-1,3,3)/100.+[b['x'],b['y'],b['z']]
    for t in p:
        (ax,ay,az),(bx,by,bz),(cx,cy,cz)=t;d=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
        if abs(d)<.02: continue
        i0,i1=int((min(ax,bx,cx)-X0)/c),int((max(ax,bx,cx)-X0)/c)+1;j0,j1=int((min(az,bz,cz)-Z0)/c),int((max(az,bz,cz)-Z0)/c)+1
        i0,j0=max(i0,0),max(j0,0);i1,j1=min(i1,M),min(j1,M)
        if i0>=i1 or j0>=j1: continue
        X,Z=np.meshgrid(xs[i0:i1],zs[j0:j1]);u=((bz-cz)*(X-cx)+(cx-bx)*(Z-cz))/d;v=((cz-az)*(X-cx)+(ax-cx)*(Z-cz))/d;w=1-u-v
        ok=(u>-.02)&(v>-.02)&(w>-.02);h=u*ay+v*by+w*cy;q=top[j0:j1,i0:i1];q[ok]=np.maximum(q[ok],h[ok]);n+=1
haus=top-gr>1.6
baum=gr.copy()
for t in P['tree']:
    x,z,h,r=t[:4]
    i,j,k=(x-X0)/c,(z-Z0)/c,r/c
    if not(-k<i<M+k and -k<j<M+k): continue
    a,b2,e,f=max(int(i-k),0),min(int(i+k)+1,M),max(int(j-k),0),min(int(j+k)+1,M)
    if a>=b2 or e>=f: continue
    I,J=np.meshgrid(np.arange(a,b2),np.arange(e,f));q=1-((I-i)**2+(J-j)**2)/k**2;ok=q>0;s=baum[e:f,a:b2];gg=gr[e:f,a:b2];s[ok]=np.maximum(s[ok],(gg+h*.45+h*.5*np.sqrt(np.maximum(q,0)))[ok])
print('Dreiecke',n,time.time()-t0,flush=True)
ce=np.arange(N)*F+F//2;g0=gr[np.ix_(ce,ce)]
D=[1,1.7,2.6,3.7,5,6.7,9,12,16,21,28,37];A=16;out=np.zeros((LV,N,N),'f4')
J,I=np.meshgrid(ce,ce,indexing='ij')
for a in range(A):
    ca,sa=np.cos(a*2*np.pi/A+.1),np.sin(a*2*np.pi/A+.1)
    T=[];U=[]
    for d in D:
        jj=np.clip(np.rint(J+sa*d/c).astype(int),0,M-1);ii=np.clip(np.rint(I+ca*d/c).astype(int),0,M-1);T.append((top[jj,ii]-g0)/d);U.append((baum[jj,ii]-g0)/d)
    for k,h in enumerate(HH):
        m=np.full((N,N),0.,'f4');v=m.copy()
        for d,t,u in zip(D,T,U): np.maximum(m,t-h/d,out=m);np.maximum(v,u-h/d,out=v)
        s1=m/np.sqrt(1+m*m);s2=np.maximum(v/np.sqrt(1+v*v),s1);out[k]+=(1-s1-.45*(s2-s1))/A
print('Strahlen',time.time()-t0,flush=True)
hc=haus[np.ix_(ce,ce)];th=(top-gr)[np.ix_(ce,ce)];Z=[]
for k,h in enumerate(HH):
    innen=hc&(th>h+.3);ix=nd.distance_transform_edt(innen,return_distances=False,return_indices=True);q=out[k][tuple(ix)];Z.append(nd.gaussian_filter(q,.6))
Z=np.array(Z);print('min/mittel',Z.min(),[round(float(z.mean()),2) for z in Z])
T=np.vstack([np.hstack(Z[r*4:r*4+4]) for r in range(3)]);Image.fromarray(np.uint8(np.clip(T,0,1)*255)).save(o+'/licht.webp',quality=86,method=5)
Image.fromarray(np.uint8(np.clip(Z[1],0,1)*255)).save(S+'/licht1.png');import os;print(os.path.getsize(o+'/licht.webp'),time.time()-t0)
