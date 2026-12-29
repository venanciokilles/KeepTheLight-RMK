"""Geada em penas, como cristal em vidro frio: haste curva, ramos finos dos dois lados. R = quão cedo congela. Uso: python3 arte/python/geada.py"""
import math,random,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
random.seed(7); N=1024; im=Image.new('L',(3*N,3*N)); d=ImageDraw.Draw(im)
def pena(x,y,a,L,curva,v,nivel):
    n=max(int(L/(7 if nivel==0 else 5)),3); p=L/n
    for i in range(n):
        k=i/n; x2,y2=x+math.cos(a)*p,y+math.sin(a)*p; t=int(v*(1-.55*k)); 
        if t>im.getpixel((int(x),int(y))) or True: d.line((x,y,x2,y2),fill=t,width=3 if nivel==0 and k<.6 else (2 if nivel<2 else 1))
        if nivel<2:
            r=L*(.34 if nivel==0 else .30)*(1-k)**.8*random.uniform(.7,1.15)
            if r>5:
                for s in(-1,1): pena(x2,y2,a+s*random.uniform(.55,.8),r,-s*.012+curva*.5,t*.86,nivel+1)
        x,y=x2,y2; a+=curva*p*.35+random.uniform(-.03,.03)
for _ in range(34): pena(N+random.random()*N,N+random.random()*N,random.uniform(-2.6,-.5),random.uniform(210,470),random.choice((-1,1))*random.uniform(.004,.012),random.randint(170,255),0)
a=np.asarray(im).reshape(3,N,3,N).max(axis=(0,2)); g=Image.fromarray(a); b=np.asarray(g.filter(ImageFilter.GaussianBlur(5)),np.float32); o=np.clip(a.astype(np.float32)*.85+b*.55,0,255).astype(np.uint8)
Image.fromarray(o).save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','texturas','geada.png'))
