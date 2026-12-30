import sys,json
from pyproj import Transformer
g=sys.argv[1];T=Transformer.from_crs(4326,25832,always_xy=True)
def L(q):
    e,n=T.transform(q['lon'],q['lat']);return round(e-514600),round(5424700-n)
try:
    for e in json.load(open(g+'/wind.json',encoding='utf8'))['elements']: print('W',e['type'],e.get('tags'),L(e if 'lat' in e else e['geometry'][0]))
except Exception as x: print(open(g+'/wind.json').read()[:300],x)
for e in json.load(open(g+'/osm.json',encoding='utf8'))['elements']:
    t=e.get('tags',{})
    if e['type']=='way' and t.get('waterway') in('river','canal','stream','weir','dam'):
        p=[L(q) for q in e['geometry']];p=[q for q in p if -1100<q[0]<1100 and -1400<q[1]<800];print(t.get('waterway'),t.get('name'),len(p),p[:2],p[len(p)//2:len(p)//2+1],p[-2:])
