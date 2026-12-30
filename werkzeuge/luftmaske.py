import sys,numpy as np
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
S,O=sys.argv[1:3];G=S+'/geo'
x0,z0,x1,z1=-60,20,180,180
Y=Image.new('RGB',(8000,8000))
for i in (0,1):
    for j in (0,1): Y.paste(Image.open(f'{G}/in_{i}_{j}.jpg'),(i*4000,(1-j)*4000))
c=Y.crop(((x0+1000)*4,(z0+1300)*4,(x1+1000)*4,(z1+1300)*4)).resize((1440,960),3)
m=np.array(Image.open(O+'/mask.webp').convert('RGB')).astype(float);r=m.shape[0]/2000;print(m.shape)
q=Image.fromarray(m.astype(np.uint8)).crop((int((x0+1000)*r),int((z0+1300)*r),int((x1+1000)*r),int((z1+1300)*r))).resize((1440,960),2);q=(np.array(q).astype(float)-128)/40
a=np.array(c).astype(float);b=a.copy();A=q[...,0]>0;C=(q[...,2]>0)&~A;H=(q[...,1]>0)&~A&~C
for M,k in ((A,(60,90,255)),(C,(255,200,0)),(H,(255,60,200))): b[M]=b[M]*.6+np.array(k)*.4
B=Image.new('RGB',(1440,1920));B.paste(c,(0,0));B.paste(Image.fromarray(b.astype(np.uint8)),(0,960));d=ImageDraw.Draw(B)
for n,(x,z) in dict(H30=(0,73),Rathaus=(63.6,78),Back=(80,95),Kelter=(48,90),Pfarr=(30,50),Nr39=(76,77),Trog=(-76,60),Fachw=(110,120),Kirche=(74,104)).items():
    for yy in (0,960): d.text(((x-x0)*6,(z-z0)*6+yy),n,fill=(255,0,0))
B.save(S+'/luftmaske.jpg',quality=88)
