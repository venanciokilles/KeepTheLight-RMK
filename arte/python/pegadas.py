"""Marca da bota: máscara com a cor da neve prensada e relevo da borda empurrada. Uso: python3 arte/python/pegadas.py"""
import numpy as np, os
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','texturas'); W,H=128,256
y,x=np.mgrid[0:H,0:W]; u=(x+.5)/W*2-1; v=(y+.5)/H*2-1; rng=np.random.default_rng(3)
n=np.kron(rng.random((32,16)),np.ones((8,8))); 
for _ in range(3):
    for e in(0,1): n=(np.roll(n,3,e)+n+np.roll(n,-3,e))/3
meio=.05*np.sin((v+.2)*2.4); larg=np.interp(v,[-.84,-.7,-.4,-.05,.18,.34,.6,.78,.86],[.20,.46,.60,.54,.40,.38,.45,.36,.12])
d=np.abs(u-meio)-larg; d=np.maximum(d,np.abs(v+.01)-.86)+(n-.5)*.10        # <0 dentro da sola
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
dentro=1-ss(-.07,.03,d); borda=np.exp(-((d-.10)/.075)**2)
n2=np.kron(rng.random((16,8)),np.ones((16,16)))
for _ in range(4):
    for e in(0,1): n2=(np.roll(n2,5,e)+n2+np.roll(n2,-5,e))/3
trav=ss(-.2,.5,np.sin(v*25+u*u*1.2))*ss(.50,.62,np.abs(v-.24)*3+.35)*ss(.40,.56,n2) ; h=-dentro*(.80+.20*trav)+borda*.42+(n-.5)*.05
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*5.0; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*5.0; N=np.stack([-gx,gy,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
fim=ss(1.0,.9,np.abs(u))*ss(1.0,.94,np.abs(v)); a=np.clip(dentro*.92+borda*.55,0,1)*fim
parede=np.clip((np.roll(dentro,9,0)-dentro)*-1.1+(np.roll(dentro,5,1)-dentro)*-.6,0,1) # a parede de cima fica na sombra
c=np.array([.21,.27,.36])*((1-.22*trav)*(1-.62*parede)*(.80+.4*n))[...,None]*dentro[...,None]+np.array([.74,.79,.86])*(1-dentro[...,None])
Image.fromarray((np.dstack([np.clip(c,0,1)**(1/2.2),a])*255).astype(np.uint8),'RGBA').save(f'{R}/pegada.png'); Image.fromarray(((N*.5+.5)*255).astype(np.uint8)).save(f'{R}/pegada_normal.png')
m=dentro*fim*(.55+.45*trav); Image.fromarray((np.dstack([np.full((H,W,3),.03),m*.55])*255).astype(np.uint8),'RGBA').save(f'{R}/pegada_molhada.png'); Image.fromarray((np.dstack([np.ones((H,W)),np.full((H,W),.12),np.zeros((H,W)),m])*255).astype(np.uint8),'RGBA').save(f'{R}/pegada_molhada_orm.png'); print('pegadas')
