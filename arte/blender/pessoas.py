"""June, Harlan, Pell e Ellis, feitos do zero: cabeça por pontos anatômicos, corpo e mãos esculpidos, roupa costurada em volta. Uso: blender -b --python arte/blender/pessoas.py -- nome [pasta de retratos]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,time,numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.kdtree import KDTree
import cabeca as K; from vestir import *; from receitas import R
from boneco import dobras
AQ=os.path.dirname(os.path.abspath(__file__)); SAIDA=os.path.join(AQ,'..','..','modelos')
DED=['dedo%d%s.%s'%(i,k,l) for l in 'ED' for i in(1,2,3,4) for k in 'ABC']
NOMES=['quadril','coluna','peito','pescoco','cabeca']+[n+'.'+l for l in 'ED' for n in('ombro','braco','antebraco','mao','polegar','polegarB','coxa','canela','pe')]+DED
PAI=dict(quadril=None,coluna='quadril',peito='coluna',pescoco='peito',cabeca='pescoco')
for l in 'ED':
    for n,p in(('ombro','peito'),('braco','ombro.'),('antebraco','braco.'),('mao','antebraco.'),('polegar','mao.'),('polegarB','polegar.'),('coxa','quadril'),('canela','coxa.'),('pe','canela.')): PAI[n+'.'+l]=p+l if p.endswith('.') else p
    for i in(1,2,3,4):
        for k in 'ABC': PAI['dedo%d%s.%s'%(i,k,l)]='mao.'+l if k=='A' else 'dedo%d%s.%s'%(i,'AB'['BC'.index(k)],l)
OLHOS=['olho.E','olho.D'] if 'june' in sys.argv else [] # só ela mexe os olhos dentro da cabeça
NOMES+=OLHOS; PAI.update({n:'cabeca' for n in OLHOS})
# ---- mão direita-esquerda em cm: x ao longo dos dedos, y para o polegar, z para as costas da mão
DEDOS=dict(d1=((9.1,2.35,.15),5,(4.5,2.6,2.2),(.92,.84,.76,.66)),d2=((9.5,.35,.3),1,(5.0,3.0,2.4),(.95,.87,.78,.68)),d3=((9.1,-1.6,.15),-3,(4.6,2.8,2.3),(.89,.81,.73,.63)),d4=((8.2,-3.35,-.15),-8,(3.6,2.1,2.0),(.78,.70,.63,.55)))
def ossos_mao():
    o={}
    for i,(b,az,c,_) in enumerate(DEDOS.values()):
        p=A(*b); q=[p]; dobra=0
        for k,L in enumerate(c): dobra+=(10,14,9)[k]+i*2; a,d=math.radians(az),math.radians(dobra); p=p+L*A(math.cos(a)*math.cos(d),math.sin(a)*math.cos(d),-math.sin(d)); q.append(p)
        o[i+1]=q
    o[0]=[A(1.6,2.2,-.9),A(5.0,4.6,-1.7),A(7.9,6.2,-2.0),A(10.3,7.0,-2.3)]; return o
def mao_campo(crianca=False):
    o=ossos_mao(); g=1.06 if crianca else 1.; ju=.0 if crianca else 1.
    def f(P):
        P=np.asarray(P,float); d=None
        for i in(1,2,3,4):
            q=o[i]; r=list(DEDOS.values())[i-1][3]; x=linha(q,[a*g for a in r],k=.12)(P)
            for k in(1,2): n=norm(np.cross(q[k+1]-q[k-1],A(0,1,0))); n=n if n[2]>0 else -n; x=une(x,elip(tuple(q[k]+n*.12),(.62,r[k]*.92,r[k]*.86))(P),.25); x=x+ju*.035*sum(np.exp(-(((P-q[k]-(q[k+1]-q[k])/np.linalg.norm(q[k+1]-q[k])*s)@norm(q[k+1]-q[k-1]))/.055)**2)*np.exp(-(((P-q[k])**2).sum(-1))/1.3) for s in(-.16,0,.16)) # pregas das juntas
            u=norm(q[3]-q[2]); n=norm(np.cross(u,A(0,1,0))); n=n if n[2]>0 else -n; la=np.cross(n,u); w=P-(q[3]+u*.10+n*(r[3]*.74)); a_,b_,c_=w@u,w@la,w@n+(w@la)**2*.42/r[3]; pl=np.maximum(np.maximum(np.abs(a_)-.52,np.abs(b_)-r[3]*.72),np.abs(c_)-.10); x=np.maximum(x,-(np.maximum(np.maximum(np.abs(a_+.02)-.60,np.abs(b_)-r[3]*.82),np.abs(c_-.06)-.12)))if False else x; x=np.minimum(x,pl+.0); d=x if d is None else une(d,x,.10)
        pa=None
        for i,(b,w) in enumerate((((1.2,.9,0),.95),((1.0,.2,.15),1.0),((1.0,-.5,.1),.95),((1.2,-1.1,-.1),.85))): c=o[i+1][0]; x=cap(b,tuple(c),1.25*g,w*1.02*g,(1,1,1))(P); pa=x if pa is None else une(pa,x,.9)
        pa=une(pa,elip((3.6,2.1,-1.25),(2.9,1.35,1.15))(P),.9); pa=une(pa,elip((4.0,-2.3,-1.0),(3.3,1.0,1.0))(P),.8) # tenar e hipotenar
        t=o[0]; x=linha(t,[1.25*g,1.02*g,.92*g,.72*g],k=.25)(P); u=norm(t[3]-t[2]); n=norm(A(-.25,.35,1)-u*(A(-.25,.35,1)@u)); la=np.cross(n,u); w=P-(t[3]+u*.05+n*.56); pl=np.maximum(np.maximum(np.abs(w@u)-.62,np.abs(w@la)-.60),np.abs(w@n+(w@la)**2*.5)-.10); x=np.minimum(x,pl); pa=une(pa,x,.75)
        pa=une(pa,linha([(-7,0,.1),(-1.5,0,.05),(1.6,.1,.05)],[2.75*g,2.25*g,1.9*g],(1,1.08,.80),k=.3)(P),1.2); d=une(d,pa,.42)
        for i in(1,2,3,4): c=o[i][0]; d=d-.10*np.exp(-((P-c-A(0,0,.8))**2).sum(-1)/.55)-ju*.075*np.exp(-((P[...,1]-(c[1]*P[...,0]/c[0]))/.17)**2)*np.clip((P[...,2]-.3)*2,0,1)*np.clip((P[...,0]-1.5)*.5,0,1)*np.clip((c[0]-.4-P[...,0]),0,1) # nós e tendões
        d=d+.06*np.exp(-((P[...,0]-.2-.05*P[...,1]**2)/.10)**2)*np.clip(-P[...,2]*2,0,1); return d
    return f,o
def orelha_campo():
    """a para a frente, b para cima, c para fora, a partir do canal"""
    he=[(-.3,-.25,.45),(.30,.42,.62),(.58,1.45,.75),(.20,2.65,1.05),(-.85,3.20,1.45),(-1.95,2.72,1.78),(-2.50,1.45,1.95),(-2.42,.10,1.85),(-1.95,-1.2,1.5),(-1.25,-2.05,1.15)]; rh=[.20,.25,.27,.29,.31,.30,.28,.25,.23,.24]
    def f(P):
        w=A(-.95,.45,.0); q=P-w; pr=.35+.42*np.clip(-q[...,0]+1.2,0,3)-.0*q[...,1]; e=np.hypot(q[...,0]/1.55,(q[...,1]-.05)/2.75); pl=np.maximum((e-1)*1.4,np.abs(P[...,2]-pr-.18)-.16); x=une(pl,linha(he,rh,k=.12)(P),.16)
        x=une(x,linha([(-.75,-1.15,1.05),(-1.42,-.45,1.42),(-1.62,.55,1.50),(-1.25,1.45,1.38),(-.75,2.05,1.22),(-.25,2.35,1.05)],[.20,.25,.26,.24,.19,.12],k=.1)(P),.20); x=une(x,cap((-1.3,1.45,1.38),(-1.15,2.45,1.32),.20,.12)(P),.18)
        x=une(x,elip((-.62,-2.18,.86),(.62,.72,.26))(P),.30); x=une(x,linha([(-1.25,-2.05,1.15),(-.55,-2.72,.80),(.12,-2.25,.45),(.30,-1.4,.30)],[.22,.24,.22,.2],k=.1)(P),.25); x=une(x,elip((-.55,-1.08,1.02),(.36,.26,.26))(P),.18)
        x=tira(x,elip((-.55,-.05,1.18),(.78,.92,.95))(P),.14); x=tira(x,cap((-.2,-.1,.9),(.35,-.1,-.6),.30,.25)(P),.12)
        x=une(x,elip((.40,-.12,.50),(.17,.46,.26),('Z',-12))(P),.24); return np.maximum(x,-(P[...,2]+.6))
    return f
class Gente:
    def __init__(s,nome):
        s.nome=nome; s.R=R[nome]; alt=s.R['alt']; s.e=e=s.R['k']; b=alt/1.78; s.b=b; s.R['corpo']=dict(metros=alt); s.sola=.024; s.pecas=[]
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        s.H=K.Cabeca(s.R); s.U,T=s.H.topo(); X=s.H.pele(s.U); X=s.rel(X,T); s.zo=alt+s.sola*.6-s.H.pele(np.array([[0.,K.VC]]))[0,2]*.01; s.yo=-.004*b; s.P=s.mundo(X); c=s.P[T].mean(1); n=np.cross(s.P[T[:,1]]-s.P[T[:,0]],s.P[T[:,2]]-s.P[T[:,0]]); k=((c-A(0,s.yo,s.zo))*n).sum(1)<0; s.vira=k.mean()>.5; s.T=T[:,::-1] if s.vira else T; s.UVt=s.H.UVt[:,::-1] if s.vira else s.H.UVt; s.N=K.normais(s.P,s.T)
        s.C=s.U[s.T].mean(1) if False else s.UVt.mean(1); q=lambda u,v:s.mundo(s.H.pele(np.array([[u,v]],float)))[0]; s.q=q; s.nariz=q(0,-4.1); s.queixo=q(0,-11.75); s.topo=q(0,K.VC)[2]; s.bz=q(0,-7.14)[2]; es=A(*s.R['escala']); o=s.H.o; s.oE=s.mundo((o['c']*es)[None])[0]; s.oD=s.oE*A(-1,1,1); s.Ro=o['R']*.01*es[1]
        P=s.pts_corpo(b); s.J=P; [P.__setitem__(n,s.oE*A(1 if n[-1]=='E' else -1,1,1)) for n in OLHOS]; s.corpo_sdf(b); s.cab=arv(s.P,[t for t,c in zip(s.T.tolist(),s.C) if c[1]>-19])
        s.kd=KDTree(len(s.V)); [s.kd.insert(p,i) for i,p in enumerate(s.V.tolist())]; s.kd.balance(); s.h=type('H',(),dict(V=s.V,F=s.F,corpo=list(range(len(s.V)))))(); s.kp=KDTree(len(s.P)); [s.kp.insert(p,i) for i,p in enumerate(s.P.tolist())]; s.kp.balance()
    def rel(s,X,T,U=None): N=K.normais(X,T); f=1 if ((X-A(0,0,0))*N).sum(1).mean()>0 else -1; return X+N*f*K.vincos(s.U if U is None else U,s.R['vincos'])[:,None]
    def arv(s,oss): return arv(s.V,[f for f,d in zip(s.F,s.dono) if d.split('.')[0] in oss])
    def mundo(s,X): X=np.asarray(X); return np.stack([X[...,0]*.01,-X[...,1]*.01+s.yo,X[...,2]*.01+s.zo],-1)
    def pts_corpo(s,b):
        cr=s.nome=='june'; w=.90 if cr else 1.; z0=s.sola*.6; Z=lambda z:z*b+z0; J=dict(quadril=A(0,.0,Z(.955)),coluna=A(0,.0,Z(1.085)),peito=A(0,.010*b,Z(1.235)))
        n=s.mundo(s.H.pele(np.array([[0,-22.],[K.UM,-22.],[0,-17.],[K.UM,-15.]]))); J['pescoco']=(n[0]*.4+n[1]*.6); J['pescoco'][2]=n[:2,2].mean()+.026*b; J['cabeca']=A(0,s.yo+.012*s.e,s.zo-.035*s.e); zs=J['pescoco'][2]-.074*b
        for l,g in(('E',1),('D',-1)):
            q=lambda x,y,z:A(g*x*b*w,y*b,z); om=q(.186,.020,zs); co=om+q(.205,.018,-.205*b); pu=co+q(.176,-.040,-.172*b); J.update({'ombro.'+l:q(.030,.004,zs+.012*b),'braco.'+l:om,'antebraco.'+l:co,'mao.'+l:pu,'coxa.'+l:q(.092,.0,Z(.915)),'canela.'+l:q(.103,-.004,Z(.500)),'pe.'+l:q(.108,.020,Z(.088))})
            ex=norm(pu-co+A(0,-.012*b,0)); po=norm(A(g*-.10,-1.,.10)-ex*(A(g*-.10,-1.,.10)@ex)); co_=np.cross(ex,po); co_=co_ if co_[2]>0 else -co_; ms=.0098*b*(.97 if cr else 1.); J['_m'+l]=(pu,np.stack([ex,po,co_],0),ms); om_=ossos_mao(); W=lambda c:pu+(c@J['_m'+l][1])*ms
            for i in(1,2,3,4):
                for k in range(3): J['dedo%d%s.%s'%(i,'ABC'[k],l)]=W(om_[i][k])
                J['_p%d%s'%(i,l)]=W(om_[i][3])
            J['polegar.'+l]=W(om_[0][1]); J['polegarB.'+l]=W(om_[0][2]); J['_p0'+l]=W(om_[0][3])
        return J
    def segs(s):
        J=s.J; S=[('quadril',J['quadril']-A(0,0,.03),J['coluna']),('coluna',J['coluna'],J['peito']),('peito',J['peito'],J['pescoco']),('pescoco',J['pescoco'],J['cabeca']),('cabeca',J['cabeca'],J['cabeca']+A(0,0,.12))]
        for l in 'ED': S+=[('ombro.'+l,J['ombro.'+l],J['braco.'+l]),('braco.'+l,J['braco.'+l],J['antebraco.'+l]),('antebraco.'+l,J['antebraco.'+l],J['mao.'+l]),('mao.'+l,J['mao.'+l],J['dedo2A.'+l]),('coxa.'+l,J['coxa.'+l],J['canela.'+l]),('canela.'+l,J['canela.'+l],J['pe.'+l]),('pe.'+l,J['pe.'+l],J['pe.'+l]+A(0,-.14*s.b,-.05*s.b))]
        return S
    def pesa(s,P,S,larg):
        D=[]
        for _,a,b in S: t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); D.append(np.linalg.norm(P-a-t[:,None]*(b-a),axis=1))
        D=np.array(D).T; w=np.exp(-((D-D.min(1,keepdims=True))/larg)**2); W=np.zeros((len(P),len(NOMES)))
        for j,(n,*_) in enumerate(S): W[:,NOMES.index(n)]+=w[:,j]
        return W/W.sum(1,keepdims=True)
    def corpo_sdf(s,b):
        """o corpo que fica por baixo da roupa: volume, ombro, peito, quadril, coxa e panturrilha"""
        J=s.J; g=s.R.get('gordo',0.); cr=s.nome=='june'; pz=J['peito'][2]; f=[]; q=J['quadril']; c=J['coluna']; m=(1.02 if cr else 1.)*b; pe=J['pescoco']
        f+=[(elip((0,.0,q[2]-.02*b),(.160*m,.112*m,.125*b)),.05),(elip((0,-.004,c[2]+.01*b),((.140+.02*g)*m,(.104+.045*g)*m,.13*b)),.06),(elip((0,-.002,pz+.045*b),(.160*m,.120*m,.185*b)),.06),(cap(tuple(J['braco.E']*A(.82,1,1)-A(0,0,.012*b)),tuple(J['braco.D']*A(.82,1,1)-A(0,0,.012*b)),.060*m,.060*m),.06),(cap((0,.022*b,pe[2]+.045*b),(0,.018*b,pe[2]-.05*b),.056*m,.070*m),.05)]
        for l in 'ED':
            o,co,pu=J['braco.'+l],J['antebraco.'+l],J['mao.'+l]; k,j,t=J['coxa.'+l],J['canela.'+l],J['pe.'+l]; L=lambda a,b_,u:tuple(a+(b_-a)*u); mu=.9 if cr else 1.
            f+=[(linha([tuple(o),L(o,co,.45),tuple(co)],[.060*m*mu,.051*m*mu,.040*m*mu]),.05),(linha([tuple(co),L(co,pu,.28),L(co,pu,.8),tuple(pu)],[.040*m*mu,.043*m*mu,.029*m*mu,.026*m*mu]),.02),(linha([tuple(k),L(k,j,.4),tuple(j)],[.088*m*mu,.074*m*mu,.056*m*mu]),.05),(linha([tuple(j),tuple(A(*L(j,t,.32))+A(0,.012*b,0)),L(j,t,.8),tuple(t)],[.055*m*mu,.058*m*mu,.039*m*mu,.037*m*mu]),.03),(linha([(t[0],t[1]+.028*b,.045*b+s.sola*.5),(t[0]*1.08,t[1]-.07*b,.045*b+s.sola*.5),(t[0]*1.12,t[1]-.160*b,.032*b+s.sola*.5)],[.034*b,.038*b,.032*b]),.03)]
        def campo(P):
            d=None
            for x,k in f: y=x(P); d=y if d is None else une(d,y,k*b)
            return d
        a=abs(J['mao.E'][0])+.04; P,F,_=malha(campo,(-a,-.26*b,.0),(a,.22*b,pe[2]+.05*b),.0135*max(b,.8)); s.V=np.asarray(P,float); s.F=[list(map(int,x)) for x in F]; S=s.segs(); s.Wb=alisa(s.pesa(s.V,S,.030*b),s.F,8,.5); s.fb=list(range(len(s.F))); d=s.Wb.argmax(1); s.dom=d; s.dono=[NOMES[d[x[0]]] for x in s.F]; s.corpo=arv(s.V,s.F)
    def pesos_perto(s,P,F=None,n=3,so=None,saia=None):
        W=np.zeros((len(P),len(NOMES)))
        for i,p in enumerate(P):
            q=s.corpo.find_nearest(V(p)); r=s.kd.find_n(q[0],n); w=np.array([1/(d+.002) for *_,d in r]); W[i]=(s.Wb[[j for _,j,_ in r]]*w[:,None]).sum(0)/w.sum()
        if so is not None:
            m=np.array([x.split('.')[0].rstrip('ABC1234') in so for x in NOMES]); W=W*m
        W/=np.maximum(W.sum(1,keepdims=True),1e-9)
        if F is not None: W=alisa(W,F,14,.6)
        return W
    def poe(s,mat,P,F,UV,W,cor,no='',formas=None): s.pecas.append(dict(mat=mat,P=np.asarray(P,float),F=F,UV=np.asarray(UV,float),W=W,cor=np.asarray(cor,float),no=no,formas=formas or {}))
    def rigida(s,osso,n): W=np.zeros((n,len(NOMES))); W[:,NOMES.index(osso)]=1; return W
    # ---- pele, olhos, dentes, cílios
    EX=dict(fala=dict(abre=11.),pisca=dict(pisca=1.),dor=dict(mexe=[((1.2,9.7,2.1),(1.2,1.4,1.),(-.12,.08,.42)),((3.8,9.,2.3),(1.2,1.4,.9),(0,0,-.10)),((2.5,8.9,-7.2),(.8,1.2,.8),(.02,-.03,-.26)),((0,9.9,-9.6),(1.4,1,.8),(0,.10,.12))],arregala=-.06),sorriso=dict(mexe=[((2.55,8.9,-7.2),(1.,1.2,.9),(.58,-.24,.74)),((3.7,8.1,-4.),(1.4,1.6,1.3),(.14,.42,.50)),((0,10.5,-6.95),(1.7,1.4,.42),(0,-.04,.40))],arregala=-.07,baixo=-.20),medo=dict(mexe=[((2.4,9.5,2.2),(3,1.6,1.3),(0,.02,.34))],arregala=.16,baixo=.05,abre=3.))
    def corpo_visivel(s,pele):
        U=s.U; s.X={n:s.mundo(s.rel(s.H.pele(U,e),s.H.T))-s.P for n,e in s.R.get('ex',s.EX).items()}; J=s.J; S=[('peito',J['peito'],J['pescoco']-A(0,0,.01)),('pescoco',J['pescoco'],J['cabeca']-A(0,.0,.02*s.e))]; z=s.P[:,2]; k=K.suave(U[:,1],-16.5,-11.5); p=K.suave(U[:,1],-24,-20.5); W=np.zeros((len(U),len(NOMES))); W[:,NOMES.index('cabeca')]=k; W[:,NOMES.index('pescoco')]=(1-k)*p; W[:,NOMES.index('peito')]=(1-k)*(1-p); s.Wp=W
        cor=np.zeros((len(U),4)); cor[:,3]=1; cor[:,2]=.5; s.poe(pele,s.P,s.T.tolist(),K.st(s.UVt.reshape(-1,2)),W,cor,formas=s.X)
        s.orelhas(pele)
        # olhos
        if not s.R.get('morto') or True:
            nu,nv=40,22; D=[];Uo=[]
            for j in range(nv+1):
                a=math.pi*.62*(j/nv)**1.15
                for i in range(nu): b=2*math.pi*i/nu; D.append((math.sin(a)*math.cos(b),-math.cos(a),math.sin(a)*math.sin(b),a))
            D=np.array(D); R_=s.Ro; r=R_*(1+.050*np.exp(-(D[:,3]/.40)**4)); F=[[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(nv) for i in range(nu)]; ir=.485/math.sin(.505)/s.R.get('iris',1.)
            for l in(1,-1):
                giro=math.radians((-1.5 if not OLHOS else -3.)*l); X=D[:,:3]*r[:,None]; X=np.c_[X[:,0]*math.cos(giro)-X[:,1]*math.sin(giro),X[:,0]*math.sin(giro)+X[:,1]*math.cos(giro),X[:,2]]+s.oE*A(l,1,1); u=np.c_[.5+.5*D[:,0]*ir*.985,.5+.5*D[:,2]*ir*.985]; u=np.clip(u,.01,.99); cr=np.tile([.5,0,.0,1.],(len(X),1)); alto=(X[:,2]-s.oE[2])/R_; ab=s.H.o['cima']*(1-s.H.o['fechado'])/1.22; cr[:,0]=.5; G=F if self_ok(X,F,X.mean(0)+A(0,.01,0)) else [x[::-1] for x in F]; s.poe('olho_'+s.R['cor_olho'],X,G,np.array([u[i] for f_ in G for i in f_]),s.rigida(('olho.E' if l>0 else 'olho.D') if OLHOS else 'cabeca',len(X)),cr,'_olhos')
                # canto rosado do olho
                c=np.array(K.palpebra(s.H.o,.045,1,.03)); th=np.linspace(0,2*math.pi,12,endpoint=False); ph=np.linspace(.15,math.pi-.15,7); E=np.array([(math.sin(p)*math.cos(t)*.17,math.sin(p)*math.sin(t)*.12,math.cos(p)*.12) for p in ph for t in th]); X=s.mundo(((E+A(c[0]+.04,c[1]-.10,c[2]-.02))*A(*s.R['escala']))*A(l,1,1)); G=[[j*12+i,(j+1)*12+i,(j+1)*12+(i+1)%12,j*12+(i+1)%12] for j in range(6) for i in range(12)]; G=G if self_ok(X,G) else [x[::-1] for x in G]; s.poe('mucosa',X,G,np.zeros((len(G)*4,2)),s.rigida('cabeca',len(X)),np.tile([.4,0,0,1.],(len(X),1)),'_olhos')
        s.dentes(); s.cilios()
        for l in 'ED': s.mao_nua(l)
    def orelhas(s,pele):
        # orelhas
        f=orelha_campo(); P,F,_=malha(f,(-3.2,-3.4,-.75),(1.2,3.8,2.5),.125 if s.nome!='june' else .14); P=alisa(np.asarray(P,float),F,1,.35); q=.98 if s.nome!='june' else .92; gr=1.12 if s.R['tex']['idade']>.8 else 1.; an=math.radians(9); Q=np.c_[P[:,2]*.92,(P[:,0]*math.cos(an)+P[:,1]*math.sin(an))*q*gr,(-P[:,0]*math.sin(an)+P[:,1]*math.cos(an))*q*gr]; c=s.H.pele(np.array([[7.55,-2.15]]))[0]; s.ore=s.mundo((c+A(1.2,-1.,.3))[None])[0]; an2=math.radians(-7); Q=Q+A(-.42,0,0); uv=np.array([[8.1+P[i][0]*.28,-3.2+P[i][1]*.55] for x in F for i in x]); fundo=np.clip((1.15-P[:,2])/1.1,0,1)*np.exp(-((P[:,0]+.4)/.9)**2-((P[:,1]+.1)/1.)**2)
        for l in(1,-1):
            X=s.mundo((Q+c*A(1,1,1))*A(l,1,1)); Fl=[list(map(int,x)) for x in F]; Fl=Fl if self_ok(X,Fl) else [x[::-1] for x in Fl]; u=uv if self_ok(X,[list(map(int,x)) for x in F]) else np.concatenate([uv.reshape(-1,4,2)[:,::-1]]).reshape(-1,2); cr=np.tile([.55,0,.5,1.],(len(X),1)); cr[:,1]=fundo*.8; s.poe(pele,X,Fl,K.st(u),s.rigida('cabeca',len(X)),cr)
    def dentes(s):
        es=A(*s.R['escala']); larg=[.42,.34,.38,.34,.34,.48,.46]; al=[.92,.80,.90,.74,.70,.62,.58]; cr=s.nome=='june'
        for ar in(1,-1):
            f=[];x=0
            for i,(w,h) in enumerate(zip(larg,al)):
                w=w*(1 if ar>0 else .80 if i<2 else .95); xc=x+w*.5; x+=w; t=xc/2.95; an=t*1.45; px=2.45*math.sin(an)*1.02; pd=9.05-2.55*(1-math.cos(an))-(0 if ar>0 else .22)
                for l in(1,-1): f.append((A(l*px,pd,-7.02-.30*ar*-1 if ar<0 else -6.88),l*an,w,h))
            def campo(P):
                d=None
                for c,an,w,h in f:
                    q=P-c; a=q[...,0]*math.cos(an)-q[...,1]*math.sin(an); b=q[...,0]*math.sin(an)+q[...,1]*math.cos(an); z=q[...,2]; v=np.stack([np.abs(a)-w*(.515 if cr else .40)+.05*(z*ar>0)*z*ar,np.abs(b+.10*(z*ar))-.13,np.abs(z)-h*.5],-1); x_=np.linalg.norm(np.maximum(v+.10,0),axis=-1)+np.minimum(v.max(-1)+.10,0)-.10; d=x_ if d is None else np.minimum(d,x_)
                an=np.arctan2(P[...,0],P[...,1]-6.4); r=np.hypot(P[...,0]*1.02,P[...,1]-6.4); ge=np.hypot(np.maximum(np.abs(r-2.5)-.14,0),P[...,2]-(-6.42 if ar>0 else -7.82))-.24; return une(d,ge+.02,.06),
            c1=lambda P:campo(P)[0]; P,F,_=malha(c1,(-2.9,6.0,-8.3 if ar<0 else -7.5),(2.9,9.5,-7.0 if ar<0 else -6.1),.105); P=np.asarray(P,float); go=K.suave(P[:,2]*ar,-6.72 if ar>0 else 7.44,-6.60 if ar>0 else 7.56); P=P+(A(0,-.02,-.40 if ar>0 else -.22) if cr else A(0,-.25,0)); N_=s.H.encolhe(P); X=s.mundo(N_*es); F=[list(map(int,x)) for x in F]; F=[x[::-1] for x in F]; fm={}
            if ar<0: a=math.radians(s.R.get('ex',s.EX)['fala']['abre']); ei=A(0,.6,-2.2); q=N_-ei; Y=N_.copy(); Y[:,1]=ei[1]+q[:,1]*math.cos(-a)-q[:,2]*math.sin(-a); Y[:,2]=ei[2]+q[:,1]*math.sin(-a)+q[:,2]*math.cos(-a); fm={'fala':s.mundo(Y*es)-X}
            cr_=np.tile([.5,0,0,1.],(len(X),1)); cr_[:,1]=go; s.poe('dentes',X,F,np.array([P[i][[0,2]]*.1 for f_ in F for i in f_]),s.rigida('cabeca',len(X)),cr_,formas=fm)
        # fundo da boca: um saco escuro
        th=np.linspace(0,2*math.pi,16,endpoint=False); L=[(8.9,2.45,.10),(8.6,2.5,.5),(7.4,2.55,1.1),(5.6,2.1,1.2),(4.2,.9,.6)]; P=np.array([(w*math.cos(t),d-1.1*(abs(math.cos(t))**2)*(i<2),-7.25+h*math.sin(t)) for i,(d,w,h) in enumerate(L) for t in th]); F=[[j*16+i,j*16+(i+1)%16,(j+1)*16+(i+1)%16,(j+1)*16+i] for j in range(4) for i in range(16)]; a=math.radians(s.R.get('ex',s.EX)['fala']['abre']); w=(P[:,2]<-7.2)*1.; P=s.H.encolhe(P); q=P-A(0,.6,-2.2); Y=P.copy(); Y[:,1]=.6+q[:,1]*np.cos(a*w)+q[:,2]*np.sin(a*w); Y[:,2]=-2.2-q[:,1]*np.sin(a*w)+q[:,2]*np.cos(a*w); X=s.mundo(P*es); s.poe('mucosa',X,F+[f[::-1] for f in F],np.zeros((len(F)*8,2)),s.rigida('cabeca',len(X)),np.tile([0.,1,0,.62 if s.nome=='june' else .3],(len(X),1)),formas={'fala':s.mundo(Y*es)-X})
        if s.nome=='june': # a língua, deitada atrás dos dentes de baixo
            n=14; m=8; P=np.array([(1.55*math.sin(math.pi*i/m)*math.cos(t),7.55+1.25*math.cos(math.pi*i/m),-7.62+(.42-.16*math.cos(t)**2)*math.sin(math.pi*i/m)*math.sin(t)+.10*math.cos(math.pi*i/m)) for i in range(m+1) for t in np.linspace(0,2*math.pi,n,endpoint=False)]); F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(1,m-1) for j in range(n)]+[[n+j for j in range(n)][::-1],[(m-1)*n+j for j in range(n)]]; us=sorted({k for f in F for k in f}); de={k:i for i,k in enumerate(us)}; P=s.H.encolhe(P[us]); F=[[de[k] for k in f] for f in F]; q=P-A(0,.6,-2.2); Y=P.copy(); Y[:,1]=.6+q[:,1]*math.cos(a)+q[:,2]*math.sin(a); Y[:,2]=-2.2-q[:,1]*math.sin(a)+q[:,2]*math.cos(a); X=s.mundo(P*es); F=F if self_ok(X,F) else [f[::-1] for f in F]; s.poe('mucosa',X,F,np.zeros((sum(map(len,F)),2)),s.rigida('cabeca',len(X)),np.tile([0.,1,0,.9],(len(X),1)),formas={'fala':s.mundo(Y*es)-X})
    def cilios(s):
        r=np.random.default_rng(1); o=s.H.o; f=Fios(); es=A(*s.R['escala']); fe=dict(o,fechado=1.); D=[]; cr=s.nome=='june'
        for l in(1,-1):
            for lado,n,L in((1,46,.62 if cr else .68),(-1,30,.42)):
                for i in range(n):
                    t=.10+.86*(i+r.uniform(-.3,.3))/(n-1); t=min(max(t,.07),.97); p=A(*K.palpebra(o,t,lado,.10)); fo=A((t-.42)*.9,1.,.12*lado); fo/=np.linalg.norm(fo); C=L*r.uniform(.75,1.1)*(.6+.55*t); pts=np.array([p+fo*C*k+A(0,0,lado*.55*C*k*k-(.10*C*k if lado>0 else 0)) for k in(0,.4,.75,1.)]); X=s.mundo(pts*es)*A(l,1,1); f.mais(X,np.array([.00034,.00030,.00020,.00006]),A(0,-.3,1.),0,0,.2); d=(s.mundo((A(*K.palpebra(fe,t,lado,.10))*es)[None])[0]-s.mundo((p*es)[None])[0])*A(l,1,1); g=np.repeat((np.array([0,.4,.75,1.])**1.5)[:,None],2,0) if lado>0 else np.zeros((8,1)); D.append(d+A(0,0,-.75*C*.01)*g)
        P,F,UV,_,_=f.fim(); s.poe('cilios',P,F,UV,s.rigida('cabeca',len(P)),np.tile([.1,0,0,1.],(len(P),1)),'_fios',{'pisca':np.concatenate(D)})
    def mao_nua(s,l,mat=None):
        mat=mat or 'mao_'+s.nome
        f,o=mao_campo(s.nome=='june'); h=.30; P,F,_=malha(f,(-7.6,-4.9,-4.8),(19.2,8.4,2.4),h); P=alisa(np.asarray(P,float),F,1,.25); k=P[:,0]>-7.2; F=[list(map(int,x)) for x in F if k[list(x)].all()]; P,F,_=limpa(P,F); pu,E,m=s.J['_m'+l]; X=pu+(P@E)*m; F=F if self_ok(X,F) else [x[::-1] for x in F]; J=s.J; S=[('antebraco.'+l,pu-E[0]*.07,pu-E[0]*.004),('mao.'+l,pu,J['dedo2A.'+l]),('mao.'+l,pu,J['dedo4A.'+l]),('mao.'+l,pu,J['dedo1A.'+l]),('mao.'+l,pu,J['polegar.'+l])]
        for i in(1,2,3,4): q=[J['dedo%d%s.%s'%(i,c,l)] for c in 'ABC']+[J['_p%d%s'%(i,l)]]; S+=[('dedo%d%s.%s'%(i,'ABC'[c],l),q[c],q[c+1]) for c in range(3)]
        S+=[('polegar.'+l,J['polegar.'+l],J['polegarB.'+l]),('polegarB.'+l,J['polegarB.'+l],J['_p0'+l])]; W=alisa(s.pesa(X,S,.0042*s.b),F,3,.5)
        cr=np.tile([.25,0,.4,1.],(len(X),1)); un=np.zeros(len(P))
        for i in range(5):
            q=o[i]; 
            for j,w in((0,.75) if i else (1,.6),(1,.8),(2,.5)): cr[:,0]=np.maximum(cr[:,0],.25+w*np.exp(-((P-q[j]-A(0,0,.6))**2).sum(1)/.7))
            cr[:,0]=np.maximum(cr[:,0],.25+.6*np.exp(-((P-q[3])**2).sum(1)/1.1)); u=norm(q[3]-q[2]); n=norm(np.cross(u,A(0,1,0))) if i else norm(A(-.25,.35,1)-u*(A(-.25,.35,1)@u)); n=n if n[2]>0 else -n; la=np.cross(n,u); r_=.72 if i==0 else list(DEDOS.values())[i-1][3][3]; w=P-(q[3]+u*.08+n*r_*.74); un=np.maximum(un,((np.abs(w@u)<.58)&(np.abs(w@la)<r_*.80)&(np.abs(w@n+(w@la)**2*.45)<.17))*1.)
        cr[:,1]=un; UV=np.array([(P[i][0]*.1,P[i][1]*.1+(.5 if P[i][2]<0 else 0)) for f_ in F for i in f_]); s.poe(mat,X,F,UV*1.1,W,cr)
    # ---- cabelo
    def ang(s,p): c=A(0,(s.oE[1]+.085*s.e),0); return math.degrees(math.atan2(abs(p[0]),-(p[1]-c[1])))
    def raizes(s,cond,n,rnd):
        """raízes espalhadas onde cond(u,v)>0"""
        w=cond(s.C[:,0],s.C[:,1])>0; F=[list(t) for t,k in zip(s.T.tolist(),w) if k]; return sorteia(s.P,F,lambda c:True,n,rnd)
    def pelos(s,fios,mat,osso='cabeca',formas=None):
        P,F,UV,ra,tom=fios.fim(); c=np.stack([tom,np.zeros(len(P)),np.full(len(P),.4),np.ones(len(P))],1); fm={n:s.X[n][ra.astype(int)] for n in(formas or ())}; s.poe(mat,P,F,UV,s.rigida(osso,len(P)) if osso else s.Wp[ra.astype(int)],c,'_fios',fm)
    def barba(s,mat,L=.022,n=1500,rnd=4,cheia=1.):
        e=s.e; r=np.random.default_rng(rnd); X,N,I=s.raizes(lambda u,v:K.barba_uv(u,v)+.0*u,int(n*1.25),rnd); borda=K.barba_uv(s.U[I][:,0],s.U[I][:,1]); f=Fios()
        for x,nn,i,bo in zip(X,N,I,borda):
            u,v=s.U[i]; big=v>-7.3 and abs(u)<2.7
            if r.random()>(.85 if big else .25)+bo*1.6: continue
            lado=np.clip((abs(u)-3.2)/3.,0,1); ba=np.clip((-v-7.6)/2.5,0,1); c_=L*e*(1-.55*lado)*(.75+.5*ba)*r.uniform(.7,1.25)*(.74 if big else 1.); d=norm(nn*(.44 if big else .62)+A(np.sign(x[0])*(1.0 if big else .12)+r.normal(0,.18),-.10+r.normal(0,.12),-1.)); pts=fio_solto(x,nn,d,c_,5,s.cab,.0030*e+r.random()*.007*e*(1-.6*lado),.6,.0006*e,r,.12); f.mais(pts,np.array([.0030,.0042,.0046,.0042,.0032,.0016])*e*r.uniform(.75,1.25)*cheia,norm(nn+r.normal(0,.35,3)),r.integers(4),i,r.uniform(.1,.95))
        s.pelos(f,mat,None,('fala','dor','sorriso','medo'))
    def sobrancelha(s,mat,n=90,L=.010,rnd=2,grossa=1.):
        r=np.random.default_rng(rnd); f=Fios(); e=s.e; X,N,I=s.raizes(lambda u,v:K.sobr_uv(u,v,grossa)-.03,n*2,rnd)
        for x,nn,i in zip(X,N,I):
            la=1 if x[0]>0 else -1; t=np.clip((abs(s.U[i][0])-.9)/4.2,0,1); d=norm(A(la*(.45+.75*t),.05*t,(.85-1.35*t))+nn*.20+r.normal(0,.10,3)); pts=fio_solto(x,nn,d,L*e*r.uniform(.7,1.2)*(1-.3*t),3,s.cab,.0010*e,.0,0,r,.4); f.mais(pts,np.array([.0013,.0017,.0014,.0006])*e*min(grossa,1.1),nn,r.integers(4),i,r.uniform(.05,.6))
        s.pelos(f,mat,None,('dor','medo','pisca'))
    def cabelo_curto(s,mat,L=.028,n=1300,rnd=9,ate=None):
        """dos lados e na nuca, o que aparece por baixo do chapéu"""
        e=s.e;r=np.random.default_rng(rnd); en=s.R['tex']['entrada']; X,N,I=s.raizes(lambda u,v:np.where((v<7)&(np.abs(u)>4.5),K.cabelo_uv(u,v,en)-.05,-1),int(n*1.7),rnd); f=Fios(); nb=norm(A(0,.34 if ate else .10,1)); ok=((X-A(0,s.oE[1],s.oE[2]+(ate or .050)*e))@nb)<.004*e; X,N,I=X[ok],N[ok],I[ok]
        for x,nn,i in zip(X,N,I): u=abs(s.U[i][0]); d=norm(A(0,.75 if u<9 else .15,-1.)+nn*.12+r.normal(0,.12,3)); q=.45 if u<7.4 else 1.; pts=fio_solto(x,nn,d,L*e*q*r.uniform(.7,1.2),4,s.cab,.0018*e+r.random()*.0050*e*q,.2,0,r,.7); f.mais(pts,np.array([.0030,.0044,.0048,.0040,.0020])*e,norm(nn+r.normal(0,.25,3)),r.integers(4),i,r.uniform(.1,.9))
        s.pelos(f,mat)
    def cabelo_june(s,mat):
        """curto e fino, repartido de lado: a franja é varrida para a têmpora e deixa a testa à mostra; rente em cima, ondula de leve e as pontas viram para o queixo"""
        e=s.e;r=np.random.default_rng(11); X,N,I=s.raizes(lambda u,v:K.cabelo_uv(u,v)-.05,4300,7); f=Fios(); ris=.022*e; zq=s.queixo[2]+.016*e; topo=s.topo; ce=A(0,s.J['cabeca'][1],s.oE[2]+.03*e); ol=s.oE[2]
        for x,nn,i in zip(X,N,I):
            u,v=s.U[i]; a=abs(u)/K.RM*57.3; la=1 if x[0]>ris else -1; tras=np.clip((a-55)/85,0,1); frente=np.clip((62-a)/26,0,1)*np.clip((14.5-v)/3.,0,1); fiapo=False; varre=frente>.45 and x[0]<ris+.012*e and r.random()<.80; la=-1 if varre else la
            fr=np.clip((x[2]-(topo-.06*e))/(.05*e),0,1); d1=A(la*(1.-tras)**.8+r.normal(0,.13)*tras,-.55*(1-tras)+1.0*tras*fr,.10-.35*tras*(1-fr)); d2=A(la*(1.05+r.normal(0,.10)),-.42+r.normal(0,.07),.02); d2=A(-.50-.95*np.clip((x[0]+.045*e)/(.07*e),0,1)+r.normal(0,.10),-.80,.10) if varre else d2; d=norm(d1*(1-frente)+d2*frente+nn*(.20+.16*fr))
            zf=zq+r.normal(0,.0055)*e+.006*e*tras; af=.0040*e+r.random()**1.4*.0105*e; h=.0075*e; pts=[x-nn*.002]; dd=d
            if frente>.35: zf=ol-.030*e-.022*e*r.random()-(.020*e if la>0 else 0) # a varrida acaba na maçã do rosto, emoldurando
            if varre: zf=ol+.019*e+r.normal(0,.0045)*e-.019*e*np.clip((-x[0]-.012*e)/(.045*e),0,1); af=.0030*e+r.random()*.0065*e # franja varrida: curta no meio, comprida para a têmpora
            for j in range(75):
                dd=norm(dd+A(0,0,-1)*((.10+.022*j)*(1-frente)+((.075+.020*j) if varre else (.028+.010*j))*frente)); p=pts[-1]+dd*h; q=s.cab.find_nearest(V(p),.3); m=np.array(q[1])
                if a<104 and frente<.35: p=p+A(0,-.0006*e*np.clip((p[1]-(s.oE[1]+.016*e))/(.02*e),0,1),0); q=s.cab.find_nearest(V(p),.3); m=np.array(q[1])
                g_=(p-np.array(q[0]))@m; al=af*(.22+.78*min(1,(j/12.))**1.2)+.0125*math.exp(-((abs(p[0])-s.ore[0])/.034)**2-((p[1]-s.ore[1])/.024)**4-((p[2]-s.ore[2])/.036)**4)
                if p[2]>ol-.055*e or g_<al: p=p+m*(al-g_)*(.9 if g_<al else .34)
                baixo=np.clip((ol-.035*e-p[2])/(.05*e),0,1)
                if baixo>0: p=p-norm(A(p[0],p[1]-ce[1],0))*.0021*e*baixo # abraça o rosto e a nuca, pontas para dentro
                if not varre and p[1]<s.oE[1]-.002*e and p[2]<ol+.038*e and abs(p[0])<.064*e: p=p+A(la*.0046*e,.0012*e,0) # nunca na frente dos olhos
                pts.append(p); dd=norm(pts[-1]-pts[-2]); dd=norm(dd*(A(.72,.72,1) if p[2]<ol-.02*e else 1.))
                if p[2]<zf: break
            P=np.array(pts)
            for _ in range(12): P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
            # ondas largas: vizinhos ondulam juntos, sem virar cunha na ponta
            L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; k=15; az=math.atan2(P[-1][0],-(P[-1][1]-ce[1])); nm=11.; mi=int(math.floor(az*nm+r.normal(0,.30))); rm=np.random.default_rng(900+mi+(50 if frente>.35 else 0)); cen=(mi+.5+rm.uniform(-.2,.2))/nm; fase=az*2.3+rm.uniform(-.7,.7); vol=rm.uniform(-.2,.8); solto=r.random()<.09
            w_=np.linspace(0,1,k)*L[-1]*r.uniform(.86,1.); q=np.stack([np.interp(w_,L,P[:,c]) for c in range(3)],1); t=np.linspace(0,1,k)[:,None]; hr=(q-ce)*A(1,1,0); hr=hr/np.maximum(np.linalg.norm(hr,axis=1)[:,None],1e-6); la_=np.stack([-hr[:,1],hr[:,0],0*hr[:,0]],1); am=np.clip(L[-1]/(.12*e),.3,1.)*np.clip(t*1.6-.18,0,1)*(.45 if varre else .40 if frente>.35 else 1.)
            q=q+la_*((cen-az)*.016*e*t**2+np.sin(fase+t*7.4+r.normal(0,.16))*.0086*e*am*(1.5 if solto else 1.))+hr*(np.sin(fase*1.3+t*6.2+1.1)*.0054*am+np.clip(vol,0,1)*.0022*np.sin(np.pi*t)+(.0060*t**2 if solto else 0)+r.uniform(-.0006,.0012)*t)*e
            for c in range(1,k): # a onda não entra na pele
                z_=s.cab.find_nearest(V(q[c]),.3); m=np.array(z_[1]); g_=(q[c]-np.array(z_[0]))@m
                if g_<.0014*e: q[c]=q[c]+m*(.0014*e-g_)
            m=norm(q-ce); w=np.interp(np.linspace(0,1,k),[0,.10,.55,.85,1],[.55,1,.95,.72,.30])*(.0034 if varre else .0042)*e*r.uniform(.65,1.25)*(.45 if solto else 1.); f.mais(q,w,norm(m+la_*r.normal(0,.26)+r.normal(0,.06,3)),r.integers(4),i,np.clip(rm.uniform(.25,.65)+r.normal(0,.15),.02,.98))
        s.pelos(f,mat)
        # por baixo, uma touca da cor do cabelo: entre as mechas nunca aparece pele
        w=K.cabelo_uv(s.C[:,0],s.C[:,1])>.10; T=np.asarray(s.T)[w]; us,iv=np.unique(T,return_inverse=True); iv=iv.reshape(T.shape); Q=np.asarray(s.P)[us]; N_=norm(Q-ce); Q=Q+N_*.0016*e; F=[list(map(int,t)) for t in iv]
        an=np.arctan2(Q[:,0],Q[:,1]-ce[1]); UV=np.array([(an[i]*.9%1.*.24,Q[i][2]*3.) for t in F for i in t]); s.poe(mat,Q,F,UV,s.rigida('cabeca',len(Q)),np.tile([.22,0,.5,1.],(len(Q),1)),'_touca')
    # ---- pano
    def veste(s,mat,P,F,partes,so,no='',tom=.5,W=None,sombra=True):
        s.poe(mat,P,F,uv_tubo(P,F,partes),s.pesos_perto(P,F,so=so) if W is None else W,np.tile([tom,0,.45,1.],(len(P),1)),no)
    def fecha(s,foto=None):
        # oclusão: cada conjunto contra tudo que aparece junto
        VV=[];FF=[];o=0
        for p in s.pecas:
            if p['no'] in('_fios','_capa'): continue
            VV+=[tuple(v) for v in p['P']]; FF+=[tuple(i+o for i in f) for f in p['F']]; o+=len(p['P'])
        b=BVHTree.FromPolygons(VV,FF); D=[]
        for i in range(14): z=1-2*(i+.5)/14;r=math.sqrt(1-z*z);a=i*2.39996; D.append(V((r*math.cos(a),r*math.sin(a),z)))
        ar=bpy.data.armatures.new('Armature'); oa=bpy.data.objects.new('Armature',ar); bpy.context.collection.objects.link(oa); bpy.context.view_layer.objects.active=oa; bpy.ops.object.mode_set(mode='EDIT')
        fl={'cabeca':A(0,0,.18),'quadril':A(0,0,.06)}
        for n in NOMES:
            q=[m for m in NOMES if PAI[m]==n]; a=s.J[n]; c=fl.get(n); c=a+c if c is not None else s.J[q[0] if n!='mao.E' and n!='mao.D' else ('dedo2A.'+n[-1])] if q else a+(a-s.J[PAI[n]])*.8; x=ar.edit_bones.new(n); x.head=a; x.tail=c if np.linalg.norm(c-a)>.004 else a+A(0,-.03,0); x.roll=0; x.parent=ar.edit_bones[PAI[n]] if PAI[n] else None
        bpy.ops.object.mode_set(mode='OBJECT'); nos={}; tri=0
        for p in s.pecas: nos.setdefault(p['no'],[]).append(p)
        for no,ps in nos.items():
            me=bpy.data.meshes.new(s.nome+no); Pt=np.concatenate([p['P'] for p in ps]); F=[];mi=[];ms=[];o=0;UV=[];C=[];W=[]
            for p in ps:
                if p['mat'] not in ms: ms.append(p['mat'])
                F+=[[i+o for i in f] for f in p['F']]; mi+=[ms.index(p['mat'])]*len(p['F']); o+=len(p['P']); UV.append(p['UV']); C.append(p['cor']); W.append(p['W'])
            me.from_pydata([tuple(v) for v in Pt],[],F); [me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)) for m in ms]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[True]*len(F)); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.concatenate(UV).reshape(-1).astype('f4')); C=np.concatenate(C); W=np.concatenate(W); me.update()
            N=np.empty(len(Pt)*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3)
            if no=='_fios': # o fio recebe luz como se fosse a cabeça, senão cada tira brilha sozinha
                ce=s.J['cabeca']+A(0,-.02,.07); q_=Pt-ce; q_[:,2]=np.where(q_[:,2]<0,q_[:,2]*.12,q_[:,2]); N=norm(norm(q_)*.8+N*.2*np.sign((N*(Pt-ce)).sum(1,keepdims=True))); me.normals_split_custom_set_from_vertices(N.tolist())
            for i,(v,n) in enumerate(zip(Pt,N)):
                v_=V(v);n_=V(n);h=t=0
                for d in D:
                    w=d.dot(n_)
                    if w<=.05: continue
                    t+=w; r=b.ray_cast(v_+n_*.004,d,.16)
                    if r[0] is not None: h+=w*(1-r[3]/.16)
                C[i,3]*=1-(h/t if t else 0)*(.55 if no=='_fios' else 1.)
            de=np.concatenate([np.full(len(p['P']),p['mat']=='dentes') for p in ps]); C[de,3]=np.maximum(C[de,3],.85) # de boca fechada o cálculo acha que dente vive no breu
            lc=np.array([i for f in F for i in f]); col=me.color_attributes.new('Cor','FLOAT_COLOR','CORNER'); col.data.foreach_set('color',C[lc].reshape(-1).astype('f4')); me.color_attributes.active_color=col; me.color_attributes.render_color_index=0
            ob=bpy.data.objects.new(s.nome+no,me); bpy.context.collection.objects.link(ob); ob.parent=oa; md=ob.modifiers.new('a','ARMATURE'); md.object=oa
            c4=np.sort(W,1)[:,-4][:,None]; W=np.where(W>=c4,W,0); W/=np.maximum(W.sum(1,keepdims=True),1e-9)
            for j,n in enumerate(NOMES):
                k=np.where(W[:,j]>.004)[0]
                if len(k): vg=ob.vertex_groups.new(name=n); [vg.add([int(i)],float(W[i,j]),'REPLACE') for i in k]
            fn=[n for n in('fala','pisca','dor','sorriso','medo') if any(n in p['formas'] for p in ps)]
            if fn:
                ob.shape_key_add(name='Basis')
                for n in fn: D_=np.concatenate([p['formas'].get(n,np.zeros_like(p['P'])) for p in ps]); q=ob.shape_key_add(name=n); q.value=0; q.data.foreach_set('co',(Pt+D_).reshape(-1))
            tri+=sum(len(f)-2 for f in F)
        bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'{SAIDA}/{s.nome}.glb',export_format='GLB',export_yup=True,export_apply=False,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_tangents=True,export_animations=False,export_skins=True,export_morph=True,export_morph_normal=False,export_morph_tangent=False)
        print({p['mat']+p['no']+str(i):sum(len(f)-2 for f in p['F']) for i,p in enumerate(s.pecas)}); print(f'MODELO {s.nome}: {tri} tri, {len(s.pecas)} partes, {time.time()-T0:.0f}s')
T0=time.time()
def self_ok(P,F,c=None):
    q=np.array([f[:3] for f in F]); n=np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]); v=(n*(P[q].mean(1)-(P.mean(0) if c is None else c))).sum(); return v>0
def sub(P,F,UV=None,linear=False):
    me=bpy.data.meshes.new('s'); me.from_pydata([tuple(p) for p in P],[],F)
    if UV is not None: me.uv_layers.new().data.foreach_set('uv',np.asarray(UV,'f4').reshape(-1))
    o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=1; m.subdivision_type='SIMPLE' if linear else 'CATMULL_CLARK'; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); R_=np.empty(len(q.vertices)*3); q.vertices.foreach_get('co',R_); FF=[list(f.vertices) for f in q.polygons] if not linear else None; U=None
    if UV is not None: U=np.empty(len(q.loops)*2); q.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2)
    e.to_mesh_clear(); bpy.data.objects.remove(o); return R_.reshape(-1,3),FF,U
import roupas
if __name__=='__main__':
    ar=sys.argv[sys.argv.index('--')+1:]; g=Gente(ar[0]); so=os.environ.get('SO_ROSTO')
    if so: # rascunho: sem roupa e sem gravar o modelo
        for n in('calca','botas','sueter','casaco','gorro','sudoeste'): setattr(roupas,n,lambda *a,**k:Pano(np.zeros((1,3)),[]))
        SAIDA=ar[1]
    roupas.V[ar[0]](g); g.fecha()
    if len(ar)>1: import retrato; retrato.faz(g,ar[1],((-10,3,.86,'rosto',{}),(-10,3,.86,'rosto',dict(sorriso=.6)),(-10,3,.86,'rosto',dict(sorriso=1.)),(-50,3,.86,'rosto',dict(sorriso=1.)),(-10,3,.86,'rosto',dict(sorriso=.7,fala=.6)),(10,18,1.0,'rosto',{}),(95,5,1.0,'rosto',{}),(180,8,1.0,'rosto',{})) if so else ((-14,3,.98,'rosto'),(-60,3,.98,'rosto'),(-22,4,3.9,'corpo'),(150,6,3.9,'corpo'))); print(f'retratos {time.time()-T0:.0f}s')
