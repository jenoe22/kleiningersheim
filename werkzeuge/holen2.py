import json,sys,os,re,io,zipfile
from urllib.request import urlopen,Request
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
r=sys.argv[1];H={'User-Agent':'asset-fetch/1.0'}
def G(u): return urlopen(Request(u,headers=H),timeout=100).read()
def put(p,b): os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(b)
T='asphalt_04 asphalt_02 cobblestone_square cobblestone_floor_08 pavement_03 concrete_pavement_02 gravel_floor_02 leafy_grass brown_mud_dry leaves_forest_ground castle_wall_slates medieval_blocks_05 painted_plaster_wall grey_plaster_02 roof_09 clay_roof_tiles_03 red_slate_roof_tiles_01 brown_planks_03 weathered_planks tree_bark_03 bark_brown_02'.split()
def tex(t):
    j=json.loads(G('https://api.polyhaven.com/files/'+t));o=[]
    for k,n in (('Diffuse','diff'),('Displacement','disp'),('AO','ao')):
        if k in j: put(f'{r}/tex/{t}/{n}.jpg',G(j[k]['1k']['jpg']['url']));o.append(n)
    return t,o
def acg(a):
    b=G(f'https://ambientcg.com/get?file={a}_1K-JPG.zip')
    z=zipfile.ZipFile(io.BytesIO(b));o=[]
    for n in z.namelist():
        b0=os.path.basename(n)
        if re.search(r'(Color|Displacement|Opacity|AmbientOcclusion)\.(jpg|png)$',b0): put(f'{r}/tex/{a}/{b0}',z.read(n));o.append(b0)
    return a,o
def mod(k):
    j=json.loads(G('https://api.polyhaven.com/files/'+k));g=j['gltf']['1k']['gltf'];put(f'{r}/mod/{k}/{k}.gltf',G(g['url']))
    for p,v in g['include'].items():
        if '_nor_' in p: continue
        assert '..' not in p; put(f'{r}/mod/{k}/{p}',G(v['url']))
    return k,g['size']
mh='https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/'
M=[t['path'][len('makehuman/data/'):] for t in json.load(open(r+'/gh.json'))[1]['tree'] if t['type']=='blob' and re.search(r'/data/(3dobjs/base\.obj|rigs/default[^/]*$|targets/macrodetails/[^/]*\.target$|animations/|poses/)',t['path'])]
def m(p): b=G(mh+quote(p));put(f'{r}/mh/{p}',b);return p,len(b)
def th(a): 
    u=next((v for k,v in a['previewImage'].items() if k.startswith('256')),None);return a['assetId'],G(u)
A=json.load(open(r+'/acg.json',encoding='utf8'))['foundAssets']
def go(f,x):
    try: return f(x)
    except Exception as e: return x if isinstance(x,str) else '?','FEHLER '+str(e)
with ThreadPoolExecutor(8) as ex:
    J=[ex.submit(go,tex,t) for t in T]+[ex.submit(go,acg,a) for a in ['Grass004','Grass001','Grass005']]+[ex.submit(go,m,p) for p in M]+[ex.submit(go,mod,k) for k in ['tree_small_02','shrub_04','fir_sapling_medium','covered_car']]
    L=[ex.submit(go,th,a) for a in A if re.search('LeafSet|Foliage|Needle',a['assetId'])]
    for j in J: print(*j.result())
    from PIL import Image,ImageDraw
    I=[(l.result()) for l in L];I=[x for x in I if isinstance(x[1],bytes)]
    S=Image.new('RGB',(8*200,((len(I)+7)//8)*214),'#555');d=ImageDraw.Draw(S)
    for i,(n,b) in enumerate(I): im=Image.open(io.BytesIO(b)).convert('RGBA').resize((198,198));S.paste(im,(i%8*200,i//8*214),im);d.text((i%8*200+3,i//8*214+199),n,fill='white')
    S.save(r+'/laub.jpg')
