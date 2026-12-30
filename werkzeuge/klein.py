# Bestand kleiner packen: Bilder als WebP, Hausgitter als verlustfreies Datenbild
import sys,json,base64,numpy as np,io
from PIL import Image
o,part=sys.argv[1:3]
if part=='bild':
    for f in ['mask','h_in','class','h_out','h_water']:
        a=np.array(Image.open(f'{o}/{f}.png').convert('RGB'));Image.fromarray(a).save(f'{o}/{f}.webp',lossless=True,quality=100,method=4)
        b=np.array(Image.open(f'{o}/{f}.webp').convert('RGB'));assert (a==b).all();print(f,'ok',flush=True)
if part=='luft':
    for f,q in [('g_all',74),('g_core',76),('g_out',72),('ao',80)]: Image.open(f'{o}/{f}.jpg').convert('RGB').save(f'{o}/{f}.webp',quality=q,method=5);print(f,flush=True)
if part=='haus':
    B=json.load(open(o+'/buildings.json'));P={k:[] for k in('w','wu','d','du')}
    for b in B:
        for k in P:
            a=np.frombuffer(base64.b64decode(b[k]),'<i2') if b.get(k) else np.zeros(0,'<i2')
            b['n'+k]=int(a.size);b.pop(k,None);P[k].append(a)
    raw=np.concatenate([np.concatenate(P[k]) for k in('w','wu','d','du')]).view('u2')
    best=None
    for W in (1026,1536,2052):
        n=raw.size;H=-(-n//W);v=np.zeros(W*H,'u2');v[:n]=raw;v=v.reshape(H,W);im=np.zeros((H,W,3),'u1');im[...,0]=v&255;im[...,1]=v>>8
        z=io.BytesIO();Image.fromarray(im).save(z,'WEBP',lossless=True,quality=100,method=6);print(W,z.tell(),flush=True)
        if best is None or z.tell()<best[0]: best=(z.tell(),z.getvalue(),v)
    open(o+'/gitter.webp','wb').write(best[1]);im=np.array(Image.open(io.BytesIO(best[1])).convert('RGB')).astype('u2');assert ((im[...,0]|im[...,1]<<8)==best[2]).all()
    json.dump(B,open(o+'/buildings.json','w'),separators=(',',':'),ensure_ascii=False);print('json ok')
