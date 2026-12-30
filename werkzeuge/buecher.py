import sys,json,re,urllib.request,urllib.parse,numpy as np
from PIL import Image
S,O=sys.argv[1:3];i=Image.open(S+'/roh/fotos/d/buecher.jpg').convert('RGB');k=i.width/1659;print(i.size)
q=[(365,300),(1503,368),(1325,1832),(412,1836)];w,h=512,768;D=[(0,0),(w,0),(w,h),(0,h)];A=[];b=[]
for (x,y),(u,v) in zip([(a*k,c*k) for a,c in q],D):
    A+=[[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]];b+=[x,y]
c=np.linalg.solve(np.array(A,float),np.array(b,float));j=i.transform((w*2,h*2),Image.PERSPECTIVE,[c[0]/2,c[1]/2,c[2],c[3]/2,c[4]/2,c[5],c[6]/2,c[7]/2],3).resize((w,h),1)
j.save(O+'/tex/foto_buecher.webp',quality=82,method=6);j.save(S+'/buecher_e.jpg',quality=88)
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrnamespace=6,gsrlimit=20,gsrsearch='Kleiningersheim',prop='imageinfo',iiprop='extmetadata'))
for p in json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=25))['query']['pages'].values():
    if 'cherschrank' in p['title']:m=p['imageinfo'][0]['extmetadata'];print(p['title'],m['LicenseShortName']['value'],re.sub('<[^>]+>','',m['Artist']['value']))
