"""Gera as texturas do jogo (todas ladrilháveis). Uso: python3 arte/python/texturas.py"""
import numpy as np, os
from PIL import Image
N=1024
OUT=os.path.join(os.path.dirname(__file__),'..','..','texturas')
fy,fx=np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N,indexing='ij')

def norm(a,lo=1,hi=99):
    p,q=np.percentile(a,[lo,hi]); return np.clip((a-p)/(q-p),0,1)
def ruido(seed,beta=1.6,ax=1.,ay=1.,fmin=0,fmax=1e9):
    r=np.random.default_rng(seed); w=np.fft.fft2(r.standard_normal((N,N)))
    f=np.sqrt((fx*ax)**2+(fy*ay)**2); f[0,0]=1
    m=f**-beta*(f>=fmin)*(f<=fmax); m[0,0]=0
    return norm(np.real(np.fft.ifft2(w*m)))
def warp(a,dx,dy):
    yy,xx=np.mgrid[0:N,0:N]; x=(xx+dx)%N; y=(yy+dy)%N
    x0=x.astype(int)%N; y0=y.astype(int)%N; tx=x-np.floor(x); ty=y-np.floor(y); x1=(x0+1)%N; y1=(y0+1)%N
    return (a[y0,x0]*(1-tx)+a[y0,x1]*tx)*(1-ty)+(a[y1,x0]*(1-tx)+a[y1,x1]*tx)*ty
def worley(seed,c,ax=1,ay=1):
    """distâncias F1 e F2 e id da célula, ladrilhável"""
    r=np.random.default_rng(seed); cx,cy=c*ax,c*ay; P=r.random((cy,cx,2)); I=r.random((cy,cx))
    yy,xx=np.mgrid[0:N,0:N]; u=xx/N*cx; v=yy/N*cy; iu=u.astype(int); iv=v.astype(int)
    f1=np.full((N,N),9.); f2=np.full((N,N),9.); idd=np.zeros((N,N))
    for j in(-1,0,1):
        for i in(-1,0,1):
            gx=(iu+i)%cx; gy=(iv+j)%cy; p=P[gy,gx]
            d=np.hypot(iu+i+p[...,0]-u,iv+j+p[...,1]-v)
            m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); idd=np.where(m,I[gy,gx],idd); f1=np.where(m,d,f1)
    return f1,f2,idd
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cor(t,*paradas):
    """rampa de cor: (pos,(r,g,b)) em sRGB 0-255"""
    ps=[p for p,_ in paradas]; return np.stack([np.interp(t,ps,[c[k] for _,c in paradas]) for k in range(3)],-1)
def salvar(nome,rgb,h,rug,forca):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*forca; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*forca
    n=np.stack([-gx,gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    a=np.dstack([np.clip(rgb,0,255),np.clip(rug,0,1)*255]).astype(np.uint8)
    Image.fromarray(a,'RGBA').save(f'{OUT}/{nome}_cor.png')
    Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(f'{OUT}/{nome}_normal.png'); print(nome)

yy,xx=np.mgrid[0:N,0:N]
# --- madeira: veio ao longo de U
def madeira():
    w=(ruido(1,1.9,3,1)-.5)*90
    r=np.random.default_rng(5); 
    for _ in range(5): # nós
        cx,cy=r.random(2)*N; dx=(xx-cx+N/2)%N-N/2; dy=(yy-cy+N/2)%N-N/2
        d=np.sqrt((dx/3.2)**2+dy**2); w+=np.sign(dy)*46*np.exp(-(d/34)**2)
    veio=warp(ruido(2,1.05,22,1),0,w); fino=warp(ruido(3,.55,40,1),0,w)
    aneis=.5+.5*np.sin(2*np.pi*((yy+w)/N*22)+ruido(4,1.8,4,1)*7)
    racha=ss(.80,.93,warp(ruido(6,.95,26,1,3),0,w))
    h=.5*veio+.25*fino+.25*aneis-.9*racha
    t=np.clip(.5*veio+.3*aneis+.2*fino,0,1)
    c=cor(t,(0,(62,52,44)),(.45,(112,98,84)),(.75,(142,127,110)),(1,(172,158,140)))
    c*=(1-.72*racha)[...,None]; c*=(.86+.28*ruido(7,2))[...,None]
    salvar('madeira',c,h,.72+.2*fino,5)
def pedra():
    a=ruido(11,1.35); dx=(ruido(12,1.9)-.5)*120; dy=(ruido(13,1.9)-.5)*120
    f1,f2,i=worley(14,3); f1=warp(f1,dx,dy); f2=warp(f2,dx,dy); i=warp(i,dx,dy)
    g1,g2,_=worley(15,13); g1=warp(g1,dx*.6,dy*.6); g2=warp(g2,dx*.6,dy*.6)
    fenda=(1-ss(0,.045,f2-f1))*ss(.42,.7,ruido(19,1.7)); micro=(1-ss(0,.05,g2-g1))*ss(.45,.7,ruido(16,1.5))
    fino=ruido(17,.7); h=.6*a+.22*fino+.35*i-.5*fenda-.22*micro
    c=cor(np.clip(.55*a+.25*i+.2*fino,0,1),(0,(58,60,63)),(.5,(98,99,99)),(1,(146,144,138)))
    liq=ss(.62,.8,ruido(18,1.25))*ss(.35,.6,fino); c=c*(1-.55*liq[...,None])+np.array([142,146,112])*.55*liq[...,None]
    c*=(1-.5*fenda-.22*micro)[...,None]; salvar('pedra',c,h,.74+.2*fino,7)
def reboco():
    a=ruido(21,1.5); f=ruido(22,.6); f1,f2,_=worley(23,4); d=(ruido(24,1.7)-.5)*150
    tr=(1-ss(0,.03,warp(f2-f1,d,-d)))*ss(.5,.68,ruido(25,1.8))
    h=.55*a+.2*f-.7*tr; c=cor(np.clip(.7*a+.3*f,0,1),(0,(126,120,110)),(.5,(158,152,141)),(1,(188,183,172)))
    c*=(1-.6*tr)[...,None]; salvar('reboco',c,h,.78+.15*f,4)
def metal():
    a=ruido(31,1.6); f=ruido(32,.7); b=ruido(33,1.15); m=ss(.30,.62,b*.7+a*.3)
    fer=cor(f*.6+a*.4,(0,(52,27,17)),(.5,(108,56,30)),(1,(158,92,52))); aco=cor(f*.4+a*.6,(0,(58,60,62)),(1,(104,106,107)))
    c=fer*m[...,None]+aco*(1-m[...,None]); h=.4*m*f+.25*b*m+.06*f; salvar('metal',c,h,.42+.45*m,5)
def grama():
    f=warp(ruido(41,.75,1,1,8),(ruido(42,1.8)-.5)*60,(ruido(43,1.8)-.5)*60); a=ruido(44,1.5)
    fio=np.maximum(warp(ruido(45,.7,9,1,20),0,(xx*.35)%N),warp(ruido(46,.7,1,9,20),(yy*.3)%N,0)); fio=norm(fio)
    h=.5*fio+.4*a+.2*f; c=cor(np.clip(.6*fio+.4*a,0,1),(0,(34,33,20)),(.45,(72,74,40)),(.8,(108,106,60)),(1,(148,138,86)))
    c*=(.8+.35*ruido(47,1.9))[...,None]; salvar('grama',c,h,.85+.1*f,5)
def terra():
    a=ruido(51,1.4); f=ruido(52,.65); f1,_,i=worley(53,17); g1,_,k=worley(54,42)
    p=ss(.34,.16,f1)*(i>.6); q=ss(.32,.16,g1)*(k>.55); h=.5*a+.15*f+.55*p+.25*q
    c=cor(np.clip(.7*a+.3*f,0,1),(0,(50,38,28)),(.5,(86,67,49)),(1,(118,96,72)))
    s=np.clip(p+.8*q,0,1)[...,None]*.75; c=c*(1-s)+cor(np.where(p>q,i,k),(.5,(92,88,82)),(1,(146,140,130)))*s
    salvar('terra',c,h,.8+.15*f,6)
def areia():
    a=ruido(61,1.7); d=(ruido(62,1.9)-.5)*140; o=.5+.5*np.sin(2*np.pi*(yy+d)/N*18); f=ruido(63,.35); g1,_,k=worley(64,30)
    q=ss(.22,.1,g1)*(k>.86); h=.3*o*ruido(65,1.8)+.12*f+.3*a+.35*q
    c=cor(np.clip(.6*a+.2*o+.2*f,0,1),(0,(92,82,66)),(.5,(128,116,95)),(1,(164,150,126))); c=c*(1-.6*q[...,None])+np.array([176,170,160])*.6*q[...,None]
    salvar('areia',c,h,.7+.2*f,5)
def tecido():
    t=.5+.25*np.sin(2*np.pi*xx/N*96)*np.sign(np.sin(2*np.pi*yy/N*48))+.25*np.sin(2*np.pi*yy/N*96); a=ruido(71,1.5); f=ruido(72,.6)
    h=.5*t+.5*a; c=cor(np.clip(.3*t+.5*a+.2*f,0,1),(0,(120,118,114)),(1,(205,202,196))); salvar('tecido',c,h,.85+.1*f,3)
def mascara():
    # R: manchas grandes, G: descascado (alongado em U), B: escorridos (ao longo de V)
    g=norm(.6*warp(ruido(82,1.25,2.6,1),(ruido(83,1.8)-.5)*50,(ruido(84,1.8)-.5)*50)+.4*ruido(85,.95))
    Image.fromarray((np.dstack([ruido(81,1.7),g,norm(ruido(86,1.0,1,14))])*255).astype(np.uint8)).save(f'{OUT}/mascara.png'); print('mascara')
def trico():
    # ponto meia graúdo: colunas de V, fio fofo, vão escuro entre os pontos
    # feltrada: o ponto só se adivinha, por cima de um fio macio e irregular
    c,l=26,34; u=xx/N*c+(ruido(96,1.7)-.5)*.35; v=yy/N*l+(ruido(97,1.7)-.5)*.35; x=u%1; d=np.abs(x-.5); y=(v+d*1.1)%1; p=np.sqrt(np.clip(1-((d-.25)/.30)**2,0,1))*np.sqrt(np.clip(1-((y-.5)/.62)**2,0,1))
    a=ruido(94,1.8); f=ruido(95,.75); h=.30*p+.45*a+.25*f; t=np.clip(.62+.13*(p-.6)+.30*(a-.5)+.16*(f-.5),0,1); salvar('trico',cor(t,(0,(70,69,69)),(.5,(150,148,145)),(1,(226,224,219))),h,np.full((N,N),.97),3)
for f in (madeira,mascara,trico): f() # as demais vêm de baixar_texturas.py e pintar.py
