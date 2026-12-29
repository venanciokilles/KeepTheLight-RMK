"""Mechas finas em 4 colunas, com a ponta desfiada: cor em cinza (o material tinge) e recorte no alfa. Mais a versão curta e crespa, da barba."""
import numpy as np,sys,os
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','texturas')
def faz(nome,n,curva,ponta,larg,rnd,W=1024,H=1024):
    r=np.random.default_rng(rnd); cor=np.zeros((H,W));alf=np.zeros((H,W)); y=np.arange(H)/H
    for c in range(4):
        L=W/4; x0=c*L
        for i in range(n):
            u=r.uniform(.10,.90); fim=1-abs(r.normal(0,ponta)); ini=0; jun=r.uniform(.25,.75); px=(u+(jun-u)*.45*y**1.6)*L+curva*L*(np.sin(y*r.uniform(2,7)+r.uniform(0,6))-np.sin(r.uniform(0,6)))*.5*y; w=larg*r.uniform(.6,1.4)*np.clip((fim-y)/.22,0,1)**.6; t=r.uniform(.45,1.)*(1+.12*np.sin(y*9+r.uniform(0,6)))
            px=np.clip(px,L*.03,L*.97)+x0
            for k in range(-4,5):
                xi=np.floor(px).astype(int)+k; d=np.abs(xi+.5-px); a=np.clip(w-d+.5,0,1)*(y<fim); m=(xi>=0)&(xi<W); yy=np.arange(H)[m]; xx=xi[m]; aa=a[m]; som=1-.45*np.clip(d[m]/np.maximum(w[m],.4),0,1); cor[yy,xx]=cor[yy,xx]*(1-aa)+t[m]*som*aa; alf[yy,xx]=np.maximum(alf[yy,xx],aa)
    # cor espalhada para fora do recorte, senão a borda fica preta
    from PIL import ImageFilter
    b=cor.copy();p=alf.copy()
    for s in(2,6,18,60): q=np.asarray(Image.fromarray((cor*255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)),float)/255; g=np.asarray(Image.fromarray((alf*255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)),float)/255; m=p<.05; b=np.where(m&(g>.01),q/np.maximum(g,.01),b); p=np.where(m&(g>.01),1,p)
    Image.fromarray(np.stack([(np.clip(b,0,1)*255).astype('uint8')]*3+[(alf*255).astype('uint8')],-1),'RGBA').save(f'{D}/{nome}.png')
faz('fio_longo',85,.10,.14,1.9,3); faz('fio_curto',42,.30,.30,2.2,5)
