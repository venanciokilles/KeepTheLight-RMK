"""Cabeça esculpida do zero: pontos anatômicos em cm (x para o lado, d para a frente a partir do ouvido, z para cima a partir da pupila) e pele esticada entre eles.
O "molde" é um cilindro com tampa (u = volta, v = altura): serve de topologia, de textura e de lugar para rugas. Só numpy; a triangulação usa o Blender."""
import math,numpy as np
A=lambda *a:np.array(a,float)
RM=8.; VT=4.; CM=.19 # # raio do molde e altura onde começa a tampa
def uv0(x,d,z):
    th=math.atan2(x,d) if abs(x)+abs(d)>1e-6 else 0.; return (th*RM, z if z<=VT else VT+RM*math.atan2(z-VT,math.hypot(x,d)))
def molde(U):
    U=np.asarray(U,float); th=U[...,0]/RM; v=U[...,1]; f=np.clip((v-VT)/RM,0,math.pi/2); r=RM*np.cos(f); return np.stack([r*np.sin(th),r*np.cos(th),np.where(v<VT,v,VT+RM*np.sin(f))],-1)
# ---- pontos do adulto neutro: (x,d,z[,v]) ; v só quando a pele vira para baixo ou para dentro
MEIO=[(0,-1,11.6),(0,3.4,11.0),(0,6.9,9.1),(0,9.1,6.7),(0,9.85,4.6),(0,9.95,3.0),(0,9.9,2.2),(0,9.55,1.3),(0,9.2,.6),(0,9.75,-.6),(0,10.5,-1.8),(0,11.35,-3.0),(0,12.0,-3.8),(0,12.1,-4.2),(0,11.75,-4.62,-4.62),(0,11.1,-4.9,-5.0),(0,10.38,-5.12,-5.45),
 (0,10.42,-5.9,-6.0),(0,-5,10.7),(0,-8.2,8.0),(0,-9.6,4.2),(0,-9.6,0.),(0,-8.7,-3.),(0,-7.0,-6.),(0,-5.9,-8.6,-9.4),(0,-5.8,-12.,-13.8),(0,-6.2,-15.,-18.),(0,-7.4,-19,-22),(0,-8.8,-23,-26),
 (0,9.66,-9.0),(0,9.92,-10.2),(0,9.5,-11.1),(0,8.5,-11.65,-11.9),(0,6.8,-11.75,-13.2),(0,4.7,-12.0,-15.),(0,3.95,-13.4,-16.6),(0,4.15,-14.5,-17.6),(0,3.5,-16,-19.),(0,2.5,-19,-22),(0,3.2,-23,-26)]
CRANIO=[(3.2,6.3,9),(5.3,3.4,9),(6.2,-.2,9),(5.9,-3.6,9),(3.8,-6.4,9),(3.2,-1,11.1),(2.5,9.05,6),(4.6,7.35,6),(6.0,4.6,6),(7.2,1,6),(7.6,-2.5,6),(6.6,-5.8,6),(4,-8.2,6),(2.2,9.6,3.6),(4.2,8.45,3.6),(5.4,6.7,3.6),(6.1,4.6,3.5),(6.9,2,3.5),(7.45,-1.5,3.5),(7.1,-4.6,3.5),(5.2,-7.6,3.5),(2.6,-9.2,3.5),
 (6.35,4.2,1.2),(6.9,1.4,1.2),(6.1,5.0,-.2),(6.8,2.4,-.2),(7.05,.6,-.2),(7.15,-2,0),(6.9,-4.5,0),(5.4,-7.2,0),(2.8,-9.0,0),
 (6.75,1.0,-2.5),(6.6,-1.5,-2.5),(6.0,-4.4,-2.8),(4.3,-6.9,-3),(2,-8.2,-3),(6.35,1.4,-4.6),(6.1,-1.2,-4.6),(5.5,-4,-5),(3.8,-6.0,-5.5),
 (6.0,1.6,-6.5),(5.4,-.9,-7,-7.4),(5.2,-3.4,-7.4,-8.0),(3.4,-5.4,-8.3,-9.2),(5.55,1.7,-8.2),(4.95,.6,-9.2,-10.4),(5.2,-1.4,-10.,-11.8),(5.4,-3.4,-11,-12.8),(3.3,-5.5,-11.8,-13.6),
 (5.15,3.6,-9.0),(4.45,5.4,-9.85,-9.9),(3.3,7.2,-10.55,-10.7),(1.9,8.7,-11.1,-11.2),(3.2,5.8,-11.1,-12.6),(4.4,3.2,-10.5,-12.2),(1.6,6.8,-11.75,-13.1),(2.3,4.2,-12.,-15.),(4.0,2.1,-11.8,-14.6),(5.1,-.4,-12.2,-14.8),
 (1.1,3.75,-14.5,-17.6),(3.0,2.7,-15,-18),(4.8,.6,-15,-18),(5.7,-2,-15,-18),(5.1,-4.6,-15,-18),(2.9,-6.1,-15,-18),(2.4,2.1,-19,-22),(5.4,-.2,-19,-22),(6.5,-2.8,-19,-22),(5.7,-5.4,-19,-22),(3,-7.1,-19,-22),(4.6,2.3,-23,-26),(9.,-.4,-23,-26),(11.,-3.2,-23,-26),(8,-6.6,-23,-26),(4,-8.4,-23,-26)]
FACE=[(1.2,9.85,2.3),(2.4,9.5,2.25),(3.7,8.85,2.35),(4.8,7.85,2.1),(5.5,6.7,1.5),(5.75,6.0,.4),(.9,9.35,1.4),(1.5,8.75,1.25),(2.4,8.55,1.45),(3.3,8.4,1.5),(4.2,7.95,1.4),(5.0,7.1,1.05), # órbita por cima
 (1.55,8.05,.65),(5.25,6.6,.25), (1.75,7.95,-.95),(2.5,7.98,-1.3),(3.3,7.95,-1.4),(4.2,7.5,-1.25),(5.0,6.78,-.7),
 (1.95,8.2,-1.9),(2.9,8.2,-2.0),(3.9,7.85,-2.0),(5.0,7.05,-1.8),(5.9,5.8,-1.6),(2.6,8.45,-3.1),(3.7,8.3,-3.0),(4.8,7.55,-2.9),(5.8,6.2,-2.7),(6.5,4.4,-2.5),(6.8,2.8,-2.4),
 (3.1,8.6,-4.3),(4.3,7.7,-4.5),(5.4,6.2,-4.4),(6.2,3.9,-4.4),(3.5,8.15,-5.8),(4.6,6.9,-6.2),(5.5,5.0,-6.3),(5.95,3.2,-6.4),(3.6,7.8,-7.6),(4.55,6.2,-8.0),(5.35,3.9,-8.0),
 # dorso e paredes do nariz
 (.48,8.95,.6),(.9,8.3,.55),(1.4,8.0,.5),(.40,9.45,-.6),(.72,8.85,-.6),(1.1,8.2,-.6),(1.7,7.98,-.5),(.40,10.2,-1.8),(.70,9.65,-1.8),(1.0,8.85,-1.8),(1.45,8.35,-1.85),(2.0,8.25,-1.9),(.44,11.0,-2.95),(.78,10.4,-2.95),(1.08,9.5,-2.95),(1.45,8.85,-2.95),(2.1,8.55,-3.0),
 (.42,11.75,-3.6),(.48,11.95,-4.1),(.78,11.42,-3.7),(.88,11.35,-4.15),(.66,11.5,-4.5,-4.5),
 (1.0,10.5,-3.55),(1.22,9.75,-3.35),(1.6,9.0,-3.38),(1.98,8.78,-3.85),(2.12,8.75,-4.5),(2.0,8.95,-5.02,-5.05),(1.7,9.4,-5.2,-5.4), # sulco em volta da asa
 (1.28,10.85,-4.1),(1.46,10.5,-3.82),(1.74,10.0,-3.8),(1.94,9.45,-4.02),(1.68,10.45,-4.35),(1.97,9.95,-4.4),(2.0,9.45,-4.65),
 (1.0,11.1,-4.56,-4.62),(1.38,10.65,-4.8,-4.76),(1.64,10.15,-4.95,-4.92),(1.7,9.72,-5.05,-5.12),(.46,11.3,-4.74,-4.74),(.36,10.75,-4.98,-5.05),(.58,10.32,-5.12,-5.4),(1.12,9.98,-5.14,-5.34),
 # filtro, bigode, sulco
 (.34,10.56,-5.95,-6.05),(1.0,10.28,-6.0,-6.08),(1.8,9.62,-6.0,-6.05),(2.35,9.12,-5.5),(2.75,8.85,-6.2),(3.05,8.6,-7.1),
 (.95,9.52,-8.95),(1.9,8.95,-8.6),(2.75,8.42,-8.2),(.95,9.75,-10.2),(1.9,8.95,-10.0),(2.9,7.85,-9.5),(1.0,9.15,-11.1)]
# boca: (x,d,z,v)
BOCA=dict(borda_s=[(0,10.6,-6.52,-6.56),(.40,10.76,-6.36,-6.42),(1.0,10.42,-6.55,-6.58),(1.7,9.86,-6.87,-6.86),(2.25,9.24,-7.1,-7.07)],corpo_s=[(0,10.84,-6.86,-6.84),(.6,10.76,-6.82,-6.82),(1.3,10.28,-6.97,-6.96),(2.0,9.55,-7.13,-7.11)],
 frente_s=[(0,10.76,-7.12,-7.02),(.7,10.62,-7.06,-7.0),(1.5,9.98,-7.14,-7.08),(2.2,9.2,-7.22,-7.16)],toca_s=[(0,10.46,-7.30,-7.14),(.7,10.34,-7.25,-7.13),(1.5,9.78,-7.27,-7.15),(2.2,9.1,-7.26,-7.2),(2.5,8.86,-7.26,-7.235)],dentro_s=[(0,9.8,-7.12,-7.2),(.7,9.7,-7.12,-7.2),(1.5,9.25,-7.14,-7.21),(2.2,8.82,-7.2,-7.225),(2.5,8.74,-7.25,-7.245)],
 dentro_i=[(0,9.75,-7.36,-7.3),(.7,9.65,-7.36,-7.3),(1.5,9.2,-7.34,-7.29),(2.2,8.8,-7.3,-7.275),(2.5,8.74,-7.26,-7.255)],toca_i=[(0,10.42,-7.22,-7.36),(.7,10.3,-7.17,-7.37),(1.5,9.75,-7.20,-7.35),(2.2,9.08,-7.25,-7.31),(2.5,8.86,-7.26,-7.265)],
 frente_i=[(0,10.66,-7.42,-7.48),(.7,10.54,-7.38,-7.48),(1.5,9.94,-7.38,-7.44),(2.2,9.16,-7.34,-7.35)],corpo_i=[(0,10.68,-7.72,-7.7),(.7,10.58,-7.7,-7.7),(1.4,10.04,-7.6,-7.6),(2.0,9.42,-7.46,-7.45)],borda_i=[(0,10.32,-8.2,-8.15),(.8,10.16,-8.13,-8.1),(1.5,9.66,-7.9,-7.87),(2.1,9.18,-7.62,-7.6)],canto=[(2.62,8.86,-7.27,-7.25)])
OLHO=dict(c=A(3.15,6.66,0.),R=1.22,xi=1.74,xe=4.36,zi=-.16,ze=.08,di=7.34,de=7.08,cima=.56,baixo=.50,dobra=.40,fechado=0.)
def palpebra(o,t,lado,esp,fora=0.):
    """ponto da borda: t de 0 (canto do nariz) a 1; lado +1 em cima; esp: folga sobre o globo"""
    x=o['xi']+(o['xe']-o['xi'])*t; zb=o['zi']+(o['ze']-o['zi'])*t; s=math.sin(math.pi*t**(.80 if lado>0 else 1.18))**(.72 if lado>0 else .85); zi=zb-o['baixo']*math.sin(math.pi*t**1.18)**.85; zc=zb+o['cima']*math.sin(math.pi*t**.80)**.72; f=o['fechado']
    z=zi+(zc-zi)*(1-f) if lado>0 else zi+.10*f*(zc-zi); z+=fora*lado*s; R=o['R']+esp; q=R*R-(x-o['c'][0])**2-(z-o['c'][2])**2; ln=o['di']+(o['de']-o['di'])*t+.12*math.sin(math.pi*t)+esp*.3; g=o['c'][1]+math.sqrt(q) if q>0 else -9; k=.10; h=min(max(.5+.5*(g-ln)/k,0),1); return (x,ln*(1-h)+g*h+k*h*(1-h),z)
def olho_pts(o,o0):
    """lista de (uv neutro, posição): borda de dentro, quina, meia pálpebra, sulco"""
    out=[]
    for lado in(1,-1):
        for i,t in enumerate(np.linspace(0,1,13)):
            if lado<0 and i in(0,12): continue
            for esp,fo,uvf in((.015,-.02,-.055),(.115,.02,0.),(.13,.13,.13)):
                n=palpebra(o0,t,lado,.115,0.); s=math.sin(math.pi*min(max(t,.02),.98)); u=uv0(*n); cu=uv0(3.12,7.9,0.); dv=A(u[0]-cu[0],(u[1]-cu[1])*1.9); dv/=max(np.linalg.norm(dv),1e-6); w=(u[0]+dv[0]*uvf*(1 if i in(0,12) else .5),u[1]+dv[1]*uvf); p=palpebra(o,t,lado,esp,fo); out.append((w,p))
        for t in np.linspace(.06,.95,8): # sulco: a pele de cima cai por cima da pálpebra
            s=math.sin(math.pi*t)**.6; n=palpebra(o0,t,lado,.115); 
            if lado>0:
                ab=dict(o,fechado=o['fechado']*.25); p=palpebra(ab,t,1,.14); cr=o['dobra']; f=.26*o['fechado']; out.append(((uv0(*n)[0],n[2]+.40*s+.03),(p[0],p[1]-.05-.10*s,p[2]+cr*s+.03))); out.append(((uv0(*n)[0],n[2]+.56*s+.05),(p[0],p[1]+.12*s+o.get('pele',0.)*s*.6,p[2]+(cr+.06)*s+.05-o.get('pele',0.)*s*.5)))
            elif .1<t<.9: p=palpebra(o,t,-1,.14); out.append(((uv0(*n)[0],n[2]-.42*s),(p[0],p[1]+.02,p[2]-.42*s)))
    return out
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Cabeca:
    def __init__(s,traco):
        """traco: escala=(x,d,z), mexe=[((x,d,z),raio,(dx,dd,dz))], olho={}, vincos=[...]"""
        s.t=traco; s.o=dict(OLHO); s.o.update(traco.get('olho',{})); s.dU=[];X=[];s.j=[];lam=[]
        def poe(l,la):
            for p in l: s.dU.append((uv0(*p[:3])[0],p[3]) if len(p)>3 else uv0(*p)); X.append(p[:3]); lam.append(la)
        poe(MEIO,.02); poe(CRANIO,.10); poe(FACE,.035); n0=len(X)
        
        for k,l in BOCA.items():
            if len(l)>1: q=curva(np.r_[[A(-1,1,1,1)*l[1]],l],16); q=q[(q[:,0]>-1e-6)]; q=q[np.r_[True,np.diff(q[:,0])>.07]]; q[0,0]=0; q[np.abs(q[:,0])<.02,0]=0; l=[tuple(x) for x in q]
            poe(l,.0008)
        # dentro da narina
        for u,v,p in((.62,-4.93,(.86,10.75,-4.35)),(.92,-4.95,(1.12,10.35,-4.35)),(.66,-5.08,(.82,10.45,-4.4)),(.76,-5.0,(.92,10.45,-3.9))): s.dU.append((u,v)); X.append(p); lam.append(.002)
        s.nb=(n0,len(X)); s.X0=np.array(X,float); s.lam=lam
        s.lim=len(X); ol=olho_pts(s.o,dict(OLHO)); s.dU+= [a for a,b in ol]; s.lam=np.array(lam+[.001]*len(ol)); s.dU=np.array(s.dU,float)
        E=molde(s.dU); m=s.dU[:,0]>1e-6; s.esp=np.where(m)[0]; s.E=np.r_[E,E[m]*A(-1,1,1)]; L=np.r_[s.lam,s.lam[m]]; n=len(s.E); K=s.nuc(s.E,s.E)+np.diag(L*2.); Q=np.c_[np.ones(n),s.E]; s.M=np.linalg.inv(np.block([[K,Q],[Q.T,np.zeros((4,4))]])); s.n=n
        s.base=s.pontos({})
    @staticmethod
    def nuc(a,b): return -np.sqrt(((a[:,None]-b[None])**2).sum(-1)+CM**2) # multiquádrica: suave sem inventar bojo entre os pontos
    def brocha(s,P,l):
        P=P.copy()
        for c,r,dl in l:
            c=A(*c); w=np.exp(-(((P-c)/np.asarray(r))**2).sum(-1)); P+=w[:,None]*A(*dl)
            if abs(c[0])>.01: w=np.exp(-(((P-c*A(-1,1,1))/np.asarray(r))**2).sum(-1))*(P[:,0]<-.01); P+=w[:,None]*A(*dl)*A(-1,1,1)
        P[np.abs(s.X0[:,0])<1e-6,0]=0 if len(P)==len(s.X0) else P[np.abs(s.X0[:,0])<1e-6,0]; return P
    def encolhe(s,P):
        """rosto de criança: a metade de baixo é mais curta e estreita. Dente e fundo da boca passam por aqui também"""
        P=np.array(P,float)
        if s.t.get('crianca'):
            z=P[:,2].copy(); P[:,0]*=np.interp(z,[-18,-14,-9,-6,-3,0,4],[.82,.80,.88,.95,.975,.965,1.]); P[:,2]=np.where(z<0,z*np.interp(z,[-19,-12,-8,0],[.90,.77,.75,.79]),z)
        return P
    def pontos(s,ex):
        """posição dos pontos para uma expressão: abre (graus do queixo), pisca, dor, sorriso, medo"""
        P=s.brocha(s.X0,s.t.get('mexe',[])); U=s.dU[:s.lim]; o=dict(s.o); 
        l=list(ex.get('mexe',[])); P=s.encolhe(s.brocha(P,l)); a=math.radians(ex.get('abre',0.)+s.t.get('abre',0.))
        if a:
            fr=smooth(1.5,6.,s.X0[:,1]); w=smooth(-7.24,-7.32,U[:,1])*fr*smooth(-15.5,-12.6,U[:,1]); i0=[i for i in range(len(U)) if abs(U[i,1]+7.25)<.001]; w[i0]=.42; w*=1-.94*smooth(1.0,2.5,np.abs(s.X0[:,0]))*smooth(-9.4,-7.7,U[:,1]); lat=smooth(3.4,6.,s.X0[:,0]); w=np.maximum(w*(1-.25*lat),.45*lat*smooth(-5.,-8.,U[:,1])*smooth(-13,-10.5,U[:,1])*smooth(0,3,s.X0[:,1])); ei=A(0,.6,-2.2); q=P-ei; an=-a*w; P[:,1]=ei[1]+q[:,1]*np.cos(an)-q[:,2]*np.sin(an); P[:,2]=ei[2]+q[:,1]*np.sin(an)+q[:,2]*np.cos(an)
        o['fechado']=o['fechado']+(1-o['fechado'])*ex.get('pisca',0.); o['cima']=o['cima']+ex.get('arregala',0.); o['baixo']+=ex.get('baixo',0.); e=[b for _,b in olho_pts(o,dict(OLHO))]; X=np.r_[P,np.array(e)]; X=np.r_[X,X[s.esp]*A(-1,1,1)]; return X
    def pele(s,U,ex=None,lote=4000):
        X=s.base if ex is None else s.pontos(ex); C=s.M@np.r_[X,np.zeros((4,3))]; T=molde(U); P=np.concatenate([np.c_[s.nuc(T[i:i+lote],s.E),np.ones(len(T[i:i+lote])),T[i:i+lote]]@C for i in range(0,len(T),lote)]); P=s.fora_do_globo(P,np.asarray(U)); return P*A(*s.t.get('escala',(1,1,1)))
    def fora_do_globo(s,P,U):
        c=s.o['c'];R=s.o['R']; cu=A(3.05,0.); k=(np.abs(np.abs(U[:,0])-cu[0])<2.2)&(np.abs(U[:,1])<1.8)
        for l in(1,-1):
            m=np.where(k&(U[:,0]*l>0))[0]; q=P[m]-c*A(l,1,1); r=np.linalg.norm(q,axis=1); D=np.hypot((np.abs(U[m,0])-cu[0]),U[m,1]*2.2); al=R+.012+.095*np.clip((np.linalg.norm(s.borda_perto(U[m]),axis=1))/.05,0,1); f=(r<al)&(q[:,1]>.1); P[m[f]]=c*A(l,1,1)+q[f]*(al[f]/r[f])[:,None]
        return P
    def borda_perto(s,U):
        if not hasattr(s,'_bo'): o0=dict(OLHO); cu=A(uv0(3.05,7.9,0.)[0],0); an=np.array([uv0(*palpebra(o0,t,l,.115)) for l in(1,-1) for t in np.linspace(0,1,40)]); s._bo=an
        V=np.c_[np.abs(U[:,0]),U[:,1]]; d=V[:,None]-s._bo[None]; i=(d**2).sum(-1).argmin(1); q=d[np.arange(len(V)),i]; cu=A(3.05,0.); den=(np.linalg.norm((V-cu)*A(1,1.9),axis=1)<np.linalg.norm((s._bo[i]-cu)*A(1,1.9),axis=1)); q[den]=0; return q
    # ---- topologia: um lado, espelhado
    def topo(s):
        from mathutils.geometry import delaunay_2d_cdt; from mathutils import Vector; pt=[];fx=[]
        def novo(u,v,lim=0.):
            if lim:
                q=np.array(pt)
                if (np.hypot(q[:,0]-u,q[:,1]-v)<lim).any(): return
            pt.append((u,v))
        # anéis do olho
        o0=dict(OLHO); cu=A(*uv0(3.12,7.9,0.)); cu[1]-=.02; an=[]
        for lado in(1,-1):
            for t in(np.linspace(0,1,23) if lado>0 else np.linspace(1,0,23)[1:-1]): an.append(uv0(*palpebra(o0,.5-.5*math.cos(math.pi*t),lado,.115)))
        an=np.array(an); d=an-cu; dn=np.c_[d[:,0],d[:,1]*1.9]; dn/=np.linalg.norm(dn,axis=1,keepdims=True); s.furo_o=an+dn*-.045
        for k in(-.045,0.,.035,.08,.14,.21,.29,.37,.46,.57,.70,.86): pt+=[tuple(p) for p in an+dn*k]
        # boca: linhas em volta do corte
        uc=uv0(*BOCA['canto'][0][:3])[0]; s.uc=uc; tt=np.linspace(0,1,17)**.9
        def bl(k,l): return [(uc*x,-7.25+l*(.045*(1-x**4)**.5+0)+l*k*(1-.0*x)) for x in tt[:-1]]
        for i,k in enumerate((0.,.05,.11,.18,.26,.35,.45,.56,.69,.84,1.0)):
            for l in(1,-1): pt+=bl(k,l)
            if k==0: pt.append((uc,-7.25))
            else: pt+=[(uc+k*math.sin(a),-7.25+k*math.cos(a)) for a in np.linspace(0,math.pi,9 if k<.4 else 13)[0:]]
        s.furo_b=lambda u,v:u<uc and abs(v+7.25)<.045*(1-(u/uc)**4)**.5*.98+1e-4
        for r in(0.,.35,.65,.9,1.15,1.45,1.8): # narina
            for a in([0] if r==0 else np.linspace(0,2*math.pi,14,endpoint=False)): novo(.80+.27*r*math.cos(a),-5.0+.125*r*math.sin(a)+.03*r*math.cos(a),.05)
        def passo(u,v):
            f=.21; n=.13 if u<2.2 and -5.8<v<-2.9 else .17 if u<1.6 and -8.6<v<1 else f; k=max(0,u-5.6)*.07+max(0,-v-11)*.06+max(0,v-3.2)*.05; o=np.hypot(u-cu[0],(v-cu[1])*1.2); n=min(n,.15+max(0,o-2)*.1); return min(n+k,.72)
        vmax=VT+RM*math.pi/2; v=-26.; lin=0; uM=math.pi*RM; bloco=np.array(pt); L=[]
        # borda do meio (u=0 e u=pi) precisa de pontos exatos
        for u in(0.,uM):
            v=-26.
            while v<vmax-.4: L.append((u,v)) if not (len(bloco) and (np.hypot(bloco[:,0]-u,bloco[:,1]-v)<passo(u,v)*.55).any()) else 0; v+=passo(u,v)
        v=-26.
        while v<vmax-.35:
            esc=max(.06,math.cos(max(0,v-VT)/RM)); u=0.; lin+=1; mn=.72
            while u<uM:
                h=passo(u,v); mn=min(mn,h); u+=h/esc
                L.append((u+(.5*h/esc if lin%2 else 0),v))
            v+=mn*.87
        cel={}; ok=[]
        def perto(p,h):
            c=(int(p[0]//.8),int(p[1]//.8))
            for i in(-1,0,1):
                for j in(-1,0,1):
                    for q in cel.get((c[0]+i,c[1]+j),()):
                        if (q[0]-p[0])**2+(q[1]-p[1])**2<h*h: return True
            return False
        def ins(p): cel.setdefault((int(p[0]//.8),int(p[1]//.8)),[]).append(p); ok.append(p)
        for p in pt: ins(p)
        for p in L:
            if p[0]>uM+1e-6 or (p[0]>uM-.12 and p[0]!=uM) or (p[0]<.09 and p[0]!=0): continue
            esc=max(.06,math.cos(max(0,p[1]-VT)/RM))
            if not perto(p,min(passo(*p)*.70,.79)*(1 if esc>.5 else .6)): ins(p)
        for u in np.linspace(0,uM,9): ok.append((u,vmax))
        q=delaunay_2d_cdt([Vector(p) for p in ok],[],[],0,1e-5); P=np.array([v[:] for v in q[0]]); T=np.array(q[2]); c=P[T].mean(1)
        poli=s.furo_o; 
        def dentro(p):
            n=len(poli);r=False
            for i in range(n):
                a,b=poli[i],poli[i-1]
                if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: r=not r
            return r
        k=[i for i,p in enumerate(c) if not s.furo_b(*p) and not(abs(p[0]-cu[0])<1.7 and abs(p[1])<1 and dentro(p))]; T=T[k]; ar=(P[T[:,1]]-P[T[:,0]]); br=(P[T[:,2]]-P[T[:,0]]); sg=ar[:,0]*br[:,1]-ar[:,1]*br[:,0]; T=T[np.abs(sg)>1e-7]; sg=sg[np.abs(sg)>1e-7]; T[sg<0]=T[sg<0][:,::-1]
        # espelha; junta os pontos do meio e o polo
        n=len(P); id2=np.arange(n)+n; me=(P[:,0]<1e-5)|(P[:,0]>uM-1e-5); id2[me]=np.where(me)[0]; U=np.r_[P,P*A(-1,1)]; T2=id2[T][:,::-1]; UVt=np.r_[P[T],(P*A(-1,1))[T][:,::-1]]; T=np.r_[T,T2]; po=np.where(U[:,1]>vmax-1e-4)[0]; T[np.isin(T,po)]=po[0]; bom=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]); T=T[bom]; UVt=UVt[bom]; us=np.unique(T); m=np.full(len(U),-1); m[us]=np.arange(len(us)); s.U=U[us]; s.T=m[T][:,::-1]; s.UVt=UVt[:,::-1]; return s.U,s.T
def normais(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P)
    for i in range(3): np.add.at(N,T[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def dist_linha(U,l):
    """distância até a linha, lado (+ para cima/fora) e posição 0..1 ao longo"""
    U=np.asarray(U,float); l=np.asarray(l,float); D=np.full(len(U),9e9);S=np.zeros(len(U));K=np.zeros(len(U)); sg=np.linalg.norm(np.diff(l,axis=0),axis=1); ac=np.r_[0,np.cumsum(sg)]
    for i in range(len(l)-1):
        a,b=l[i],l[i+1]; t=np.clip(((U-a)@(b-a))/((b-a)@(b-a)),0,1); q=U-(a+t[:,None]*(b-a)); d=np.hypot(*q.T); m=d<D; D[m]=d[m]; S[m]=np.sign((b[0]-a[0])*q[:,1]-(b[1]-a[1])*q[:,0])[m]; K[m]=((ac[i]+t*sg[i])/ac[-1])[m]
    return D,S,K
def curva(l,n=24):
    """linha suave que passa pelos pontos"""
    l=np.asarray(l,float); q=np.r_[[2*l[0]-l[1]],l,[2*l[-1]-l[-2]]]; o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n//(len(l)-1)+1,endpoint=False): o.append(.5*((2*q[i])+(-q[i-1]+q[i+1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(-q[i-1]+3*q[i]-3*q[i+1]+q[i+2])*t**3))
    return np.array(o+[l[-1]])
def vincos(U,lista):
    """relevo em cm: cada vinco = (linha em uv, fundo, largura, bojo do lado de cima)"""
    V=np.c_[np.abs(U[:,0]),U[:,1]]; h=np.zeros(len(U))
    for l,f,w,b in lista:
        D,S,K=dist_linha(V,curva(l)); p=np.clip(np.sin(math.pi*np.clip(K,.02,.98)),0,1)**.6; h+=p*(-f*np.exp(-(D/w)**2)+b*np.exp(-((D*S-1.9*w)/(1.6*w))**2)*(S>0))
    return h

# ---- onde cada coisa cai na pele, em (u,v)
UM=math.pi*RM; VB=-26.; VC=VT+RM*math.pi/2
def st(U):
    """molde -> textura: o rosto fica com quase tudo"""
    U=np.asarray(U,float); a=np.abs(U[...,0]); g=np.where(a<9,a*.04,.36+(a-9)*(.14/(UM-9))); v=U[...,1]; h=np.where(v<-12.5,(v-VB)*(.10/13.5),np.where(v<7,.10+(v+12.5)*.04,.88+(v-7)*(.12/(VC-7)))); return np.stack([.5+np.sign(U[...,0])*g,h],-1)
def uv_de(s,t):
    a=np.abs(s-.5); u=np.where(a<.36,a/.04,9+(a-.36)*((UM-9)/.14)); v=np.where(t<.10,VB+t*135,np.where(t<.88,(t-.10)/.04-12.5,7+(t-.88)*((VC-7)/.12))); return np.sign(s-.5)*u,v
def labio(u,v):
    """>0 dentro do vermelho dos lábios (cm até a borda)"""
    x=np.abs(u); b=curva([(uv0(*p[:3])[0],p[3]) for p in BOCA['borda_s']]+[(uv0(*BOCA['canto'][0][:3])[0]+.03,-7.25)],40); c=curva([(uv0(*p[:3])[0],p[3]) for p in BOCA['borda_i']]+[(uv0(*BOCA['canto'][0][:3])[0]+.03,-7.25)],40); return np.where(x>b[-1,0],-1.,np.minimum(np.interp(x,b[:,0],b[:,1])-v,v-np.interp(x,c[:,0],c[:,1])))
def cabelo_uv(u,v,entrada=0.):
    """>0 dentro do couro cabeludo"""
    x=np.abs(u); l=np.interp(x,[0,1.5,3.,4.4,5.4,6.1,6.6,7.4,8.2,9.6,11,14,UM],[7.1-entrada*.6,7.2,7.3+entrada,6.6+entrada,4.6+entrada*.6,2.4,-1.6,-1.8,2.2,1.5,-3.0,-7.2,-8.0]); return v-l
def barba_uv(u,v,cheia=1.):
    x=np.abs(u); alto=np.interp(x,[0,2.6,3.1,4.2,5.4,6.2,6.7,7.2,8.],[-8.3,-7.3,-6.8,-6.3-.6*(1-cheia),-5.2-.6*(1-cheia),-3.2,-1.2,-1.4,-9.]); q=np.minimum(alto-v,v+np.interp(x,[0,4,7],[13.6,12.8,9.5])); q=np.where(x>7.3,-1.,q); q=np.where((x<2.7),np.minimum(q,np.where(x<.55,.5,np.maximum(-labio(u,v)-.22,-9))),q)
    big=np.minimum(np.minimum(-5.72-.12*x-v,-labio(u,v)-.06),2.75-x); big=np.where((v>-7.4)&(x>.03),big,-1.); return np.maximum(q,big)
def sobr_uv(u,v,larg=1.):
    x=np.abs(u); m=np.interp(x,[.85,1.6,2.6,3.6,4.6,5.2],[1.9,2.2,2.48,2.58,2.2,1.8]); w=np.interp(x,[.75,1.0,2.2,3.6,5.0,5.3],[.0,.34,.36,.27,.10,0])*larg; return w-np.abs(v-m)
def suave(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
