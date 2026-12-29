"""Gente e bicho: corpo esculpido por campo de distância, com esqueleto. Cada volume pertence a um osso; o peso de cada ponto da pele
sai da distância até os volumes, então as juntas dobram macias. Uso: blender -b --python arte/blender/gente.py -- nome [foto]"""
import bpy,sys,os,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
SAIDA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','modelos')
A=lambda *x: np.array(x,float)
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# ---- volumes
def cap(a,b,ra,rb=None,acha=(1,1,1)):
    a=A(*a);b=A(*b);rb=ra if rb is None else rb; e=A(*acha)
    def f(P):
        p=P/e; q=a/e; d=b/e-q; t=np.clip(((p-q)@d)/max(d@d,1e-12),0,1); return (np.linalg.norm(p-(q+t[...,None]*d),axis=-1)-(ra+(rb-ra)*t))*min(acha)
    return f
def linha(pts,rs,acha=(1,1,1),k=.01):
    fs=[cap(a,b,r,s,acha) for a,b,r,s in zip(pts,pts[1:],rs,rs[1:])]
    def f(P):
        d=fs[0](P)
        for g in fs[1:]: d=une(d,g(P),k)
        return d
    return f
def elip(c,r,rot=None):
    c=A(*c);r=A(*r); R=None if rot is None else np.array(M.Rotation(math.radians(rot[1]),3,rot[0]))
    def f(P):
        q=P-c
        if R is not None: q=q@R
        k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-9)
    return f
def caixa(c,m,r=.01,rot=None):
    c=A(*c);m=A(*m)-r; R=None if rot is None else np.array(M.Rotation(math.radians(rot[1]),3,rot[0]))
    def f(P):
        q=P-c
        if R is not None: q=q@R
        q=np.abs(q)-m; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    return f
def rosca(c,R_,r,eixo=(0,0,1),acha=(1,1,1)):
    c=A(*c);n=norm(A(*eixo));e=A(*acha)
    def f(P): q=(P-c)/e; h=q@n; return (np.hypot(np.linalg.norm(q-h[...,None]*n,axis=-1)-R_,h)-r)*min(acha)
    return f
def une(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def tira(a,b,k): h=np.clip(.5-.5*(b+a)/k,0,1); return a*(1-h)-b*h+k*h*(1-h)
def corta(a,b,k): return -une(-a,-b,k)
def casca(f,e): return lambda P: np.abs(f(P))-e
def plano(p,n): p=A(*p);n=norm(A(*n)); return lambda P:(P-p)@n # negativo atrás da normal
# ---- ruído
_r=np.random.default_rng(7); _T=_r.random((64,64,64)).astype(np.float32)*2-1
def ruido(P,f=1.,s=0.):
    q=P*f+s; i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); i&=63; j=(i+1)&63; x,y,z=i[...,0],i[...,1],i[...,2]; X,Y,Z=j[...,0],j[...,1],j[...,2]; a,b,c=t[...,0],t[...,1],t[...,2]
    l=lambda u,v,w:u*(1-w)+v*w
    return l(l(l(_T[x,y,z],_T[X,y,z],a),l(_T[x,Y,z],_T[X,Y,z],a),b),l(l(_T[x,y,Z],_T[X,y,Z],a),l(_T[x,Y,Z],_T[X,Y,Z],a),b),c)
def fbm(P,f,s=0.,o=3): return sum(ruido(P,f*2**i,s+i*9.7)*.5**i for i in range(o))
def dobras(P,esc,amp,s=0.,nit=.35):
    """pregas de pano: cristas finas e vales largos, no sentido dado pela escala (sx,sy,sz)"""
    q=P*A(*esc); w=q+.35*np.stack([ruido(q,.7,s+3),ruido(q,.7,s+17),ruido(q,.7,s+31)],-1); n=1-np.abs(ruido(w,1.,s))*2; return -amp*(np.maximum(n,0)**(1/nit)-.25)
class Parte:
    def __init__(s,mat,vols,k=.03,passo=.007,det=None,corte=None,tom=.5,uv=1.,no='',peso=.018,soma=None,ao=True,tomf=None): s.__dict__.update(mat=mat,vols=vols,k=k,passo=passo,det=det,corte=corte,tom=tom,uv=uv,no=no,peso=peso,soma=soma,ao=ao,tomf=tomf,formas={})
    def campo(s,P):
        d=None
        for v in s.vols:
            g=v[1](P); k=v[2] if len(v)>2 else s.k; d=g if d is None else une(d,g,k)
        if s.corte: d=s.corte(P,d)
        if s.det: d=d+s.det(P,d)
        return d
def malha(f,lo,hi,h):
    """redes de superfície só nos blocos por onde a pele passa"""
    B=12; lo=A(*lo);hi=A(*hi); nb=np.ceil((hi-lo)/(h*B)).astype(int)+1; g=np.stack(np.meshgrid(*[np.arange(n) for n in nb],indexing='ij'),-1).reshape(-1,3); c=lo+(g+.5)*h*B; d=f(c); g=g[np.abs(d)<h*B*.866*1.35+.02]
    o=np.arange(B+1); L=np.stack(np.meshgrid(o,o,o,indexing='ij'),-1); vivos={}; Vs=[];n=0;Q=[]
    chave=lambda I:I[:,0]*4000003+I[:,1]*2003+I[:,2]
    K=[];Pt=[];celF=[]
    for i in range(0,len(g),40):
        G=g[i:i+40]; I=G[:,None,None,None]*B+L; D=f(lo+I*h)
        S=D<0; cant=[(a,b,e) for a in(0,1) for b in(0,1) for e in(0,1)]; q=lambda X,o:X[:,o[0]:B+o[0],o[1]:B+o[1],o[2]:B+o[2]]
        som=sum(q(S,o).astype(int) for o in cant); viva=(som>0)&(som<8)
        if not viva.any(): continue
        acc=np.zeros(viva.shape+(3,));cnt=np.zeros(viva.shape)
        for a in cant:
            for e in range(3):
                if a[e]: continue
                b=tuple(a[j]+(j==e) for j in range(3)); da,db=q(D,a),q(D,b); m=(da<0)!=(db<0); t=np.where(m,da/np.where(m,da-db,1),0)
                for j in range(3): acc[...,j]+=m*(a[j]+(t if j==e else 0))
                cnt+=m
        w=np.argwhere(viva); ci=G[w[:,0]]*B+w[:,1:]; K.append(chave(ci)); Pt.append(lo+(ci+acc[viva]/cnt[viva][:,None])*h)
        for e in range(3): # arestas que cruzam a pele, a partir do canto de baixo de cada célula
            b=[0,0,0];b[e]=1; s0=q(S,(0,0,0));s1=q(S,tuple(b)); m=np.argwhere(s0!=s1); 
            if len(m): celF.append((e,G[m[:,0]]*B+m[:,1:],s0[tuple(m.T)]))
    K=np.concatenate(K);Pt=np.concatenate(Pt); od=np.argsort(K);K=K[od];Pt=Pt[od]; F=[]
    for e,ci,s0 in celF:
        u,w=[(1,2),(2,0),(0,1)][e]; du=np.eye(3,dtype=int)[u];dw=np.eye(3,dtype=int)[w]; r=[]; ok=np.ones(len(ci),bool)
        for x in(ci-du-dw,ci-dw,ci,ci-du): k=chave(x); j=np.clip(np.searchsorted(K,k),0,len(K)-1); ok&=(K[j]==k)&(x>=0).all(1); r.append(j)
        r=np.stack(r,1); r=np.where(s0[:,None],r,r[:,::-1]); F.append(r[ok])
    F=np.concatenate(F)
    for _ in range(2): d=f(Pt); N=grad(f,Pt,h*.5); Pt=Pt-N*np.clip(d,-h*.5,h*.5)[:,None]
    return Pt,F,grad(f,Pt,h*.6)
def grad(f,P,e): return norm(np.stack([f(P+A(*(e*(j==i) for j in range(3))))-f(P-A(*(e*(j==i) for j in range(3)))) for i in range(3)],-1))
class Boneco:
    def __init__(s,nome): s.nome=nome; s.ossos=[]; s.partes=[]
    def osso(s,n,pai,a,b): s.ossos.append((n,pai,a,b))
    def parte(s,mat,vols,**k): p=Parte(mat,vols,**k); s.partes.append(p); return p
    def feito(s,foto=None,escala=1.):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        ar=bpy.data.armatures.new('Armature'); oa=bpy.data.objects.new('Armature',ar); bpy.context.collection.objects.link(oa); bpy.context.view_layer.objects.active=oa; bpy.ops.object.mode_set(mode='EDIT')
        for n,pai,a,b in s.ossos: e=ar.edit_bones.new(n); e.head=a; e.tail=b; e.roll=0; e.parent=ar.edit_bones[pai] if pai else None
        bpy.ops.object.mode_set(mode='OBJECT'); tudo=[]; tri=0
        for pt in s.partes:
            G=np.stack(np.meshgrid(*[np.linspace(-1.6,1.6,41),np.linspace(-1.6,1.6,41),np.linspace(-.3,3,43)],indexing='ij'),-1).reshape(-1,3); d=pt.campo(G); q=G[d<.09*1.0+.03]
            if len(q)==0: q=G[np.argsort(d)[:8]]
            lo=q.min(0)-.10;hi=q.max(0)+.10; pt.V,pt.F,pt.N=malha(pt.campo,lo,hi,pt.passo); tudo.append(pt)
        off=0;VV=[];FF=[]
        for pt in tudo: 
            if pt.ao: VV+=[tuple(v) for v in pt.V]; FF+=[tuple(int(x)+off for x in f) for f in pt.F]; off+=len(pt.V)
        bvh=BVHTree.FromPolygons(VV,FF); dirs=[]
        for i in range(12): z=1-2*(i+.5)/12;r=math.sqrt(1-z*z);a=i*2.39996; dirs.append(V((r*math.cos(a),r*math.sin(a),z)))
        nos={}
        for pt in tudo: nos.setdefault(pt.no,[]).append(pt)
        for no,ps in nos.items():
            me=bpy.data.meshes.new(s.nome+no); vs=np.concatenate([p.V for p in ps]); N=np.concatenate([p.N for p in ps]); fs=[];mi=[];uvs=[];tn=[];o=0; ms=[]
            for p in ps:
                if p.mat not in ms: ms.append(p.mat)
                C=p.V[p.F]; nf=np.abs(np.cross(C[:,2]-C[:,0],C[:,3]-C[:,1])); e=nf.argmax(1); u=np.array([1,0,0])[e]; w=np.array([2,2,1])[e]; k=np.arange(len(e))[:,None]
                uvs.append(np.stack([C[k,np.arange(4)[None],u[:,None]],C[k,np.arange(4)[None],w[:,None]]],-1)*p.uv); fs.append(p.F+o); mi+=[ms.index(p.mat)]*len(p.F); o+=len(p.V)
            fs=np.concatenate(fs);uvs=np.concatenate(uvs); me.from_pydata(vs.tolist(),[],fs.tolist()); [me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)) for m in ms]
            me.polygons.foreach_set('material_index',mi); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uvs.reshape(-1)); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.update(); me.normals_split_custom_set_from_vertices(N.tolist())
            cor=[]
            for p in ps:
                e=.006; cv=np.clip((p.campo(p.V-p.N*e)+e)/e*2.2,-1,1); tm=np.clip(p.tom if p.tomf is None else p.tomf(p.V),0,1)*np.ones(len(p.V))
                for v,n,g,t in zip(p.V,p.N,cv,tm):
                    oc=1.
                    if p.ao:
                        v_=V(v);n_=V(n);h=tt=0
                        for d in dirs:
                            w=d.dot(n_)
                            if w<=.05: continue
                            tt+=w; r=bvh.ray_cast(v_+n_*.006,d,.22)
                            if r[0] is not None: h+=w*(1-r[3]/.22)
                        oc=1-h/tt if tt else 1.
                    cor.append((t,max(g,0),max(0.,n[2])*.5+.15,oc))
            cor=np.array(cor); col=me.color_attributes.new('Cor','FLOAT_COLOR','CORNER'); col.data.foreach_set('color',cor[fs.reshape(-1)].reshape(-1)); me.color_attributes.active_color=col; me.color_attributes.render_color_index=0
            ob=bpy.data.objects.new(s.nome+no,me); bpy.context.collection.objects.link(ob); ob.parent=oa; md=ob.modifiers.new('a','ARMATURE'); md.object=oa; o=0
            formas={}
            for p in ps:
                P=p.V; W={}
                for v in p.vols:
                    if v[0] is None: continue
                    d=v[1](P); W[v[0]]=np.minimum(W[v[0]],d) if v[0] in W else d
                nm=list(W); D=np.stack([W[n] for n in nm],1); D=D-D.min(1,keepdims=True); X=np.exp(-np.maximum(D,0)/p.peso); 
                if p.soma: X=p.soma(P,nm,X)
                if X.shape[1]>4: c=np.sort(X,1)[:,-4][:,None]; X=np.where(X>=c,X,0)
                X/=X.sum(1,keepdims=True)
                for i,n in enumerate(nm):
                    vg=ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
                    for j in np.where(X[:,i]>.004)[0]: vg.add([int(j)+o],float(X[j,i]),'REPLACE')
                for fn,ff in p.formas.items(): formas.setdefault(fn,[]).append((o,ff(P)))
                o+=len(P)
            if formas:
                ob.shape_key_add(name='Basis')
                for fn,l in formas.items():
                    q=ob.shape_key_add(name=fn); q.value=0
                    for o_,P in l:
                        for j,v in enumerate(P): q.data[o_+j].co=v
            tri+=2*len(fs)
        os.makedirs(SAIDA,exist_ok=True); bpy.ops.object.select_all(action='SELECT')
        bpy.ops.export_scene.gltf(filepath=f'{SAIDA}/{s.nome}.glb',export_format='GLB',export_yup=True,export_apply=False,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_tangents=True,export_animations=False,export_skins=True,export_morph=True,export_morph_normal=False,export_morph_tangent=False,export_def_bones=False,export_rest_position_armature=True)
        print(f'MODELO {s.nome}: {tri} tri, {len(s.partes)} partes, {len(s.ossos)} ossos')
        if foto: fotografa(s,foto)
CORES={}
def fotografa(s,arq,vistas=((-20,8,1.),(0,2,.33),(-90,5,1.),(-38,4,.33)),alvo=None):
    """retrato rápido em Cycles: corpo de frente, rosto, lado, rosto em três quartos"""
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=14; sc.cycles.use_denoising=False; sc.cycles.device='CPU'; sc.render.resolution_x=520; sc.render.resolution_y=760; sc.view_settings.view_transform='AgX'
    for m in bpy.data.materials:
        h=CORES.get(m.name,'888888'); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
        if b: b.inputs['Base Color'].default_value=[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)]+[1]; b.inputs['Roughness'].default_value=.55 if 'olho' not in m.name else .1
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.12,.15,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.6
    vs=np.concatenate([p.V for p in s.partes]); lo,hi=vs.min(0),vs.max(0); alt=hi[2]-lo[2]; cab=alvo or getattr(s,'rosto',(0,0,hi[2]-.12))
    for e,pos,tam in((130,(-1.4,-2.2,2.4),.6),(60,(1.8,1.6,2.2),.5)):
        l=bpy.data.lights.new('l','AREA'); l.energy=e*alt*alt/2; l.size=tam*alt; o=bpy.data.objects.new('l',l); o.location=V(pos)*alt*.8; sc.collection.objects.link(o); o.rotation_euler=(V((0,0,alt*.6))-o.location).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.cameras.new('c'); oc=bpy.data.objects.new('c',c); sc.collection.objects.link(oc); sc.camera=oc; c.type='ORTHO'
    for i,(az,el,z) in enumerate(vistas):
        a=V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2)) if z>=1 else V(cab); d=V((math.sin(math.radians(az)),-math.cos(math.radians(az)),math.tan(math.radians(el)))).normalized(); oc.location=a+d*6; oc.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.ortho_scale=max(alt,(hi[0]-lo[0])*1.35)*1.08 if z>=1 else getattr(s,'zoom',.42)
        sc.render.filepath=f'{arq}_{i}.png'; bpy.ops.render.render(write_still=True)
