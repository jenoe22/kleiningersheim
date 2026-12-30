# Figuren aus MakeHuman (CC0): Koerper formen, Kleidung anpassen, 17 Knochen, ein Atlas je Figur
import sys,json,re,os,glob,numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=sys.argv[1];r=S+'/roh';mh=r+'/mh';X=r+'/mhx'
def obj(p):
    V,T,F,FT,g=[],[],[],[],'';G=[]
    for l in open(p,encoding='utf8',errors='replace'):
        k=l.split()
        if not k: continue
        if k[0]=='v': V.append([float(a) for a in k[1:4]])
        elif k[0]=='vt': T.append([float(a) for a in k[1:3]])
        elif k[0]=='g': g=k[1]
        elif k[0]=='f':
            q=[a.split('/') for a in k[1:]]
            for i in range(1,len(q)-1):
                t=(q[0],q[i],q[i+1]);F.append([int(a[0])-1 for a in t]);FT.append([int(a[1])-1 for a in t]);G.append(g)
    return np.array(V),np.array(T),np.array(F),np.array(FT),np.array(G)
BV,BT,BF,BFT,BG=obj(mh+'/3dobjs/base.obj');print('Basis',BV.shape,len(BF))
def ziel(n):
    d=np.zeros_like(BV)
    for l in open(f'{mh}/targets/macrodetails/{n}.target'):
        k=l.split()
        if len(k)==4 and k[0]!='#': d[int(k[0])]=[float(a) for a in k[1:]]
    return d
sk=json.load(open(mh+'/rigs/default.mhskel'));bo=sk['bones'];w=json.load(open(mh+'/rigs/default_weights.mhw'))['weights']
KN=['hips','spine','chest','neck','head']+[a+s for s in('L','R') for a in('ua','la','ha','th','sh','fo')]
KJ={'hips':'root','spine':'spine05','chest':'spine02','neck':'neck01','head':'head'}
for s in 'LR': KJ.update({'ua'+s:'upperarm01.'+s,'la'+s:'lowerarm01.'+s,'ha'+s:'wrist.'+s,'th'+s:'upperleg01.'+s,'sh'+s:'lowerleg01.'+s,'fo'+s:'foot.'+s})
inv={v:KN.index(k) for k,v in KJ.items()}
def zu(b):
    while b:
        if b in inv: return inv[b]
        if b.startswith('shoulder01'): return KN.index('ua'+b[-1])
        b=bo[b]['parent']
    return 0
WB=np.zeros((len(BV),17))
for b,l in w.items():
    k=zu(b)
    for i,a in l: WB[i,k]+=a
print('ohne Gewicht',(WB.sum(1)<.01).sum())
def clo(d,n,V):
    L=open(f'{X}/{d}/{n}/{n}.mhclo',encoding='utf8',errors='replace').read().splitlines();sc=np.ones(3);R=[];W=np.zeros((0,17));rm=set();m=None
    for l in L:
        k=l.split()
        if not k or k[0][0]=='#': continue
        if k[0] in('x_scale','y_scale','z_scale'): a='xyz'.index(k[0][0]);sc[a]=abs(V[int(k[1])][a]-V[int(k[2])][a])/float(k[3])
        elif k[0]=='verts': m='v'
        elif k[0]=='delete_verts': m='d'
        elif m=='v' and re.match(r'^\d',k[0]):
            if len(k)==1: R.append(([int(k[0])]*3,[1,0,0],[0,0,0]))
            else: R.append(([int(a) for a in k[:3]],[float(a) for a in k[3:6]],[float(a) for a in k[6:9]]))
        elif m=='d':
            for a in re.findall(r'(\d+)(?:\s*-\s*(\d+))?',l): rm|=set(range(int(a[0]),int(a[1] or a[0])+1))

    I=np.array([a[0] for a in R]);w3=np.array([a[1] for a in R]);of=np.array([a[2] for a in R])
    P=(V[I]*w3[...,None]).sum(1)+of*sc;WW=(WB[I]*np.abs(w3)[...,None]).sum(1)
    _,T,F,FT,_=obj(f'{X}/{d}/{n}/{n}.obj');return P,T,F,FT,WW,rm
def tex(d,n):
    t=open(f'{X}/{d}/{n}/{n}.mhmat',encoding='utf8',errors='replace').read();m=re.search(r'^diffuseTexture\s+(.+)$',t,re.M);p=f'{X}/{d}/{n}/'+os.path.basename(m[1].strip());im=Image.open(p).convert('RGBA')
    a=glob.glob(f'{X}/{d}/{n}/*_ao.png')
    if a: q=np.asarray(im,float).copy();q[...,:3]*=(.35+.65*np.asarray(Image.open(a[0]).convert('L').resize(im.size),float)/255)[...,None];im=Image.fromarray(np.uint8(q),'RGBA')
    return im
F=[('jung_m',[('caucasian-male-young',1)],'young_caucasian_male','male_casualsuit03','shoes05','short02',(1,1,1),1,None),
('alt_m',[('caucasian-male-old',.75),('caucasian-male-young',.25)],'old_caucasian_male','male_casualsuit05','shoes01','short04',(3.2,3.2,3.3),1,None),
('mitte_m',[('caucasian-male-old',.35),('caucasian-male-young',.65)],'middleage_caucasian_male','male_casualsuit01','shoes02','short01',(1.6,1.25,1),1,None),
('jung_w',[('caucasian-female-young',1)],'young_caucasian_female','female_casualsuit01','shoes06','ponytail01',(1.1,1,.9),1,'logo'),
('alt_w',[('caucasian-female-old',.7),('caucasian-female-young',.3)],'old_caucasian_female','female_elegantsuit01','shoes04','bob02',(.8,.8,.82),1,None),
('arbeit_m',[('caucasian-male-old',.2),('caucasian-male-young',.8)],'middleage_caucasian_male','male_worksuit01','shoes03','short03',(.9,.8,.7),1,None),
('kind',[('caucasian-male-child',1)],'young_caucasian_male','male_casualsuit06','shoes05','short03',(1.5,1.3,1),1,None)]
os.makedirs(S+'/figur',exist_ok=True)
for name,ta,haut,suit,shoe,hair,hc,_,ex in F:
    V=BV.copy()
    for t,a in ta: V+=ziel(t)*a
    parts=[];rm=set()
    for d,n in(('clothes',suit),('clothes',shoe),('hair',hair),('eyes','low-poly'),('eyebrows','eyebrow001')):
        P,T,Fa,FT,WW,q=clo(d,n,V);rm|=q if d=='clothes' else set();parts.append([d+'/'+n,P,T,Fa,FT,WW])
    from scipy.spatial import cKDTree
    fb=BF[BG=='body'];fnn=np.cross(V[fb[:,1]]-V[fb[:,0]],V[fb[:,2]]-V[fb[:,0]]);NB=np.zeros_like(V)
    for c in range(3): np.add.at(NB,fb[:,c],fnn)
    NB/=np.linalg.norm(NB,axis=1,keepdims=True)+1e-9;pt=[]
    for q in parts[:2]:
        T3=q[1][q[3]]
        for w3 in((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.5,.5,0),(0,.5,.5),(.5,0,.5)): pt.append((T3*np.array(w3)[None,:,None]).sum(1))
    pt=np.vstack(pt);dd,ii=cKDTree(pt).query(V,k=6);of=pt[ii]-V[:,None];pr=(of*NB[:,None]).sum(2);la=np.linalg.norm(of-pr[...,None]*NB[:,None],axis=2);zu_=((la<.16)&(pr>-.12)&(pr<.6)).any(1)
    k=(BG=='body')&~np.isin(BF,list(rm)).all(1)&~zu_[BF].all(1);print(name,'Hautflaechen verdeckt',zu_[BF].all(1).sum());parts.insert(1,['haut',V,BT,BF[k],BFT[k],WB])
    # Atlas 1024x768
    A=Image.new('RGBA',(1024,768),(90,80,70,0));LAGE=[(0,0,512,512),(512,0,512,512),(256,512,256,256),(0,512,256,256),(512,512,128,128),(640,512,128,128)];PO,UV,WE,IX,MA=[],[],[],[],[];n0=0
    for i,((n,P,T,Fa,FT,WW),(x,y,w_,h_)) in enumerate(zip(parts,LAGE)):
        if n=='haut': im=Image.open(glob.glob(f'{X}/skins/{haut}/*diffuse*.png')[0]).convert('RGBA')
        elif n.startswith('eyes'): im=Image.open(glob.glob(X+'/eyes/materials/brown*.png')[0]).convert('RGBA')
        else: im=tex(*n.split('/'))
        u=T[FT.ravel()].reshape(-1,3,2).copy();lo,hi=u.reshape(-1,2).min(0),u.reshape(-1,2).max(0)
        W0,H0=im.size;pad=.004;lo=np.maximum(lo-pad,0);hi=np.minimum(hi+pad,1);c=im.crop((int(lo[0]*W0),int((1-hi[1])*H0),max(int(hi[0]*W0),1),max(int((1-lo[1])*H0),1)))
        a=np.asarray(c.resize((w_,h_),Image.LANCZOS),float).copy()
        if n.startswith('hair') : a[...,:3]*=hc;m=a[...,3]>90;a[~m,:3]=a[m][:,:3].mean(0);a[...,3]=np.clip(a[...,3]*1.25,0,255)
        elif n.startswith('eyebrows'): a[...,:3]=[62,46,34]
        else: a[...,3]=255
        if ex=='logo' and i==0:   # Aufdruck entfernen und Hemd umfaerben
            R,G,B=a[...,0],a[...,1],a[...,2];blau=(B>R*1.35)&(B>G*1.15)&(B>70);o=(R>G*1.25)&(R>B*1.1)&(R>90);l=B*.9;oo=o|((R>150)&(G>130)&(B>130));a[blau,:3]=np.stack([l*.95,l*.5,l*.47],-1)[blau]
            med=np.median(a[blau][:,:3],0);a[oo,:3]=med
        A.paste(Image.fromarray(np.uint8(np.clip(a,0,255)),'RGBA'),(x,y))
        D=Image.new('L',(w_,h_),0);dr=ImageDraw.Draw(D)
        for q in (u-lo)/(hi-lo): dr.polygon([(a_*w_,(1-b_)*h_) for a_,b_ in q],fill=255)
        D=np.asarray(D.filter(ImageFilter.MaxFilter(7)))>0;a=np.where(D[...,None],a,a[D].mean(0));A.paste(Image.fromarray(np.uint8(np.clip(a,0,255)),'RGBA'),(x,y))
        uv=(u-lo)/(hi-lo);uv[...,0]=(x+1+uv[...,0]*(w_-2))/1024;uv[...,1]=(y+1+(1-uv[...,1])*(h_-2))/768
        key,ii=np.unique(np.column_stack([Fa.ravel(),np.rint(uv.reshape(-1,2)*8192).astype(int)]),axis=0,return_inverse=True);ii=ii.ravel();first=np.zeros(len(key),int);first[ii]=np.arange(len(ii))
        PO.append(P[key[:,0]]);UV.append(uv.reshape(-1,2)[first]);WE.append(WW[key[:,0]]);IX.append(ii.reshape(-1,3)+n0);MA.append(np.full(len(ii)//3,i));n0+=len(key)
    PO=np.vstack(PO)*.1;UV=np.vstack(UV);WE=np.vstack(WE);IX=np.vstack(IX);y0=PO[:,1].min();PO[:,1]-=y0
    J={k:V[sk['joints'][bo[b]['head']]].mean(0)*.1-[0,y0,0] for k,b in KJ.items()};J['kopf']=V[sk['joints'][bo['head']['tail']]].mean(0)*.1-[0,y0,0]
    q=np.rint(PO*2e4).astype(int);_,qi=np.unique(q,axis=0,return_inverse=True);qi=qi.ravel();a=PO[IX];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);N=np.zeros((qi.max()+1,3))
    for c in range(3): np.add.at(N,qi[IX[:,c]],fn)
    N=N[qi];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    o4=np.argsort(-WE,1)[:,:4];w4=np.take_along_axis(WE,o4,1);w4/=np.maximum(w4.sum(1,keepdims=True),1e-6)
    A.save(f'{S}/figur/{name}.png')
    json.dump(dict(name=name,n=N.round(3).ravel().tolist(),p=PO.round(5).ravel().tolist(),u=UV.round(5).ravel().tolist(),j=o4.ravel().tolist(),w=w4.round(4).ravel().tolist(),i=IX.ravel().tolist(),m=np.concatenate(MA).tolist(),J={k:v.round(4).tolist() for k,v in J.items()}),open(f'{S}/figur/{name}.json','w'))
    print(name,'Ecken',len(PO),'Dreiecke',np.bincount(np.concatenate(MA)),'Hoehe',PO[:,1].max().round(2),{k:v.round(2).tolist() for k,v in J.items() if k in('thL','uaL','haL','foL')})
