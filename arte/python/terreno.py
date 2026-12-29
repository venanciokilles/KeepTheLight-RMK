"""Gera a ilha: alturas, mapa de superfícies e posições de tudo. Uso: python3 arte/python/terreno.py
Coordenadas do Godot: +x leste, +z sul, y para cima, nível do mar = 0."""
import numpy as np, json, os
from PIL import Image
R=os.path.join(os.path.dirname(__file__),'..','..','mundo')
LADO=320.; N=401; PASSO=LADO/(N-1)
eixo=np.linspace(-LADO/2,LADO/2,N); X,Z=np.meshgrid(eixo,eixo)
rng=np.random.default_rng(1987)
def ruido(seed,beta,fmin,fmax,n=N):
    r=np.random.default_rng(seed); k=np.fft.fftfreq(n)*n; a,b=np.meshgrid(k,k,indexing='ij'); f=np.hypot(a,b); f[0,0]=1
    w=np.fft.fft2(r.standard_normal((n,n)))*f**-beta*(f>=fmin)*(f<=fmax); o=np.real(np.fft.ifft2(w)); return o/o.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

# lugares: x, z, altura, raio plano, raio de transição
L=dict(cais=(0,118,1.5,5,16),casa_barcos=(-21,108,2.1,8,12),casa=(19,62,9.,9,13),galpao=(-17,33,14.5,6,10),
       farol=(4,-8,21.5,9,18),cemiterio=(58,8,14.5,8,12),antena=(84,-16,12.5,10,13),sirene=(-2,-88,10.5,7,12),
       cerca=(-60,4,11.,4,10),praia=(-101,14,.9,9,18))
T=[ # trilhas (x,z); alturas saem dos lugares e são interpoladas
 [('cais',),(3,104),(10,88),(12,74),('casa_f',16.6,69.2)],
 [(12,74),(4,58),(-6,46),('galpao_f',-10.5,34)],
 [(-6,46),(4,34),(9,18),('farol_f',4,1)],
 [('cais',),(-9,113),('barcos_f',-21,101)],
 [(9,18),(24,8),(42,7),('cemiterio',),(70,-3),('antena',)],
 [('farol_f',4,1),(-9,-5),(-12,-24),(-5,-46),(2,-66),('sirene_f',-2,-81)],
 [(4,34),(-10,22),(-28,12),(-44,5),('cerca',),(-72,7),(-82,15),(-92,12),('praia',)]]
FIX={'casa_f':9.,'galpao_f':14.5,'farol_f':21.5,'barcos_f':2.1,'sirene_f':10.5,(12,74):8.6,(-6,46):11.6,(4,34):14.6,(9,18):18.6}

ang=np.arctan2(Z,X); r=np.hypot(X/104.,Z/116.)
borda=1+.09*np.sin(ang*3+.6)+.07*np.sin(ang*5-1.1)+.045*np.sin(ang*9+2)+.02*ruido(1,1.2,6,40)
d=r/borda
oeste=np.exp(-((np.abs(ang)-np.pi+.12)/.42)**2)*(X<0); sul=np.exp(-((ang-np.pi/2)/.42)**2); suave=np.clip(oeste+sul,0,1)
H=22*(1-ss(.0,1.02,d))+3.5*(1-ss(.7,1.,d)); falesia=5.5*(1-ss(.93,1.0,d))*(1-suave); H=H*.88+falesia
H+=(ruido(2,1.7,3,60)*1.25+ruido(3,1.3,14,120)*.32)*(1-ss(.85,1.05,d))
fundo=-1.2-13*ss(1.,1.5,d)+ruido(4,1.5,4,60)*.7
H=np.where(d<1,H,0)*(1-ss(.96,1.04,d))+fundo*ss(.94,1.06,d)
def aplanar(H,x,z,h,r0,r1): w=1-ss(r0,r0+r1,np.hypot(X-x,Z-z)); return H*(1-w)+h*w
for x,z,h,a,b in L.values(): H=aplanar(H,x,z,h,a,b)

def ponto(p):
    if isinstance(p[0],str):
        if len(p)==1: x,z,h,*_=L[p[0]]; return x,z,h
        return p[1],p[2],FIX[p[0]]
    return p[0],p[1],FIX.get(p)
def catmull(P,n=14):
    P=np.array(P); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,e=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    o.append(P[-1]); return np.array(o)
trilhas=[]; caminho=np.full((N,N),99.); alvo=np.zeros((N,N))
for t in T:
    P=[ponto(p) for p in t]; xy=np.array([(p[0],p[1]) for p in P],float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))]
    k=[i for i,p in enumerate(P) if p[2] is not None]; hs=np.interp(s,s[k],[P[i][2] for i in k])
    C=catmull(np.c_[xy,hs]); trilhas.append(C)
    for a,b in zip(C[:-1],C[1:]):
        v=b[:2]-a[:2]; u=np.clip(((X-a[0])*v[0]+(Z-a[1])*v[1])/(v@v+1e-9),0,1); dd=np.hypot(X-a[0]-u*v[0],Z-a[1]-u*v[1])
        m=dd<caminho; caminho=np.where(m,dd,caminho); alvo=np.where(m,a[2]+(b[2]-a[2])*u,alvo)
w=1-ss(1.6,8.5,caminho); H=H*(1-w)+(alvo-.10*(1-ss(.2,1.5,caminho)))*w
for n in('farol','casa','galpao','casa_barcos','sirene'): x,z,h,a,b=L[n]; H=aplanar(H,x,z,h,a*.62,3)
# água só onde o mar chega: buraco seco abaixo do nível do mar vira chão
from collections import deque
mar=np.zeros((N,N),bool); f=deque([(0,0)]); mar[0,0]=True; baixo=H<.35
while f:
    j,i=f.popleft()
    for a_,b_ in((j+1,i),(j-1,i),(j,i+1),(j,i-1)):
        if 0<=a_<N and 0<=b_<N and baixo[a_,b_] and not mar[a_,b_]: mar[a_,b_]=True; f.append((a_,b_))
print('poças abaixo do mar tapadas:',int((baixo&~mar).sum()))
funda=1-ss(9,15,np.hypot(X+3,Z-95)); H=np.maximum(H,np.where(mar,H,1.0)*1.0); H=np.maximum(H,1.7*funda+H*(1-funda))
H=H.astype(np.float32)

gy,gx=np.gradient(H,PASSO); incl=np.hypot(gx,gy)
n1=ruido(8,1.3,10,150)
terra=(1-ss(.9,2.1,caminho+n1*.28)); areia=ss(2.6,1.2,H+n1*.3)*(1-ss(.5,.9,incl)); areia=np.maximum(areia,(1-ss(9,17,np.hypot(X+101,Z-14)+n1))*(H<3.2))
rocha=ss(.62,.95,incl+n1*.06); 
perto=np.ones_like(H)
for n,(rr) in dict(farol=5.6,casa=5.8,galpao=4.3,casa_barcos=6.4,sirene=4.4).items(): perto*=ss(rr,rr+1.6,np.hypot(X-L[n][0],Z-L[n][1]))
terra=np.maximum(terra,(1-perto)*.8)
relva=np.clip(1-terra*1.3-areia*1.4-rocha*1.5,0,1)*ss(1.8,3.2,H)*perto
Image.fromarray((np.dstack([np.clip(v,0,1) for v in(terra,areia,rocha,relva)])*255).astype(np.uint8),'RGBA').save(R+'/superficies.bin',format='PNG')
H.tofile(R+'/alturas.bin')

def alt(x,z):
    u=(x+LADO/2)/PASSO; v=(z+LADO/2)/PASSO; i=int(np.clip(u,0,N-2)); j=int(np.clip(v,0,N-2)); a=u-i; b=v-j
    return float((H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b)
def val(M,x,z): return float(M[int(np.clip(round((z+160)/PASSO),0,N-1)),int(np.clip(round((x+160)/PASSO),0,N-1))])
O=[]
def por(cena,x,z,rot=0,esc=1.,dy=0.,y=None,inc=0.,nome=None,**k):
    if cena.startswith('cerca'): # cerca nenhuma pode atravessar uma trilha
        r=np.radians(rot); dx,dz=np.cos(r)*1.05,-np.sin(r)*1.05
        if min(val(caminho,x+dx*t,z+dz*t) for t in(-1,-.5,0,.5,1))<1.35: return
    o=dict(cena=cena,pos=[round(float(x),3),round((alt(x,z) if y is None else y)+dy,3),round(float(z),3)],rot=round(float(rot),2),esc=round(float(esc),3))
    if inc: o['inc']=round(float(inc),2)
    if nome: o['nome']=nome
    o.update(k); O.append(o)
g=lambda a,b: rng.uniform(a,b)
# prédios (frente do modelo = +z)
por('farol',4,-8,y=21.5,nome='Farol'); por('caixa',4-.9,-8-1.4,y=21.5,dy=.04,rot=20); por('casa',19,62,y=9.,rot=0,nome='Casa'); por('galpao',-17,33,y=14.5,rot=90,nome='Galpao')
por('casa_barcos',-21,108,y=2.1,rot=180,nome='CasaDeBarcos'); por('casa_sirene',-2,-88,y=10.5,rot=0,nome='CasaDaSirene'); por('cais',0,117,y=0,nome='Cais')
# postes ao longo das trilhas
def ao_longo(C,ini,cada,lado,fim=1e9):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; q=ini
    while q<min(s[-1],fim):
        i=min(np.searchsorted(s,q),len(C)-1); i=max(i,1); t=C[i,:2]-C[i-1,:2]; t/=np.linalg.norm(t)+1e-9; nrm=np.array([-t[1],t[0]])*lado; yield C[i,:2]+nrm*2.0,nrm,t; q+=cada; lado=-lado; 
np_=0
for C,ini,cada,lado in[(trilhas[0],9,17,1),(trilhas[1],12,18,-1),(trilhas[2],10,17,1),(trilhas[4],13,19,-1),(trilhas[5],15,19,1),(trilhas[6],16,19,1)]:
    for p,nrm,t in ao_longo(C,ini,cada,lado):
        if p[0]<-70: continue
        por('poste',p[0],p[1],rot=np.degrees(np.arctan2(-nrm[0],-nrm[1])),inc=g(-3,3),nome=f'Poste{np_:02d}'); np_+=1
por('poste',3.2,-78.5,rot=-90,nome=f'Poste{np_:02d}')
# cercas de madeira velha
for C,a,b,l in[(trilhas[0],20,46,-1),(trilhas[2],8,30,-1),(trilhas[4],18,44,1),(trilhas[5],30,58,-1)]:
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]
    for q in np.arange(a,b,2.2):
        i=max(1,np.searchsorted(s,q)); t=C[i,:2]-C[i-1,:2]; t/=np.linalg.norm(t); p=C[i,:2]+np.array([-t[1],t[0]])*l*2.9
        if rng.random()<.86: por('cerca_velha' if rng.random()<.7 else 'cerca_quebrada',p[0],p[1],rot=np.degrees(np.arctan2(-t[1],t[0])),inc=g(-5,5))
# cerca branca torta na descida oeste, dos dois lados da trilha, para guiar até a praia
C=trilhas[6]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; i0=np.argmin(np.hypot(C[:,0]+52,C[:,1]-4)); 
for l in(1,-1):
    for q in np.arange(s[i0],s[-1]-9,1.9):
        i=np.searchsorted(s,q); t=C[i,:2]-C[i-1,:2]; t/=np.linalg.norm(t); p=C[i,:2]+np.array([-t[1],t[0]])*l*1.9
        if l==-1 and rng.random()<.45: continue
        por('cerca_branca',p[0],p[1],rot=np.degrees(np.arctan2(-t[1],t[0])),inc=g(-11,11))
# cemitério e antena
for i,(x,z) in enumerate([(55,4),(58,3.2),(61,4.2),(56,9.5),(59.8,10.2)]): por(['lapide_a','cruz','lapide_b','cruz','lapide_a'][i],x,z,rot=g(-14,14),inc=g(-8,8))
for a in np.arange(0,360,24):
    if 195<a<260: continue
    x=58+7.2*np.cos(np.radians(a)); z=7+6.2*np.sin(np.radians(a)); por('cerca_velha',x,z,rot=-a+90,inc=g(-6,6),esc=.85)
por('antena',84,-16,rot=28,nome='Antena')
# praia
por('capa',-103.5,17,rot=35,dy=.62,nome='Capa'); por('pedra_chata',-103.5,17,rot=20,dy=-.15)
# objetos soltos
for c,x,z,ro in[('barril',2.2,115.5,0),('barril',2.9,114.4,40),('caixa',-2.4,115.6,12),('caixa',-2.6,114.3,-20),('covo',-3.4,116.4,30),('covo',-13.4,103,75),('covo',-13.2,104.6,95),('covo',-13.8,104,10),
  ('ancora',-28.6,99,25),('rolo_corda',-1.2,113.6,0),('boia',-14.3,101.4,0),('boia',-14.6,100.6,80),('barco',-32,112,64),('barril',12.6,58.6,0),('lenha',25.4,62.2,90),
  ('barril',-12.6,29.2,0),('barril',-12.4,28.2,0),('caixa',-12.8,38.4,15),('covo',-95,20.5,40),('barco',-93,2.5,-38),('caixa',9.4,-4,33),('barril',10,-5.4,0),('barril',2.7,-84.2,0)]: por(c,x,z,rot=ro)
# árvores mortas e arbustos
ocup=[(v[0],v[1],v[3]+4) for v in L.values()]
def livre(x,z,m): return all(np.hypot(x-a,z-b)>c+m-3 for a,b,c in ocup) and val(caminho,x,z)>m
k=0
while k<34:
    x,z=g(-90,90),g(-105,108)
    if alt(x,z)>4 and val(incl,x,z)<.6 and livre(x,z,3.6): por(f'arvore_{"abc"[k%3]}',x,z,rot=g(0,360),esc=g(.8,1.3),dy=-.12); ocup.append((x,z,3)); k+=1
k=0
while k<150:
    x,z=g(-100,100),g(-112,112)
    if alt(x,z)>2.6 and val(incl,x,z)<.75 and livre(x,z,2.6): por(f'arbusto_{"ab"[k%2]}',x,z,rot=g(0,360),esc=g(.7,1.45),dy=-.05); k+=1
# pedras: encostas e costa
k=t=0
while k<90 and t<9000:
    t+=1; x,z=g(-105,105),g(-118,118); h=alt(x,z)
    if h>2.5 and val(caminho,x,z)>3.2 and livre(x,z,3.5) and rng.random()<.12+val(rocha,x,z): por(f'pedra_{"abcdef"[k%6]}',x,z,rot=g(0,360),esc=g(.35,1.5)*(1+val(rocha,x,z)*.8),dy=-.3); k+=1
k=t=0
while k<230 and t<40000:
    t+=1; x,z=g(-140,140),g(-150,150); h=alt(x,z)
    if -2.6<h<1.6 and not(abs(x)<11 and z>95) and np.hypot(x+101,z-14)>13 and not(-34<x<-9 and z>104) and np.hypot(x+93,z-2.5)>6: 
        por(f'pedra_{"abcdef"[k%6]}',x,z,rot=g(0,360),esc=g(1.,3.3)*(1.25 if h<-.5 else 1),dy=-.4); k+=1
json.dump(dict(lado=LADO,n=N,passo=PASSO,lugares={k:[v[0],v[2],v[1]] for k,v in L.items()},objetos=O),open(R+'/mapa.json','w'),indent=0,ensure_ascii=False)
print(len(O),'objetos;',np_+1,'postes; altura',H.min(),H.max(),'; inclinação máx. na trilha',incl[caminho<1].max())
img=np.dstack([np.clip(H/24,0,1)]*3)*.6+.15; img[H<0]=(.08,.13,.2); sh=np.clip(.5+(gx+gy)*.4,0,1)[...,None]; img=img*.5+img*sh; img[terra>.5]=(.55,.4,.25); img[(areia>.5)&(H>0)]=(.8,.75,.5)
Im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).resize((1203,1203))
from PIL import ImageDraw; D=ImageDraw.Draw(Im)
for o in O:
    x,_,z=o['pos']; u,v=(x+160)/LADO*1203,(z+160)/LADO*1203; c={'poste':'yellow','capa':'yellow'}.get(o['cena'],'gray' if 'pedra' in o['cena'] else 'green' if 'ar' == o['cena'][:2] else 'white' if 'cerca' in o['cena'] else 'red'); q=5 if o.get('nome') else 2; D.ellipse([u-q,v-q,u+q,v+q],fill=c)
import sys
if len(sys.argv)>1: Im.save(sys.argv[1])

# ---------- relva: um arquivo binário com as posições, em blocos de 20 m (lido por scripts/mundo.gd)
import numpy as _n, struct
from PIL import Image as _I
def _relva():
    r=_n.random.default_rng(12); alt=_n.fromfile(R+'/alturas.bin','<f4').reshape(N,N); sup=_n.asarray(_I.open(R+'/superficies.bin').convert('RGBA')).astype(float)/255; ls=sup.shape[0]
    def am(a,x,z,l): 
        u=_n.clip((x/LADO+.5)*(l-1),0,l-1.001); v=_n.clip((z/LADO+.5)*(l-1),0,l-1.001); i=u.astype(int); j=v.astype(int); fu=u-i; fv=v-j; return (a[j,i]*(1-fu)+a[j,i+1]*fu)*(1-fv)+(a[j+1,i]*(1-fu)+a[j+1,i+1]*fu)*fv
    q=int(LADO*LADO*15); x=r.uniform(-LADO/2,LADO/2,q); z=r.uniform(-LADO/2,LADO/2,q); y=am(alt,x,z,N); d=am(sup[...,3],x,z,ls); e=.5; dec=_n.hypot(am(alt,x+e,z,N)-y,am(alt,x,z+e,N)-y)/e
    manchas=.55+.45*_n.sin(x*.21+_n.sin(z*.13)*2)*_n.sin(z*.17+_n.cos(x*.11)*2); ok=(r.random(q)<d*manchas)&(y>2.3)&(dec<.95)
    for o in O: # nada de relva atravessando piso
        m={'farol':5.4,'casa':0,'galpao':0,'casa_barcos':0,'casa_sirene':0}.get(o['cena']); 
        if m is None: continue
        w,p=dict(casa=(4.6,5.2),galpao=(3.1,2.8),casa_barcos=(4,5),casa_sirene=(3.1,2.9)).get(o['cena'],(m,m)); a=_n.radians(o['rot']); dx,dz=x-o['pos'][0],z-o['pos'][2]; lx=dx*_n.cos(a)-dz*_n.sin(a); lz=dx*_n.sin(a)+dz*_n.cos(a); ok&=~((abs(lx)<w)&(abs(lz)<p)) if m==0 else _n.hypot(dx,dz)>m
    import json as _j
    for a_ in _j.load(open(R+'/achados.json')): # o mato abre em volta do que está escondido, senão ninguém enxerga
        if a_['em']=='': ok&=_n.hypot(x-a_['pos'][0],z-a_['pos'][2])>.75+.35*r.random(q)
    x,y,z=x[ok],y[ok],z[ok]; n=len(x); u=r.random(n); costa=_n.clip((7-y)/5,0,1); tipo=_n.where(u<.05+.10*costa,3,_n.where(u<.22+.45*costa,2,_n.where(u<.62,0,1))); esc=r.uniform(.7,1.35,n); a=r.uniform(0,6.283,n); c,s=_n.cos(a)*esc,_n.sin(a)*esc
    B=_n.stack([c,0*c,s,x, 0*c,esc*r.uniform(.8,1.25,n),0*c,y-.02, -s,0*c,c,z],1).astype('<f4'); bl=20; bx=((x+LADO/2)//bl).astype(int); bz=((z+LADO/2)//bl).astype(int); L=int(LADO//bl); ch=(tipo*L*L+bz*L+bx); od=_n.argsort(ch,kind='stable'); ch=ch[od]; B=B[od]; ids,ini,cnt=_n.unique(ch,return_index=True,return_counts=True)
    with open(R+'/relva.bin','wb') as f:
        f.write(struct.pack('<i',len(ids))); [f.write(struct.pack('<iiii',int(i//(L*L)),int(i%L),int((i//L)%L),int(k))) for i,k in zip(ids,cnt)]; f.write(B.tobytes())
    print(n,'tufos em',len(ids),'blocos')
_relva()
