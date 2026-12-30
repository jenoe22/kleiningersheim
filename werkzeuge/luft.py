import sys
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
G=sys.argv[1]
W=[('Epple',623.4,-55.6),('Tal',418,111.2),('Kelter',54.1,88.4),('Sau',-954.1,266.5),('Sendach',-584.9,190.4),('Haupt',-76.1,60.7)]
T={(i,j):Image.open(f'{G}/in_{i}_{j}.jpg') for i in(0,1) for j in(0,1)}
print({k:v.size for k,v in T.items()})
big=Image.new('RGB',(8192,8192))
for v in (0,1):
    S=Image.new('RGB',(1260,880))
    for n,(k,x,z) in enumerate(W):
        i=int((x+1000)//1000); r=(z+1300)/1000; row=int(r//1); j=row if v==0 else 1-row
        t=T[(i,j)]; s=t.size[0]/1000; px=((x+1000)%1000)*s; py=((z+1300)%1000)*s; h=14*s
        c=t.crop((int(px-h),int(py-h),int(px+h),int(py+h))).resize((410,410),Image.LANCZOS); d=ImageDraw.Draw(c); d.text((6,6),k,fill=(255,0,0)); d.ellipse((199,199,211,211),outline=(255,0,0))
        S.paste(c,((n%3)*420,(n//3)*440))
    S.save(f'{sys.argv[2]}/luft{v}.jpg',quality=88)
