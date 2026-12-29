"""Costura e cabelo: pano que nasce em volta do corpo e cai com a gravidade; fios em tiras finas."""
import bpy,bmesh,math,random
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from boneco import malha,une,tira,cap,elip,linha,rosca,caixa,norm,ruido,fbm,A
def arv(P,F): return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(i) for i in f) for f in F])
def dist(bvh,longe=.5):
    """distância com sinal até a pele"""
    def f(P):
        s=P.shape[:-1]; o=np.empty(int(np.prod(s))); g=bvh.find_nearest
        for i,p in enumerate(P.reshape(-1,3).tolist()):
            q=g(p,longe)
            if q[0] is None: o[i]=longe; continue
            l,n=q[0],q[1]; d=q[3]; o[i]=d if (p[0]-l[0])*n[0]+(p[1]-l[1])*n[1]+(p[2]-l[2])*n[2]>=0 else -d
        return o.reshape(s)
    return f
class Pano:
    """superfície aberta: vértices, faces, uv por canto"""
    def __init__(s,P,F,UV=None): s.P=np.asarray(P,float); s.F=[list(map(int,f)) for f in F]; s.UV=UV
def limpa(P,F):
    u=sorted({i for f in F for i in f}); m={a:b for b,a in enumerate(u)}; return P[u],[[m[i] for i in f] for f in F],u
def molda(campo,lo,hi,h,cortes):
    """superfície de um campo, aberta por planos: cortes = [(ponto, normal para fora, condição)]"""
    P,F,N=malha(campo,lo,hi,h); bm=bmesh.new(); vs=[bm.verts.new(p) for p in P]; bm.verts.ensure_lookup_table()
    for f in F:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    for p,n,cond in cortes:
        fs=[f for f in bm.faces if cond(f.calc_center_median())]; ge=list({v for f in fs for v in f.verts})+list({e for f in fs for e in f.edges})+fs
        bmesh.ops.bisect_plane(bm,geom=ge,dist=h*.12,plane_co=V(p),plane_no=V(n).normalized(),clear_outer=True)
    # só o maior pedaço
    bm.verts.ensure_lookup_table(); vis=set(); melhor=[]
    for v in bm.verts:
        if v in vis: continue
        g=[v];vis.add(v)
        for a in g:
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in vis: vis.add(b); g.append(b)
        if len(g)>len(melhor): melhor=g
    m=set(melhor); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in m],context='VERTS'); bm.verts.index_update(); P=np.array([v.co[:] for v in bm.verts]); F=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); return Pano(P,F)
def simula(pano,corpos,quadros=34,cresce=.03,rijo=15.,dobra=.5,peso=.35,preso=None,folga=.003,grav=1.,auto=False):
    """deixa cair sobre o corpo; `preso`: 0..1 por ponto (gola, cós)"""
    sc=bpy.context.scene; cols=[]
    for P,F in corpos:
        me=bpy.data.meshes.new('c'); me.from_pydata([tuple(p) for p in P],[],F); o=bpy.data.objects.new('c',me); sc.collection.objects.link(o); m=o.modifiers.new('col','COLLISION'); o.collision.thickness_outer=folga; o.collision.cloth_friction=12; o.collision.damping=.6; cols.append(o)
    me=bpy.data.meshes.new('p'); me.from_pydata([tuple(p) for p in pano.P],[],pano.F); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o)
    m=o.modifiers.new('pano','CLOTH'); c=m.settings; c.quality=6; c.mass=peso; c.tension_stiffness=c.compression_stiffness=rijo; c.shear_stiffness=rijo*.4; c.bending_stiffness=dobra; c.tension_damping=c.compression_damping=8; c.bending_damping=1.; c.air_damping=4.; c.shrink_min=-cresce; c.effector_weights.gravity=grav; m.collision_settings.distance_min=.003; m.collision_settings.collision_quality=3; m.collision_settings.use_self_collision=auto; m.collision_settings.self_distance_min=.003
    if preso is not None:
        g=o.vertex_groups.new(name='preso')
        for i,w in enumerate(preso):
            if w>.01: g.add([i],float(w),'REPLACE')
        c.vertex_group_mass='preso'; c.pin_stiffness=1.
    m.point_cache.frame_start=1; m.point_cache.frame_end=quadros+2; sc.gravity=(0,0,-9.81)
    for f in range(1,quadros+1): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); P=np.empty(len(q.vertices)*3); q.vertices.foreach_get('co',P); e.to_mesh_clear(); P=P.reshape(-1,3); sc.frame_set(1)
    for x in cols+[o]: bpy.data.objects.remove(x)
    if not np.isfinite(P).all(): print('pano explodiu; fica o molde'); return pano
    return Pano(P,pano.F)
def borda(F):
    from collections import Counter
    c=Counter(tuple(sorted((f[i],f[i-1]))) for f in F for i in range(len(f))); return [e for e,k in c.items() if k==1]
def alisa(P,F,n=2,k=.5,fixo=None,lados=True):
    ar=np.array(sorted({tuple(sorted((f[i],f[i-1]))) for f in F for i in range(len(f))})); P=P.copy(); g=np.zeros(len(P)); np.add.at(g,ar[:,0],1); np.add.at(g,ar[:,1],1)
    for _ in range(n): s=np.zeros_like(P); np.add.at(s,ar[:,0],P[ar[:,1]]); np.add.at(s,ar[:,1],P[ar[:,0]]); q=P+(s/np.maximum(g,1).reshape((-1,)+(1,)*(P.ndim-1))-P)*k; P=q if fixo is None else np.where(fixo[:,None],P,q)
    return P
def refina(pano,sub=1,grosso=.004):
    """arredonda e dá espessura"""
    me=bpy.data.meshes.new('r'); me.from_pydata([tuple(p) for p in pano.P],[],pano.F); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o)
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=sub
    if grosso: m=o.modifiers.new('e','SOLIDIFY'); m.thickness=grosso; m.offset=-1.; m.use_rim=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); P=np.array([v.co[:] for v in q.vertices]); F=[list(f.vertices) for f in q.polygons]; e.to_mesh_clear(); bpy.data.objects.remove(o); return Pano(P,F)
def uv_tubo(P,F,partes):
    """trama que acompanha o corte: cada parte = (condição(centro), origem, eixo, frente); u dá a volta, v corre ao longo; em metros"""
    C=np.array([P[f].mean(0) for f in F]); dono=np.zeros(len(F),int)
    for i,(cond,*_) in enumerate(partes): dono[[cond(c) for c in C]]=i
    uv=[]
    for f,d,c in zip(F,dono,C):
        _,o,ei,fr=partes[d][:4]; ei=norm(A(*ei)); fr=norm(A(*fr)-ei*(A(*fr)@ei)); la=np.cross(ei,fr); q=P[f]-A(*o); r=max(np.linalg.norm((c-A(*o))-ei*((c-A(*o))@ei)),.02); a0=math.atan2((c-A(*o))@la,(c-A(*o))@fr); a=np.arctan2(q@la,q@fr); a=a0+(a-a0+math.pi)%(2*math.pi)-math.pi; R=partes[d][4] if len(partes[d])>4 else .12; uv+=[(x*R,y) for x,y in zip(a,q@ei)]
    return np.array(uv)
def grade(nu,nv,f):
    P=np.array([f(u/(nu-1),v/(nv-1)) for v in range(nv) for u in range(nu)]); F=[[v*nu+u,v*nu+u+1,(v+1)*nu+u+1,(v+1)*nu+u] for v in range(nv-1) for u in range(nu-1)]; return P,F
def frente(bvh,x,z,folga,de=(0,-1,0),y0=0.):
    """ponto na frente (ou de lado) do casaco, um pouco para fora"""
    d=V(de).normalized(); o=V((x,y0,z))+d*.8; r=bvh.ray_cast(o,-d,1.6)
    if r[0] is None: return np.array((x,y0-.12,z)),np.array(de)
    n=r[1] if r[1].dot(d)>0 else -r[1]; return np.array(r[0]+n*folga),np.array(n)
# ------------------------------------------------------------------ fios
def tira_de_fio(pts,larg,normal,col,ncol=4):
    """fita que segue os pontos; normal: para onde ela olha"""
    pts=np.asarray(pts,float); n=len(pts); t=norm(np.gradient(pts,axis=0)); la=norm(np.cross(t,np.broadcast_to(np.asarray(normal,float),t.shape))); w=np.asarray(larg)*np.ones(n); P=np.empty((2*n,3)); P[0::2]=pts-la*w[:,None]*.5; P[1::2]=pts+la*w[:,None]*.5
    F=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)]; u0=(col+.02)/ncol;u1=(col+.98)/ncol; v=np.linspace(1,0,n); return P,F,[c for i in range(n-1) for c in((u0,v[i]),(u1,v[i]),(u1,v[i+1]),(u0,v[i+1]))]
class Fios:
    def __init__(s): s.P=[];s.F=[];s.UV=[];s.raiz=[];s.tom=[];s.n=0
    def mais(s,pts,larg,normal,col,raiz,tom): P,F,U=tira_de_fio(pts,larg,normal,col); s.P.append(P); s.F+=[[i+s.n for i in f] for f in F]; s.UV+=U; s.raiz+=[raiz]*len(P); s.tom+=[tom]*len(P); s.n+=len(P)
    def fim(s): return np.concatenate(s.P),s.F,np.array(s.UV),np.array(s.raiz),np.array(s.tom)
def sorteia(P,F,cond,n,rnd):
    """n pontos espalhados por igual nas faces que passam; devolve ponto, normal e vértices de origem"""
    r=np.random.default_rng(rnd); T=np.array([t for f in F for t in((f[0],f[1],f[2]),(f[0],f[2],f[-1])) if len(f)>=3 and t[1]!=t[2]]); C=P[T].mean(1); T=T[np.array([bool(cond(c)) for c in C])]; a=P[T]; cr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); ar=np.linalg.norm(cr,axis=1); k=r.choice(len(T),n*6,p=ar/ar.sum()); u=r.random((len(k),2)); u=np.where(u.sum(1,keepdims=True)>1,1-u,u); w=np.c_[1-u.sum(1),u]; X=(P[T[k]]*w[...,None]).sum(1); N=norm(cr[k])
    sel=[]; dm=math.sqrt(ar.sum()/n)*.72; g={} # afasta as raízes
    for i,x in enumerate(X):
        c=tuple((x//dm).astype(int)); ok=True
        for d in np.ndindex(3,3,3):
            for j in g.get((c[0]+d[0]-1,c[1]+d[1]-1,c[2]+d[2]-1),()):
                if np.sum((X[j]-x)**2)<dm*dm: ok=False;break
            if not ok: break
        if ok: sel.append(i); g.setdefault(c,[]).append(i)
        if len(sel)>=n: break
    return X[sel],N[sel],T[k[sel]][:,0]
def fio_solto(x,n,dir0,comp,passos,cabeca,afasta,cai=1.,onda=0.,r=None,cola=.6):
    """fio que sai da pele, tomba e escorre por cima da cabeça sem atravessar"""
    pts=[x-n*.002]; d=norm(dir0); h=comp/passos; fase=r.uniform(0,6) if r is not None else 0
    for i in range(passos):
        d=norm(d+A(0,0,-1)*cai*(.10+.35*i/passos)); p=pts[-1]+d*h; q=cabeca.find_nearest(V(p),.3)
        if q[0] is not None:
            nn=np.array(q[1]); f=(p-np.array(q[0]))@nn; al=afasta*(min(1,(i+1)/2.5))
            if f<al: p=p+nn*(al-f); d=norm(p-pts[-1])
            elif i<passos*.55: p=p-nn*(f-al)*cola*.35
        if onda: p=p+norm(np.cross(d,n)+1e-6)*math.sin(fase+i*1.3)*onda
        pts.append(p)
    return np.array(pts)
