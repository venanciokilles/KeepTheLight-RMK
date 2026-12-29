"""Marca o chão de onde se consegue voltar a pé até a casa. Saída: mundo/volta.bin (1 = dá). Uso: python3 arte/python/sem_volta.py"""
import numpy as np, os
from collections import deque
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','mundo'); h=np.fromfile(R+'/alturas.bin',np.float32); N=int(round(len(h)**.5)); h=h.reshape(N,N); L=320.; p=L/(N-1)
raso=h>-.62; sobe=1.10 # um pouco menos que os 52 graus do jogador
gx0,gx1=np.diff(h,axis=1,append=h[:,-1:])/p,np.diff(h,axis=1,prepend=h[:,:1])/p; gy0,gy1=np.diff(h,axis=0,append=h[-1:])/p,np.diff(h,axis=0,prepend=h[:1])/p
incl=np.min([np.hypot(a,b) for a in(gx0,gx1) for b in(gy0,gy1)],0) # a face mais mansa em volta do ponto
firme=incl<1.0 # acima disso o pé escorrega: só se desce
ok=np.zeros((N,N),bool); a=(int(round((62+18)/L*0+ (24/L+.5)*(N-1))),int(round((72/L+.5)*(N-1)))); q=deque([(a[1],a[0])]); ok[a[1],a[0]]=True
viz=[(dy,dx) for dy in(-1,0,1) for dx in(-1,0,1) if dy or dx]
while q: # de trás para a frente: quem alcança um ponto bom também é bom
    j,i=q.popleft()
    for dy,dx in viz:
        y,x=j+dy,i+dx
        if 0<=y<N and 0<=x<N and not ok[y,x] and raso[y,x] and (h[j,i]-h[y,x]<.04 or (firme[y,x] and firme[j,i] and (h[j,i]-h[y,x])/(p*(dy*dy+dx*dx)**.5)<sobe)): ok[y,x]=True; q.append((y,x))
ruim=(h>1.)&~ok # um passo de folga antes da beira, para o pé não escorregar
f=np.zeros_like(ok)
for dy in(-1,0,1):
    for dx in(-1,0,1): f|=np.roll(ruim,(dy,dx),(0,1))
ok&=~(f&(h>1.))
for _ in range(6): # ponto solto na beira prende o pé: só vale chão com vizinhança
    n=sum(np.roll(ok,(a,b),(0,1)).astype(int) for a,b in viz); ok&=n>=4
ok.astype(np.uint8).tofile(R+'/volta.bin'); terra=h>.2; print(f'N={N} passo={p:.2f}  terra {terra.sum()}  sem volta em terra {(terra&~ok).sum()}')
Y,X=np.where(terra&~ok); 
from PIL import Image
im=np.zeros((N,N,3),np.uint8); im[terra]=(90,110,80); im[~terra]=(20,40,70); im[terra&~ok]=(220,60,40); im[raso&ok&~terra]=(60,110,140); Image.fromarray(im).resize((800,800)).save('/tmp/claude-1000/s/862772450995/scratchpad/m/volta.png')
