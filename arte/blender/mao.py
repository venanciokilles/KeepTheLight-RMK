"""A mão de Ellis segurando a lanterna de sinal. Esculpida por campo de distância: ossos viram volumes que se fundem, e a
superfície sai numa malha só. Forma simples e expressiva: dedos grossos de luva, poucas dobras, todas grandes."""
from estruturas import *
import numpy as np

def cap(P,a,b,ra,rb):
    """cápsula que afina de ra (em a) para rb (em b)"""
    a=np.array(a,float); b=np.array(b,float); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-(a+t[...,None]*d),axis=-1)-(ra+(rb-ra)*t)
def elip(P,c,r): q=(P-np.array(c,float))/np.array(r,float); n=np.linalg.norm(q,axis=-1); return (n-1)*min(r)
def une(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def tira(a,b,k): h=np.clip(.5-.5*(b+a)/k,0,1); return a*(1-h)-b*h+k*h*(1-h)

def malha_sdf(k,f,lo,hi,passo,mat,tom=.5,gasto=None,uvf=None,regiao=None):
    """redes de superfície: um vértice por célula cortada, no ponto médio dos cortes"""
    ax=[np.arange(lo[i],hi[i]+passo,passo) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=np.empty(G.shape[:3])
    for i in range(0,G.shape[0],24): D[i:i+24]=f(G[i:i+24])
    n=np.array(D.shape); s=D<0; cant=[(i,j,l) for i in(0,1) for j in(0,1) for l in(0,1)]; c=lambda A,o: A[o[0]:n[0]-1+o[0],o[1]:n[1]-1+o[1],o[2]:n[2]-1+o[2]]
    soma=sum(c(s,o).astype(int) for o in cant); viva=(soma>0)&(soma<8); acc=np.zeros(viva.shape+(3,)); cnt=np.zeros(viva.shape)
    for a in cant:
        for e in range(3):
            if a[e]: continue
            b=tuple(a[i]+(i==e) for i in range(3)); da,db=c(D,a),c(D,b); m=(da<0)!=(db<0); t=np.where(m,da/np.where(m,da-db,1),0)
            for i in range(3): acc[...,i]+=m*(a[i]+(t if i==e else 0))
            cnt+=m
    idx=-np.ones(viva.shape,int); W=np.argwhere(viva); idx[viva]=np.arange(len(W)); V_=np.array(lo)+(W+acc[viva]/cnt[viva][:,None])*passo; F=[]
    for e in range(3):
        u,w=[(1,2),(2,0),(0,1)][e]; sh=[slice(None)]*3; sh[e]=slice(0,-1); sh2=[slice(None)]*3; sh2[e]=slice(1,None); a,b=s[tuple(sh)],s[tuple(sh2)]
        for q in np.argwhere(a!=b):
            if q[u]<1 or q[w]<1 or q[u]>=viva.shape[u] or q[w]>=viva.shape[w]: continue
            du=np.eye(3,dtype=int)[u]; dw=np.eye(3,dtype=int)[w]; r=[idx[tuple(q-du-dw)],idx[tuple(q-dw)],idx[tuple(q)],idx[tuple(q-du)]]
            if min(r)>=0: F.append(r if a[tuple(q)] else r[::-1])
    N=np.zeros_like(V_); A=V_[np.array(F)]; nf=np.cross(A[:,2]-A[:,0],A[:,3]-A[:,1])
    for j in range(4): np.add.at(N,np.array(F)[:,j],nf)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    # curvatura: o que salta fica mais claro de tão gasto
    g=np.clip((f((V_+N*.004)[None])[0]-.004+ -(f((V_-N*.004)[None])[0]+.004))*-1,-1,1) if gasto is None else gasto(V_)
    uv=[]
    for fc,no in zip(F,nf): e=int(np.argmax(np.abs(no))); u,w=[(1,2),(0,2),(0,1)][e]; uv.append([(V_[v][u],V_[v][w]) for v in fc])
    if uvf: uv=uvf(V_,F)
    if regiao is None: k.malha([tuple(v) for v in V_],F,mat,uv,tom,[[float(max(g[v],0)) for v in fc] for fc in F]); return
    Fa=np.array(F); dentro=regiao(A.mean(1))<0; R=np.where(dentro,'mao_reforco',mat); toca=np.zeros((len(V_),2),bool)
    for j in range(4): toca[Fa[dentro,j],0]=True; toca[Fa[~dentro,j],1]=True
    b=np.where(toca.all(1))[0]
    for _ in range(3): # a divisa entre os tecidos escorrega até cair em cima da costura
        c=regiao(V_[b]); G=np.stack([regiao(V_[b]+np.array(e)*.0004)-c for e in np.eye(3)],-1)/.0004; G/=np.maximum((G**2).sum(1),.2)[:,None]; V_[b]-=np.clip(G*c[:,None],-.0011,.0011)
    for m in sorted(set(R)):
        Fi=[i for i in range(len(F)) if R[i]==m]; us=sorted({v for i in Fi for v in F[i]}); q={v:n for n,v in enumerate(us)}
        k.malha([tuple(V_[v]) for v in us],[[q[v] for v in F[i]] for i in Fi],m,[uv[i] for i in Fi],tom,[[float(max(g[v],0)) for v in F[i]] for i in Fi])

ZD=(.0400,.0134,-.0134,-.0392) # altura de cada dedo na alça, do indicador ao mindinho
def dedos():
    """juntas de cada dedo: nó, meio, ponta"""
    r=[]
    for i,z in enumerate(ZD):
        e=(1.,1.05,1.,.86)[i]; r.append(((.043,.012-.004*abs(i-1.2),z*1.04),(.027*e+.002,.043*e,z*1.02),(-.013*e,.040*e,z),(-.036*e,.013,z*.97),(-.031,-.003,z*.95)))
    return r

PUL=np.array((.10,-.92,-.36)); PUL/=np.linalg.norm(PUL); PO=np.array((.043,-.082,-.002)) # eixo do pulso
def vinco(f,P,J,u,c,fundo,larg=.0021,pregas=11):
    """costura que aperta o acolchoado em volta do dedo: sulco e o franzido do náilon dos dois lados"""
    u=np.array(u,float); u/=np.linalg.norm(u); q=P-np.array(J,float); s=q@u; x=np.cross(u,(.3,.2,.9)); x/=np.linalg.norm(x); y=np.cross(u,x); an=np.arctan2(q@y,q@x)
    return f+fundo*np.exp(-(s/larg)**2)+.0006*np.cos(an*pregas+c)*np.exp(-(s/.0075)**2)
def luva(P,qual=0):
    """luva de esqui dos anos 80: gomos de náilon cheios entre costuras, elástico franzido no pulso, punho largo por cima da manga"""
    D=None
    for i,(a,b,c,d,e) in enumerate(dedos()):
        a,b,c,d,e=(np.array(x) for x in(a,b,c,d,e)); q=.0170-(.0014 if i==3 else 0); f=une(cap(P,a,b,q*1.10,q*1.04),cap(P,b,c,q*1.07,q*1.05),.010); f=une(f,cap(P,c,d,q*1.05,q*1.03),.009); f=une(f,cap(P,d,e,q*1.02,q*.92),.008)
        f=vinco(f,P,(a+b)/2+(b-a)*.12,b-a,i,.0030); f=vinco(f,P,(b+c)/2+(c-b)*.18,c-b,i*2,.0030); f=vinco(f,P,(c+d)/2+(d-c)*.30,d-c,i*3,.0026); D=f if D is None else une(D,f,.0026)
    M_=None
    for i,(a,*_) in enumerate(dedos()): f=cap(P,(.046,-.082,ZD[i]*.55-.002),a,.0215,.0200); M_=f if M_ is None else une(M_,f,.016)
    M_=une(M_,cap(P,(.030,-.066,.012),(.024,-.018,.018),.0225,.0190),.016); M_=une(M_,cap(P,(.034,-.066,-.022),(.030,-.012,-.030),.0215,.0175),.016)
    for i,(a,*_) in enumerate(dedos()): M_=une(M_,elip(P,(a[0]+.0050,a[1]-.004,a[2]),(.0165,.0170,.0150)),.010)
    costas=np.clip((P[...,0]-.036)/.012,0,1); z=P[...,2]; y=P[...,1]
    for y0,cv in((-.028,10.),(-.053,7.)): s=y-(y0-cv*z*z); M_=M_+costas*(.0030*np.exp(-(s/.0023)**2)+.0006*np.cos(z*420)*np.exp(-(s/.008)**2)) # gomos nas costas, em arco
    F_=D; D=une(D,M_,.0050)
    if qual==2: return F_,M_
    p0,p1,p2,p3=(np.array(x) for x in((.030,-.066,.014),(.002,-.043,.042),(-.026,-.016,.0605),(-.031,.019,.0635)))
    T=une(cap(P,p0,p1,.0245,.0222),cap(P,p1,p2,.0215,.0195),.010); T=une(T,cap(P,p2,p3,.0192,.0176),.008); T=vinco(T,P,(p1+p2)/2,p2-p1,1.,.0032); T=vinco(T,P,p2+(p3-p2)*.25,p3-p2,2.,.0028); T=vinco(T,P,p1-(p1-p0)*.35,p1-p0,0.,.0026)
    if qual==1: return tira(T,cap(P,(0,0,-.1),(0,0,.1),.0168,.0168),.002) # o polegar é malha à parte: abre sem esticar o tecido do indicador
    q=P-PO; t=q@PUL; r=np.linalg.norm(q-t[...,None]*PUL,axis=-1); lado=np.arctan2(q@np.array((0,.36,-.92)),q[...,0])
    raio=np.interp(t,[-.03,-.004,.010,.022,.040,.066,.090,.104],[.0350,.0345,.0290,.0330,.0455,.0520,.0525,.0500]) # aperta no elástico e abre no punho
    el=np.exp(-((t-.011)/.013)**2); raio=raio+el*(.0020*np.cos(lado*19+1.2*np.sin(lado*3))+.0011*np.cos(t*900)) # franzido
    raio=raio-.0028*np.exp(-((t-.062)/.0024)**2)+.0007*np.cos(lado*26)*np.exp(-((t-.062)/.008)**2)+.0010*np.sin(lado*4+t*60)*np.clip((t-.03)/.02,0,1)+.0022*np.clip((t-.0935)/.0015,0,1)
    C=np.maximum(np.maximum((r-raio)*.90,-t-.012),t-.103); D=une(D,C,.006); D=np.maximum(D,-np.maximum(r-(raio-.0062),.046-t))
    return tira(D,cap(P,(0,0,-.1),(0,0,.1),.0168,.0168),.002)
def solta(v,polegar):
    """formas de abrir cada dedo, junta por junta. Peso 1 = dedo quase esticado; negativo = aperta mais a alça"""
    v=np.asarray(v,float); r={}; ss=lambda x: np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    def gira(P,c,eixo,ang): # Rodrigues, ângulo por vértice
        q=P-c; e=np.array(eixo,float); e/=np.linalg.norm(e); C,S_=np.cos(ang)[:,None],np.sin(ang)[:,None]; return c+q*C+np.cross(e,q)*S_+e*(q@e)[:,None]*(1-C)
    def ao_longo(P,J): # comprimento percorrido no osso mais próximo
        melhor=np.full(len(P),9.); s=np.zeros(len(P)); L=0
        for a,b in zip(J,J[1:]):
            d=b-a; n=np.linalg.norm(d); t=((P-a)@d)/n; tt=np.clip(t,0,n); m=np.linalg.norm(P-(a+tt[:,None]*d/n),axis=1); p=m<melhor; s[p]=(L+(t if a is J[0] else np.maximum(t,0)))[p]; melhor=np.minimum(melhor,m); L+=n
        return s,melhor
    if polegar:
        J=[np.array(x) for x in((.030,-.066,.014),(.002,-.043,.042),(-.026,-.016,.0605),(-.031,.019,.0635))]; s,_=ao_longo(v,J); L=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(J,J[1:])]); P=v
        for j,ang,larg in((2,.50,.018),(1,.75,.024)): P=gira(P,J[j],(0,0,1) if j==2 else (.25,.25,.93),ang*ss((s-L[j]+larg/2)/larg))
        r['polegar']=P; return r
    D=[[np.array(x) for x in j] for j in dedos()]; M_=[ao_longo(v,J) for J in D]; dist=np.stack([m for _,m in M_]); palma=luva(v[None],2)[1][0]
    for i,(nome,J) in enumerate(zip(('indicador','medio','anelar','mindinho'),D)):
        s,m=M_[i]; outros=np.min(np.delete(dist,i,0),0); w=ss(.5+(outros-m)/.005)*ss(.75+(palma-(m-.0165))/.006); L=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(J,J[1:])]); P=v
        for j,ang,larg in((3,.35,.014),(2,.80,.020),(1,.75,.024),(0,.42,.026)): P=gira(P,J[j],(0,0,-1),ang*w*ss((s-L[j]+larg/2)/larg))
        r[nome]=P
    return r
def concavo(v,qual=0):
    """onde a neve e a sujeira param: fundo dos vincos"""
    h=.0042; f0=luva(v[None],qual)[0]; L=sum(luva((v+np.array(e)*h*sg)[None],qual)[0] for e in np.eye(3) for sg in(-1,1))-6*f0; return np.clip(-L/h/h/330,0,1)
def regioes(P,qual=0):
    """negativo = lona escura: pontas dos dedos, a partir da última costura, e o viés na boca do punho"""
    g=.0930-(P-PO)@PUL
    def ponta(J,m,e,r): J,m,e=(np.array(x,float) for x in(J,m,e)); u=(m-J)/np.linalg.norm(m-J); return np.maximum(-(P-J)@u,np.minimum(cap(P,J,m,r,r),cap(P,m,e,r,r))-.0065)
    for i,(a,b,c,d,e) in enumerate(dedos()): c,d=np.array(c),np.array(d); q=.0170-(.0014 if i==3 else 0); J=(c+d)/2+(d-c)*.30; u=(d-c)/np.linalg.norm(d-c); g=np.minimum(g,np.maximum(-(P-J)@u,np.minimum(cap(P,J,d,q,q),cap(P,d,e,q,q))-.0050))
    if qual==0: return g
    p2,p3=np.array((-.026,-.016,.0605)),np.array((-.031,.019,.0635)); return np.minimum(g,ponta(p2+(p3-p2)*.25,p2+(p3-p2)*.9,p3,.0185))

def curva(P,n=6):
    P=[V(p) for p in P]; r=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for j in range(n): t=j/n; r.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return r+[P[-1]]

def pano(k,mat,eixo,raios,ini,fim,dobra,fase,n=72,m=70,vira=0.,tom=.5,esp=.004,achata=1.):
    """manga: tubo ao longo de `eixo` (lista de pontos) com dobras largas que torcem e se acumulam onde aperta"""
    E_=[V(p) for p in eixo]; L=[0]
    for a,b in zip(E_,E_[1:]): L.append(L[-1]+(b-a).length)
    def em(t):
        s=t*L[-1]
        for i in range(len(E_)-1):
            if s<=L[i+1] or i==len(E_)-2: f=(s-L[i])/(L[i+1]-L[i]); return E_[i].lerp(E_[i+1],f),i+f
    vs=[]; fs=[]; uv=[]; g=[]; linhas=[(ini+(fim-ini)*j/m,1.) for j in range(m+1)]; borda=[(ini+.012,esp*2.2),(ini+.004,esp*1.2),(ini-.001,esp*.5)]
    for j,(t,_) in enumerate([(t,0) for t,_ in borda]+linhas):
        c,i=em(max(min(t,1),0)); c2=em(min(max(t,0)+.02,1))[0]; d=(c2-em(max(min(t,1)-.02,0))[0]).normalized(); x=V((0,0,1)).cross(d).normalized(); y=d.cross(x); r=float(np.interp(i,range(len(raios)),raios))
        for a in range(n):
            w=2*math.pi*a/n; A=dobra*(.35+.65*math.exp(-((t-ini)/.45)**2)); h=t*17+fase+1.5*math.sin(w+t*3)+.7*math.sin(2*w-t*4+1.3); s=1-abs(math.sin(h))**.55; rr=r+A*(s-.38)+A*.30*math.sin(w*2+t*7)+A*.22*math.sin(t*31+3*w+2*math.sin(w)); rr-=.0032*sum(math.exp(-(((w-c0+math.pi)%(2*math.pi)-math.pi)/.055)**2) for c0 in(1.15,1.15+math.pi)) # costura ao longo do braço
            if j<3: rr-=borda[j][1]
            elif t<ini+.10: rr+=vira*(1 if t<ini+.085 else (ini+.10-t)/.015)
            q=c+(x*math.cos(w)+y*math.sin(w)*achata)*rr; q.z-=.012*max(0,-math.sin(w))*min(1,(t-ini)*2.5); vs.append(q); g.append(max(0,s-.55)*1.3)
    q=len(vs)//n
    for j in range(q-1):
        for a in range(n): f=[j*n+a,j*n+(a+1)%n,(j+1)*n+(a+1)%n,(j+1)*n+a]; fs.append(f); uv.append([(a*.36/n,j*.0075),((a+1)*.36/n,j*.0075),((a+1)*.36/n,(j+1)*.0075),(a*.36/n,(j+1)*.0075)])
    k.malha(vs,fs,mat,uv,tom,[[g[v] for v in f] for f in fs]); return em

def chapa(k,perfil,mat,T,n=56,amassa=.0009,mossas=(),quinas=(),semente=3):
    """chapa virada à mão: cilindro com ondulação, mossas e as viradas gastas. mossas: (ângulo, z, fundo, raio)"""
    r_=__import__('random').Random(semente); f1,f2=r_.random()*6,r_.random()*6; ps=[]
    for (a,za),(b,zb) in zip(perfil,perfil[1:]):
        m=max(1,int(math.hypot(b-a,zb-za)/.007)); ps+=[(a+(b-a)*i/m,za+(zb-za)*i/m) for i in range(m)]
    ps.append(perfil[-1]); vs=[]; gs=[]
    for r,z in ps:
        for i in range(n):
            t=2*math.pi*i/n; d=amassa*(math.sin(3*t+f1+z*30)+.6*math.sin(5*t+f2-z*55))
            for a,zm,f,ra in mossas: da=(t-rad(a)+math.pi)%(2*math.pi)-math.pi; d-=f*math.exp(-((da*r)**2+(z-zm)**2)/ra**2)
            q=max(r+(d if r>.01 else 0),1e-5); vs.append((q*math.cos(t),q*math.sin(t),z))
        gs.append(max([math.exp(-((r-a)**2+(z-b)**2)/.0032**2) for a,b in quinas],default=0))
    fs=[]; uv=[]; g=[]; L=0
    for j in range(len(ps)-1):
        dl=math.hypot(ps[j+1][0]-ps[j][0],ps[j+1][1]-ps[j][1])
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; fs.append([a,b,b+n,a+n]); w=2*math.pi*.058/n; uv.append([(i*w,L),((i+1)*w,L),((i+1)*w,L+dl),(i*w,L+dl)]); g.append([gs[j],gs[j],gs[j+1],gs[j+1]])
        L+=dl
    k.malha(vs,fs,mat,uv,.5,g,T)

def rebite(k,p,n,mat='mao_ferro',r=.0036):
    k.torno([(r*1.25,0),(r,r*.55),(r*.55,r*.85),(1e-5,r*.95)],10,T=M.Translation(p)@V(n).to_track_quat('Z','Y').to_matrix().to_4x4(),mat=mat,tom=.5)

def mao_lampiao():
    """Lanterna-tempestade de querosene, pendurada pela alça. Origem no meio da alça (onde a mão fecha), pendurada para -Z.
    Tanque baixo, dois tubos laterais, globo de vidro com arame cruzado, chaminé furada e chama no pavio."""
    k=Peca('mao_lampiao',30); I=M.Identity(4)
    # alça de arame, com rolo onde a mão segura
    k.tubo(curva([(-.0560,0,-.112),(-.0600,0,-.095),(-.0610,0,-.070),(-.0560,0,-.032),(-.0450,0,-.008),(-.0330,0,0),(0,0,0),(.0330,0,0),(.0450,0,-.008),(.0560,0,-.032),(.0610,0,-.070),(.0600,0,-.095),(.0560,0,-.112)]),.0024,8,'mao_ferro',tom=.5)
    k.tubo([(-.036+.0021*a*.29,.0100*math.cos(a*.7),.0100*math.sin(a*.7)) for a in range(0,119)],.0033,7,'mao_corda',tom=.5)
    # chaminé: tampa, tambor furado, saia
    chapa(k,[(1e-5,-.0660),(.0120,-.0665),(.0220,-.0690),(.0270,-.0725),(.0275,-.0750),(.0240,-.0765),(.0225,-.0775)][::-1],'mao_lata',I,44,.0006,((230,-.071,.0018,.008),),((.0272,-.0738),),5)
    k.torno([(.0170,-.0935),(.0170,-.0765)],24,mat='vidro_fresta',tom=.5)
    for i in range(20): a=rad(18*i); k.caixa((.0036,.0040,.0175),(.0212*math.cos(a),.0212*math.sin(a),-.0850),(0,0,18*i),'mao_lata',ch=.0007)
    chapa(k,[(.0190,-.0925),(.0235,-.0925),(.0245,-.0945),(.0300,-.1010),(.0385,-.1090),(.0400,-.1120),(.0400,-.1190),(.0385,-.1200),(.0330,-.1200)][::-1],'mao_lata',I,48,.0007,((140,-.107,.0022,.010),(20,-.113,.0014,.008)),((.0400,-.1185),(.0240,-.0935)),7)
    # tubos laterais, achatados na emenda com o tanque
    for sx in(-1,1):
        k.tubo(curva([(sx*.0340,0,-.1060),(sx*.0480,0,-.1055),(sx*.0580,0,-.1120),(sx*.0605,0,-.1260),(sx*.0600,0,-.1700),(sx*.0590,0,-.2120),(sx*.0540,0,-.2270),(sx*.0420,0,-.2330)]),.0060,14,'mao_lata',tom=.5); rebite(k,(sx*.0600,0,-.1125),(sx,0,.1),r=.0038)
    # globo de vidro
    k.torno([(.0300,-.1195),(.0320,-.1260),(.0385,-.1400),(.0425,-.1560),(.0425,-.1660),(.0390,-.1800),(.0325,-.1920),(.0290,-.1975)][::-1],44,mat='vidro_globo',tom=.5)
    # arame: dois aros e o X na frente e atrás
    for z,r in((-.1405,.0415),(-.1800,.0415)): k.tubo([(r*math.cos(rad(a)),r*math.sin(rad(a)),z) for a in range(0,365,10)],.0014,6,'mao_ferro',tom=.5)
    for lado in(0,180):
        for s_ in(-1,1): k.tubo([((.0415+.0045*math.cos(rad(a)))*math.sin(rad(a))*(1 if lado==0 else -1),(.0415+.0045*math.cos(rad(a)))*math.cos(rad(a))*(1 if lado==0 else -1),-.1602+s_*a/82*.0215) for a in range(-82,83,8)],.0014,6,'mao_ferro',tom=.5)
    # queimador, pavio e chama
    k.torno([(.0300,-.2050),(.0310,-.1990),(.0290,-.1965),(.0190,-.1950),(.0150,-.1900),(.0085,-.1860),(.0070,-.1865)],28,mat='mao_latao',tom=.5); k.caixa((.0095,.0030,.007),(0,0,-.1840),mat='mao_ferro',ch=.0008)
    k.torno([(1e-5,-.1845),(.0052,-.1820),(.0078,-.1770),(.0080,-.1720),(.0062,-.1650),(.0036,-.1575),(.0014,-.1510),(1e-5,-.1470)],18,mat='chama_mao',tom=.5)
    k.entre((.0100,-.0180,-.2010),(.0240,-.0560,-.2030),.0016,n=8,mat='mao_ferro'); k.torno([(1e-5,.0),(.0075,.0005),(.0080,.0020),(.0075,.0035),(1e-5,.0040)],16,T=M.Translation((.0240,-.0560,-.2030))@V((.0140,-.0380,-.002)).to_track_quat('Z','Y').to_matrix().to_4x4(),mat='mao_ferro',tom=.5)
    # tanque: ombro, bojo amassado e pé virado; tampa do querosene
    chapa(k,[(.0270,-.2050),(.0330,-.2060),(.0460,-.2130),(.0570,-.2210),(.0600,-.2270),(.0600,-.2440),(.0615,-.2460),(.0650,-.2520),(.0650,-.2545),(.0560,-.2550),(.0540,-.2500)][::-1],'mao_lata',I,60,.0009,((250,-.236,.0032,.013),(330,-.219,.0018,.010),(120,-.234,.0026,.014)),((.0600,-.2265),(.0650,-.2535)),3)
    k.torno([(.0105,.0),(.0108,.0060),(.0095,.0075),(1e-5,.0080)],20,T=M.Translation((-.0330,-.0290,-.2150))@M.Rotation(rad(24),4,V((.66,-.75,0))),mat='mao_latao',tom=.5)
    k.salvar(centro_chuva=False,ao=16,raio=.05,liso=50)

def luva_e_manga(k,eixo,raios=(.0420,.0530,.0640,.0730,.0840),pontas=True):
    """luva de punho fechado, tira do pulso e manga. eixo: pontos da manga depois do punho, já no espaço final"""
    B=k.base.inverted()
    k.grupos={'mao_casaco':'_manga','mao_luva':'_luva','mao_reforco':'_luva'} # a manga dobra no pulso; a luva tem os dedos com juntas
    for q in(0,1):
        n0=len(k.v); malha_sdf(k,lambda P: luva(P,q),(-.074,-.218,-.104),(.116,.084,.098),.0019,'mao_luva',gasto=lambda v: concavo(v,q),regiao=(lambda P: regioes(P,q)) if pontas else lambda P: .0930-(P-PO)@PUL); loc=np.array([tuple(B@p) for p in k.v[n0:]])
        for nome,P in solta(loc,q==1).items(): k.formas.setdefault(nome,{}).update({n0+i:k.base@V(P[i]) for i in np.where(np.linalg.norm(P-loc,axis=1)>1e-5)[0]})
    # tira de ajuste no pulso, com fivela
    u=V(PUL); o=V(PO); w=V((1,0,0)); w=(w-u*w.dot(u)).normalized(); v=u.cross(w); n=40; vs=[]; fs=[]
    for i in range(n):
        a=2*math.pi*i/n; dr=w*math.cos(a)+v*math.sin(a); vs+=[o+u*.004+dr*.0322,o+u*.005+dr*.0345,o+u*.017+dr*.0345,o+u*.018+dr*.0322]
    for i in range(n): j=(i+1)%n; fs+=[[4*i+x,4*j+x,4*j+x+1,4*i+x+1] for x in range(3)]
    k.malha(vs,fs,'mao_reforco',None,.5); dr=(w*math.cos(2.5)+v*math.sin(2.5))
    k.caixa((.020,.016,.005),T=M.Translation(o+u*.011+dr*.0362)@dr.to_track_quat('Z','Y').to_matrix().to_4x4(),mat='mao_ferro',ch=.0014,seg=2)
    e0=k.base@(o+u*.066); print('MODELO PULSO',k.nome,'godot',[round(x,4) for x in(e0.x,e0.z,-e0.y)]); pano(k,'mao_casaco',[B@(e0+V(q)) for q in eixo],list(raios),.0,1.,.0135,.4,vira=.0)

def mao_direita():
    """Luva de esqui e manga, de punho fechado na alça do lampião. Origem no meio da alça; frente em +Y."""
    k=Peca('mao_direita',30); k.base=M.Rotation(rad(28),4,'X')@M.Rotation(rad(-90),4,'Y')
    luva_e_manga(k,((0,0,0),(.018,-.072,-.032),(.038,-.160,-.080),(.064,-.265,-.150),(.096,-.385,-.250))); k.salvar(centro_chuva=False,ao=16,raio=.05,liso=62)

ZC=.1130 # altura do centro da cabeça
def corpo_tl(P):
    """corpo canelado e cotovelo da cabeça, fundidos"""
    x,y,z=P[...,0],P[...,1],P[...,2]; t=np.arctan2(y,x); r=np.hypot(x,y); can=np.clip((z+.060)/.004,0,1)*np.clip((.080-z)/.004,0,1)
    C=np.maximum(r-.0176+.0009*can*np.clip(np.cos(t*16)*2-.6,0,1),np.maximum(-.070-z,z-.106))
    rh=np.hypot(x,z-ZC); H=np.maximum(rh-.0212,np.maximum(-.004-y,y-.028)); T=elip(P,(0,-.001,ZC-.002),(.0200,.0190,.0212)); D=une(une(C,H,.009),T,.006)
    D=np.minimum(D,np.maximum(rh-.0232,np.abs(y-.0215)-.0018)) # rebordo onde o aro enrosca
    return np.minimum(D,np.maximum(np.hypot(y+.002,z-.0915)-.0105,np.abs(x)-.0186)) # medalhão liso dos dois lados
def tl122(k):
    """Lanterna militar de cabeça em ângulo (TL-122): corpo em pé, luz para +Y. Origem onde a mão fecha."""
    malha_sdf(k,corpo_tl,(-.027,-.027,-.074),(.027,.034,.140),.00125,'mao_oliva',gasto=lambda v: np.clip(np.exp(-((v[:,2]-.133)/.004)**2)+np.exp(-((v[:,1]-.0215)/.002)**2)*.8+np.exp(-((v[:,2]+.069)/.003)**2),0,1))
    # tampa das pilhas, com gomos
    chapa(k,[(1e-5,-.1050),(.0160,-.1050),(.0198,-.1040),(.0206,-.1015),(.0206,-.0760),(.0196,-.0735),(.0196,-.0700),(.0170,-.0690)],'mao_oliva',M.Identity(4),48,.0002,((200,-.090,.0010,.006),),((.0206,-.1025),(.0206,-.0750)),4)
    for i in range(14): a=2*math.pi*i/14; k.caixa((.0022,.0046,.0190),(.0205*math.cos(a),.0205*math.sin(a),-.0890),(0,0,math.degrees(a)),'mao_oliva',ch=.0008)
    # aro da lente: serrilhado, com a boca virada
    T=M.Translation((0,0,ZC))@M.Rotation(rad(-90),4,'X'); n=144; pf=[(.0205,.0235,0),(.0262,.0238,0),(.0272,.0250,1),(.0272,.0325,1),(.0264,.0335,0),(.0268,.0350,0),(.0268,.0410,0),(.0258,.0425,0),(.0240,.0425,0),(.0234,.0405,0)]; vs=[]; fs=[]; g=[]
    for r,y,q in pf: vs+=[((r-(.0007 if q and i%2 else 0))*math.cos(2*math.pi*i/n),(r-(.0007 if q and i%2 else 0))*math.sin(2*math.pi*i/n),y) for i in range(n)]
    for j in range(len(pf)-1):
        for i in range(n): b=(i+1)%n; fs.append([j*n+i,j*n+b,(j+1)*n+b,(j+1)*n+i]); g.append([.7 if j in(6,7) else .25]*4)
    k.malha(vs,fs,'mao_oliva',[[(.002*(x%n),.12*(x//n)) for x in f] for f in fs],.5,g,T)
    k.torno([(.0232,.0385),(.0200,.0310),(.0130,.0250),(.0060,.0225),(1e-5,.0222)],36,T=T,mat='metal_limpo',tom=.5); k.torno([(1e-5,.0225),(.0030,.0235),(.0036,.0280),(.0020,.0315),(1e-5,.0325)],12,T=T,mat='filamento_velho',tom=.5)
    k.torno([(.0236,.0392),(.0160,.0402),(.0080,.0406),(1e-5,.0407)],36,T=T,mat='vidro_ambar',tom=.5)
    # interruptor do lado do polegar e presilha preta nas costas
    k.caixa((.0030,.0125,.0400),(-.0180,.0040,.0660),mat='mao_oliva',ch=.0011,seg=2); k.caixa((.0040,.0068,.0125),(-.0200,.0040,.0700),mat='mao_ferro',ch=.0010,seg=2)
    for i in range(4): k.caixa((.0012,.0066,.0010),(-.0222,.0040,.0660+i*.0026),mat='mao_ferro',ch=.0003)
    for z in(.0830,.0500): rebite(k,(-.0186,.0040,z),(-1,0,0),r=.0017)
    k.tubo([(0,-.0190,.1200),(0,-.0245,.1190),(0,-.0262,.1120),(0,-.0255,.0920),(0,-.0238,.0780),(0,-.0258,.0720)],.0016,6,'mao_ferro',tom=.5); k.caixa((.0110,.0014,.0400),(0,-.0258,.0960),(-3,0,0),'mao_ferro',ch=.0005); rebite(k,(0,-.0200,.1200),(0,-1,.1),r=.0024)

def mao_lanterna():
    """A mesma luva segurando a TL-122 em pé. Origem no meio do corpo."""
    k=Peca('mao_lanterna',30); tl122(k); luva_e_manga(k,((0,0,0),(.012,-.070,-.032),(.030,-.158,-.078),(.055,-.262,-.140),(.086,-.385,-.225)),pontas=False); k.salvar(centro_chuva=False,ao=16,raio=.05,liso=55)
def lanterna_velha():
    """A TL-122 sozinha, em pé sobre a tampa. Origem no chão."""
    k=Peca('lanterna_velha',31); k.base=M.Translation((0,0,.105)); tl122(k); k.salvar(centro_chuva=False,ao=16,raio=.05,liso=55)
