"""Tira o ruído de foto das texturas e deixa pinceladas: áreas de cor chapada com borda, e relevo só do que é grande.
Lê arte/originais, escreve texturas/. Uso: python3 arte/python/pintar.py [nome ...]"""
import numpy as np, os, sys
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); N=1024
DETALHE=.62
FORCA=dict(areia=(7,.55),grama=(6,.55),madeira=(4,.65),metal=(7,.6),pedra=(8,.8),reboco=(8,.7),tecido=(4,.4),terra=(8,.6))
def caixa(a,r):
    """média numa janela quadrada (2r+1), dando a volta na borda para continuar ladrilhando"""
    for e in(0,1):
        p=np.concatenate([np.take(a,range(-r-1,0),e),a,np.take(a,range(0,r),e)],e); c=np.cumsum(p,e,dtype=np.float64); n=a.shape[e]; a=((np.take(c,range(2*r+1,2*r+1+n),e)-np.take(c,range(0,n),e))/(2*r+1)).astype(np.float32)
    return a
def pinta(im,r):
    """Kuwahara com 8 setores: cada ponto fica com a média do lado mais liso"""
    h=max(r//2,1); m=caixa(im,h); y=im[...,:3].mean(-1,keepdims=True); v=np.maximum(caixa(y*y,h)-caixa(y,h)**2,0); s=0; w=0
    for k in range(8):
        a=k*np.pi/4; d=(int(round(np.sin(a)*r*.75)),int(round(np.cos(a)*r*.75))); q=1/(1e-5+np.roll(v,d,(0,1)))**3; s=s+np.roll(m,d,(0,1))*q; w=w+q
    return s/w
def blur(a,s):
    f=np.fft.fftfreq(N)[:,None]**2+np.fft.rfftfreq(N)[None]**2; g=np.exp(-2*(np.pi*s)**2*f); return np.stack([np.fft.irfft2(np.fft.rfft2(a[...,i])*g,(N,N)) for i in range(a.shape[-1])],-1)
for n in sys.argv[1:] or FORCA:
    r,f=FORCA[n]; ab=lambda x: np.asarray(Image.open(f'{R}/arte/originais/{n}_{x}.png').resize((N,N),Image.LANCZOS),np.float32)/255
    c=ab('cor'); o0=c; c=pinta(pinta(c,r),max(r-2,2)); c=c+(o0-blur(o0,5))*DETALHE; # a matéria volta por cima da pincelada
    y=c[...,:3].mean(-1,keepdims=True); c[...,:3]=y+(c[...,:3]-y)*1.12
    Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8),'RGBA').save(f'{R}/texturas/{n}_cor.png')
    o=ab('normal')[...,:3]*2-1; b=blur(o,2.4 if n!='madeira' else 1.4); b[...,:2]=b[...,:2]*f+(pinta(o,r)[...,:2]-b[...,:2])*.35*f+(o[...,:2]-b[...,:2])*.55*f; b[...,2]=np.maximum(b[...,2],.2); b/=np.linalg.norm(b,axis=-1,keepdims=True)
    Image.fromarray(((b*.5+.5)*255).astype(np.uint8)).save(f'{R}/texturas/{n}_normal.png'); print('pintada',n)
