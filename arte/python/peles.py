"""Pinta a pele de cada um no mapa da cabeça, os olhos e a pele das mãos. Uso: python peles.py [nomes]"""
import sys,os,math,numpy as np; aq=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,aq+'/../blender')
from PIL import Image; from scipy.ndimage import gaussian_filter as gf, zoom
from cabeca import *; from receitas import R
SA=aq+'/../../texturas/'; N=2048
def rd(n,sig,r,m='wrap'): x=gf(r.standard_normal((n,n)).astype('f4'),sig,mode=m); return x/x.std()
def cx(*c): return np.array(c,'f4')
def salva(n,rgb,a=None):
    x=np.clip(rgb if a is None else np.dstack([rgb,a]),0,1); Image.fromarray((x*255+.5).astype('u1')).save(SA+n+'.png')
def normal(H,px,forca=1.): # H em cm, px por cm; linha 0 = topo
    gy,gx=np.gradient(H); n=np.dstack([-gx*px*forca,gy*px*forca,np.ones_like(H)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n*.5+.5
def cabeca_(nome):
    x=R[nome]; t=x['tex']; r=np.random.default_rng(t['rnd']); M=1024; j=(np.arange(M)+.5)/M; s,tt=np.meshgrid(j,1-j); u,v=uv_de(s,tt); u=u.astype('f4');v=v.astype('f4'); a=np.abs(u); UV=np.c_[u.ravel(),v.ravel()]; up=lambda q:zoom(q.astype('f4'),2,order=1,grid_mode=True,mode='nearest'); ros=(a<8.8)&(v>-13)&(v<8); idx=np.where(ros.ravel())[0]
    G=lambda cu,cv,su,sv:np.exp(-((a-cu)/su)**2-((v-cv)/sv)**2)
    # rugas finas: as mesmas do relevo, mais estreitas e tremidas, e as que só aparecem na textura
    H=np.zeros(M*M,'f4'); tr=np.c_[gf(r.standard_normal((M,M)),14).ravel(),gf(r.standard_normal((M,M)),14).ravel()]; tr=tr/tr.std()*.045; q=(np.c_[a.ravel(),v.ravel()]+tr)[idx]; id_=t['idade']; L=[(l,f*.30,w*.38,0.) for l,f,w,b in x['vincos']]
    if id_>.2:
        for i in range(int(7*id_)): b=r.uniform(-.5,.9); L.append(([(4.6+r.uniform(0,.3),b*.3),(5.3,b*.75),(5.9+r.uniform(0,.5),b*1.3+r.uniform(-.2,.2))],.010*id_,.028,0))
        for i in range(int(9*id_)): c=1.7+r.uniform(0,2.6); L.append(([(c,-.75-r.uniform(0,.9)),(c+.35,-.95-r.uniform(0,.9)),(c+.8,-.85-r.uniform(0,.9))],.008*id_,.03,0))
        for i in range(int(8*id_)): c=r.uniform(.2,2.4); L.append(([(c,-5.95-r.uniform(0,.2)),(c*1.02+.03,-6.3),(c*1.04+.05,-6.62)],.009*id_,.028,0))
        for i in range(int(9*id_)): c=r.uniform(2.9,5.6); d=r.uniform(-7,-2.5); L.append(([(c,d),(c+.25,d-.9),(c+.15,d-1.9)],.009*id_,.035,0))
        for i in range(int(6*id_)): c=r.uniform(0,3.); d=r.uniform(3.3,6.8); L.append(([(c,d),(c+.8,d+r.uniform(-.1,.12)),(c+1.7,d-.12)],.008*id_,.03,0))
    for l,f,w,_ in L:
        c=curva(l,14); m=(q[:,0]>c[:,0].min()-.4)&(q[:,0]<c[:,0].max()+.4)&(q[:,1]>c[:,1].min()-.4)&(q[:,1]<c[:,1].max()+.4); k=np.where(m)[0]
        if len(k): D,_,K=dist_linha(q[k],c); H[idx[k]]-=(f*np.exp(-(D/w)**2)*np.sin(math.pi*np.clip(K,.03,.97))**.5).astype('f4')
    H=up(H.reshape(M,M)); lb=labio(u,v); Lb=up(suave(lb,-.07,.09)); A2=up(a);V2=up(v); U2=np.sign(np.linspace(-1,1,N))[None]*A2
    # poros, trama da pele
    po=(r.random((N,N))<.012).astype('f4'); po=gf(po,1.25); po/=po.max(); onde=up(.35+.9*G(0,-3.4,1.7,1.6)+.75*G(2.6,-3.4,1.5,1.6)+.35*G(0,3.6,3.,1.6)+.3*G(0,-9.8,1.6,1.2)); tra=np.minimum(np.abs(rd(N,(1.1,2.6),r)),np.abs(rd(N,(2.4,1.2),r))); fin=rd(N,1.0,r)*.4+rd(N,2.6,r)*.6; H+=(-.0085*t['poros']*po*np.clip(onde,0,1.5)+.0016*np.clip(tra,0,1.2)*(.5+.5*id_)+.0010*fin)*(1-Lb)
    H+=Lb*(.35+.65*id_)*(-.0065*np.clip(np.abs(rd(N,(9,1.7),r)),0,2)+.002*fin)
    # cor
    base=cx(*t['cor']); C=np.ones((N,N,3),'f4')*base; m1,m2,m3=rd(N,70,r),rd(N,22,r),rd(N,7,r); rb=t['rubor']; ver=up(.62*G(0,-3.9,1.5,1.5)+.42*G(1.55,-4.3,.8,.9)+.42*G(3.4,-3.1,2.5,1.9)+.30*G(0,-10.2,1.5,.9)+.22*G(0,3.,2.4,1.)+.42*G(7.6,-1.5,1.1,2.8)); ver=np.clip(ver*(1+.28*m1+.22*m2+.08*m3),0,1.2)
    C*=1+(.35+.65*id_)*(m1*.020+m2*.022+m3*.018)[...,None]*cx(.7,1.,1.1); C*=1+(ver*rb)[...,None]*cx(.02,-.17,-.16)
    C*=1-up(.16*np.exp(-((v-5)/3.2)**2)*np.exp(-(a/6)**2)*(id_*.3))[...,None]*cx(.2,.4,.7) # testa amarelada
    olh=up(np.exp(-((a-3.05)/1.75)**4-((v+.12)/1.15)**2)); C*=1-olh[...,None]*cx(.10,.19,.13)*(.45 if nome=='june' else 1+.7*id_+.8*t.get('roxo',0)); bol=up(G(2.6,-1.35,1.1,.42)); C*=1-bol[...,None]*cx(.10,.13,.06)*(.5+id_)
    rim=up(np.clip(1-np.abs(np.linalg.norm(((UV-0)*0+UV*0),axis=1).reshape(M,M)),0,0)) if False else 0
    if t.get('roxo'): C*=1-t['roxo']*(np.clip(.5+.5*m1,0,1)*up(np.clip(suave(-v,3,12),0,1))*.16)[...,None]*cx(1.,1.05,.75); C=C*.93+C.mean(2,keepdims=True)*cx(.96,1.,1.04)*.07
    vaso=np.exp(-(np.abs(rd(N,(4,5),r))/.055)**2)*np.clip(rd(N,18,r)-.2,0,1); C*=1-(vaso*np.clip(ver-.35,0,1)*max(id_-.2,0)*max(rb,0)*.40)[...,None]*cx(.12,.75,.75)
    # sardas e manchas
    def pinta(q,rs,forca,cor,onde):
        nonlocal C
        for _ in range(q):
            y,z=r.integers(20,N-20,2); w=onde[y,z]
            if r.random()>w: continue
            R_=r.uniform(*rs); k=int(R_*3+3); Y,X=np.mgrid[-k:k+1,-k:k+1]; y0,x0=max(y-k,0),max(z-k,0); y1,x1=min(y+k+1,N),min(z+k+1,N); g=np.exp(-((X*r.uniform(.8,1.2)+Y*r.uniform(-.4,.4))**2+Y**2)/(R_*R_))[y0-y+k:y1-y+k,x0-z+k:x1-z+k]; C[y0:y1,x0:x1]*=1-(g*forca*r.uniform(.4,1))[...,None]*cor
    pinta(int(3800*t['sardas']),(1.4,3.4),.30,cx(.35,.62,.8),up(np.clip(G(2.6,-2.6,2.6,1.6)+G(0,-2.4,1.2,1.4)+.12,0,1)))
    if id_>.6: pinta(260,(4,13),.30,cx(.35,.62,.8),up(np.clip(suave(a,2.5,6)+suave(v,3,6),.08,1)))
    pinta(26,(1.6,3.),.6,cx(.6,.8,.85),np.ones((N,N)))
    # barba por fazer, couro cabeludo, sobrancelha por baixo dos fios
    pelo=cx(*t['cabelo']); pt=gf((r.random((N,N))<.055).astype('f4'),.75); pt/=np.percentile(pt,99.5); pt=np.clip(pt,0,1)
    if nome!='june': bb=up(suave(barba_uv(u,v)+.12*gf(r.standard_normal((M,M)),4)*14,-.45,1.0)); so=t.get('sombra',.30); C=C*(1-(bb*so*.26)[...,None]*cx(1.,.86,.72)); C=C*(1-(bb*so*.62*pt)[...,None])+pelo*(bb*so*.62*pt)[...,None]; H+=bb*so*pt*.004
    cc=up(suave(cabelo_uv(u,v,t['entrada'])+.35*gf(r.standard_normal((M,M)),3)*10,-.7,1.0)); k=(cc*(.42+.40*pt)*(1.6 if nome=='june' else 1. if nome=='ellis' else .45))[...,None]; k=np.clip(k,0,.93); k=k*0 if t.get('bicho') else k; C=C*(1-k)+pelo*k; ss=up(suave(sobr_uv(u,v),-.10,.16)); k=(ss*t['sobr']*(.45+.55*pt))[...,None]; C=C*(1-k)+pelo*k
    # lábios
    bo=cx(*t['boca']); q=1+(.35+.65*id_)*(.10*m3+.07*rd(N,(9,2),r)); lin=up(np.exp(-(np.abs(v+7.25)/.13)**2)*suave(2.42-a,0,.3)); C=C*(1-Lb[...,None]*.82)+bo*q[...,None]*Lb[...,None]*.82; C*=1-lin[...,None]*cx(.55,.72,.70)
    # borda molhada da pálpebra e dentro da narina
    o0=dict(OLHO); an=np.array([uv0(*palpebra(o0,k,l,.115)) for l in(1,-1) for k in np.linspace(0,1,40)]); k=np.where(((a>1.2)&(a<5)&(np.abs(v)<1.2)).ravel())[0]; d=np.full(M*M,9.); d[k]=np.sqrt(((np.c_[a.ravel(),v.ravel()][k][:,None]-an[None])**2).sum(-1).min(1)); br=up(np.exp(-(d.reshape(M,M)/.085)**2)); C=C*(1-br[...,None]*.55)+cx(.56,.27,.24)*(1. if not t.get('roxo') else .7)*br[...,None]*.55
    na=up(np.exp(-((a-.80)/.27)**2-((v+4.98)/.14)**2)); C*=1-na[...,None]*cx(.72,.85,.85)
    rug=np.clip(.56-.13*up(np.clip(G(0,-3.3,1.4,2.2)+.6*G(0,3.6,3.2,1.6),0,1))-.20*Lb+.05*po-.05*m3*.4+.04*id_,.2,.8)
    if t.get('bicho'): # pele que nunca viu sol: veias azuis por baixo, manchas translúcidas, brilho de peixe
        ve=np.exp(-(np.abs(rd(N,(30,24),r)+.35*rd(N,9,r))/.045)**2); v2=np.exp(-(np.abs(rd(N,(14,15),r))/.05)**2); C*=1-((ve*.26+v2*.15)*np.clip(.6+.5*m1,0,1))[...,None]*cx(1.,.62,.42); C*=1-up(np.exp(-((a-3.9)/1.5)**2-((v-.5)/1.2)**2))[...,None]*cx(.34,.38,.28); C*=1-(np.clip(m2-1.,0,1)*.25)[...,None]*cx(.8,.5,.4); H+=.0035*np.abs(rd(N,(5,8),r))*(1-Lb); rug=np.clip(rug-.24,.12,.6)
    # o que é longe do rosto tem outra escala de pixel: some com o relevo
    H*=np.clip((8.95-A2)/.4,0,1)*np.clip((V2+12.4)/.6,0,1)*np.clip((6.95-V2)/.4,0,1); salva('pele_'+nome,C,rug); salva('pele_'+nome+'_n',normal(H,N*.04)); print('pele',nome,C.mean((0,1)))
def maos():
    r=np.random.default_rng(4); n=512; po=gf((r.random((n,n))<.02).astype('f4'),1.1,mode='wrap'); po/=po.max(); tr=np.minimum(np.abs(rd(n,(1.3,3.2),r)),np.abs(rd(n,(3.2,1.4),r))); H=.004*np.clip(tr,0,1.2)-.004*po; C=np.ones((n,n,3))*(1+(rd(n,40,r)*.03+rd(n,9,r)*.03+rd(n,3,r)*.015)[...,None]*cx(.7,1,1.1)); C*=1-(np.exp(-(np.abs(rd(n,26,r))/.05)**2)*.08)[...,None]*cx(1.,.6,.4); C*=1-(np.clip(rd(n,4,r)-1.9,0,1)*.3)[...,None]*cx(.3,.6,.8); salva('pele_mao',C*.80,np.clip(.55+.03*rd(n,4,r),0,1)); salva('pele_mao_n',normal(H,90))
def olho_bicho():
    r=np.random.default_rng(3); n=512; y,x=np.mgrid[0:n,0:n]; X=(x+.5)/n*2-1; Y=1-(y+.5)/n*2; q=np.hypot(X,Y); f=rd(n,18,r)*.5+rd(n,6,r)*.3; C=np.ones((n,n,3))*cx(.62,.68,.66); m=1-suave(q,.62,.72); C=C*(1-m[...,None])+cx(.44,.55,.56)*(1+.12*f)[...,None]*m[...,None]; a_=np.exp(-((q-.66)/.05)**2); C*=1-a_[...,None]*.7; p=1-suave(q,.20,.34); C=C*(1-p[...,None]*.75)+cx(.10,.14,.15)*p[...,None]*.75; ca=np.exp(-((X+.08)**2+(Y-.05)**2)/.06); C+=ca[...,None]*.10; salva('olho_bicho',C)
def olho(nome,fora,dentro,borda,pup=(.125,.160),branco=(.83,.79,.745)):
    r=np.random.default_rng(7); n=512; y,x=np.mgrid[0:n,0:n]; X=(x+.5)/n*2-1; Y=1-(y+.5)/n*2; q=np.hypot(X,Y); a=np.arctan2(Y,X); C=np.ones((n,n,3),'f4')*cx(*branco); C*=1-(np.clip(q-.5,0,1)**1.3*.75)[...,None]*cx(.18,.62,.62)
    for i in range(46): # vasinhos
        b=r.uniform(0,6.283); p=np.array([math.cos(b),math.sin(b)])*.99; d=-p+r.normal(0,.3,2); w=r.uniform(.4,1.)
        for k in range(int(r.uniform(18,46))):
            d+=r.normal(0,.22,2); d/=np.linalg.norm(d); p=p+d*.011; ix,iy=int((p[0]+1)*n/2),int((1-p[1])*n/2)
            if 1<ix<n-2 and 1<iy<n-2 and np.hypot(*p)>.52: C[iy,ix]*=1-.42*w*cx(.15,.8,.8); C[iy,ix+1]*=1-.2*w*cx(.15,.8,.8)
    Ri=.485; f=rd(256,(1,1),r); ang=((a/(2*math.pi)+.5)*1024).astype(int)%1024; fi=gf(r.standard_normal((40,1024)),(6,1.6),mode='wrap'); fi/=fi.std(); fb=fi[np.clip((q/Ri*39).astype(int),0,39),ang]; t=np.clip(q/Ri,0,1); I=cx(*dentro)*(1-suave(t,.35,.75))[...,None]+cx(*fora)*suave(t,.35,.75)[...,None]; I=I*(1+.28*fb)[...,None]; I=I*(1-suave(t,.80,1.)[...,None]*.85)+cx(*borda)*suave(t,.80,1.)[...,None]*.6; I*=(1-.35*suave(Y,-.1,.45))[...,None]; I*=suave(q,*pup)[...,None]; m=1-suave(q,Ri-.022,Ri+.03); C=C*(1-m[...,None])+I*m[...,None]; salva('olho_'+nome,C)
if __name__=='__main__':
    n=sys.argv[1:] or ['june','harlan','pell','ellis','criatura','resto']
    if 'resto' in n: maos(); olho_bicho(); olho('castanho',(.40,.215,.095),(.62,.35,.15),(.05,.03,.02)); olho('june',(.27,.155,.080),(.43,.27,.135),(.035,.022,.018),(.185,.225),(.76,.725,.69)); olho('cinza',(.46,.54,.57),(.62,.60,.48),(.08,.10,.12))
    for k in n:
        if k in R: cabeca_(k)
