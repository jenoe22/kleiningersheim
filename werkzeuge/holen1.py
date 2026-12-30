import json,sys,re,os,hashlib
from urllib.request import urlopen,Request
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
r=sys.argv[1];H={'User-Agent':'asset-fetch/1.0'}
def G(u): return urlopen(Request(u,headers=H),timeout=70).read()
R=json.load(open(r+'/gh.json'));RAW='https://raw.githubusercontent.com/cyberbotics/webots/master/'
P=[t['path'] for t in R[0]['tree'] if t['type']=='blob']
want=[p for p in P if re.search(r'^projects/humans/skin_animated_humans/(protos/(skins|textures)/|protos/CharacterSkin.proto|motions/walk)',p)]
want+=[p for p in P if re.search(r'^projects/vehicles/protos/(toyota|citroen|lincoln|bmw|range_rover|tesla)/',p) and not re.search('nterior|icons|Seats',p)]
want+=['LICENSE']
def sv(p):
    q=r+'/webots/'+p
    if os.path.exists(q): return p,0
    try: b=G(RAW+quote(p))
    except Exception as e: return p,str(e)
    os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(b);return p,len(b)
with ThreadPoolExecutor(10) as ex: L=list(ex.map(sv,want))
print([x for x in L if isinstance(x[1],str)]);print(len(L),sum(x[1] for x in L if not isinstance(x[1],str))/1e6)
for p,n in L:
    if p.endswith('.proto'): print(p.split('/protos/')[1],n)
print(open(r+'/webots/projects/humans/skin_animated_humans/protos/CharacterSkin.proto').read()[:1400])
