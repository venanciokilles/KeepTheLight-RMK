"""A criatura. Corpo de gente esticado pelo fundo do mar: a mesma cabeça por pontos anatômicos, com a cara errada; costelas, coluna, braços compridos demais, membrana entre os dedos, guelras e a luz na testa.
Uso: blender -b --python arte/blender/bicho.py -- criatura [pasta de retratos]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pessoas as pe; from pessoas import *; from boneco import dobras,fbm,ruido
EXTRA=['haste1','haste2','isca']
pe.NOMES+=EXTRA; pe.PAI.update(haste1='cabeca',haste2='haste1',isca='haste2')
def fundo(X):
    """crânio baixo e jogado para trás; a cara fica onde está"""
    X=np.array(X,float); z=X[...,2]; t=np.maximum(z-1.8,0); q=t*t/(t+2.2); X[...,2]=z-.24*q; X[...,1]-=.26*q; b=np.maximum(2.-X[...,1],0); X[...,1]-=.34*b*b/(b+4)*K.suave(z,-9,-1); X[...,0]*=1-.012*b*K.suave(z,-2,3); return X
_pele=K.Cabeca.pele; K.Cabeca.pele=lambda s,*a,**k:fundo(_pele(s,*a,**k))
class Bicho(Gente):
    def pts_corpo(s,b):
        n=s.mundo(s.H.pele(np.array([[0,-22.],[K.UM,-22.]]))); J=dict(quadril=A(0,.03,1.00),coluna=A(0,.045,1.17),peito=A(0,.05,1.36)); J['pescoco']=n.mean(0); J['pescoco'][2]+=.03; J['cabeca']=A(0,s.yo+.02,s.zo-.04); zs=J['pescoco'][2]-.10
        for l,g in(('E',1),('D',-1)):
            q=lambda x,y,z:A(g*x,y,z); om=q(.205,.045,zs); co=om+q(.315,.050,-.375); pu=co+q(.320,-.060,-.385); J.update({'ombro.'+l:q(.035,.03,zs+.02),'braco.'+l:om,'antebraco.'+l:co,'mao.'+l:pu,'coxa.'+l:q(.098,.03,.965),'canela.'+l:q(.135,-.03,.535),'pe.'+l:q(.140,.055,.115)})
            ex=norm(pu-co+A(0,-.02,-.03)); po=norm(A(g*-.10,-1.,.10)-ex*(A(g*-.10,-1.,.10)@ex)); c_=np.cross(ex,po); c_=c_ if c_[2]>0 else -c_; ms=.0152; J['_m'+l]=(pu,np.stack([ex,po,c_],0),ms); o=ossos_mao(); W=lambda c:pu+(c@J['_m'+l][1])*ms
            for i in(1,2,3,4):
                for k in range(3): J['dedo%d%s.%s'%(i,'ABC'[k],l)]=W(o[i][k])
                J['_p%d%s'%(i,l)]=W(o[i][3])
            J['polegar.'+l]=W(o[0][1]); J['polegarB.'+l]=W(o[0][2]); J['_p0'+l]=W(o[0][3])
        f=s.q(0,4.2); J['haste1']=f+A(0,.006,-.004); J['haste2']=f+A(0,-.075,.125); J['isca']=f+A(0,-.215,.105); return J
    def corpo_sdf(s,b):
        J=s.J; pz=J['peito'][2]; q=J['quadril']; c=J['coluna']; n=J['pescoco']; zs=J['braco.E'][2]; T=lambda v:tuple(v); L=lambda a,b_,u,d=(0,0,0):tuple(a+(b_-a)*u+A(*d))
        f=[(elip((0,.035,q[2]-.005),(.128,.082,.105)),.05),(elip((0,.030,c[2]+.03),(.098,.070,.17)),.07),(elip((0,.025,pz+.06),(.150,.118,.205)),.06),(elip((0,.075,zs-.05),(.135,.075,.12)),.06),(linha([T(n+A(0,.0,.0)),T(n+A(0,.012,-.05)),(0,.040,zs-.02)],[.044,.056,.085]),.05),(elip((0,.022,zs-.040),(.155,.074,.062)),.06)]
        for l,g in(('E',1),('D',-1)):
            o,co,pu=J['braco.'+l],J['antebraco.'+l],J['mao.'+l]; k,j,t=J['coxa.'+l],J['canela.'+l],J['pe.'+l]
            f+=[(cap((g*.02,-.048,zs+.004),T(o+A(-g*.03,-.012,.010)),.0095,.012),.028),(linha([T(o),L(o,co,.35),L(o,co,.8),T(co)],[.040,.036,.027,.029]),.05),(elip(T(o+A(-g*.004,.004,-.012)),(.041,.043,.055)),.05),(linha([T(co),L(co,pu,.25,(0,.004,0)),L(co,pu,.75),T(pu)],[.030,.040,.027,.028]),.02),(elip(T(co+A(g*.004,.020,.004)),(.019,.020,.024)),.014),(elip(T(pu+A(g*.010,.006,.012)),(.011,.012,.014)),.012),
                (linha([T(k),L(k,j,.35),L(k,j,.85),T(j)],[.070,.060,.040,.042]),.05),(elip(T(j+A(0,-.018,.004)),(.032,.026,.036)),.02),(linha([T(j),L(j,t,.28,(0,.022,0)),L(j,t,.75),T(t)],[.040,.045,.025,.026]),.03),(elip(T(t+A(g*.022,0,.004)),(.012,.014,.016)),.012),(linha([T(t+A(0,.045,-.075)),T(t+A(0,-.02,-.055)),T(t+A(g*.012,-.150,-.088))],[.027,.028,.022]),.03)]
            for i in range(4): u=(i-1.5); f.append((linha([T(t+A(g*(.012+u*.012),-.13,-.085)),T(t+A(g*(.014+u*.032),-.235,-.083)),T(t+A(g*(.014+u*.043),-.315,-.103))],[.0165,.0135,.0070],k=.004),.012))
            f.append((elip((g*.092,.112,zs-.10),(.052,.016,.085),('Y',g*14)),.022)) # escápula
            f.append((elip((g*.086,-.005,q[2]+.040),(.022,.040,.026),('Y',g*30)),.06)) # osso da bacia
        for i in range(13): z=q[2]-.02+i*.052; y=float(np.interp(z,[.95,1.15,1.35,1.55,1.75],[.108,.112,.148,.150,.105])); f.append((elip((0,y,z),(.0115,.017,.0165)),.014))
        def campo(P):
            d=None
            for x,k in f: y=x(P); d=y if d is None else une(d,y,k)
            z=P[...,2]; x=np.abs(P[...,0]); an=np.arctan2(x,-(P[...,1]-.03)); fz=np.clip(1-np.abs(z-(pz+.055))/.19,0,1)**.5*np.clip((.185-x)*18,0,1); d=d-.0072*np.sin((z+.055*an+.02*np.cos(an))*2*math.pi/.041)*fz*np.clip(np.abs(an)*2.2-.35,0,1)*np.clip((2.75-an)*2,0,1) # costelas
            d=d+.010*np.exp(-(x/.013)**2)*np.clip((-P[...,1])*30,0,1)*np.clip(1-np.abs(z-(pz+.05))/.17,0,1) # esterno fundo
            d=d+.020*np.exp(-((z-(pz-.155))/.06)**2)*np.clip(-P[...,1]*18,0,1)*np.clip((.11-x)*14,0,1) # barriga encolhida
            jo=sum(np.exp(-(np.linalg.norm(P-J[k+'.'+l],axis=-1)/.07)**2) for l in 'ED' for k in('antebraco','canela','braco')); return d+dobras(P,(11,11,24),.0030,8)*np.clip(jo,0,1)+dobras(P,(4,4,15),.0040,5)*np.clip(1.2-np.abs(z-c[2])*8,0,1)+.0018*fbm(P,24,3)+.0012*fbm(P,60,7)
        s.campo=campo; a=J['mao.E'][0]+.05; P,F,_=malha(campo,(-a,-.36,-.01),(a,.24,n[2]+.055),.0105); s.V=np.asarray(P,float); s.F=[list(map(int,x)) for x in F]; S=[x for x in s.segs() if x[0]!='cabeca' and not x[0].startswith('pe.')]+[('pe.'+l,J['pe.'+l],J['pe.'+l]+A(0,-.30,-.09)) for l in 'ED']; s.Wb=alisa(s.pesa(s.V,S,.034),s.F,8,.5); s.fb=list(range(len(s.F))); s.dom=s.Wb.argmax(1); s.dono=[pe.NOMES[s.dom[x[0]]] for x in s.F]; s.corpo=arv(s.V,s.F)
    def dentes(s):
        r=np.random.default_rng(4); es=A(*s.R['escala']); Ps=[];Fs=[];ma=[];n=0; ex=s.H
        # pontas finas de vidro, plantadas na gengiva dos dois lados
        for ar in(1,-1):
            for i in range(25):
                t=(i+r.uniform(-.25,.25)-12)/12.6; u=t*3.55; base=s.H.pele(np.array([[u,-7.17 if ar>0 else -7.33]]))[0]/es; ho=A(math.sin(u/K.RM*1.6),math.cos(u/K.RM*1.6),0); L=r.uniform(1.0,2.3)*(1.15-.45*abs(t))*(1.25 if i%3==0 else .72)*(1. if ar>0 else 1.38); fo=1. if ar>0 else 3.4; p0=base-ho*r.uniform(.15,.45)+A(0,0,ar*.12); tw=r.uniform(-.25,.25); ax=[p0,p0+(ho*.10*fo+A(tw*.3,0,-ar*.55))*L,p0+(ho*(-.12 if ar>0 else .10)+A(tw*.5,0,-ar*1.05))*L]; ra=(.13,.075,.008); m=7
                X=[]
                for k,(c,q) in enumerate(zip(ax,ra)):
                    for j in range(m): a=2*math.pi*j/m; X.append(c+ho*math.cos(a)*q+A(ho[1],-ho[0],0)*math.sin(a)*q)
                X=np.array(X); F=[[k*m+j,k*m+(j+1)%m,(k+1)*m+(j+1)%m,(k+1)*m+j] for k in range(2) for j in range(m)]; X=s.mundo(X*es); F=F if self_ok(X,F) else [f[::-1] for f in F]; Ps.append(X); Fs+=[[a+n for a in f] for f in F]; ma+=[ar<0]*len(X); n+=len(X)
        P=np.concatenate(Ps); ma=np.array(ma); d=np.zeros_like(P); a=math.radians(11); ei=s.mundo((A(0,.6,-2.2)*es)[None])[0]; q=P-ei; ca,sa=math.cos(a),math.sin(a); Y=P.copy(); Y[:,1]=ei[1]+q[:,1]*ca-q[:,2]*sa*-1*-1; Y[:,2]=ei[2]+q[:,1]*sa+q[:,2]*ca; d[ma]=(Y-P)[ma]
        s.poe('dente',P,Fs,np.array([P[i][[0,2]] for f in Fs for i in f]),s.rigida('cabeca',len(P)),np.tile([.6,0,0,1.],(len(P),1)),formas={'fala':d})
        th=np.linspace(0,2*math.pi,20,endpoint=False); L=[(7.6,3.9,.7),(6.6,3.9,1.7),(4.8,3.3,1.9),(2.2,1.8,1.2)]; X=np.array([(w*math.cos(t),d_-1.6*(abs(math.cos(t))**2)*(i<2),-8.1+h*math.sin(t)) for i,(d_,w,h) in enumerate(L) for t in th]); F=[[j*20+i,j*20+(i+1)%20,(j+1)*20+(i+1)%20,(j+1)*20+i] for j in range(3) for i in range(20)]; X=s.mundo(X*es); s.poe('mucosa',X,F+[f[::-1] for f in F],np.zeros((len(F)*8,2)),s.rigida('cabeca',len(X)),np.tile([0.,1,0,.25],(len(X),1)))
    def cilios(s): pass
    def orelhas(s,pele): pass
    def monta(s):
        s.corpo_visivel('pele_criatura'); J=s.J; s.assenta()
        # corpo: a pele do pescoço encontra a da cabeça
        z=s.V[:,2]; k=[i for i,f in enumerate(s.F) if s.V[f,2].mean()<J['pescoco'][2]+.018]; P,F,u=limpa(s.V,[s.F[i] for i in k]); up=[(lambda c:True,(0,.04,0),(0,0,1),(0,1,0),.16)]+[(lambda c,l=l,g=g:(c-J['braco.'+l])@norm(J['mao.'+l]-J['braco.'+l])>.02 and c[0]*g>.2,tuple(J['braco.'+l]),tuple(norm(J['mao.'+l]-J['braco.'+l])),(0,1,0),.045) for l,g in(('E',1),('D',-1))]+[(lambda c,l=l,g=g:c[2]<J['coxa.E'][2]-.06 and c[0]*g>0,tuple(J['coxa.'+l]),(0,0,1),(0,1,0),.065) for l,g in(('E',1),('D',-1))]
        x=np.abs(P[:,0]); cor=np.zeros((len(P),4)); cor[:,0]=np.clip(.5+.30*fbm(P,5,1)+.16*fbm(P,22,5)-.30*np.clip((x-.50)*3,0,1)-.25*np.clip((.45-P[:,2])*3,0,1),.02,1); cor[:,2]=.4; cor[:,3]=1; s.poe('pele_bicho',P,F,uv_tubo(P,F,up),s.Wb[u],cor)
        s.nadadeiras(); s.haste()
    def mao_nua(s,l):
        Gente.mao_nua(s,l,'pele_bicho'); p=s.pecas[-1]; s.punho(p,l); X=p['P']; p['cor'][:,0]=np.clip(.16+.22*fbm(X,9,1)+.5*p['cor'][:,1],0,1); p['cor'][:,1]=0; J=s.J; pu,E,m=J['_m'+l]; o=ossos_mao(); PP=[];FF=[];WW=[]
        # membrana entre os dedos
        for a,b_ in((1,2),(2,3),(3,4)):
            nu,nv=6,9; n0=len(PP)
            for v_ in range(nv):
                t=v_/(nv-1); f=lambda q:(q[0]+(q[1]-q[0])*min(t*1.75,1) if t<.571 else q[1]+(q[2]-q[1])*(t-.571)/.429*.75)
                pa,pb=f(o[a]),f(o[b_])
                for u_ in range(nu): w=u_/(nu-1); c=pa+(pb-pa)*w; puxa=.32*math.sin(math.pi*w)*t*3.2; c=c-A(puxa,0,.25*math.sin(math.pi*w)); PP.append(pu+(c@E)*m); W=np.zeros(len(pe.NOMES)); d1,d2='dedo%d%s.%s'%(a,'A' if t<.55 else 'B',l),'dedo%d%s.%s'%(b_,'A' if t<.55 else 'B',l); h=np.clip(1-t*4,0,1); W[pe.NOMES.index('mao.'+l)]+=h; W[pe.NOMES.index(d1)]+=(1-h)*(1-w); W[pe.NOMES.index(d2)]+=(1-h)*w; WW.append(W)
            FF+=[[n0+j*nu+i,n0+j*nu+i+1,n0+(j+1)*nu+i+1,n0+(j+1)*nu+i] for j in range(nv-1) for i in range(nu-1)]
        P=np.array(PP); F=FF+[f[::-1] for f in FF]; s.poe('membrana',P,F,np.array([P[i][[0,1]]*3 for f in F for i in f]),np.array(WW),np.tile([.4,0,0,1.],(len(P),1)))
    def punho(s,p,l):
        pu,E,m=s.J['_m'+l]; X=p['P'].copy(); c=((X-pu)@E.T)[:,0]/m; w=1-K.suave(c,c.min()+.15,c.min()+3.2)
        for i in np.where(w>0)[0]:
            q=s.corpo.find_nearest(V(X[i])); n=np.array(q[1]); X[i]=X[i]*(1-w[i])+(np.array(q[0])+n*.0010)*w[i]
        p['P']=X
    def assenta(s):
        """a base do pescoço pousa no corpo, sem degrau"""
        p=s.pecas[0]; X=p['P'].copy(); w=1-K.suave(s.U[:,1],-24.,-17.5)
        for i in np.where(w>0)[0]:
            q=s.corpo.find_nearest(V(X[i])); 
            if q[0] is None: continue
            n=np.array(q[1]); of=.0014-.0034*K.suave(-s.U[i,1],24.6,25.9); a=np.array(q[0])+n*of; X[i]=X[i]*(1-w[i])+a*w[i]
            q=s.corpo.find_nearest(V(X[i])); n=np.array(q[1]); f=(X[i]-np.array(q[0]))@n
            if f<of and w[i]>.05: X[i]+=n*(of-f)
        p['P']=X; s.cab=arv(X,[t for t,c in zip(s.T.tolist(),s.C) if c[1]>-19])
    def nadadeiras(s):
        """crista rasgada na coluna, guelras, franja nos antebraços"""
        J=s.J; r=np.random.default_rng(12); PP=[];FF=[];C=[]
        def leque(base,dirs,comp,sub=3):
            n0=len(PP); k=len(base)
            for i,(b_,d,L) in enumerate(zip(base,dirs,comp)):
                for j in range(sub+1): t=j/sub; PP.append(b_+d*L*t+A(0,0,-.10*L*t*t)); C.append([.55-.3*t+.25*(i%2),0,0,1])
            FF.extend([[n0+i*(sub+1)+j,n0+(i+1)*(sub+1)+j,n0+(i+1)*(sub+1)+j+1,n0+i*(sub+1)+j+1] for i in range(k-1) for j in range(sub) if not(j==sub-1 and r.random()<.35)])
        zs=np.linspace(1.12,1.74,34); ys=[]
        for z in zs: q=s.corpo.ray_cast(V((0,.6,z)),V((0,-1,0)),1.); ys.append(q[0][1] if q[0] is not None else .12)
        leque([A(.0,y-.006,z) for y,z in zip(ys,zs)],[norm(A(r.normal(0,.10),1,-.75)) for _ in zs],[(.022+.040*math.sin(math.pi*(i/33))**.8)*(1 if i%2==0 else .72)*r.uniform(.8,1.1) for i in range(34)])
        for l,g in(('E',1),('D',-1)):
            a,b_=J['antebraco.'+l],J['mao.'+l]; ei=norm(b_-a); la=norm(np.cross(ei,A(0,1,0)))*-1; la=la if la[0]*g>0 else -la; n=20; bs=[]
            for i in range(n): c=a+(b_-a)*(.06+.80*i/(n-1)); d=norm(la*.55+A(0,1,0)); q=s.corpo.ray_cast(V(c+d*.2),V(-d),.3); bs.append(np.array(q[0])-d*.003 if q[0] is not None else c)
            leque(bs,[norm(la*.7+A(0,.8,0)+ei*.45)]*n,[(.010+.034*math.sin(math.pi*(i/(n-1))**.8))*(1 if i%2==0 else .75)*r.uniform(.8,1.1) for i in range(n)],2)
            for k in range(4): # guelras: abas no pescoço
                m=9; an=np.linspace(.75,2.0,m); z0=J['pescoco'][2]+.085-.019*k; bs=[];ds=[]
                for i,t in enumerate(an):
                    d=A(g*math.sin(t),-math.cos(t),0); o=A(0,J['pescoco'][1],z0-.010*i/m-.02*math.cos(t)); q=s.cab.ray_cast(V(o+d*.25),V(-d),.3); q2=s.corpo.ray_cast(V(o+d*.25),V(-d),.3); q=max([x for x in(q,q2) if x[0] is not None],key=lambda x:-x[3],default=(o,)); bs.append(np.array(q[0])-d*.002); ds.append(norm(d*.65+A(0,.75,-.25)))
                leque(bs,ds,[.022*math.sin(math.pi*(i+.6)/(m+.2)) for i in range(m)],2)
        P=np.array(PP); F=FF+[f[::-1] for f in FF]; W=np.zeros((len(P),len(pe.NOMES))); d=np.array([s.corpo.find_nearest(V(p))[0] for p in P]); W=s.pesos_perto(P,None); s.poe('membrana',P,F,np.array([P[i][[0,2]]*2 if abs(P[i][0])>.03 else P[i][[1,2]]*2 for f in F for i in f]),W,np.array(C,float))
    def haste(s):
        J=s.J; a,b_,c=J['haste1'],J['haste2'],J['isca']; pts=np.array([a-A(0,-.02,.03),a,a*.55+b_*.45+A(0,.018,.012),b_,b_*.5+c*.5+A(0,0,.028),c,c+A(0,-.012,-.030)]); q=K.curva(pts,42); n=len(q); ra=np.interp(np.linspace(0,1,n),[0,.15,.3,.9,1],[.019,.0125,.0075,.0046,.0060]); m=10; X=[]
        for i,(p,r_) in enumerate(zip(q,ra)):
            t=norm(q[min(i+1,n-1)]-q[max(i-1,0)]); u=A(1,0,0); v=np.cross(t,u)
            for j in range(m): h=2*math.pi*j/m; X.append(p+(u*math.cos(h)+v*math.sin(h))*r_*(1+.10*math.sin(i*1.9+j)))
        X=np.array(X); F=[[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j] for i in range(n-1) for j in range(m)]; F=F if self_ok(X[m:],[[k-m for k in f] for f in F[m:]]) else [f[::-1] for f in F]; W=s.pesa(X,[('cabeca',a-A(0,-.03,.05),a-A(0,0,.004)),('haste1',a,b_),('haste2',b_,c),('isca',c,c+A(0,-.01,-.05))],.012); s.poe('pele_bicho',X,F,np.array([(X[i][1]*2,X[i][2]*2) for f in F for i in f]),W,np.tile([.35,0,0,1.],(len(X),1)))
        # a luz: bolsa macia com filamentos
        o=c+A(0,-.016,-.048); th,ph=16,10; X=[]
        for i in range(ph+1):
            f=math.pi*i/ph; w=.0165*math.sin(f)**.85*(1+.12*math.cos(f*1)); 
            for j in range(th): h=2*math.pi*j/th; X.append(o+A(w*math.cos(h),w*math.sin(h),.023*math.cos(f)))
        F=[[i*th+j,(i+1)*th+j,(i+1)*th+(j+1)%th,i*th+(j+1)%th] for i in range(ph) for j in range(th)]; n0=len(X); r=np.random.default_rng(2)
        for k in range(5):
            h=2*math.pi*k/5; p0=o+A(.007*math.cos(h),.007*math.sin(h),-.018); L=r.uniform(.035,.075)
            for i in range(6): t=i/5; ra=.0016*(1-t)+.0002; p=p0+A(.012*math.cos(h)*t+.004*math.sin(t*6+k),.012*math.sin(h)*t,-L*t); X+=[p+A(ra*math.cos(g),ra*math.sin(g),0) for g in(0,2.1,4.2)]
            F+=[[n0+i*3+j,n0+i*3+(j+1)%3,n0+(i+1)*3+(j+1)%3,n0+(i+1)*3+j] for i in range(5) for j in range(3)]; n0+=18
        X=np.array(X); s.poe('isca',X,F,np.zeros((len(F)*4,2)),s.rigida('isca',len(X)),np.tile([1,0,0,1.],(len(X),1)),'_isca_vidro')
if __name__=='__main__':
    ar=sys.argv[sys.argv.index('--')+1:]; g=Bicho('criatura'); g.monta(); g.fecha()
    if len(ar)>1: import retrato; retrato.faz(g,ar[1],((-16,2,1.35,'rosto'),(-62,4,1.35,'rosto'),(-24,4,3.7,'corpo'),(140,8,3.7,'corpo'))); print(f'retratos {time.time()-T0:.0f}s')
