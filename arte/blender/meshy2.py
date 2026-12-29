# Segunda parte: do meio_<nome>.npz ao modelos/<nome>.glb. Expressões, olhos, boca por dentro, pesos e a capa da June.
# blender -b --python arte/blender/meshy2.py -- <nome> [foto]
import bpy,sys,os,math,time,json,struct,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
AQ=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:]; n=A[0]; RAIZ=os.path.abspath(AQ+'/../..'); OF=os.path.expanduser('~/.cache/keepthelight_oficina/meshy/'); T0=time.time(); sys.path.insert(0,AQ)
from meshy_marcas import G; g=G[n]
def diz(*a): print(f'[{n} {time.time()-T0:.0f}s]',*a,flush=True)
def liso(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
norm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); co=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1)
D=np.load(OF+f'meio_{n}.npz'); P=D['P'];F=D['F'];UV=D['UV'];W=D['W'];NOMES=[str(x) for x in D['NOMES']];PAI=dict(zip(NOMES,[str(x) or None for x in D['PAI']]));J=dict(zip(NOMES,D['J']));boca=D['boca'];cima=D['cima'];baixo=D['baixo'];esf=D['esf'];sob=D['sob'];esc=float(D['esc']);zf=float(D['zf']);yq=float(D['yq']);larg=float(D['larg'])*esc;KJ=float(D['KJ']);cor=D['cor'];rug=D['rug'];nor=D['nor'];TAM=cor.shape[0]; ID={b:i for i,b in enumerate(NOMES)}
# cor de cada vértice
vc=np.zeros((len(P),3)); ct=np.zeros(len(P)); u=(UV*TAM).astype(int).clip(0,TAM-1); c=cor[u[:,1],u[:,0]]/255.; np.add.at(vc,F.ravel(),c); np.add.at(ct,F.ravel(),1); vc/=np.maximum(ct,1)[:,None]; r_,g_,b_=vc.T
nf=norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])); N=np.zeros_like(P); [np.add.at(N,F[:,k],nf) for k in range(3)]; N=norm(N)
# ---- pesos: a cabeça é uma peça só; cabelo, gorro e barba vão com ela
def linha(pts): pts=np.array(sorted(pts)); return lambda z:np.interp(z,pts[:,0],pts[:,1])
if n=='june':
    k=k_=KJ; yc=lambda y:(y+.22*.36)*KJ if y<=.955 else (.955+(y-.955)*.91+.22*.36)*KJ
    lim=linha([(-.05*k,yc(1.0)),(0,yc(.986)),(.050*k,yc(.968)),(.12*k,yc(.960))]); creme=(b_>.60)&(r_-b_<.225)&(P[:,1]<yc(1.004))&(abs(P[:,0])<.082*k); rg=np.hypot(P[:,0],P[:,2]+.008); fo_=(N[:,0]*P[:,0]+N[:,2]*(P[:,2]+.008))/np.maximum(rg,1e-6); mancha=(r_<.66)&(b_<.48)&(P[:,1]>.97)&((P[:,1]<1.044)&((rg<np.where(P[:,2]<-.035,.079,.088))&(rg>.061)&(fo_>.15)&~((P[:,2]>.03)&(abs(P[:,0])<.045)))); cabelo=(r_<.52)&(b_<.36)&(P[:,1]>yc(.95))&~mancha; h=(P[:,1]>lim(P[:,2]))&~creme|cabelo|((P[:,1]>yc(.972))&(abs(P[:,0])>.082*k)&(abs(P[:,0])<.2)); h&=~mancha; ruim=(creme|mancha)&~cabelo
else:
    pl=dict(ellis=[(.13,1.470),(.045,1.474),(.02,1.488),(-.09,1.537)],harlan=[(.12,1.506),(.075,1.510),(.04,1.535),(-.06,1.588),(-.10,1.575),(-.17,1.565)],pell=[(.12,1.456),(.05,1.462),(.02,1.480),(-.09,1.552)])[n]; lim=linha(pl); h=P[:,1]>lim(P[:,2]); ruim=(~h)&(P[:,1]>J['pescoco'][1]-.02)
ic,ip=ID['cabeca'],ID['pescoco']; W[W.sum(1)<1e-6,ID['peito']]=1; W/=W.sum(1,keepdims=True); W[ruim,ip]+=W[ruim,ic]; W[ruim,ic]=0
d=lim(P[:,2])-P[:,1]; pele=(r_-b_>.16)&(r_>.35)&(r_<.97); pe=(~h)&(d<.035)&pele&(abs(P[:,0])<larg)&(P[:,1]>J['pescoco'][1]); t=1-liso(0,.035,d); W[pe]*=1-t[pe][:,None]; W[pe,ic]+=t[pe]; W[h]=0; W[h,ic]=1
if n in('harlan','pell'): # saia do casaco: segue as coxas só em parte, para sentar sem abrir ao meio
    pass
# suaviza os pesos do corpo, sem mexer na cabeça
E_=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); gr=np.bincount(E_.ravel(),minlength=len(P)).astype(float)
maoz=W[:,[ID[x] for x in NOMES if x.startswith(('dedo','polegar','mao'))]].sum(1)>.2
for _ in range(5): S=np.zeros_like(W); np.add.at(S,E_[:,0],W[E_[:,1]]); np.add.at(S,E_[:,1],W[E_[:,0]]); k=(~h)&(~maoz)&(gr>0); W[k]=W[k]*.5+.5*S[k]/gr[k][:,None]
# ---- expressões
frente=(P[:,2]>zf)&h; X,Y,Z=P.T; gx=lambda cx,cy,sx,sy:np.exp(-((X-cx)/sx)**2-((Y-cy)/sy)**2); FO={}
kk=esc if n=='june' else 1.; ab=len(boca)>0; TOPO=sob[1]+.012*kk
naofranja=1-liso(sob[1]+.006*kk,sob[1]+.013*kk,Y); lado_=1-liso(larg*.74,larg*.9,abs(X)); rosto=frente*lado_*(1-liso(.0,.02,zf+.012-Z))
if ab:
    xc=abs(boca[:,0]).max(); bl=lambda x:np.interp(x,boca[:,0],boca[:,1]); dl=bl(X)-Y; lab=np.zeros(len(P)); cb=(P[F]).mean(1); s=np.sign(bl(cb[:,0])-cb[:,1]); cn=np.zeros(len(P)); [np.add.at(lab,F[:,k],s) for k in range(3)]; [np.add.at(cn,F[:,k],1) for k in range(3)]; lab/=np.maximum(cn,1)
    beira=(abs(dl)<6e-5)&(abs(X)<xc-1e-5)&(Z>zf); dl=np.where(beira,np.where(lab>0,1e-4,-1e-4),dl); ba=dl>0; o=np.sqrt(np.clip(1-(X/xc)**2,0,1))**.9; fundo=liso(.0,.030*kk,dl)
    wj=np.where(ba,o*(1-fundo)+fundo,0)*liso(J['cabeca'][2]+.01,zf+.035*kk,Z)*(1-liso(larg*.62,larg*1.02,abs(X))); wj=np.where(h,wj,0); piv=np.array([0,bl(0)+.028*kk,J['cabeca'][2]+.012])
    def queixo(an,Q=P,w=None): # abre girando na dobradiça do queixo
        w=wj if w is None else w; a=np.radians(an)*w; q=Q-piv; ca,sa=np.cos(a),np.sin(a); return np.stack([q[:,0]*0,q[:,1]*(ca-1)-q[:,2]*sa,q[:,1]*sa+q[:,2]*(ca-1)],1)*[1,1,.6]
    cim=np.where(~ba,o*np.exp(-np.clip(-dl,0,1)/(.010*kk)),0)*rosto; ANG=dict(june=13.,ellis=10.,harlan=8.)[n]
    fala=queixo(ANG); fala[:,1]+=cim*.0022*kk; aperta=(1-liso(xc*.4,xc,abs(X)))*0+1; fala[:,0]-=np.sign(X)*rosto*gx(0,bl(0),xc*1.3,.014*kk)*liso(0,xc,abs(X))*.0022*kk; FO['fala']=fala
    def canto(dx,dy,dz,sx=.017,sy=.016): R=np.zeros_like(P); [R.__iadd__((rosto*gx(s*xc*1.02,bl(s*xc),sx*kk,sy*kk))[:,None]*np.array([s*dx,dy,dz])*kk) for s in(1,-1)]; return R
    def bochecha(dy,dz): R=np.zeros_like(P); [R.__iadd__((rosto*gx(s*xc*1.35,bl(0)+.026*kk,.022*kk,.018*kk))[:,None]*np.array([s*.0006,dy,dz])*kk) for s in(1,-1)]; return R
def sobr(dyi,dye,dx=0.): # sobrancelha: por dentro e por fora
    R=np.zeros_like(P); w=rosto*naofranja*np.exp(-((Y-sob[1])/(.013*kk))**2); a=liso(.010*kk,sob[0]*1.9,abs(X)); R[:,1]=w*((1-a)*dyi+a*dye)*kk; R[:,0]=-np.sign(X)*w*(1-a)*dx*kk; return R
REST=np.zeros_like(P)
if len(cima):
    zo=[]; hs,hi_=g['dobra'][0]*kk,g['dobra'][1]*kk
    for c in range(2):
        q=D['olhos'][c]; q=q[np.isfinite(q).all(1)]; AA=np.c_[np.ones(len(q)),q[:,0],q[:,1],q[:,0]**2,q[:,0]*q[:,1],q[:,1]**2]; sol=np.linalg.lstsq(AA,q[:,2],rcond=None)[0]
        ef=esf[c].copy()
        zo.append((lambda x,y,ef=ef:ef[2]+np.sqrt(np.clip(ef[3]**2-(x-ef[0])**2-(y-ef[1])**2,1e-8,None))) if n=='june' else (lambda x,y,sol=sol:sol@np.array([np.ones_like(x),x,y,x*x,x*y,y*y])))
    CIL=.0066*kk if n=='june' else .0016
    def palpebra(f,alto=0.): # f=1 fecha; alto>0 arregala
        R=np.zeros_like(P)
        for c in range(2):
            U,L=cima[c],baixo[c]; x0,x1=U[0,0],U[-1,0]; xx=np.clip(X,x0,x1); u_=np.interp(xx,U[:,0],U[:,1]); l_=np.interp(xx,L[:,0],L[:,1]); fora=np.exp(-(np.maximum(np.maximum(x0-X,X-x1),0)/(.0065*kk))**2); k=(X>x0-.018*kk)&(X<x1+.018*kk)&(Y<u_+hs)&(Y>l_-hi_)&(Z>zf-.01)&(nz>-.2)
            cf=l_+.16*(u_-l_); s=np.clip((Y-l_)/np.maximum(u_-l_,1e-6),0,1); y1=np.where(Y>=u_-1e-7,(np.where(Y-u_<CIL,cf+(Y-u_)*.45,cf+CIL*.45+(Y-u_-CIL)/(hs-CIL)*(u_+hs-cf-CIL*.45))),np.where(Y<=l_+1e-7,cf-(l_-Y)/hi_*(cf-l_+hi_),cf+(s-.5)*.0006)); y1=Y+(y1-Y)*f
            if alto: y1=y1+alto*np.where(Y>=u_-1e-7,1-np.clip((Y-u_)/hs,0,1),np.where(Y<=l_,0,s))
            y1=Y+(y1-Y)*fora; dy=y1-Y; meio=(Y<u_-1e-7)&(Y>l_+1e-7); zs=zo[c](X,y1); z1=np.where(meio,zs-.0012,np.maximum(Z,np.where((y1>l_-.001)&(y1<u_+.001),zs+.0011*kk,Z))); peso=np.clip(abs(dy)/(.0015*kk),0,1)
            R[k,1]=dy[k]; R[k,2]=((z1-Z)*peso*fora)[k]
        return R
    nz=N[:,2]; pis=palpebra(1.); FO['pisca']=pis; so=palpebra(.13)
    if ab:
        FO['sorriso']=canto(.0055+.0010*(n=='june'),.0068+.0030*(n=='june'),-.0022)+bochecha(.0040,.0026)+so+sobr(.0010,.0016)+queixo(ANG*.05)
        FO['dor']=canto(-.0012,-.0048,.0004)+sobr(.0068,-.0022,.0022)+palpebra(.24)+bochecha(.0020,.0010)+queixo(ANG*.10)
        FO['medo']=sobr(.0082+.0036*(n=='june'),.0038,.0010)+palpebra(0.,.0016*kk)+canto(.0012,-.0030-.0018*(n=='june'),-.0004)+queixo(ANG*.22)
        if n=='june': REST=canto(-.0012,-.0040,.0004,.021,.019) # em repouso ela não sorri: o sorriso é só quando a cena pede
        if g.get('alivia'): REST=sobr(.0060,-.0010,-.0010)+canto(.0010,.0034,.0,.020,.020)+bochecha(.0012,.0010) # a cara de bravo que veio no desenho vira só cansaço
# ---- bordas que entram: lábio e pálpebra ganham espessura
be=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); fi=np.tile(np.arange(len(F)),3); lk=np.concatenate([np.stack([np.arange(len(F))*3+a,np.arange(len(F))*3+(a+1)%3],1) for a in range(3)]); ch=np.sort(be,1); _,ix,cc=np.unique(ch,axis=0,return_inverse=True,return_counts=True); bo=cc[ix.ravel()]==1; bo&=(P[be][:,:,2]>zf).all(1)
Pn=[P+REST];Fn=[F];UVn=[UV];Wn=[W];FOn={k:[v] for k,v in FO.items()}; NV=len(P)
if bo.any():
    e=be[bo]; l=lk[bo]; vs=np.unique(e); mp={a:i+NV for i,a in enumerate(vs)}; prof=np.array([0,0,-.0065*kk]); ce_=np.zeros((len(vs),3)); pv=P[vs]
    if n=='june': ol=pv[:,1]>bl(0)+.03; ce_[ol]=np.stack([0*pv[ol,0],0*pv[ol,0],0*pv[ol,0]+.0005],1)
    Pn.append(pv+REST[vs]+prof+ce_); Wn.append(W[vs]); [FOn[k].append(FO[k][vs]) for k in FO]; ff=[];uu=[]
    for (a,b),(la,lb) in zip(e,l): ff+=[[b,a,mp[a]],[b,mp[a],mp[b]]]; uu+=[UV[lb],UV[la],UV[la],UV[lb],UV[la],UV[lb]]
    Fn.append(np.array(ff)); UVn.append(np.array(uu)); NV+=len(vs)
def sujo3(Q): # mancha de uso, em manchas soltas pelo corpo (verde da cor de vértice)
    r=np.random.default_rng(7).random((64,64,64)); t=0
    for f,a in((9.,.55),(21.,.30),(47.,.15)):
        q=Q*f+11.3; i=np.floor(q).astype(int); w=q-i; w=w*w*(3-2*w); v=0
        for x in(0,1):
            for y in(0,1):
                for z in(0,1): v=v+r[(i[:,0]+x)%64,(i[:,1]+y)%64,(i[:,2]+z)%64]*np.where(x,w[:,0],1-w[:,0])*np.where(y,w[:,1],1-w[:,1])*np.where(z,w[:,2],1-w[:,2])
        t=t+a*v
    return np.clip((t-.38)/.30,0,1)
P2=np.concatenate(Pn);F2=np.concatenate(Fn);UV2=np.concatenate(UVn);W2=np.concatenate(Wn);FO2={k:np.concatenate(v) for k,v in FOn.items()}
pecas=[]; carne=np.concatenate([((r_-b_>.17)&(r_>.42)&(h|maoz)).astype(float),np.ones(len(P2)-len(P))]) if n!='june' else np.concatenate([((r_-b_>.17)&(r_>.52)&(h|maoz)).astype(float),np.ones(len(P2)-len(P))])
pecas.append(dict(no='',mat='meshy_'+n,P=P2,F=F2,UV=UV2,W=W2,cor=np.c_[carne,sujo3(P2),np.zeros(len(P2)),np.ones(len(P2))],formas=FO2))
rig=lambda b,k:np.eye(len(NOMES))[ID[b]][None].repeat(k,0)
def grade(P_,nu,nv,vira=False): f=[]; [f.extend([[j*nu+i,j*nu+i+1,(j+1)*nu+i+1],[j*nu+i,(j+1)*nu+i+1,(j+1)*nu+i]] if not vira else [[j*nu+i,(j+1)*nu+i+1,j*nu+i+1],[j*nu+i,(j+1)*nu+i,(j+1)*nu+i+1]]) for j in range(nv-1) for i in range(nu-1)]; return np.array(f)
if ab:
    kb=beira; zl=lambda x:np.interp(x,*(lambda a:(a[:,0],a[:,1]))(np.array(sorted(zip(X[kb],Z[kb]))))); rb=bl(0); mov=lambda Q,w:queixo(ANG,Q,w)
    # saco escuro
    nu,nv=17,17; Q=[]
    for j in range(nv):
        t=j/(nv-1)*2-1
        for i in range(nu): b=math.pi*(i/(nu-1)-.5); cb_=max(math.cos(b),0); x=xc*.985*math.sin(b); Q.append([x,bl(x)+(.0013*t+.0135*math.sin(math.pi*t))*kk*cb_**.7,zl(x)-.0052*kk-.027*kk*math.cos(math.pi*t/2)*cb_**.8])
    Q=np.array(Q); w=(1-liso(-.004*kk,.004*kk,Q[:,1]-rb)); cz=liso(0,.018*kk,zl(Q[:,0])-Q[:,2]); pecas.append(dict(no='',mat='mucosa',P=Q,F=grade(Q,nu,nv,True),UV=np.zeros((len(grade(Q,nu,nv))*3,2)),W=rig('cabeca',len(Q)),cor=np.c_[np.zeros(len(Q)),.35+.65*cz,np.zeros(len(Q)),1-.75*cz],formas={k:mov(Q,w*{'fala':1.,'sorriso':.05,'dor':.10,'medo':.22}[k]) for k in FO if k!='pisca'}))
    for up in(1,0): # dentes
        nd=8; nu=nd*6+1; nv=6; Q=[];C=[]
        for j in range(nv):
            v=j/(nv-1)
            for i in range(nu):
                x=(i/(nu-1)*2-1)*xc*.74; f=(i%6)/6.; bo_=min(f,1-f)*2; y=(rb+.0066*kk-(.0072*kk)*v) if up else (rb-.0024*kk-(.0066*kk)*v); y+=(.0010*kk*(1-bo_)**3 if (up and j==nv-1) else (-.0010*kk*(1-bo_)**3 if(not up and j==0) else 0)); z=zl(x)-.0072*kk-.10*x*x/ (xc)*1.4+.0011*kk*bo_**.5-(.0016*kk if not up else 0)-.0006*kk*(2*v-1)**2; Q.append([x,y,z]); C.append([0,.9 if (v<.12 and up) or(v>.88 and not up) else 0,0,.55+.45*min(bo_*2.2,1)])
        Q=np.array(Q); w=np.full(len(Q),0. if up else 1.); f_=grade(Q,nu,nv,True); pecas.append(dict(no='',mat='dentes',P=Q,F=f_,UV=np.zeros((len(f_)*3,2)),W=rig('cabeca',len(Q)),cor=np.array(C),formas={k:mov(Q,w*{'fala':1.,'sorriso':.05,'dor':.10,'medo':.22}[k]) for k in FO if k!='pisca'}))
if n=='june':
    from PIL import Image as Im
    im=np.asarray(Im.open(os.path.expanduser('~/.cache/keepthelight_oficina/meshy/olho_june_ref.png')).convert('RGB')).astype(float)/255 if os.path.exists(os.path.expanduser('~/.cache/keepthelight_oficina/meshy/olho_june_ref.png')) else None; T=512; yy,xx=np.mgrid[0:T,0:T]; dx=(xx-T/2+.5)/(T/2)*2.5; dy=(yy-T/2+.5)/(T/2)*2.5; r=np.hypot(dx,dy) # em raios de íris
    px=445.3+dx*224; py=511+dy*224; cobre=py<366-14*0+abs(dx)*40; py=np.where(cobre,2*511-py,py); a=im[np.clip(py,0,999).astype(int),np.clip(px,0,999).astype(int)]; br=np.array([.90,.885,.86])*(1-.10*liso(1.0,2.4,r))[:,:,None]; m=(1-liso(.93,1.03,r))[:,:,None]; borda=1-.55*(liso(.80,.97,r)*(1-liso(.97,1.06,r)))[:,:,None]; ol=a*m*borda+br*(1-m); Im.fromarray((np.clip(ol,0,1)*255).astype('u1')).save(RAIZ+'/texturas/olho_june_meshy.png')
    for c,l in((0,'E'),(1,'D')):
        ce,R=esf[c][:3].copy(),esf[c][3]; ce=ce-[0,0,.0009]; ix_,iy=(.0522*(1 if c==0 else -1))*.91*KJ,(.955+(1.1072-.955)*.91+.22*.36)*KJ; ri=.0168*.91*KJ; nu,nv=33,25; Q=[];U=[]
        for j in range(nv):
            a=math.pi*.60*(j/(nv-1)-.5)*1.5
            for i in range(nu): b=math.pi*.62*(i/(nu-1)-.5)*1.5; d_=np.array([math.sin(b)*math.cos(a),math.sin(a),math.cos(b)*math.cos(a)]); q=ce+R*d_; Q.append(q); ang=np.array([(q[0]-ix_)/ri,(q[1]-iy)/ri]); U.append([.5+ang[0]/5,.5+ang[1]/5] if d_[2]>.12 else [.02,.5])
        Q=np.array(Q);U=np.clip(np.array(U),.01,.99); f_=grade(Q,nu,nv); C=np.ones((len(Q),4)); C[:,0:3]=0; dd=np.hypot(Q[:,0]-(cima[c][0,0]+cima[c][-1,0])/2,(Q[:,1]-iy)*1.35); C[:,3]=1-.45*liso(.016,.030,dd)-.22*liso(iy+.006,iy+.014,Q[:,1]); pecas.append(dict(no='_olhos',mat='olho_june_meshy',P=Q,F=f_,UV=U[f_.ravel()],W=rig('olho.'+l,len(Q)),cor=C.clip(0,1),formas={}))
    # ---- a capa amarela: a minha, levada dos ossos antigos para os novos e assentada por cima do suéter
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=OF+'feitos_a_mao/june.glb'); oa=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; oc=[o for o in bpy.data.objects if o.name.endswith('_capa')][0]; mc=oc.data; mw=np.array(oc.matrix_world); Pc=np.array([list(v.co) for v in mc.vertices])@mw[:3,:3].T+mw[:3,3]; Pc=np.stack([Pc[:,0],Pc[:,2],-Pc[:,1]],1); Jv={}
    for b in oa.data.bones: q=oa.matrix_world@b.head_local; Jv[b.name]=np.array([q.x,q.z,-q.y])
    Wc=np.zeros((len(Pc),len(NOMES))); ig={vg.index:vg.name for vg in oc.vertex_groups}
    for v in mc.vertices:
        for x in v.groups: Wc[v.index,ID[ig[x.group]]]=x.weight
    Wc/=Wc.sum(1,keepdims=True); FIM={'quadril':'coluna','coluna':'peito','peito':'pescoco','pescoco':'cabeca'}
    for l in 'ED': FIM.update({'ombro.'+l:'braco.'+l,'braco.'+l:'antebraco.'+l,'antebraco.'+l:'mao.'+l,'coxa.'+l:'canela.'+l,'canela.'+l:'pe.'+l})
    Pw=np.zeros_like(Pc); s0=(J['peito'][1]-J['quadril'][1])/(Jv['peito'][1]-Jv['quadril'][1])
    for b in NOMES:
        w=Wc[:,ID[b]]
        if w.max()<1e-4: continue
        q=Pc-Jv[b]
        if b in FIM and not b.startswith(('ombro','quadril','coluna','peito','pescoco')):
            a0=Jv[FIM[b]]-Jv[b];a1=J[FIM[b]]-J[b]; l0,l1=np.linalg.norm(a0),np.linalg.norm(a1); R=np.array((V(a0).rotation_difference(V(a1))).to_matrix()); t=(q@(a0/l0))[:,None]*(a0/l0); q=(t*(l1/l0)+(q-t))@R.T
        else: q=q*[1.,s0 if b!='pescoco' else 1.,1.]
        Pw+=w[:,None]*(J[b]+q)
    _,gi=np.unique(np.round(Pc,5),axis=0,return_inverse=True); gi=gi.ravel(); ng=gi.max()+1; gn=np.bincount(gi).astype(float); junta=lambda A:(np.stack([np.bincount(gi,A[:,k],ng) for k in range(A.shape[1])],1)/gn[:,None])[gi]; rep=np.zeros(ng,int); rep[gi[::-1]]=np.arange(len(gi))[::-1]; rep=rep[gi]; Wc=junta(Wc); Pw=junta(Pw); diz('capa emendada',len(gi),ng) # ponto repetido na costura anda junto
    Fc=[list(p.vertices) for p in mc.polygons]; bv=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(f) for f in F]); nb=[[] for _ in Pw]; [(nb[e.vertices[0]].append(e.vertices[1]),nb[e.vertices[1]].append(e.vertices[0])) for e in mc.edges]
    fol=np.full(len(Pw),.013); des=np.zeros_like(Pw)
    for volta in range(7):
        emp=np.zeros_like(Pw)
        for i,p in enumerate(Pw+des):
            q,nn,_,dd=bv.find_nearest(V(p),.12)
            if q is None: continue
            s=(V(p)-q).dot(nn)
            if s<fol[i]: emp[i]=np.array(nn)*(fol[i]-s)
        des+=junta(emp)
        for _ in range(4): m_=np.array([des[a].mean(0) if a else des[i] for i,a in enumerate(nb)]); des=junta(des*.45+m_*.55)
    Pf=Pw+des; uvc=np.array([list(u.uv) for u in mc.uv_layers[0].data]); ca=mc.color_attributes[0]; cv=np.zeros((len(Pf),4)); lz=[l.vertex_index for l in mc.loops]
    if ca.domain=='CORNER':
        for a,b in zip(lz,ca.data): cv[a]=list(b.color)
    else: cv=np.array([list(b.color) for b in ca.data])
    for m_i,m_ in enumerate(mc.materials):
        ps=[p for p in mc.polygons if p.material_index==m_i]
        if not ps: continue
        ps=[p for p in ps if len({int(rep[v]) for v in p.vertices})==len(p.vertices)]; wb_=Wc[:,[ID[x] for x in NOMES if x.startswith(('braco','antebraco','mao','dedo','polegar'))]].sum(1); TODAS=ps
        for no_,ps in(('_capa',[p for p in TODAS if wb_[list(p.vertices)].mean()<=.5]),('_capa_mangas',[p for p in TODAS if wb_[list(p.vertices)].mean()>.5])):
            if not ps: continue
            us=sorted({int(rep[v]) for p in ps for v in p.vertices}); mp={a:i for i,a in enumerate(us)}; mp={v:mp[int(rep[v])] for p in ps for v in p.vertices}; pecas.append(dict(no=no_,mat=m_.name.split('.')[0],P=Pf[us],F=np.array([[mp[v] for v in p.vertices] for p in ps]),UV=np.concatenate([uvc[list(p.loop_indices)] for p in ps]),W=Wc[us],cor=cv[us],formas={})); diz('capa',no_,m_.name,len(us))
# ---- oclusão e saída
bpy.ops.wm.read_factory_settings(use_empty=True); VV=[];FF=[];o=0
if n=='june':
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as Ve
    cc=[p for p in pecas if p['no'].startswith('_capa') and p['mat']=='capa_gente']; ca=dict(P=np.concatenate([p['P'] for p in cc]),F=np.concatenate([p['F']+o for p,o in zip(cc,np.cumsum([0]+[len(p['P']) for p in cc]))])); bv=BVHTree.FromPolygons([tuple(x) for x in ca['P']],[tuple(int(y) for y in x) for x in ca['F']]); co_=pecas[0]; Q=co_['P']; nf2=norm(np.cross(Q[co_['F'][:,1]]-Q[co_['F'][:,0]],Q[co_['F'][:,2]]-Q[co_['F'][:,0]])); N2=np.zeros_like(Q); [np.add.at(N2,co_['F'][:,k],nf2) for k in range(3)]; N2=norm(N2); lo_,hi2=ca['P'].min(0),ca['P'].max(0); cob=np.zeros(len(Q))
    for i_ in np.where((Q[:,1]>lo_[1]+.03)&(Q[:,1]<hi2[1]))[0]:
        nn=Ve(N2[i_]); o_=Ve(Q[i_])-nn*.014; t1=nn.orthogonal().normalized(); t2=nn.cross(t1); cob[i_]=all(bv.ray_cast(o_,(nn+t1*a_+t2*b2).normalized(),.075)[0] is not None for a_,b2 in((0,0),(.9,0),(-.9,0),(0,.9),(0,-.9)))
    for l_ in 'ED': # manga: cobre tudo até perto da boca dela
        o_=J['braco.'+l_]; e_=J['mao.'+l_]-o_; cp_=np.linalg.norm(e_); e_=e_/cp_; sg=1 if l_=='E' else -1; uc=((ca['P']-o_)@e_)[ca['P'][:,0]*sg>.16].max(); u_=(Q-o_)@e_; cob[(u_>.02)&(u_<uc-.035)&(Q[:,0]*sg>.10)&(np.linalg.norm(Q-o_-u_[:,None]*e_,axis=1)<.11)]=1
    co_['cor'][:,2]=cob; diz('coberto pela capa',int(cob.sum()),len(Q))
for p in pecas:
    if p['no'].startswith('_capa'): continue
    VV+=[tuple(v) for v in p['P']]; FF+=[tuple(int(i)+o for i in f) for f in p['F']]; o+=len(p['P'])
bv=BVHTree.FromPolygons(VV,FF); DR=[]
for i in range(16): z=1-2*(i+.5)/16;r=math.sqrt(1-z*z);a=i*2.39996; DR.append(V((r*math.cos(a),r*math.sin(a),z)))
q=pecas[0]; nq=np.zeros_like(q['P']); fn=norm(np.cross(q['P'][q['F'][:,1]]-q['P'][q['F'][:,0]],q['P'][q['F'][:,2]]-q['P'][q['F'][:,0]])); [np.add.at(nq,q['F'][:,k],fn) for k in range(3)]; nq=norm(nq)
for i,(p_,n_) in enumerate(zip(q['P'],nq)):
    if i>=len(P): q['cor'][i,3]=.5; continue
    p_=V(p_);n_=V(n_);h_=t=0
    for d in DR:
        w=d.dot(n_)
        if w<=.05: continue
        t+=w; r=bv.ray_cast(p_+n_*.004,d,.14)
        if r[0] is not None: h_+=w*(1-r[3]/.14)
    q['cor'][i,3]=1-.85*(h_/t if t else 0)
diz('oclusão')
ar=bpy.data.armatures.new('Armature'); oa=bpy.data.objects.new('Armature',ar); bpy.context.collection.objects.link(oa); bpy.context.view_layer.objects.active=oa; bpy.ops.object.mode_set(mode='EDIT'); Jb={k:co(np.array([v]))[0] for k,v in J.items()}; fl={'cabeca':[0,0,.18],'quadril':[0,0,.06]}
for b in NOMES:
    f=[m_ for m_ in NOMES if PAI[m_]==b and not m_.startswith('olho')]; a=Jb[b]; c=a+fl[b] if b in fl else (Jb['dedo2A.'+b[-1]] if b.startswith('mao') else (Jb[f[0]] if f else (a+[0,-.02,0] if b.startswith('olho') else a+(a-Jb[PAI[b]])*.8))); e=ar.edit_bones.new(b); e.head=a; e.tail=c if np.linalg.norm(c-a)>.004 else a+[0,-.03,0]; e.roll=0; e.parent=ar.edit_bones[PAI[b]] if PAI[b] else None
bpy.ops.object.mode_set(mode='OBJECT'); nos={}
for p in pecas: nos.setdefault(p['no'],[]).append(p)
for no,ps in nos.items():
    me=bpy.data.meshes.new(n+no); Pt=np.concatenate([p['P'] for p in ps]); Fa=[];mi=[];ms=[];o=0
    for p in ps:
        if p['mat'] not in ms: ms.append(p['mat'])
        Fa+=[[int(i)+o for i in f] for f in p['F']]; mi+=[ms.index(p['mat'])]*len(p['F']); o+=len(p['P'])
    me.from_pydata([tuple(v) for v in co(Pt)],[],Fa); [me.materials.append(bpy.data.materials.get(m_) or bpy.data.materials.new(m_)) for m_ in ms]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[True]*len(Fa)); u_=me.uv_layers.new(name='UVMap'); u_.data.foreach_set('uv',np.concatenate([p['UV'] for p in ps]).reshape(-1).astype('f4')); C=np.concatenate([p['cor'] for p in ps]); Wt=np.concatenate([p['W'] for p in ps]); me.update()
    lc=np.array([i for f in Fa for i in f]); col=me.color_attributes.new('Cor','FLOAT_COLOR','CORNER'); col.data.foreach_set('color',C[lc].reshape(-1).astype('f4')); me.color_attributes.active_color=col; me.color_attributes.render_color_index=0
    ob=bpy.data.objects.new(n+no,me); bpy.context.collection.objects.link(ob); ob.parent=oa; md=ob.modifiers.new('a','ARMATURE'); md.object=oa; c4=np.sort(Wt,1)[:,-4][:,None]; Wt=np.where(Wt>=c4,Wt,0); Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-9)
    for j,b in enumerate(NOMES):
        k=np.where(Wt[:,j]>.004)[0]
        if len(k): vg=ob.vertex_groups.new(name=b); [vg.add([int(i)],float(Wt[i,j]),'REPLACE') for i in k]
    fn_=[x for x in('fala','pisca','dor','sorriso','medo') if any(x in p['formas'] for p in ps)]
    if fn_:
        ob.shape_key_add(name='Basis')
        for x in fn_: D_=np.concatenate([p['formas'].get(x,np.zeros_like(p['P'])) for p in ps]); sk=ob.shape_key_add(name=x); sk.value=0; sk.data.foreach_set('co',co(Pt+D_).reshape(-1).astype('f4'))
if n=='june':
    esc_=(r_<.50)&(b_<.36); ca_=(P[:,1]>yc(.968))&(P[:,1]<yc(1.03))&((abs(P[:,0])>.066*k_)|(P[:,2]<-.02))&(b_>.42)&(r_-b_<.27)&((rg>.090)|(P[:,1]>1.046))&~((P[:,2]>.03)&(abs(P[:,0])<.075*k_)); viz=np.zeros(len(P)); np.add.at(viz,E_[:,0],esc_[E_[:,1]]); np.add.at(viz,E_[:,1],esc_[E_[:,0]]); cresce=ca_&(viz>0)
    for _ in range(14): v2=np.zeros(len(P)); np.add.at(v2,E_[:,0],cresce[E_[:,1]]); np.add.at(v2,E_[:,1],cresce[E_[:,0]]); cresce|=ca_&(v2>0)
    cresce|=(P[:,1]>1.012)&(P[:,1]<1.055)&(rg>.086)&(P[:,2]<.0)
    diz('pontas claras',int(cresce.sum()))
# ---- textura: cor com a aspereza no alfa, e o relevo
from PIL import Image as Im
from scipy_leve import borra
cf=cor.astype('f4')/255
if g.get('macio'): # rosto do Harlan e do Pell: menos risco de caneta, mais pintura, como a June
    mk=np.zeros((TAM,TAM),'f4'); tr=(UV.reshape(-1,3,2)*TAM); fr=h[F].all(1)&(P[F][:,:,2].max(1)>zf-.05); fr|=(maoz[F]).all(1)
    from PIL import ImageDraw; im=Im.new('L',(TAM,TAM)); dr=ImageDraw.Draw(im); [dr.polygon([tuple(p) for p in t],fill=255) for t in tr[fr]]; mk=np.asarray(im).astype('f4')/255; s=TAM/4096; lo=np.stack([borra(cf[:,:,k]*mk,9*s) for k in range(3)],-1)/np.maximum(borra(mk,9*s),1e-3)[:,:,None]; m2=np.stack([borra(cf[:,:,k]*mk,2.*s) for k in range(3)],-1)/np.maximum(borra(mk,2.*s),1e-3)[:,:,None]; novo=lo+(m2-lo)*(1-g['macio']); cf=cf*(1-mk[:,:,None])+novo*mk[:,:,None]
if n=='june':
    from PIL import ImageDraw; im=Im.new('L',(TAM,TAM)); dr=ImageDraw.Draw(im); tr=UV.reshape(-1,3,2)*TAM; mk_=mancha.copy(); v2=np.zeros(len(P)); np.add.at(v2,E_[:,0],mk_[E_[:,1]]); np.add.at(v2,E_[:,1],mk_[E_[:,0]]); mk_|=(v2>0)&(P[:,1]<=1.046); [dr.polygon([tuple(p) for p in t],fill=255,outline=255) for t in tr[mk_[F].sum(1)>=2]]; mk=borra(np.asarray(im).astype('f4')/255,2.*TAM/4096); lum=cf.mean(2); al=np.clip((.66-lum)/.16,0,1)*np.clip(mk*2,0,1); cf=cf*(1-al[:,:,None])+(np.array([.80,.72,.60],'f4')*(.86+.14*np.clip(lum/.5,0,1))[:,:,None])*al[:,:,None]; im=Im.new('L',(TAM,TAM)); dr=ImageDraw.Draw(im); pc_=(rg<.060)&(P[:,2]>-.01)&(P[:,1]>.99)&(P[:,1]<1.052)&(fo_>-.2); [dr.polygon([tuple(p) for p in t],fill=255,outline=255) for t in tr[pc_[F].all(1)]]; mk=np.clip(borra(np.asarray(im).astype('f4')/255,2.*TAM/4096)*2,0,1); cf=cf*(1-mk[:,:,None])+np.array([.70,.47,.36],'f4')*mk[:,:,None]; diz('gola',int(mancha.sum()))
    im=Im.new('L',(TAM,TAM)); dr=ImageDraw.Draw(im); tr=UV.reshape(-1,3,2)*TAM; [dr.polygon([tuple(p) for p in t],fill=255,outline=255) for t in tr[cresce[F].any(1)]]; mk=borra(np.asarray(im).astype('f4')/255,2.5*TAM/4096); lum=cf.mean(2); al=np.clip((lum-.20)/.14,0,1)*np.clip(mk*2,0,1); cf=cf*(1-al[:,:,None])+np.array([.27,.165,.12],'f4')*al[:,:,None]
a=np.dstack([(np.clip(cf,0,1)*255+.5).astype('u1'),rug])[::-1]; Im.fromarray(a,'RGBA').save(RAIZ+f'/texturas/meshy_{n}.png'); Im.fromarray(nor[::-1]).save(RAIZ+f'/texturas/meshy_{n}_n.png'); diz('texturas')
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'{RAIZ}/modelos/{n}.glb',export_format='GLB',export_yup=True,export_apply=False,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_tangents=True,export_animations=False,export_skins=True,export_morph=True,export_morph_normal=False,export_morph_tangent=False); diz('MODELO',{p['mat']+p['no']:len(p['F']) for p in pecas})
