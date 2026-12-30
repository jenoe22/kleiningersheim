# Auto: VRML -> ein Netz mit einem Atlas. Lack=1 bekommt spaeter die Instanzfarbe
import re,sys,glob,json,numpy as np
from PIL import Image
r,S=sys.argv[1:3];W=glob.glob(r+'/webots/**/tesla',recursive=True)[0]
def rd(n):
    t=open(f'{W}/TeslaModel3{n}.proto',encoding='utf8').read()
    f=lambda k,k2=None:np.array(re.search(k+r'\s+(?:Coordinate|TextureCoordinate)?\s*\{?\s*(?:point)?\s*\[([^\]]*)\]',t)[1].replace(',',' ').split(),float)
    co=f('coord');tc=f('texCoord');ci=f('coordIndex').astype(int).reshape(-1,4)[:,:3];ti=f('texCoordIndex').astype(int).reshape(-1,4)[:,:3]
    return co.reshape(-1,3)[ci],tc.reshape(-1,2)[ti]
Q={n:rd(n) for n in['Coachwork','Details','FrontLights','Windows','Wheel']}
for n,(p,t) in Q.items(): print(n,p.shape,p.reshape(-1,3).min(0).round(2),p.reshape(-1,3).max(0).round(2),t.reshape(-1,2).min(0).round(2),t.reshape(-1,2).max(0).round(2))
np.savez(S+'/tesla.npz',**{n+k:v for n,(p,t) in Q.items() for k,v in(('_p',p),('_t',t))})
g=W+'/textures/tesla_model3_';sh=Image.new('RGB',(1500,1000))
for i,n in enumerate(['bodywork_base_color.png','bodywork_occlusion.jpg','details_base_color.jpg','details_occlusion.jpg','wheels_base_color.png','wheels_occlusion.jpg']): sh.paste(Image.open(g+n).convert('RGB').resize((498,498)),(i%3*500,i//3*500))
sh.save(S+'/tesla.jpg')
