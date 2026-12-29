"""O que cada um veste, cortado em volta do corpo dele e largado para a gravidade dobrar."""
import math,numpy as np
from vestir import *
from boneco import dobras
from mathutils import Vector as Ve
V={}
def v(f): V[f.__name__]=f; return f
def partes_uv(g,com_pernas=False):
    J=g.J; p=[(lambda c:True,(0,J['peito'][1],0),(0,0,1),(0,-1,0),.16*g.R['corpo']['metros']/1.78)]
    for l,s in(('E',1),('D',-1)):
        a,b=J['braco.'+l],J['mao.'+l]; ei=norm(b-a); lim=a+(ei*.02); p.append((lambda c,lim=lim,ei=ei,s=s:(c-lim)@ei>0 and c[0]*s>abs(lim[0])*.98,tuple(a),tuple(ei),(0,-1,0),.07))
    return p
def casaco(g,mat,barra,folga=.020,saia=1.,grosso=.005,h=.0105,quadros=26,cresce=.055,dobra=.35,gola='alta',no='',botoes='metal_escuro',nb=4,punho=None,bolso=True,capuz=False,sobre=(),rijo=14.,aba=True,cor_gola=None):
    J=g.J;e=g.R['corpo']['metros']/1.78; b=g.arv(('quadril','coluna','peito','ombro','braco','antebraco','coxa','pescoco') if True else ()); d=dist(b); q=J['quadril']; jo=J['canela.E']; mE=J['mao.E'];cE=J['antebraco.E']; bE=J['braco.E']
    cin=J['coluna'][2]; per=[(cap(A(s*.055*e,q[1]+.004*e,q[2]+.06*e),A(s*(.085+.035*saia)*e,q[1]-.004*e,barra-.05),.118*e+folga,(.118+.050*saia)*e+folga)) for s in(1,-1)]
    def campo(P):
        x=d(P); z=P[...,2]; fo=folga*(1+.5*np.clip((cin+.02-z)/(.2*e),0,1)); br=np.clip((np.abs(P[...,0])-abs(bE[0]))/(.10*e),0,1); ante=np.clip((np.abs(P[...,0])-abs(cE[0]))/(.10*e),0,1); f=x-fo*(1-(.38*br+.12*ante)*(.45 if no else 1.))
        for p in per: f=une(f,p(P),.07*e)
        return f-.0 
    lo=h_=None; larg=abs(mE[0])+.06; lo=(-larg,min(J['peito'][1],mE[1])-.30*e,barra-.05); hi=(larg,J['peito'][1]+.28*e,J['pescoco'][2]+.10*e); pe=J['pescoco']
    dE=norm(mE-cE); cor=[]
    for s in(1,-1): m_=A(s,1,1); cor.append((tuple((mE+dE*.006*e)*m_),tuple(dE*m_),lambda c,s=s:c[0]*s>abs(cE[0])))
    cor+=[((0,0,barra),(0,0,-1),lambda c:abs(c[0])<abs(cE[0])*1.0 and c[2]<cin),(tuple(pe+A(0,-.02*e,.012*e+folga*1.45)),(0,-.24,1),lambda c:abs(c[0])<.12*e and c[2]>pe[2]-.03*e)]
    pa=molda(campo,lo,hi,h,cor); z=pa.P[:,2]; ali=alisa(pa.P,pa.F,6,.5); pa.P=ali
    r=np.hypot(pa.P[:,0],pa.P[:,1]-pe[1]); preso=np.clip(1-(r-.075*e)/(.05*e),0,1)*(z>pe[2]-.05*e)
    h_=g.h; cb=[(h_.V,[h_.F[i] for i,o in zip(g.fb,g.dono) if o.split('.')[0].rstrip('ABC1234') in('quadril','coluna','peito','ombro','braco','antebraco','coxa','canela','mao','pescoco')])]
    if sobre: cb=cb*(not no)+[(P,F) for P,F in sobre]
    fr=pa.P.copy(); pa=simula(pa,cb,quadros,cresce,rijo,dobra,preso=preso); 
    for P0,F0 in sobre: # o que está por cima fica por cima
        b0=arv(P0,F0)
        for _ in range(4):
            q=pa.P.copy(); mv=0
            for i,x in enumerate(q):
                r=b0.find_nearest(Ve(x),.05)
                if r[0] is None: continue
                n=np.array(r[1]); f=(x-np.array(r[0]))@n
                if f<.007: q[i]=x+n*(.007-f); mv+=1
            pa.P=alisa(q,pa.F,1,.25)
            if mv<4: break
    Pf,Ff=pa.P,pa.F; bv=arv(Pf,Ff); s=refina(pa,0,0); up=partes_uv(g); so=('quadril','coluna','peito','ombro','braco','antebraco','coxa'); g.veste(mat,s.P,s.F,up,so,no); bs=arv(s.P,s.F)
    cc=A(0,pe[1]-.004*e,pe[2]+.004*e)
    if gola:
        # gola: em pé e virada, assentada nos ombros
        cc=A(0,pe[1]-.004*e,pe[2]+.004*e); nu=48; R0=.066*e
        ab=.020*e if gola=='alta' else .008*e
        perf={'alta':[(.004,-.022),(.004,.012),(.008,.040),(.015,.046),(.025,.036),(.040,.008),(.052,-.022)],'pe':[(.002,-.022),(.001,.010),(.002,.036),(.006,.042),(.011,.036),(.012,.008),(.013,-.020)],'deitada':[(.002,-.018),(.004,.010),(.012,.020),(.028,.012),(.048,-.010),(.066,-.034)]}[gola]
        P=[]; 
        for dr,dz in perf:
            for i in range(nu):
                a=math.radians(-172+344*i/(nu-1)); a0=a; r_=R0+dr*e; x=math.sin(a0)*r_*.98; y=-(-math.cos(a0))*r_*1.06; ponta=abs(a0)/math.radians(172); p=A(x,cc[1]+y,cc[2]+dz*e-.020*e*ponta**3-.030*e*ponta**2*.8)
                k=bs.find_nearest(Ve(p),.2)
                if k[0] is not None:
                    n=np.array(k[1]); f=(p-np.array(k[0]))@n
                    if f<.005 and dz<.03: p=p+n*(.005-f)
                P.append(p)
        # abre na frente (a volta começa e termina em -Y)
        F=[[j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i] for j in range(len(perf)-1) for i in range(nu-1)]; P=np.array(P); P=alisa(P,F,2,.35); G=refina(Pano(P,F),1,grosso*1.1); g.veste(cor_gola or mat,G.P,G.F,[(lambda c:True,tuple(cc),(0,0,1),(0,1,0),.08)],('peito','pescoco','ombro'),no,tom=.42)
    # vista dos botões, presa por cima do pano
    zt=cc[2]-.045*e; xb=.012*e
    if aba:
        def f(u,w): z_=zt+(barra+.012-zt)*w; x=xb-.030*e+.060*e*u; p,n=frente(bs,x,z_,.0035); return p
        P,F=grade(5,60,f); P=alisa(P,F,3,.4); G=refina(Pano(P,F),1,grosso*.9); g.veste(mat,G.P,G.F,up[:1],so,no,tom=.55); bs2=arv(G.P,G.F)
        for i in range(nb):
            z_=zt-.030*e-(zt-cin+.10*e)*i/(nb-1)*1.05; p,n=frente(bs2,xb+.004*e,z_,.002); q=Ve(n).to_track_quat('Z','Y').to_matrix(); n_=14; Pb=[];Fb=[]; pf=[(.0002,.0012),(.0070,.0010),(.0086,.0030),(.0100,.0034),(.0112,.0022),(.0112,-.002)]
            for rr,zz in pf:
                for a in range(n_): t=2*math.pi*a/n_; Pb.append(p+np.array(q@Ve((rr*e*1.05*math.cos(t),rr*e*1.05*math.sin(t),zz*e))))
            for j in range(len(pf)-1): Fb+=[[j*n_+a,(j+1)*n_+a,(j+1)*n_+(a+1)%n_,j*n_+(a+1)%n_] for a in range(n_)]
            Pb=np.array(Pb); g.veste(botoes,Pb,Fb,[(lambda c:True,tuple(p),(0,-1,0),(0,0,1),.02)],so,no)
    if bolso:
        for s_ in(1,-1):
            def f(u,w,s_=s_): x=s_*(.070+.105*u)*e; z_=cin-.035*e-(.052+.004*math.sin(u*3))*e*w; p,n=frente(bs,x,z_,.004+.004*w*(1-w)*2+.002*w,(s_*.75*u,-1,0),J['peito'][1]); return p
            P,F=grade(9,5,f); P=alisa(P,F,1,.4); F=F if s_>0 else [x[::-1] for x in F]; F=[x[::-1] for x in F] if False else F; G=refina(Pano(P,F),1,grosso); g.veste(mat,G.P,G.F,up[:1],so,no,tom=.35)
    if punho:
        for l,s_ in(('E',1),('D',-1)):
            p0=J['mao.'+l]-norm(J['mao.'+l]-J['antebraco.'+l])*.014*e; ax=norm(J['mao.'+l]-J['antebraco.'+l]); X=norm(np.cross(ax,A(0,1,0)));Y=np.cross(ax,X); C=[q for q in Pf if np.linalg.norm(q-p0)<.075*e and abs((q-p0)@ax)<.02*e]; r_=np.mean([np.linalg.norm((q-p0)-ax*((q-p0)@ax)) for q in C]) if C else .045*e; ce=np.mean(C,0) if C else p0; n_=28; pf=[(-.004,.004),(.004,.006),(.0075,0),(.0075,-.045),(.0035,-.050)]; Pp=[ce+ax*b_*e+(X*math.cos(t)+Y*math.sin(t))*(r_+a_*e) for a_,b_ in pf for t in np.linspace(0,2*math.pi,n_,endpoint=False)]; Fp=[[j*n_+a,(j+1)*n_+a,(j+1)*n_+(a+1)%n_,j*n_+(a+1)%n_] for j in range(len(pf)-1) for a in range(n_)]; Pp=np.array(Pp); a_,b_,_=refina(Pano(Pp,Fp),1,0),0,0; g.veste(mat,a_.P,a_.F,[up[1 if s_>0 else 2][:0] or (lambda c:True,tuple(p0),tuple(ax),(0,-1,0),.06)],('antebraco',),no,tom=.38)
    return pa
def gola_la(g,mat,alto=.052,desce=.085,folga=.004,no=''):
    """gola rolê: sobe pelo pescoço, dobra e some dentro do casaco"""
    e=g.R['corpo']['metros']/1.78; pe=g.J['pescoco']; nu=72; ce=A(0,pe[1]-.006*e,0); z1=pe[2]+alto*e; perf=[(.024,-desce,0),(.016,-desce*.62,0),(.010,-.030*e,0),(.007,-.004*e,0),(.0075,.014*e,1),(.0135,.012*e,1),(.0150,.030*e,1),(.0135,.046*e,1),(.0085,.055*e,1),(.0035,.052*e,1),(.0015,.036*e,0)]; P=[]
    for dr,dz,_ in perf:
        for i in range(nu):
            a=2*math.pi*i/nu; ho=A(math.sin(a),-math.cos(a),0); z=pe[2]+dz*((.42+.58*max(0,math.cos(a))) if dz<-.025 else 1)-(.018*e*max(0,math.cos(a)) if dz>-.02 else 0); o=A(ce[0],ce[1],max(z,pe[2]-.028*e)); r=g.cab.ray_cast(Ve(o)+Ve(ho)*.3,-Ve(ho),.3); R_=.3-r[3] if r[0] is not None else .062*e; R_=min(R_,.080*e); cost=.0010*e*math.cos(a*36)*(1 if dr>.007 else .3); P.append(A(ce[0],ce[1],z)+ho*(R_+(folga+dr)*e+cost+.0016*e*math.sin(a*3+dz*60)+(.022*e*max(0,-dz-.03)/.055*max(0,math.cos(a)) if dz<-.03 else 0)))
    P=np.array(P); m=len(perf); F=[[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(m-1) for i in range(nu)]; r=refina(Pano(P,F),1,0); g.veste(mat,r.P,r.F,[(lambda c:True,(0,ce[1],0),(0,0,1),(0,-1,0),.075*e)],('peito','pescoco'),no)
def calca(g,mat,cano,folga=.012,no=''):
    J=g.J;e=g.R['corpo']['metros']/1.78; d=dist(g.arv(('quadril','coxa','canela','coluna'))); q=J['quadril']; hi=(.30*e,q[1]+.24*e,q[2]+.10*e); lo=(-.32*e,q[1]-.26*e,cano-.08)
    campo=lambda P:d(P)-folga*(1+.6*np.clip((J['canela.E'][2]+.05-P[...,2])/.2,0,1)); pa=molda(campo,lo,hi,.0135,[((0,0,q[2]+.05*e),(0,0,1),lambda c:c[2]>q[2]-.05),((0,0,cano-.04),(0,0,-1),lambda c:c[2]<cano+.05)]); pa.P=alisa(pa.P,pa.F,5,.5); z=pa.P[:,2]
    h=g.h; cb=[(h.V,[h.F[i] for i,o in zip(g.fb,g.dono) if o.split('.')[0] in('quadril','coluna','coxa','canela')])]; pa=simula(pa,cb,22,.045,14.,.5,preso=np.clip((z-q[2]-.01*e)/(.03*e),0,1)); 
    for l,s_ in(('E',1),('D',-1)):
        a,b=J['canela.'+l],J['pe.'+l]; m=(pa.P[:,0]*s_>0)&(pa.P[:,2]<cano+.07*e); q_=pa.P[m]; k=np.clip((a[2]-q_[:,2])/(a[2]-b[2]),0,1.2)[:,None]; c=a+(b-a)*k; c[:,1]+=.008*e; v_=q_-c; v_[:,2]=0; r=np.linalg.norm(v_,axis=1,keepdims=True); w=np.clip((cano+.07*e-q_[:,2])/(.06*e),0,1)[:,None]; alvo=np.minimum(r,.050*e); pa.P[m]=q_+v_/np.maximum(r,1e-6)*(alvo-r)*w
    s=refina(pa,0,0); p=[(lambda c,s_=s_:c[0]*s_>0,tuple(J['coxa.'+l]),(0,0,1),(0,-1,0),.085*e) for l,s_ in(('E',1),('D',-1))]; g.veste(mat,s.P,s.F,p,('quadril','coxa','canela'),no); return pa
def botas(g,mat,sola,cano,no=''):
    """bota de borracha: cano solto, peito do pé marcado, biqueira, sola com salto"""
    J=g.J;e=g.R['corpo']['metros']/1.78
    for l,s_ in(('E',1),('D',-1)):
        pe=g.h.V[[i for i in g.h.corpo if g.dom[i]==__import__('pessoas').NOMES.index('pe.'+l)] if False else [i for i in g.h.corpo if g.W_pe(l)[i]]]; t=J['pe.'+l]; j=J['canela.'+l]; y0,y1=pe[:,1].min(),pe[:,1].max(); x0,x1=pe[:,0].min(),pe[:,0].max(); xm=(x0+x1)/2; L=y1-y0; w=(x1-x0)/2; S=g.sola; zt=lambda k:S+k*e
        cal=A(t[0],y1-.036*e,0); bico=A(xm+s_*.003,y0+.030*e,0); meio=(cal+bico)/2; perna=lambda z:t+(j-t)*np.clip((z-t[2])/(j[2]-t[2]),0,1.2)
        topo=perna(cano); pts=[A(cal[0],cal[1]+.004*e,S+.036*e),A(meio[0],meio[1],S+.036*e),A(bico[0],bico[1]+.018*e,S+.030*e)]
        def campo(P):
            f=linha(pts,[.040*e,.0425*e,.0400*e],k=.03*e)(P); f=une(f,elip((bico[0],bico[1]+.020*e,S+.024*e),(.049*e,.052*e,.034*e))(P),.02*e) # biqueira
            f=une(f,linha([A(t[0],t[1]+.012*e,S+.05*e),A(t[0],t[1]+.006*e,t[2]+.03*e),A(topo[0],topo[1]+.012*e,cano+.03*e)],[.045*e,.054*e,.074*e],k=.02*e)(P),.045*e)
            z=P[...,2]; torn=np.exp(-((z-t[2]-.012*e)/(.035*e))**2); f=f+torn*(.0034*e*np.sin(z/e*330+P[...,1]/e*150+3*ruido(P,18/e,1)))*(P[...,1]<t[1]+.03*e) # vincos do tornozelo
            f=f+dobras(P,(7,7,14),.0022*e,9)*np.clip((z-t[2]-.05*e)/(.1*e),0,1); return np.maximum(f,S*.65-z)
        lo=(min(x0,topo[0]-.08*e)-.03,y0-.05*e,0.);hi=(max(x1,topo[0]+.08*e)+.03,y1+.09*e,cano+.06*e); pa=molda(campo,lo,hi,.0095*max(e,.75),[((0,0,cano),(0,0,1),lambda c:c[2]>cano-.05)]); pa.P=alisa(pa.P,pa.F,1,.4); r=refina(pa,0,0); W=lambda P:g.pesos_perto(P,None,so=('canela','pe')); g.veste(mat,r.P,r.F,[(lambda c:c[2]>t[2],tuple(t),(0,0,1),(0,-1,0),.06*e),(lambda c:c[2]<=t[2],tuple(meio),(0,1,0),(0,0,1),.05*e)],('canela','pe'),no)
        q=A(topo[0],topo[1]+.012*e,cano-.004*e); bo=[p for p in pa.P if abs(p[2]-cano)<.004]; ra=np.mean([np.hypot(*(p[:2]-np.mean(bo,0)[:2])) for p in bo]); ce=np.mean(bo,0); n=32;m_=8; Pr=[ce+A((ra+.0055*e*math.cos(b))*math.cos(a),(ra+.0055*e*math.cos(b))*math.sin(a),-.003+.0075*e*math.sin(b)) for a in np.linspace(0,2*math.pi,n,endpoint=False) for b in np.linspace(0,2*math.pi,m_,endpoint=False)]; Fr=[[i*m_+k,((i+1)%n)*m_+k,((i+1)%n)*m_+(k+1)%m_,i*m_+(k+1)%m_] for i in range(n) for k in range(m_)]; g.veste(mat,np.array(Pr),Fr,[(lambda c:True,tuple(ce),(0,0,1),(0,-1,0),.06*e)],('canela',),no,tom=.6)
        def cs(P): # contorno do pé, mais largo que a bota, com salto
            a=P.copy(); a[...,2]=0; f=linha([A(cal[0],cal[1],0),A(meio[0]+s_*.004,meio[1],0),A(bico[0],bico[1]+.016*e,0)],[.039*e,.036*e,.0475*e],k=.03*e)(a)-.0045*e; z=P[...,2]; arco=np.clip(1-np.abs(P[...,1]-(cal[1]-.075*e))/(.032*e),0,1)*.011*e; return np.maximum(np.maximum(f,z-S*1.05),arco-z)+.0006*np.sin(z*900)
        ps=molda(cs,(x0-.05,y0-.05*e,-.02),(x1+.05,y1+.05*e,S*1.05+.02),.0095*max(e,.75),[]); ps.P=alisa(ps.P,ps.F,1,.3); g.veste(sola,ps.P,ps.F,[(lambda c:True,tuple(meio),(0,0,1),(0,-1,0),.08)],('pe',),no,tom=.4)
def gorro(g,mat,alto=.036,folga=.004):
    """tricô justo no crânio, barra dobrada, um pouco de sobra em cima"""
    e=g.e; y0=g.oE[1]+.085*e; ce=A(0,y0,g.oE[2]+.02*e); n=norm(A(0,.34,1)); bar=A(0,g.oE[1],g.oE[2]+alto*e); W1=lambda P:g.rigida('cabeca',len(P)); nu=112
    # raio do crânio em cada direção (sem a orelha)
    def raio(a,el):
        d=Ve((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el))); r=g.cab.ray_cast(Ve(ce)+d*.4,-d,.5); R=.4-r[3] if r[0] is not None else .1*e; el0=math.sqrt((.079*math.sin(a))**2+(.098*math.cos(a))**2)*e; lim=el0*1.03 if el<.6 and abs(math.sin(a))>.72 else 9; return min(R,lim),np.array(d)
    def anel(k): # k: 0 = barra, 1 = topo
        q=[]
        for i in range(nu):
            a=2*math.pi*i/nu; lo_,hi_=-1.2,1.5 # elevação em que este azimute cruza o plano da barra
            for _ in range(18):
                m=(lo_+hi_)/2; R,d=raio(a,m); q_=ce+d*R; lo_,hi_=(m,hi_) if (q_-bar)@n<0 else (lo_,m)
            el=hi_+(math.pi/2-hi_)*k; R,d=raio(a,el); q.append((a,el,R,d))
        return q
    P=[];nv=20
    for j in range(nv):
        k=(j/(nv-1))**.9
        for a,el,R,d in anel(k*.985): z=k; sob=.010*math.sin(math.pi*min(1,max(0,(k-.25)/.75)))**1.5; cost=.0011*math.cos(a*56)*(1-k)**.6; P.append(ce+d*(R+(folga+.0035+sob+cost)*e)+A(0,.012*e*max(0,k-.4)**1.5,.004*e*max(0,k-.5)))
    P=np.array(P); F=[[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(nv-1) for i in range(nu)]; F.append([(nv-1)*nu+i for i in range(nu)]); P=alisa(P,F,2,.35); g.veste(mat,P,F,[(lambda c:True,(0,y0,0),(0,0,1),(0,-1,0),.095*e)],None,'',W=W1(P))
    pf=[(.0005,.004),(.0068,.000),(.0098,.005),(.0112,.014),(.0108,.026),(.0096,.037),(.0068,.0415),(.0025,.040)]; b0=anel(0); P=[]
    for f_,z in pf:
        for a,el,R,d in b0: ho=norm(A(d[0],d[1],0)); P.append(ce+d*R+ho*(folga+f_+.0014*math.cos(a*44)*(f_>.005)+.0008*math.sin(a*7+z*90))*e+n*z*e)
    F=[[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(len(pf)-1) for i in range(nu)]; P=np.array(P); g.veste(mat,P,F,[(lambda c:True,(0,y0,0),(0,0,1),(0,-1,0),.095*e)],None,'',W=W1(P),tom=.42)
def aneis(g,alto,incl,nu):
    e=g.e; y0=g.oE[1]+.085*e; ce=A(0,y0,g.oE[2]+.02*e); n=norm(A(0,incl,1)); bar=A(0,g.oE[1],g.oE[2]+alto*e)
    def raio(a,el):
        d=Ve((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el))); r=g.cab.ray_cast(Ve(ce)+d*.4,-d,.5); R=.4-r[3] if r[0] is not None else .1*e; lim=math.sqrt((.081*math.sin(a))**2+(.100*math.cos(a))**2)*e*1.03 if el<.6 and abs(math.sin(a))>.72 else 9; return min(R,lim),np.array(d)
    base=[]
    for i in range(nu):
        a=2*math.pi*i/nu; lo,hi=-1.2,1.5
        for _ in range(18):
            m=(lo+hi)/2; R,d=raio(a,m); lo,hi=(m,hi) if (ce+d*R-bar)@n<0 else (lo,m)
        base.append((a,hi))
    return ce,n,lambda k:[(a,)+raio(a,el+(math.pi/2-el)*k) for a,el in base]
def sudoeste(g,mat):
    """chapéu de oleado: copa em gomos, aba curta na testa e comprida na nuca, pespontada"""
    e=g.e; nu=96; ce,n,anel=aneis(g,.050,.10,nu); P=[]; nv=16; na=14
    for j in range(nv-1,-1,-1):
        k=(j/(nv-1))**.9*.985
        for a,R,d in anel(k): sob=.013*math.sin(math.pi*min(1,k*.62+.12))**1.3; gomo=.0022*math.exp(-(math.sin(a*3)/.10)**2)*(k<.96); mole=.0035*math.sin(a*2+1.3+k*3)*math.sin(math.pi*k); P.append(ce+d*(R+(.006+sob+gomo+mole)*e)+A(0,.010*e*k*k,0))
    b0=[(a,ce+d*(R+.0095*e),norm(A(d[0],d[1],0))) for a,R,d in anel(0)]
    for j in range(1,na+1):
        t=j/na
        for a,p,ho in b0: tr=(.5-.5*math.cos(a))**1.6; L=.046+.072*tr+.012*abs(math.sin(a)); q=.020+.075*tr+.020*abs(math.sin(a)); P.append(p+ho*L*t*e-A(0,0,1)*(q*t**1.25-.007*math.sin(a*3+.8)*t*t-.004*math.sin(a*5)*t*t)*e+A(0,0,.0009*e*math.cos(t*na*math.pi)))
    P=np.array(P); m=nv+na; F=[[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(m-1) for i in range(nu)]; F.append([i for i in range(nu)][::-1]); r=refina(Pano(P,[f[::-1] for f in F]),0,.0032*e); g.veste(mat,r.P,r.F,[(lambda c:True,(0,ce[1],0),(0,0,1),(0,-1,0),.10*e)],None,'',W=g.rigida('cabeca',len(r.P)),tom=.35)
def sueter(g,mat):
    J=g.J;e=g.R['corpo']['metros']/1.78; q=J['quadril']; return casaco(g,mat,q[2]-.045*e,folga=.013,saia=-.5,grosso=.0045,h=.0088,quadros=24,cresce=.05,dobra=1.2,gola=None,nb=0,bolso=False,aba=False)
def prepara(g):
    import pessoas as p; g.nomes=p.NOMES; g.W_pe=lambda l:g.Wb[:,p.NOMES.index('pe.'+l)]>.5
@v
def june(g):
    prepara(g); g.corpo_visivel('pele_june'); g.sobrancelha('cabelo_june',150,.0070,grossa=.62); g.cabelo_june('cabelo_june'); c=calca(g,'brim',.20,.009); botas(g,'borracha_vermelha','borracha_sola',.235); s=sueter(g,'la_clara'); gola_la(g,'la_clara',.030,.060,.003); casaco(g,'capa_gente',.45,folga=.036,saia=1.15,h=.0115,quadros=26,cresce=.045,dobra=.9,gola='deitada',no='_capa',nb=4,sobre=[(s.P,s.F),(c.P,c.F)])
@v
def harlan(g):
    prepara(g); g.corpo_visivel('pele_harlan'); g.sobrancelha('barba_cinza',120,.013,grossa=1.15); g.barba('barba_cinza',.036,2300); g.cabelo_curto('barba_cinza',.030); c=calca(g,'oleado',.36); botas(g,'borracha_preta','borracha_sola',.40); casaco(g,'oleado',.56,folga=.027,dobra=.9,cresce=.045,punho=True,sobre=[(c.P,c.F)]); sudoeste(g,'oleado'); gola_la(g,'la_escura')
@v
def pell(g):
    prepara(g); g.corpo_visivel('pele_pell'); g.sobrancelha('barba_cinza',110,.012,grossa=1.); g.barba('barba_cinza',.022,2100,8,.9); g.cabelo_curto('barba_cinza',.034,ate=.036); c=calca(g,'brim',.32); botas(g,'borracha_preta','borracha_sola',.36); casaco(g,'casaco_pesado',.62,folga=.027,botoes='latao',sobre=[(c.P,c.F)]); gorro(g,'la_escura'); gola_la(g,'la_clara')
@v
def ellis(g):
    prepara(g); g.corpo_visivel('pele_ellis'); g.sobrancelha('cabelo_ellis',130,.0100,grossa=1.); g.cabelo_curto('cabelo_ellis',.024,ate=.036); c=calca(g,'brim',.32); botas(g,'borracha_preta','borracha_sola',.36); casaco(g,'casaco_pesado',.66,folga=.025,sobre=[(c.P,c.F)]); gorro(g,'la_escura'); gola_la(g,'la_clara')
