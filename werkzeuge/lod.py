import sys,glob,importlib.util,numpy as np,pickle,os
S,G=sys.argv[1:3]; sys.argv=['x',G,'.']
sp=importlib.util.spec_from_file_location('b',S+'/buildings.py'); b=importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
Z={'kelter195':(60,94),'fach305':(67,150),'h46_218':(107,72),'pfarr217':(91,82),'pfarr202':(113,106),'h189':(102,107),'b185':(91,99)}
D=np.load(G+'/dgm.npy'); gh=lambda x,z:float(D[int(5424700-z-5422000),int(x+514600-511000)])
C=S+'/lod.pkl'; R={}
if __name__=='__main__':
    for f in glob.glob(G+'/LoD2_*/**/*.gml',recursive=True):
        for q in b.parse(f):
            s=(q['Ground'] or q['Roof'])[0][0][0]; m=s[:,:2].mean(0); x,z=m[0]-514600,5424700-m[1]
            for n,(a,c) in Z.items():
                if abs(a-x)<(6 if n!='pfarr217' else 3) and abs(c-z)<(6 if n[0]!='h' else 3) and len(s)>4 and n not in R:
                    R[n]=q; print('==',n,round(x,1),round(z,1),q['rt'],q['fn'])
                    for k in('Wall','Roof'):
                        for p in q[k]:
                            for r in p: print(' ',k,[(round(v[0]-514600,2),round(5424700-v[1],2),round(v[2],2)) for v in r[0][:-1]])
                    P=s; print('  Boden',[(round(v[0]-514600,1),round(5424700-v[1],1),round(gh(v[0]-514600,5424700-v[1]),2)) for v in P[:-1]])
    pickle.dump(R,open(C,'wb'))
