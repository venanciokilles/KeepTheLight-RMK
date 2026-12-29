"""June, Harlan, Pell, Ellis de longe e a criatura. Frente = -Y; E (esquerda de quem veste) = +X."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from boneco import *
import boneco
boneco.CORES.update(pele='c99a80',pele_velha='a98a78',pele_morta='77746c',pele_bicho='a9b0ac',cabelo='3e2616',cabelo_cinza='77736c',olho='e8e4dc',iris='3a2a1c',pupila='050505',boca='2a0d0c',la_clara='cfc4a8',la_escura='2a2f3a',brim='2f3a4a',borracha_vermelha='8a1c16',borracha_preta='15161a',capa_gente='c49a12',capa_dentro='7a6416',oleado='3a3d2c',casaco_pesado='262b36',olho_bicho='aeb8b8',dente='c9d2c8',isca='fff0c0',ferro='333333',metal_escuro='333333',labio='a86a5c',unha='c0b0a0')
B={}
def boneco_(f): B[f.__name__]=f; return f
def esq(b,J):
    """J: juntas do lado esquerdo e do meio"""
    m=lambda p,s:(p[0]*s,p[1],p[2]); j=J
    b.osso('quadril',None,j['quadril'],j['cintura']); b.osso('coluna','quadril',j['cintura'],j['peito']); b.osso('peito','coluna',j['peito'],j['gola']); b.osso('pescoco','peito',j['gola'],j['nuca']); b.osso('cabeca','pescoco',j['nuca'],j['topo'])
    for l,s in(('E',1),('D',-1)):
        for n,pai,a,c in(('ombro','peito','clav','omb'),('braco','ombro.'+l,'omb','cot'),('antebraco','braco.'+l,'cot','pul'),('mao','antebraco.'+l,'pul','no'),('dedosA','mao.'+l,'no','meio'),('dedosB','dedosA.'+l,'meio','ponta'),('polegar','mao.'+l,'pol0','pol1'),('coxa','quadril','cox','joe'),('canela','coxa.'+l,'joe','tor'),('pe','canela.'+l,'tor','bico')): b.osso(n+'.'+l,pai,m(j[a],s),m(j[c],s))
def dois(f): return [x for l,s in(('E',1),('D',-1)) for x in f(l,s)]
def mao(l,s,J,e,g=1.,garra=0.):
    """mão a partir do pulso: palma e quatro dedos separados, levemente dobrados; e = tamanho"""
    P=A(*J['pul'])*A(s,1,1); N=A(*J['no'])*A(s,1,1); ME=A(*J['meio'])*A(s,1,1); PT=A(*J['ponta'])*A(s,1,1); d=norm(N-P); d1=norm(ME-N); d2=norm(PT-ME); lado=A(0,-1,0); lado=norm(lado-d*(lado@d)); cp=np.cross(d,lado)*s # lado: do mindinho ao indicador; cp: costas
    v=[('mao.'+l,cap(P-d*.01*e,P+d*.012*e,.0235*e*g,.026*e*g,(1,1,1)),.012*e)]
    for i in range(4): u=(i-1.5)*.0205*e; v.append(('mao.'+l,cap(P+lado*u*.55+d*.01*e,N+lado*u,.0150*e*g,.0118*e*g),.012*e))
    v.append(('mao.'+l,elip(P+d*.030*e+lado*.022*e-cp*.006*e,(.020*e*g,)*3),.012*e))
    L1=np.linalg.norm(ME-N);L2=np.linalg.norm(PT-ME)
    for i,(c,r) in enumerate(((.80,.88),(.97,.97),(1.04,1.),(.96,.98))):
        u=(i-1.5)*.0205*e; a=N+lado*u; ab=lado*(i-1.5)*.10; m_=a+norm(d1+ab)*L1*c; p_=m_+norm(d2+ab)*L2*c*.62; q_=p_+norm(d2*.9+ab-cp*.28)*L2*c*.38
        v+=[('dedosA.'+l,cap(a-d*.004*e,m_,.0098*e*r*g,.0088*e*r*g),.004*e),('dedosB.'+l,linha([m_,p_,q_],[.0088*e*r*g,.0078*e*r*g,.0062*e*r*g*(1-garra*.6)]),.004*e)]
    p0=A(*J['pol0'])*A(s,1,1); p1=A(*J['pol1'])*A(s,1,1); v.append(('polegar.'+l,linha([p0,(p0+p1)/2+lado*.004*e,p1],[.0140*e*g,.0108*e*g,.0085*e*g*(1-garra*.5)]),.010*e)); return v
def punho(j,cot,e,desce=.75):
    """preenche pulso, nós e dedos no prolongamento do antebraço"""
    p=A(*j['pul']); d=norm(p-A(*j[cot])); j['no']=tuple(p+d*.078*e); q=norm(d+A(0,-.02,-.10*desce)); j['meio']=tuple(A(*j['no'])+q*.040*e); r=norm(q+A(-.10,0,-.12*desce)); j['ponta']=tuple(A(*j['meio'])+r*.044*e); la=norm(A(0,-1,0)-d*(A(0,-1,0)@d)); j['pol0']=tuple(p+d*.022*e+la*.026*e); j['pol1']=tuple(p+d*.066*e+la*.054*e+A(-.012*e,0,0)); return j
def oco(d,perto,t):
    """pano grosso: oco perto da barra, da gola e dos punhos; cheio no resto (não se vê)"""
    return np.maximum(d,-(d+t+.25*np.clip(perto,0,1)))
def punhos(P,d,J,r,folga,t=None):
    for s in(1,-1):
        q=A(*J['pul'])*A(s,1,1);c=A(*J['cot'])*A(s,1,1);u=norm(q-c); w=P-c; h=w@u; ra=np.linalg.norm(w-h[...,None]*u,axis=-1); L=np.linalg.norm(q-c)-folga; d=np.where((h>0)&(ra<r),np.maximum(d,h-L),d)
        if t is not None: d=np.where((h>L-.05)&(ra<r),np.maximum(d,-(d+t)),d)
    return d
# ---------- rosto
def rosto(b,c,e,pele='pele',velho=0.,magro=0.,barba=None,passo=.0024,olhos=('olho','iris'),aberta=0.,crianca=1.,no='',sobr='cabelo',fechado=False):
    """c: centro do crânio; e: tamanho (1 = June)"""
    X=lambda x,y,z:A(c[0]+x*e,c[1]+y*e,c[2]+z*e); R=lambda *r:tuple(x*e for x in r); adulto=1-crianca
    v=[('cabeca',elip(X(0,.010,.018),R(.0745,.0885,.0850))),('cabeca',elip(X(0,-.022,-.034),R(.0615-.004*magro,.0640,.0560)),.03*e),('cabeca',elip(X(0,-.052,-.076-.012*adulto),R(.0260+.010*adulto,.0230,.0190)),.028*e),
       ('cabeca',cap(X(0,.018,-.055),X(0,.022,-.115),.041*e,.039*e),.03*e),('pescoco',cap(X(0,.020,-.095),X(0,.028,-.175),.0385*e+.006*e*adulto,.045*e+.008*e*adulto),.02*e)]
    for s in(1,-1):
        v+=[('cabeca',elip(X(s*.037,-.050,-.040),R(.0230-.006*magro,.0210-.006*magro,.0200)),.022*e),('cabeca',cap(X(s*.012,-.0780-.003*adulto,.0215+.001*adulto),X(s*.047,-.0600,.0215-.002*adulto),(.0068+.003*adulto)*e,.0062*e),.014*e)] # maçã do rosto, sobrancelha
        v.append(('cabeca',elip(X(s*.0755,.014,-.012),R(.0085,.0170,.0260),('Z',s*22)),.006*e)) # orelha
    v+=[('cabeca',linha([X(0,-.076-.003*adulto,.004),X(0,-.0835-.006*adulto,-.012),X(0,-.0930-.011*adulto,-.0245-.003*adulto)],[.0056*e,.0062*e,(.0076+.0038*adulto)*e]),.012*e)]+[('cabeca',elip(X(s*(.0072+.002*adulto),-.0850-.004*adulto,-.0275-.003*adulto),R(.0058+.0026*adulto,.0066,.0050)),.006*e) for s in(1,-1)]
    v+=[('cabeca',elip(X(0,-.0790,-.0505),R(.0185,.0085,.0046)),.0060*e),('cabeca',elip(X(0,-.0775,-.0600),R(.0155,.0085,.0054)),.0055*e)]
    boca_z=c[2]-.0552*e
    def corte(P,d):
        for s in(1,-1):
            d=tira(d,elip(X(s*.0315,-.0850,-.0020),R(.0185,.0140,.0118))(P),.008*e); g=elip(X(s*.0315,-.0610,-.0015),R(.0186,.0186,.0186))(P); fenda=elip(X(s*.0318,-.0790,-.0030),R(.0160,.0200,.0066+.0006*crianca-.0016*velho))(P); d=une(d,tira(g,fenda,.0015*e) if not fechado else tira(g,cap(X(s*.0315-.0145,-.0790,-.0085),X(s*.0315+.0145,-.0790,-.0085),.0010*e)(P),.002*e),.004*e) # pálpebras em volta do globo
            d=tira(d,elip(X(s*.0075,-.0915,-.0350),R(.0030,.0050,.0024))(P),.002*e)
        d=tira(d,elip(X(0,-.0850,-.0552-.004*aberta),R(.0165+.002*aberta,.0190,.0017+.010*aberta))(P),.0020*e); d=tira(d,cap(X(0,-.0915,-.0385),X(0,-.0885,-.0450),.0022*e)(P),.004*e)
        return d
    def det(P,d):
        r=.0008*fbm(P,55/e,2)
        if velho:
            q=P-A(*c); r=r+velho*e*(.0016*np.sin(q[...,2]/e*420+3*ruido(P,30/e))*np.clip((q[...,2]/e-.028)*40,0,1)*(q[...,1]<-.03*e) + .0022*ruido(P*A(1,1,.45),60/e,5))
            for s in(1,-1): r=r+velho*.0045*e*np.exp(-(cap(X(s*.016,-.085,-.030),X(s*.030,-.070,-.066),.0001)(P)/(.0045*e))**2)+velho*.0035*e*np.exp(-(elip(X(s*.0315,-.078,-.018),R(.014,.02,.0015))(P)/(.004*e))**2)
        return r
    def tomf(P): # nariz, bochecha e orelha mais corados
        q=(P-A(*c))/e; t=np.full(len(P),.42); 
        for p,r,w in(((0,-.097,-.026),.016,.5),((.040,-.066,-.034),.024,.45),((-.040,-.066,-.034),.024,.45),((.078,.012,-.01),.022,.5),((-.078,.012,-.01),.022,.5)): t+=w*np.exp(-(np.linalg.norm(q-A(*p),axis=1)/r)**2)
        return t+.10*fbm(P,30/e,4)
    cr=b.parte(pele,v,k=.02*e,passo=passo*e,corte=corte,det=det,tomf=tomf,uv=1/e,no=no)
    lab=b.parte('labio' if not velho else pele,[('cabeca',elip(X(0,-.0826,-.0508),R(.0150,.0052,.0030))),('cabeca',elip(X(0,-.0815,-.0596),R(.0125,.0052,.0036)))],k=.0008*e,passo=.0016*e,corte=lambda P,d:tira(d,elip(X(0,-.088,-.0552-.004*aberta),R(.0165+.002*aberta,.03,.0015+.010*aberta))(P),.001*e),ao=False,no=no,uv=1/e)
    bc=b.parte('boca',[('cabeca',elip(X(0,-.0620,-.0560-.003*aberta),R(.0170,.0170,.0130)))],passo=.003*e,ao=False,no=no)
    ol=[]
    for s in(1,-1):
        o=X(s*.0315,-.0610,-.0015); ol.append(b.parte(olhos[0],[('cabeca',elip(o,R(.0160,)*3))],passo=.0022*e,ao=False,no='_olhos',tom=.5)); f=norm(A(s*.02,-1,-.015)); ol.append(b.parte(olhos[1],[('cabeca',lambda P,o=o,f=f:np.maximum(np.linalg.norm(P-o,axis=-1)-.0166*e,.0142*e-(P-o)@f))],passo=.0011*e,ao=False,no='_olhos')); ol.append(b.parte('pupila',[('cabeca',lambda P,o=o,f=f:np.maximum(np.linalg.norm(P-o,axis=-1)-.0169*e,.0159*e-(P-o)@f))],passo=.0009*e,ao=False,no='_olhos'))
    if sobr: # sobrancelhas: as pontas de dentro mais altas, um pouco preocupada
        b.parte(sobr,[('cabeca',linha([X(s*.0150,-.0840-.004*adulto,.0215+.0015*adulto),X(s*.0290,-.0815-.004*adulto,.0225+.0015*adulto),X(s*.0455,-.0690-.003*adulto,.0165)],[.0019*e*(1+.7*adulto),.0023*e*(1+.7*adulto),.0010*e],k=.001*e)) for s in(1,-1)],passo=.0017*e,det=lambda P,d:.0007*e*np.sin(P[...,0]*900/e+P[...,2]*1300/e),ao=False,uv=1/e,no=no)
    def fala(P): # o queixo desce
        q=(P-A(*c))/e; w=1/(1+np.exp((q[:,2]+.0552)/.0012)); w*=np.exp(-np.maximum(np.abs(q[:,0])-.018,0)/.020)*np.exp(-np.maximum(q[:,1]+.055,0)/.030)*np.exp(-np.maximum(-.100-q[:,2],0)/.02); R_=P.copy(); R_[:,2]-=w*.0085*e; R_[:,1]+=w*.0020*e; return R_
    def pisca(P):
        q=(P-A(*c))/e; R_=P.copy()
        for s in(1,-1):
            u=(q[:,0]-s*.0315)/.0168; z=q[:,2]+.0015; w=np.exp(-u**2*1.1)*(q[:,1]<-.055)*np.clip(1-np.abs(z-.006)/.013,0,1); R_[:,2]-=w*.0098*e; R_[:,1]-=w*.0024*e
        return R_
    for p in(cr,lab): p.formas['fala']=fala
    cr.formas['pisca']=pisca; b.rosto=tuple(X(0,0,-.02)); b.zoom=.36*e; return X
def mechas(b,X,e,mat,n,compr,rnd,passo=.0040):
    """cabelo fino e úmido: camadas de mechas que caem da risca, juntam em ponta e se separam"""
    r=np.random.default_rng(rnd); v=[('cabeca',elip(X(0,.014,.022),(.0785*e,.0920*e,.0870*e)))]; gru=[]
    for cam in range(2):
        for i in range(n):
            a=math.radians(-116+232*(i+.5*cam)/(n-1)+r.uniform(-7,7)); L=compr*(1+r.uniform(-.25,.18))-.012*cam; pts=[]; fo=1.0-.035*cam
            for j in range(6): ph=.16+j/5*1.36; pts.append((math.sin(a)*math.sin(ph)*.0850*fo+.010*math.exp(-ph*3),.014+math.cos(a)*math.sin(ph)*.0960*fo,.022+math.cos(ph)*.0905*fo))
            x,y,z=pts[-1]; o=r.uniform(0,6); pux=r.uniform(-.35,.35)
            for j in range(1,5): u=j/4; pts.append((x*(1-.07*u)+.007*math.sin(o+u*3.2)+pux*.02*u*math.cos(a),y-.012*u*(1 if y>0 else 0)+.007*math.cos(o*1.3+u*2.8)-pux*.02*u*math.sin(a),z-L*u))
            w=r.uniform(.72,1.12); rs=[.0135*w*e*q for q in(.7,1,1.05,1.05,1.05,1.05,1.0,.82,.56,.16)]; v.append(('cabeca',linha([X(*q) for q in pts],rs,k=.004*e),.0035*e)); gru.append(pts)
    for i in range(9): # franja rala, partida, que o vento bagunçou
        x=-.050+.100*i/8+r.uniform(-.005,.005); c_=r.uniform(-.010,.012); v.append(('cabeca',linha([X(x*.30+.008,-.030,.104),X(x*.72+.004,-.070,.080),X(x*1.0,-.0865,.055),X(x*1.12+.006*np.sign(x),-.0880+abs(x)*.32,.030+c_)],[.0100*e,.0105*e,.0085*e,.0020*e],k=.004*e),.003*e))
    def corte(P,d): return tira(d,elip(X(0,-.107,-.030),(.057*e,.050*e,.070*e))(P),.008*e)
    def det(P,d):
        q=(P-A(*X(0,0,0)))/e; an=np.arctan2(q[...,0],q[...,1]); w=ruido(P*A(1,1,.25),34/e,1); return e*(.0011*np.sin(an*61+7*w)+.0007*np.sin(an*143+11*w)+.0011*ruido(P*A(1,1,.2),75/e,4))
    return b.parte(mat,v,corte=corte,det=det,passo=passo*e,uv=1/e,k=.004*e,tomf=lambda P:.45+.45*fbm(P*A(1,1,.12),80/e,3))
def tricot(esc=150.,amp=.0011): # carreiras de tricô em relevo
    return lambda P,d:amp*np.sin(P[...,2]*esc*2.2)*np.sin(np.arctan2(P[...,0],P[...,1])*46)
@boneco_
def june():
    b=Boneco('june'); J=dict(quadril=(0,0,.62),cintura=(0,0,.70),peito=(0,0,.83),gola=(0,.006,.975),nuca=(0,.012,1.035),topo=(0,.01,1.27),clav=(.022,.004,.955),omb=(.098,.006,.945),cot=(.205,.016,.800),pul=(.305,-.004,.668),cox=(.052,0,.605),joe=(.064,-.006,.355),tor=(.072,.006,.075),bico=(.080,-.105,.028)); punho(J,'cot',.78); esq(b,J)
    m=lambda p,s:(p[0]*s,p[1],p[2]); X=rosto(b,(0,-.004,1.135),1.02); mechas(b,X,1.02,'cabelo',17,.088,5)
    b.parte('pele',[x for l,s in(('E',1),('D',-1)) for x in mao(l,s,J,.78)]+dois(lambda l,s:[('antebraco.'+l,cap(m((A(*J['cot'])*.35+A(*J['pul'])*.65),s),m(J['pul'],s),.0215,.0172))]),k=.008,passo=.0035,det=lambda P,d:.0004*fbm(P,70,3),tomf=lambda P:.45+.22*fbm(P,30,2)+.25*np.clip((.66-P[:,2])*9,0,1),uv=1.)
    # suéter creme de lã grossa, grande demais: herdou de alguém
    def sue(l,s): return [('ombro.'+l,cap((0,.006,.935),m(J['omb'],s),.062,.048),.03),('braco.'+l,cap(m(J['omb'],s),m(J['cot'],s),.0475,.0420),.02),('antebraco.'+l,linha([m(J['cot'],s),m(A(*J['cot'])*.45+A(*J['pul'])*.55,s),m(A(*J['cot'])*.13+A(*J['pul'])*.87,s)],[.0425,.0400,.0370]),.012),('antebraco.'+l,cap(m(A(*J['cot'])*.10+A(*J['pul'])*.90,s),m(A(*J['cot'])*-.02+A(*J['pul'])*1.02,s),.0275,.0265),.006)]
    def furo(P,d):
        for s in(1,-1): q=A(*J['pul']);c=A(*J['cot']);u=norm(q-c); d=tira(d,cap(m(q-u*.012,s),m(q+u*.08,s),.0205,.024)(P),.004)
        d=tira(d,elip((0,.0,.560),(.112,.082,.050))(P),.008); return tira(d,cap((0,.016,.99),(0,.018,1.08),.044,.052)(P),.004)
    def detsue(P,d):
        barra=np.clip((.615-P[...,2])*90,0,1); a=np.arctan2(P[...,0],P[...,1]); r=np.where(np.abs(P[...,0])<.13,.0016*np.sin(a*58)*barra,0); return r*1.+dobras(P,(4.5,4.5,13),.0075,2)*np.clip((P[...,2]-.60)*20,0,1)
    b.parte('la_clara',[('peito',elip((0,.004,.885),(.105,.078,.100))),('coluna',elip((0,.004,.770),(.108,.084,.090)),.05),('quadril',elip((0,.004,.665),(.116,.092,.080)),.05),('peito',rosca((0,.014,.995),.043,.0125,(0,-.12,1)),.008)]+dois(sue),k=.03,passo=.0075,corte=furo,det=detsue,uv=1.)
    b.parte('brim',[('quadril',elip((0,.004,.610),(.090,.076,.070)))]+dois(lambda l,s:[('coxa.'+l,cap(m(J['cox'],s),m(J['joe'],s),.0600,.0440),.03),('canela.'+l,linha([m(J['joe'],s),m((.068,.002,.30),s),m((.070,.004,.22),s)],[.0440,.0400,.0290]),.02)]),k=.02,passo=.0080,det=lambda P,d:dobras(P,(7,7,16),.0060,6)*np.clip(1.4-np.abs(P[...,2]-.36)*4,.2,1),uv=1.)
    def bota(l,s):
        t=J['tor']; return [('canela.'+l,cap(m((.071,.006,.10),s),m((.069,.004,.262),s),.0420,.0540),.02),('canela.'+l,rosca(m((.069,.004,.268),s),.0520,.0060),.004),('pe.'+l,cap(m((.072,.020,.045),s),m((.079,-.075,.038),s),.0400,.0400,(1,1,.95)),.02),('pe.'+l,caixa(m((.0755,-.028,.010),s),(.0385,.086,.0105),.010,('Z',s*4)),.004)]
    def boca_bota(P,d):
        for s in(1,-1): d=tira(d,cap((.069*s,.004,.250),(.069*s,.004,.31),.0375,.0415)(P),.003)
        return np.maximum(d,-P[...,2]+.0005)
    b.parte('borracha_vermelha',dois(bota),k=.014,passo=.0056,corte=boca_bota,det=lambda P,d:dobras(P,(9,9,26),.0030,9)*np.clip(1-np.abs(P[...,2]-.12)*13,0,1),uv=1.)
    # a capa amarela, por cima de tudo; só aparece depois que o pai entrega
    def mg(l,s): return [('ombro.'+l,cap((0,.006,.940),m(J['omb'],s),.074,.061),.03),('braco.'+l,cap(m(J['omb'],s),m(J['cot'],s),.0600,.0540),.02),('antebraco.'+l,cap(m(J['cot'],s),m(A(*J['cot'])*.02+A(*J['pul'])*.98,s),.0540,.0520),.012)]
    saia=[('coxa.'+l,cap((s*.052,.0,.60),(s*.075,-.002,.40),.098,.112),.05) for l,s in(('E',1),('D',-1))]
    vc=[('peito',elip((0,.006,.890),(.122,.096,.105))),('coluna',elip((0,.006,.770),(.126,.102,.095)),.05),('quadril',elip((0,.006,.655),(.132,.108,.090)),.05)]+saia+dois(mg)+[('peito',linha([(-.070,-.020,.985),(-.066,.045,1.005),(-.030,.092,.985),(.030,.092,.985),(.066,.045,1.005),(.070,-.020,.985)],[.020,.034,.046,.046,.034,.020],k=.02),.02)]
    def solta(P):
        d=None
        for v in vc: g=v[1](P); d=g if d is None else une(d,g,v[2] if len(v)>2 else .035)
        z=P[...,2]; sa=np.clip((.66-z)*6,0,1); an=np.arctan2(P[...,0],P[...,1])
        return d+dobras(P,(5,5,11),.0085,12)*np.clip((.99-z)*12,0,1)*(1-sa)+(-.012*np.abs(np.sin(an*5+1.2*ruido(P,5,2)))*sa+.005*sa)*np.clip(1-(np.abs(P[...,0])-.17)*30,0,1)
    def capa(P):
        d=solta(P); d=punhos(P,oco(d,(P[...,2]-.47)*20,.0165),J,.085,.002,.0165); d=np.maximum(d,.385+.012*ruido(P,7,3)-P[...,2]) # barra irregular
        d=tira(d,cap((0,-.012,.965),(0,.012,1.09),.050,.074)(P),.005); return une(d,rosca((0,-.004,.984),.0600,.0085,(0,-.42,1),(1,1.04,1.1))(P),.012)
    b.parte('capa_gente',vc,k=.035,passo=.0080,no='_capa',uv=1.).campo=capa
    b.parte('metal_escuro',[('peito' if z>.82 else 'coluna' if z>.7 else 'quadril',elip((.0,y,z),(.0095,.0050,.0095))) for z,y in((.915,-.0925),(.835,-.1010),(.755,-.1050),(.670,-.1100))],k=.0005,passo=.0022,no='_capa',ao=False)
    return b
# ---------- homens
def homem(nome,cabeca=(0,-.030,1.628),e=1.13,barriga=0.,curvo=0.,**k):
    b=Boneco(nome); J=dict(quadril=(0,0,.93),cintura=(0,0,1.04),peito=(0,.0,1.22),gola=(0,.010-.01*curvo,1.435),nuca=(0,.0-.02*curvo,1.505),topo=(0,-.01,1.775),clav=(.03,.004,1.405),omb=(.178,.008,1.395),cot=(.345,.022,1.170),pul=(.505,-.012,.955),cox=(.090,0,.915),joe=(.105,-.010,.515),tor=(.112,.012,.105),bico=(.122,-.165,.035)); punho(J,'cot',1.12); esq(b,J); b.J=J; b.barriga=barriga
    X=rosto(b,cabeca,e,crianca=0.,**k); return b,J,X
ms=lambda p,s:(p[0]*s,p[1],p[2])
def maos(b,J,mat,e=1.12,g=1.,garra=0.,passo=.0045):
    b.parte(mat,[x for l,s in(('E',1),('D',-1)) for x in mao(l,s,J,e,g,garra)]+dois(lambda l,s:[('antebraco.'+l,cap(ms(A(*J['cot'])*.3+A(*J['pul'])*.7,s),ms(J['pul'],s),.034,.027*g))]),k=.011,passo=passo,det=lambda P,d:.0008*fbm(P,45,3),tomf=lambda P:.42+.25*fbm(P,24,2))
def casaco(b,J,mat,barra=.60,folga=1.,gola=.052,amp=.012,no='',fundo=0.,passo=.0105,capuz=False,sm=9):
    g=.016*(folga-1); bg=b.barriga
    def mg(l,s): return [('ombro.'+l,cap((0,.008,1.360),ms(J['omb'],s),.105+g,.090+g),.05),('braco.'+l,cap(ms(J['omb'],s),ms(J['cot'],s),.079+g,.068+g),.03),('antebraco.'+l,cap(ms(J['cot'],s),ms(J['pul'],s),.068+g,.056+g),.02)]
    v=[('peito',elip((0,.006,1.29),(.182+g,.128+g,.165))),('coluna',elip((0,.002-bg*.2,1.09),(.170+g+bg*.4,.122+g+bg,.145)),.07),('quadril',elip((0,.002-bg*.15,.93),(.172+g+bg*.3,.128+g+bg*.7,.130)),.07)]+dois(mg)+[('coxa.'+l,cap((s*.070,.0,.90),(s*.098,-.004,barra+.02),.128+g,.142+g),.07) for l,s in(('E',1),('D',-1))]
    v.append(('peito',rosca((0,.004,1.480),gola+.026,.0215,(0,-.22,1),(1,1.08,2.1)),.02))
    if capuz: v.append(('peito',linha([(-.10,-.02,1.445),(-.09,.07,1.47),(-.04,.13,1.44),(.04,.13,1.44),(.09,.07,1.47),(.10,-.02,1.445)],[.03,.045,.06,.06,.045,.03],k=.03),.03))
    def f(P):
        d=None
        for x in v: q=x[1](P); d=q if d is None else une(d,q,x[2] if len(x)>2 else .05)
        z=P[...,2]; sa=np.clip((1.0-z)*4,0,1); an=np.arctan2(P[...,0],P[...,1]); br=np.clip((np.abs(P[...,0])-.20)*12,0,1); d=d+dobras(P,(3.2,3.2,7),amp,sm)*(1-sa*.7)*np.clip((1.47-z)*14,.1,1)-.012*sa*np.abs(np.sin(an*4.5+1.4*ruido(P,3.5,sm)))*(1-br)+.0018*fbm(P,22,sm)
        frente=np.exp(-((P[...,0]-.012)/.0045)**2)*(P[...,1]<0)*(1-br); d=d+.0045*frente # a aba da frente
        d=punhos(P,oco(d,(z-barra-.10)*16,.022),J,.115,.004,.022); d=np.maximum(d,barra+.012*ruido(P,4,sm)-z)
        return tira(d,cap((0,-.004,1.45),(0,-.006,1.62),gola+.006,.105)(P),.006)
    b.parte(mat,v,k=.05,passo=passo,no=no).campo=f
def botoes(b,mat,zs,y0,x=.032): b.parte(mat,[('peito' if z>1.2 else 'coluna' if z>1.0 else 'quadril',elip((x,y0(z),z),(.0125,.0060,.0125))) for z in zs],k=.0005,passo=.0032,ao=False)
def pernas(b,J,mat,bota,cano=.36):
    b.parte(mat,[('quadril',elip((0,.004,.93),(.150,.112,.115)))]+dois(lambda l,s:[('coxa.'+l,cap(ms(J['cox'],s),ms(J['joe'],s),.092,.066),.05),('canela.'+l,linha([ms(J['joe'],s),ms((.110,.004,cano+.03),s),ms((.111,.008,cano-.08),s)],[.066,.058,.040]),.03)]),k=.04,passo=.0115,det=lambda P,d:dobras(P,(4.5,4.5,10),.011,4)*np.clip(1.5-np.abs(P[...,2]-.52)*3,.25,1))
    def bt(l,s): return [('canela.'+l,cap(ms((.112,.012,.14),s),ms((.110,.008,cano),s),.060,.078),.03),('canela.'+l,rosca(ms((.110,.008,cano+.004),s),.075,.008),.004),('pe.'+l,cap(ms((.113,.030,.060),s),ms((.124,-.115,.048),s),.055,.052),.03),('pe.'+l,caixa(ms((.119,-.045,.014),s),(.054,.132,.014),.012,('Z',s*4)),.005)]
    def fu(P,d):
        for s in(1,-1): d=tira(d,cap((.110*s,.008,cano-.005),(.110*s,.008,cano+.07),.056,.062)(P),.004)
        return np.maximum(d,-P[...,2]+.0005)
    b.parte(bota,dois(bt),k=.02,passo=.0085,corte=fu,det=lambda P,d:dobras(P,(6,6,18),.0055,9)*np.clip(1-np.abs(P[...,2]-.17)*8,0,1))
def barba(b,X,e,mat,L=.03,rnd=3,cheia=1.):
    r=np.random.default_rng(rnd); v=[]
    for i in range(34):
        a=math.radians(-104+208*i/33+r.uniform(-3,3)); y=-.012-.060*math.cos(a); x=.0640*math.sin(a); gg=min(1,max(0,(abs(math.degrees(a))-52)/50)); z=-.050-.030*math.cos(a)+.058*gg; q=max(L*(.55+.75*math.cos(a)**2)*r.uniform(.75,1.2),.034*gg); ch=1-.45*gg; x*=1+.045*gg
        v.append(('cabeca',linha([X(x*.95,y,z),X(x*1.03,y-.010*math.cos(a),z-q*.5),X(x*.93,y-.012*math.cos(a),z-q)],[.0125*e*cheia*ch,.0115*e*cheia*ch,.0025*e+.0045*e*gg],k=.004*e),.004*e))
    for s in(1,-1):
        for i in range(5): v.append(('cabeca',linha([X(s*(.003+.004*i),-.0930+.0012*i*i*.4,-.0425),X(s*(.010+.0075*i),-.0905+.004*i,-.0500-.0015*i),X(s*(.014+.0085*i),-.0850+.005*i,-.060-.003*i)],[.0062*e,.0060*e,.0018*e],k=.003*e),.003*e))
    b.parte(mat,v,k=.004*e,passo=.0040*e,det=lambda P,d:e*(.0013*np.sin(P[...,0]*900/e+6*ruido(P*A(1,1,.3),40/e))+.0010*ruido(P*A(1,1,.3),90/e,2)),corte=lambda P,d:tira(d,elip(X(0,-.100,-.0552),(.0150*e,.03*e,.0050*e))(P),.003*e),uv=1/e,tomf=lambda P:.5+.5*fbm(P*A(1,1,.2),60/e,1))
@boneco_
def harlan():
    """barqueiro: oleado preto-oliva, chapéu sudoeste, barba cinza; ombros largos de remar"""
    b,J,X=homem('harlan',e=1.14,barriga=.030,curvo=.5,pele='pele_velha',velho=1.,sobr='cabelo_cinza'); e=1.14; barba(b,X,e,'cabelo_cinza',.040); maos(b,J,'pele_velha',1.16,1.12)
    casaco(b,J,'oleado',.52,1.5,amp=.014,sm=21); pernas(b,J,'oleado','borracha_preta',.38); botoes(b,'metal_escuro',(1.36,1.24,1.11,.98),lambda z:-.150-.022*np.exp(-((z-1.08)/.12)**2))
    def aba(P): # sudoeste: copa mole em gomos, aba curta na testa e comprida descendo pela nuca
        q=(P-A(*X(0,.010,.034)))/e; q=q@np.array(M.Rotation(math.radians(-9),3,'X')); an=np.arctan2(q[...,0],q[...,1]); r=np.hypot(q[...,0]/.88,q[...,1]); nuca=np.clip(.5+.5*np.cos(an),0,1)**2; L=.112+.088*nuca+.004*np.sin(an*5); desce=.50+.75*nuca; z=.004-desce*np.maximum(r-.088,0)-.9*nuca*np.maximum(r-.12,0)+.0035*np.sin(an*4+1)*np.clip((r-.09)*30,0,1)
        ab=np.maximum(np.maximum(np.abs(q[...,2]-z)-.0060,r-L),.070-r)*.62; cp=(np.linalg.norm((q-A(0,.004,.006))/A(.088,.104,.074),axis=-1)-1)*.074+.0030*np.abs(np.sin(an*3))+.0040*fbm(P,11,2); cp=np.maximum(cp,-.004-q[...,2]); costura=.0022*np.exp(-((r-.095)/.003)**2); return (une(ab,cp,.012)-costura)*e
    b.parte('oleado',[('cabeca',aba)],passo=.0058,tom=.35); b.zoom=.5; return b
@boneco_
def pell():
    """o faroleiro, sentado há semanas: gorro, casaco pesado, rosto encovado, geada na barba"""
    b,J,X=homem('pell',e=1.12,curvo=1.,pele='pele_morta',velho=1.1,magro=1.,sobr='cabelo_cinza',aberta=.35,fechado=True); barba(b,X,1.12,'cabelo_cinza',.026,8,.85); maos(b,J,'pele_morta',1.10,.88)
    casaco(b,J,'casaco_pesado',.62,1.25,amp=.013,sm=33); pernas(b,J,'brim','borracha_preta',.30); botoes(b,'latao',(1.36,1.23,1.10,.97),lambda z:-.139)
    gorro(b,X,1.12,'la_escura'); return b
def gorro(b,X,e,mat):
    b.parte(mat,[('cabeca',lambda P:np.maximum(elip(X(0,.014,.036),(.0905*e,.1045*e,.0980*e))(P),-(P-A(*X(0,0,.030)))@norm(A(0,-.10,1)))),('cabeca',rosca(X(0,.012,.036),.0885*e,.0135*e,(0,-.10,1),(.90,1.05,1.45)),.004)],passo=.0055,det=lambda P,d:.0016*np.sin(np.arctan2(P[...,0]-X(0,0,0)[0],P[...,1]-X(0,.012,0)[1])*52)+.0012*fbm(P,30))
@boneco_
def ellis():
    """só se vê de longe, no barco e nas pedras"""
    b,J,X=homem('ellis',e=1.12,velho=.45); gorro(b,X,1.12,'la_escura'); maos(b,J,'pele',1.12); casaco(b,J,'casaco_pesado',.62,1.3,amp=.013,sm=40); pernas(b,J,'brim','borracha_preta',.30); return b
# ---------- a criatura
@boneco_
def criatura():
    """vem do fundo: pele solta e pálida, boca larga de peixe, dentes de vidro, braços compridos demais, uma luz na testa"""
    b=Boneco('criatura'); J=dict(quadril=(0,0,1.02),cintura=(0,0,1.20),peito=(0,.0,1.46),gola=(0,.01,1.78),nuca=(0,-.020,1.90),topo=(0,-.06,2.22),clav=(.05,.01,1.72),omb=(.235,.015,1.70),cot=(.560,.035,1.30),pul=(.900,-.010,.905),cox=(.105,0,1.00),joe=(.150,-.02,.60),tor=(.150,.03,.20),bico=(.165,-.24,.03)); punho(J,'cot',2.05,.5); esq(b,J)
    c=A(0,-.105,2.020); X=lambda x,y,z:c+A(x,y,z)
    b.osso('maxila','cabeca',tuple(X(0,.07,-.060)),tuple(X(0,-.18,-.11))); b.osso('haste1','cabeca',tuple(X(0,-.100,.085)),tuple(X(0,-.215,.195))); b.osso('haste2','haste1',tuple(X(0,-.215,.195)),tuple(X(0,-.350,.165))); b.osso('isca','haste2',tuple(X(0,-.350,.165)),tuple(X(0,-.380,.095)))
    def perna(l,s): return [('coxa.'+l,linha([ms(J['cox'],s),ms((.140,-.012,.80),s),ms(J['joe'],s)],[.088,.070,.052]),.06),('canela.'+l,linha([ms(J['joe'],s),ms((.156,.018,.42),s),ms(J['tor'],s)],[.052,.046,.030]),.025),('pe.'+l,linha([ms(J['tor'],s),ms((.155,.0,.075),s),ms((.163,-.14,.045),s)],[.031,.036,.026]),.02)]+[('pe.'+l,linha([ms((.160+(i-1)*.022,-.12,.045),s),ms((.166+(i-1)*.050,-.24,.040),s),ms((.166+(i-1)*.062,-.32,.012),s)],[.018,.013,.005]),.010) for i in range(3)]
    def braco(l,s): return [('ombro.'+l,cap((0,.03,1.70),ms(J['omb'],s),.085,.072),.07),('braco.'+l,linha([ms(J['omb'],s),ms((.390,.030,1.52),s),ms(J['cot'],s)],[.070,.050,.040]),.05),('antebraco.'+l,linha([ms(J['cot'],s),ms((.70,.022,1.14),s),ms(J['pul'],s)],[.041,.044,.026]),.03),('braco.'+l,elip(ms((.565,.062,1.300),s),(.030,.036,.034)),.02)]
    v=[('quadril',elip((0,.004,1.03),(.128,.100,.120))),('coluna',elip((0,.020,1.22),(.098,.078,.16)),.08),('peito',elip((0,.0,1.52),(.176,.150,.225)),.09),('peito',elip((0,.075,1.68),(.150,.100,.120)),.08),('pescoco',linha([(0,.02,1.74),(0,-.005,1.86),X(0,.060,-.045)],[.100,.082,.082]),.07)]+dois(perna)+dois(braco)
    # cabeça do fundo: crânio comprido para trás, cara funda, boca de canto caído que chega atrás dos olhos
    v+=[('cabeca',elip(X(0,.050,.030),(.100,.175,.098),('X',-14)),.05),('cabeca',elip(X(0,-.085,.008),(.090,.085,.052)),.05)]+[('cabeca',cap(X(s*.012,-.150,.048),X(s*.094,-.060,.070),.014,.022),.022) for s in(1,-1)]+[('cabeca',cap(X(s*.092,-.050,.020),X(s*.104,.040,-.040),.022,.026),.03) for s in(1,-1)]
    v+=[('maxila',linha([X(-.102,.060,-.100),X(-.104,-.055,-.128),X(-.052,-.176,-.108),X(.052,-.176,-.108),X(.104,-.055,-.128),X(.102,.060,-.100)],[.026,.023,.019,.019,.023,.026],k=.03),.022),('maxila',elip(X(0,-.050,-.136),(.086,.120,.022)),.03),('maxila',linha([X(-.05,-.02,-.150),X(0,.02,-.185),X(.05,-.02,-.150)],[.020,.030,.020],k=.03),.04)]
    v+=[('haste1',linha([X(0,-.100,.085),X(0,-.150,.150),X(0,-.215,.195)],[.018,.0085,.0066]),.02),('haste2',linha([X(0,-.215,.195),X(0,-.290,.205),X(0,-.350,.165)],[.0066,.0056,.0050]),.004),('isca',cap(X(0,-.350,.165),X(0,-.378,.110),.0050,.0085),.004)]
    for i in range(9): z=1.10+i*.085; y=.105+.050*math.sin((z-1.05)*2.6); v.append(('coluna' if z<1.40 else 'peito',elip((0,y,z),(.013,.022,.024)),.020)) # vértebras
    def corte(P,d):
        q=P-c; w=q.copy(); w[...,2]+=.052+1.9*np.maximum(np.abs(q[...,0])-.030,0)**1.35+.10*np.maximum(q[...,1]+.10,0); d=tira(d,elip((0,-.080,0),(.122,.150,.032))(w),.010) # a boca, aberta até a garganta
        for s in(1,-1): o=X(s*.072,-.128,.034); d=tira(d,elip(o,(.023,.030,.019),('Z',s*28))(P),.012); d=tira(d,elip(X(s*.013,-.170,.014),(.0036,.014,.0095))(P),.004)
        for s in(1,-1):
            for i in range(4): q=cap((s*(.055+.006*i),.012+i*.012,1.80+i*.032),(s*(.098-.004*i),.050+i*.006,1.835+i*.030),.0050); d=tira(d,q(P),.010) # guelras
        return d
    def det(P,d):
        z=P[...,2]; x=np.abs(P[...,0]); r=.0022*fbm(P,26,3)+.0010*fbm(P,85,6)
        cost=np.clip(1-np.abs(z-1.50)/.17,0,1)*np.clip((.21-x)*20,0,1); r=r-.0075*np.sin((z+.55*x+.12*P[...,1])*66)*cost # costelas
        r=r+dobras(P,(3,3,9),.0080,5)*np.clip(1.3-np.abs(z-1.12)*4,0,1) # pele que sobra na barriga
        jo=sum(np.exp(-(np.linalg.norm(P-A(*ms(J[k],s)),axis=-1)/.11)**2) for s in(1,-1) for k in('cot','joe','pul','tor')); return r+dobras(P,(9,9,17),.0050,8)*np.clip(jo,0,1)
    def tomf(P): z=P[:,2]; return np.clip(.55+.35*fbm(P,5,1)+.16*fbm(P,24,5)-.35*np.clip((np.abs(P[:,0])-.62)*3,0,1)-.30*np.clip((.45-z)*3,0,1)-.18*np.clip((P[:,1]-.05)*8,0,1),.02,1)
    b.parte('pele_bicho',v,k=.05,passo=.0095,corte=corte,det=det,tomf=tomf,uv=1.,peso=.03)
    ma=[x for l,s in(('E',1),('D',-1)) for x in mao(l,s,J,2.05,.60,.4)]+dois(lambda l,s:[('antebraco.'+l,cap(ms(A(*J['cot'])*.22+A(*J['pul'])*.78,s),ms(J['pul'],s),.028,.0235))]); b.parte('pele_bicho',ma,k=.012,passo=.0058,det=lambda P,d:.0010*fbm(P,60,4),tomf=lambda P:np.clip(.22+.25*fbm(P,9,1),0,1),peso=.02)
    r=np.random.default_rng(4); de=[]; dm=[]
    for i in range(19): # dentes finos e tortos, de vidro
        a=math.radians(-78+156*i/18+r.uniform(-2,2)); L=r.uniform(.026,.066)*(1.1-.3*abs(a)); L*=1.25 if i%3 else .6; p=X(.100*math.sin(a),-.020-.136*math.cos(a),-.018-.050*abs(math.sin(a))**2.2); de.append(('cabeca',linha([p,p+A(.05*math.sin(a),-.06*math.cos(a),-.55)*L,p+A(-.03*math.sin(a),.10*math.cos(a),-1.1)*L],[.0036,.0023,.0005],k=.001)))
        a+=math.radians(4); L=r.uniform(.030,.078)*(1.1-.3*abs(a)); L*=1.35 if i%3!=1 else .55; p=X(.102*math.sin(a),-.020-.150*math.cos(a),-.106-.020*abs(math.sin(a))**2); dm.append(('maxila',linha([p,p+A(.07*math.sin(a),-.08*math.cos(a),.55)*L,p+A(-.02*math.sin(a),.08*math.cos(a),1.15)*L],[.0040,.0025,.0005],k=.001)))
    b.parte('dente',de+dm,k=.0008,passo=.0027,ao=False,peso=.004)
    b.parte('boca',[('cabeca',elip(X(0,-.005,-.050),(.096,.098,.050)))],passo=.012,ao=False)
    for s in(1,-1): b.parte('olho_bicho',[('cabeca',elip(X(s*.067,-.108,.033),(.0128,)*3))],passo=.0042,ao=False,no='_olhos')
    b.parte('isca',[('isca',elip(X(0,-.382,.098),(.0150,.0150,.0200),('X',25))) ,('isca',linha([X(0,-.386,.082),X(.006,-.392,.052),X(-.004,-.390,.020)],[.0042,.0022,.0008]))],k=.006,passo=.0038,ao=False,no='_isca_vidro')
    b.rosto=tuple(X(0,-.05,.04)); b.zoom=.72; return b
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; foto=None
    if 'foto' in a: i=a.index('foto'); foto=a[i+1]; a=a[:i]
    for n in a or B: b=B[n](); b.feito(foto and f'{foto}/{n}')
