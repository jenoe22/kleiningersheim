import sys,json,glob,os,numpy as np
from PIL import Image
S=sys.argv[1];r=S+'/roh';W=glob.glob(r+'/webots/**/tesla',recursive=True)[0]+'/textures/tesla_model3_';Z=np.load(S+'/tesla.npz');os.makedirs(S+'/auto',exist_ok=True)
rd=lambda n,m,s:np.asarray(Image.open(W+n).convert(m).resize((s,s),Image.LANCZOS),float)
# Atlas 1024x1024: Karosserie gross, Anbauteile, Felge, Glas
A=np.zeros((1024,1024,4));A[...,3]=0
b=rd('bodywork_base_color.png','RGB',768);ao=rd('bodywork_occlusion.jpg','L',768)/255;lack=(b.min(2)>225)*255.;b[(b[...,2]>b[...,0]*1.5)&(b[...,2]>60)]=[150,16,14];A[:768,:768,:3]=b*(.35+.65*ao)[...,None];A[:768,:768,3]=lack
d=rd('details_base_color.jpg','RGB',512);ao=rd('details_occlusion.jpg','L',512)/255;bl=(d[...,2]>d[...,0]*1.5)&(d[...,2]>60);d[bl]=[165,18,14];d=d*(.35+.65*ao)[...,None];A[768:,:512,:3]=np.asarray(Image.fromarray(np.uint8(d)).resize((512,256),Image.LANCZOS))
w=rd('wheels_base_color.png','RGB',512);ao=rd('wheels_occlusion.jpg','L',512)/255;bl=(w[...,2]>w[...,0]*1.5)&(w[...,2]>60);w[bl]=[150,150,155];w=np.minimum(w,175)*(.2+.8*ao)[...,None];A[768:,512:,:3]=np.asarray(Image.fromarray(np.uint8(w)).crop((0,0,512,256)).resize((512,256)))
A[:128,768:,:3]=[16,20,24];A[128:256,768:,:3]=[205,212,216];A[256:384,768:,:3]=[240,240,232]
Image.fromarray(np.uint8(np.clip(A,0,255)),'RGBA').save(S+'/auto/atlas.png')
def ort(p): q=p.copy();q[...,0],q[...,2]=-p[...,2]*-1,-(p[...,0]+.08);q[...,0]=p[...,2];q[...,1]=p[...,1]-.02;return q*.93
def bau(L):
    P,U,K,N=[],[],[],[]
    for p,u,k in L: P.append(p);U.append(u);K.append(np.full(len(p)*3,k))
    P=np.vstack(P);U=np.vstack(U).reshape(-1,2);K=np.concatenate(K);fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(fn,axis=1);e=fn/(l[:,None]+1e-12)
    _,q=np.unique(np.rint(P.reshape(-1,3)*2e3).astype(int),axis=0,return_inverse=True);q=q.ravel();o=np.argsort(q);st=np.searchsorted(q[o],np.arange(q.max()+2));N=np.zeros((len(q),3));c=np.cos(.7)
    for i in range(q.max()+1):
        ix=o[st[i]:st[i+1]];f=ix//3;G=e[f]@e[f].T>c;N[ix]=G@fn[f]
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;p=P.reshape(-1,3);key=np.column_stack([np.rint(p*2e3),np.rint(U*8e3),np.rint(N*50),K]).astype(int);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    return dict(p=p[first].round(5).ravel().tolist(),n=N[first].round(3).ravel().tolist(),u=U[first].round(5).ravel().tolist(),k=K[first].tolist(),i=inv.ravel().tolist())
uv=lambda t,x,y,w,h,v0=0:np.stack([(x+t[...,0]*w)/1024,(y+(1-t[...,1])*h)/1024],-1)
co=(ort(Z['Coachwork_p']),uv(Z['Coachwork_t'],0,0,768,768));dp=Z['Details_p'];c=dp.mean(1);inn=(abs(c[:,2])<.8)&(c[:,1]>.33)&(c[:,1]<1.3)&(c[:,0]>-1.35)&(c[:,0]<1.75);print('Innenraum weg',inn.sum(),'von',len(inn))
de=(ort(dp[~inn]),uv(Z['Details_t'][~inn],0,768,512,256));wi=(ort(Z['Windows_p']),np.full((len(Z['Windows_p']),3,2),[896/1024,64/1024]));fl=(ort(Z['FrontLights_p']),np.full((len(Z['FrontLights_p']),3,2),[896/1024,192/1024]))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def form(p,art):
    q=p.copy();x,y,z=q[...,0],q[...,1],q[...,2]
    if art:
        s,ho,hk,br=[(0,0,0,0),(.62,1.2,.62,1.0),(.95,1.13,.92,1.02),(.78,1.42,.7,1.04)][art];y0=.86
        z2=z-np.clip((y-y0)/.45,0,1)*s*.93*ss(.15,-1.,z)*np.where(z<-1.7,ss(-2.2,-1.7,z),1);z3=np.where(z2<-1.25,-1.25+(z2+1.25)*hk,z2);yy=np.where(y>y0,y0+(y-y0)*ho,y);yy=yy+(.07 if art==3 else 0)*ss(.2,.6,yy)
        q=np.stack([x*br,yy,z3],-1)
    return q
kz=lambda z,y:(np.array([[[-.24,y-.05,z],[.24,y-.05,z],[.24,y+.055,z]],[[-.24,y-.05,z],[.24,y+.055,z],[-.24,y+.055,z]]]),np.full((2,3,2),[896/1024,320/1024]))
for art,n in enumerate(['limo','kompakt','kombi','suv']):
    v=kz(2.13,.49);h=kz(-2.14,.72);h=(h[0][:,::-1],h[1]);L=[(form(p,art),u,k) for (p,u),k in((co,0),(de,1),(wi,2),(fl,4))]
    zr=L[0][0][...,2][(abs(L[0][0][...,0])<.25)&(L[0][0][...,1]>.55)&(L[0][0][...,1]<.85)].min();h[0][...,2]=zr-.012;vf=L[0][0][...,2][(abs(L[0][0][...,0])<.25)&(L[0][0][...,1]>.4)&(L[0][0][...,1]<.56)].max();v[0][...,2]=vf+.012
    m=bau(L+[(v[0],v[1],5),(h[0],h[1],5)]);json.dump(m,open(f'{S}/auto/{n}.json','w'));p=np.array(m['p']).reshape(-1,3);print(n,len(p),len(m['i'])//3,p.min(0).round(2),p.max(0).round(2))
w=Z['Wheel_p'].copy();q=np.stack([w[...,2],w[...,1],-w[...,0]],-1)*.93;t=Z['Wheel_t'];u=np.stack([(512+t[...,0]*512)/1024,(768+(1-t[...,1])*2*256*.98)/1024],-1);u[...,1]=np.clip(u[...,1],.751,.999);m=bau([(q,u,3)]);json.dump(m,open(S+'/auto/rad.json','w'));print('rad',len(m['p'])//3,q.reshape(-1,3).min(0),q.reshape(-1,3).max(0))
print('Achsen z',(-(-1.55+.08)*.93),(-(1.39+.08)*.93),'x',.86*.93,'y',(.39-.02)*.93)
