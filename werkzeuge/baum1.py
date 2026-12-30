import json,sys,numpy as np
from scipy.cluster.vq import kmeans2
S=sys.argv[1];rng=np.random.default_rng(5);CT={5126:'<f4',5125:'<u4',5123:'<u2'}
def lade(n):
    d=f'{S}/roh/mod/{n}/';g=json.load(open(d+n+'.gltf'));B=np.memmap(d+g['buffers'][0]['uri'],'u1','r')
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);dt=np.dtype(CT[a['componentType']]);st=v.get('byteStride',0)
        if st and st!=k*dt.itemsize: return np.ndarray((a['count'],k),dt,B,o,(st,dt.itemsize)).copy()
        return np.frombuffer(B[o:o+a['count']*k*dt.itemsize].tobytes(),dt).reshape(-1,k)
    return g['meshes'][0]['primitives'],acc
for n,K,far,blatt in(('tree_small_02',58,15,1),('fir_sapling_medium',64,22,1)):
    pr,acc=lade(n);L=acc(pr[1]['attributes']['POSITION'])[::7].astype(float);H=L[:,1].max();c=np.median(L[L[:,1]>L[:,1].mean()-9],0);P=[];U=[];N=[];I=[];b=0
    base=acc(pr[2]['attributes']['POSITION']).astype(float);bx=base[base[:,1]<.15][:,[0,2]].mean(0);cx=np.array([(L[:,0].min()+L[:,0].max())/2,(L[:,2].min()+L[:,2].max())/2])
    def nm(p):
        q=p.astype(float).copy();t=np.clip(q[:,1]/(L[:,1].min()+(H-L[:,1].min())*.35),0,1)[:,None];q[:,[0,2]]-=bx+(cx-bx)*t;return q
    l=nm(L);R=np.percentile(np.hypot(l[:,0],l[:,2]),97)
    for i in (0,2) if n[0]=='t' else (0,):
        a=pr[i]['attributes'];p=nm(acc(a['POSITION']))/[R,H,R];u=acc(a['TEXCOORD_0'])*(1 if i else 1);P.append(p);U.append(u);N.append(acc(a['NORMAL']));I.append(acc(pr[i]['indices']).ravel().astype(int)+b);b+=len(p)
    P,U,N,I=map(np.concatenate,(P,U,N,I))
    U=np.stack([np.arctan2(P[:,2],P[:,0])/np.pi*1.0,P[:,1]*3.0],1) if n[0]!='t' else U*[2,2]
    sm=l[rng.choice(len(l),16000)]/[R,H,R]
    def cl(k):
        w=sm*[1,2,1];c,_=kmeans2(w,k,minit='++',seed=3,iter=12);return (c/[1,2,1]).round(4).tolist()
    json.dump(dict(p=P.round(5).ravel().tolist(),n=N.astype(float).round(3).ravel().tolist(),u=U.astype(float).round(4).ravel().tolist(),i=I.tolist(),nah=cl(K),fern=cl(far),R=R,H=H,y0=float(L[:,1].min()/H)),open(f'{S}/{n}.json','w'));print(n,'H',H,'R',R,len(P),len(I)//3,'Krone ab',L[:,1].min()/H,'c',cx,bx)
