"""Kit de modelagem de Carrow Rock. Tudo é montado peça por peça, com chanfro.
Frente dos modelos = -Y no Blender (= +Z no Godot). Cor de vértice: R tom da peça, G quina gasta, B exposto à chuva, A oclusão."""
import bpy, bmesh, math, random, os
from mathutils import Vector as V, Matrix as M, noise
from mathutils.bvhtree import BVHTree
SAIDA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','modelos')
rad=math.radians

class Peca:
    def __init__(s,nome,semente=1):
        s.nome=nome; s.r=random.Random(semente); s.v=[]; s.f=[]; s.uv=[]; s.c=[]; s.mat=[]; s.mats=[]; s.cv=[]; s.cf=[]; s.base=M.Identity(4); s.formas={} # formas: nome -> {vértice: posição nova}
    def g(s,a,b): return s.r.uniform(a,b)
    def _m(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def malha(s,verts,faces,mat,uvs=None,tom=None,gasto=None,T=None):
        """verts locais; uvs/gasto por canto (lista de listas)"""
        T=s.base@(T or M.Identity(4)); b=len(s.v); tom=s.g(0,1) if tom is None else tom; k=s._m(mat); s.v+=[T@V(p) for p in verts]
        for i,f in enumerate(faces):
            s.f.append([b+x for x in f]); s.mat.append(k); s.uv.append(uvs[i] if uvs else [(0,0)]*len(f)); s.c.append([(tom,(gasto[i][j] if gasto else 0)) for j in range(len(f))])
    def _bm(s,bm,mat,T,uvf,tom=None,chanfro=0,seg=1):
        novos=set()
        if chanfro>0:
            es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>rad(28)]
            o=bmesh.ops.bevel(bm,geom=es,offset=chanfro,offset_type='OFFSET',segments=seg,profile=.6,affect='EDGES',clamp_overlap=True); novos=set(o['faces'])
        bm.normal_update(); bm.verts.index_update()
        s.malha([v.co.copy() for v in bm.verts],[[l.vert.index for l in f.loops] for f in bm.faces],mat,[[uvf(l.vert.co,f.normal) for l in f.loops] for f in bm.faces],tom,[[1. if f in novos else 0.]*len(f.loops) for f in bm.faces],T); bm.free()
    def _uvcaixa(s,d):
        o=(s.g(0,9),s.g(0,9)); ordem=sorted(range(3),key=lambda i:-d[i])
        def uv(p,n):
            e=max(range(3),key=lambda i:abs(n[i])); a=[i for i in ordem if i!=e]; return (p[a[0]]+o[0],p[a[1]]+o[1])
        return uv
    def caixa(s,d,p=(0,0,0),rot=(0,0,0),mat='madeira',ch=.012,torto=0.,tom=None,col=False,forma=None,seg=1,T=None):
        """d=dimensões, p=centro; forma(v)->v altera os cantos; torto=irregularidade"""
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:
            v.co=V((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
            if torto: v.co+=V((s.g(-torto,torto),s.g(-torto,torto),s.g(-torto,torto)))
            if forma: v.co=V(forma(v.co))
        X=T or (M.Translation(p)@M.LocRotScale(None,__import__('mathutils').Euler([rad(a) for a in rot]),None)); uv=s._uvcaixa(d)
        if col: s.col(d,T=X)
        s._bm(bm,mat,X,uv,tom,min(ch,min(d)*.32),seg)
    def col(s,d,p=(0,0,0),rot=0,T=None):
        X=s.base@(T or (M.Translation(p)@M.Rotation(rad(rot),4,'Z'))); b=len(s.cv)
        s.cv+=[X@V((x*d[0]/2,y*d[1]/2,z*d[2]/2)) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
        s.cf+=[[b+i for i in f] for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    def colf(s,vs,fs,duplo=False):
        b=len(s.cv); s.cv+=[s.base@V(p) for p in vs]; s.cf+=[[b+i for i in f] for f in fs]
        if duplo: s.cf+=[[b+i for i in reversed(f)] for f in fs]
    def torno(s,perfil,n=16,p=(0,0,0),mat='metal',ch=0,a0=0,a1=360,T=None,tom=None,vert=False,fechar=True):
        """gira um perfil [(raio,z)...] em volta de Z"""
        cheio=abs(a1-a0)>=359.9; q=n if cheio else n+1; vs=[]; fs=[]; uv=[]; o=(s.g(0,9),s.g(0,9)); X=T or M.Translation(p); L=[0]
        for a,b in zip(perfil,perfil[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
        for (r,z) in perfil:
            for i in range(q): t=rad(a0+(a1-a0)*i/n); vs.append((r*math.cos(t),r*math.sin(t),z))
        rm=max(r for r,_ in perfil)
        for j in range(len(perfil)-1):
            for i in range(n):
                a=j*q+i; b=j*q+(i+1)%q; c=a+q; d=b+q; w=rad(a1-a0)*rm/n
                if perfil[j][0]<1e-5: fs.append([a,d,c]); k=[(i,j),(i+1,j+1),(i,j+1)]
                elif perfil[j+1][0]<1e-5: fs.append([a,b,c]); k=[(i,j),(i+1,j),(i,j+1)]
                else: fs.append([a,b,d,c]); k=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                uv.append([((L[y]+o[0],x*w+o[1]) if vert else (x*w+o[0],L[y]+o[1])) for x,y in k])
        s.malha(vs,fs,mat,uv,tom,None,X)
    def cil(s,r,h,p=(0,0,0),r2=None,n=12,mat='madeira',ch=.012,T=None,rot=(0,0,0),tom=None,torto=0):
        """cilindro com base em p, veio ao longo do comprimento"""
        r2=r if r2 is None else r2; ch=min(ch,r*.4,h*.3); X=T or (M.Translation(p)@M.LocRotScale(None,__import__('mathutils').Euler([rad(a) for a in rot]),None))
        s.torno([(1e-6,0),(r-ch,0),(r,ch),(r2,h-ch),(r2-ch,h),(1e-6,h)],n,mat=mat,T=X,tom=tom,vert=True)
    def entre(s,a,b,r,r2=None,n=8,mat='madeira',**k):
        a=V(a); b=V(b); d=b-a; s.cil(r,d.length,r2=r2,n=n,mat=mat,T=M.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),**k)
    def viga(s,a,b,w,h,mat='madeira',**k):
        """caixa comprida entre dois pontos"""
        a=V(a); b=V(b); d=b-a; s.caixa((w,h,d.length),mat=mat,T=M.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),**k)
    def tubo(s,pts,r,n=8,mat='corda',tom=None):
        """tubo que segue pontos; r pode ser lista"""
        P=[V(p) for p in pts]; R=r if isinstance(r,(list,tuple)) else [r]*len(P); vs=[]; fs=[]; uv=[]; o=s.g(0,9); up=V((0,0,1)); L=0; Ls=[]
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x=(px-t*px.dot(t)) if i else t.cross(up); x=x.normalized() if x.length>.05 else t.cross(V((1,0,0))).normalized(); px=x; y=t.cross(x) # leva o eixo junto, sem torcer
            if i: L+=(p-P[i-1]).length
            Ls.append(L)
            for k in range(n): a=2*math.pi*k/n; vs.append(p+(x*math.cos(a)+y*math.sin(a))*R[i])
        for i in range(len(P)-1):
            for k in range(n):
                a=i*n+k; b=i*n+(k+1)%n; fs.append([a,b,b+n,a+n]); w=2*math.pi*max(R[i],.01)/n; uv.append([(Ls[i]+o,k*w),(Ls[i]+o,(k+1)*w),(Ls[i+1]+o,(k+1)*w),(Ls[i+1]+o,k*w)])
        for j,rev in((0,1),(len(P)-1,0)):
            f=[j*n+k for k in range(n)]; fs.append(f[::-1] if rev else f); uv.append([(0,0)]*n)
        s.malha(vs,fs,mat,uv,tom)
    def quad(s,ps,mat,tom=None,uv=None): s.malha(ps,[[0,1,2,3]],mat,[uv or [(0,0),(1,0),(1,1),(0,1)]],tom)
    # ---- nada voando: peça que não toca em nenhuma outra anda até encostar na mais próxima
    ALCANCE=.13
    def encosta(s,livres=('giz','sulco','chama','filamento','tinta_preta')):
        n=len(s.v); pai=list(range(n))
        def r(a):
            while pai[a]!=a: pai[a]=pai[pai[a]]; a=pai[a]
            return a
        for f in s.f:
            a=r(f[0])
            for v in f[1:]: pai[r(v)]=a
        D={}
        for i,f in enumerate(s.f):
            if not s.mats[s.mat[i]].startswith(livres): D.setdefault(r(f[0]),[]).append(i)
        C=[]
        for F in D.values():
            c=dict(vs=sorted({v for i in F for v in s.f[i]}),F=F); s._medir(c); C.append(c)
        m=len(C); up=list(range(m+1))
        if not m: return
        def q(a):
            while up[a]!=a: up[a]=up[up[a]]; a=up[a]
            return a
        def perto(a,b,al): # menor vetor que leva a até b
            if any(a['lo'][k]>b['hi'][k]+al or b['lo'][k]>a['hi'][k]+al for k in range(3)): return None
            if a['b'].overlap(b['b']): return 0.,V((0,0,0))
            me=None
            for x,y,sg in((a,b,1),(b,a,-1)):
                for p in x['S']:
                    if any(p[k]>y['hi'][k]+al or p[k]<y['lo'][k]-al for k in range(3)): continue
                    h=y['b'].find_nearest(p,me[0] if me else al)
                    if h[0] is not None and (me is None or h[3]<me[0]): me=(h[3],(h[0]-p)*sg)
            return me
        for i in range(m):
            if C[i]['lo'][2]<=.012: up[q(i)]=q(m)
        if all(q(i)!=q(m) for i in range(m)): up[max(range(m),key=lambda i:(C[i]['hi']-C[i]['lo']+V((.01,.01,.01))).length)]=m
        ordem=sorted(range(m),key=lambda i:C[i]['lo'].x)
        for u,i in enumerate(ordem):
            for j in ordem[u+1:]:
                if C[j]['lo'].x>C[i]['hi'].x+.003: break
                if q(i)!=q(j) and perto(C[i],C[j],.003): up[q(i)]=q(j)
        G={}
        for i in range(m): G.setdefault(q(i),[]).append(i)
        preso=G.pop(q(m)); best={g:None for g in G}; novos=preso; andou=0
        while G:
            for g,I in G.items():
                for i in I:
                    for j in novos:
                        d=perto(C[i],C[j],best[g][0] if best[g] else s.ALCANCE)
                        if d and (best[g] is None or d[0]<best[g][0]): best[g]=d
            vivos=[g for g in G if best[g]]
            if not vivos: break
            g=min(vivos,key=lambda g:best[g][0]); d,v=best[g]; I=G.pop(g); best.pop(g)
            if d>1e-5:
                v=v*(1+.002/d); andou+=1
                for i in I:
                    for x in C[i]['vs']: s.v[x]=s.v[x]+v
                    s._medir(C[i])
            novos=I
        for g,I in G.items(): lo=V([min(C[i]['lo'][k] for i in I) for k in range(3)]); hi=V([max(C[i]['hi'][k] for i in I) for k in range(3)]); print(f'MODELO {s.nome}: SOLTO {s.mats[s.mat[C[I[0]]["F"][0]]]} x{len(I)} de {[round(x,2) for x in lo]} a {[round(x,2) for x in hi]}')
        if andou: print(f'MODELO {s.nome}: {andou} grupos encostados')
    def _medir(s,c):
        P=[s.v[v] for v in c['vs']]; k={v:i for i,v in enumerate(c['vs'])}; c['b']=BVHTree.FromPolygons(P,[[k[v] for v in s.f[i]] for i in c['F']]); c['lo']=V([min(p[a] for p in P) for a in range(3)]); c['hi']=V([max(p[a] for p in P) for a in range(3)])
        S=list(P); E=set()
        for i in c['F']:
            f=s.f[i]
            for a,b in zip(f,f[1:]+f[:1]): E.add((min(a,b),max(a,b)))
        for a,b in E: # pontos no meio das arestas longas, senão tábua cruzada com tábua parece solta
            A,B=s.v[a],s.v[b]; t=int((B-A).length/.03)
            if t>1: S+=[A.lerp(B,x/t) for x in range(1,min(t,60))]
        c['S']=S if len(S)<900 else S[::len(S)//600]
    # ---- fechamento
    def salvar(s,ao=20,lods=True,raio=2.2,liso=48,recalc=True,centro_chuva=True):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        if not s.nome.startswith(('mao','relva','junco')): s.encosta()
        bvh=BVHTree.FromPolygons(s.v,s.f); dirs=[]; rr=random.Random(3)
        for i in range(ao):
            z=1-2*(i+.5)/ao; q=math.sqrt(1-z*z); a=i*2.39996; dirs.append(V((q*math.cos(a),q*math.sin(a),z)))
        chuva=[V((.12,.1,1)).normalized(),V((-.25,.18,1)).normalized(),V((.3,-.25,1)).normalized()]
        claro=lambda m: s.mats[m].startswith(('vidro','chama','filamento','brasa'))
        fora=getattr(s,'fora',None); grupos=getattr(s,'grupos',{}); parte_de=lambda m: grupos[s.mats[m]] if s.mats[m] in grupos else '_vidro' if claro(m) else '_fora' if fora and s.mats[m] in fora else '' # '_fora' não recebe a luz ambiente de dentro
        for parte,sel in ((s.nome+x,[i for i,m in enumerate(s.mat) if parte_de(m)==x]) for x in('','_fora','_vidro',*dict.fromkeys(grupos.values()))):
            if sel: s._parte(parte,sel,bvh,dirs,chuva,ao,raio,liso,centro_chuva)
        if s.cf:
            mc=bpy.data.meshes.new('colisao'); mc.from_pydata(s.cv,[],s.cf); oc=bpy.data.objects.new('colisao-colonly',mc); bpy.context.collection.objects.link(oc)
        os.makedirs(SAIDA,exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=f'{SAIDA}/{s.nome}.glb',export_format='GLB',export_apply=not s.formas,export_yup=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_tangents=True,export_animations=False,export_skins=False,export_morph=True,export_morph_normal=True,export_morph_tangent=False)
        print(f'MODELO {s.nome}: {sum(len(f)-2 for f in s.f)} tri, {len(s.mats)} materiais')
    def _parte(s,nome,sel,bvh,dirs,chuva,ao,raio,liso,centro_chuva):
        usados=sorted({v for i in sel for v in s.f[i]}); nv={v:i for i,v in enumerate(usados)}; ms=sorted({s.mat[i] for i in sel})
        me=bpy.data.meshes.new(nome); me.from_pydata([s.v[v] for v in usados],[],[[nv[v] for v in s.f[i]] for i in sel])
        for m in ms: me.materials.append(bpy.data.materials.get(s.mats[m]) or bpy.data.materials.new(s.mats[m]))
        me.polygons.foreach_set('material_index',[ms.index(s.mat[i]) for i in sel]); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[x for i in sel for p in s.uv[i] for x in p]); me.update(); cs=[]
        for pi,p in zip(sel,me.polygons):
            n=p.normal; c=p.center
            for j,li in enumerate(p.loop_indices):
                co=V(me.vertices[me.loops[li].vertex_index].co); o=co.lerp(c,.04)+n*.012; hit=tot=0
                if ao:
                    for d in dirs:
                        w=d.dot(n)
                        if w<=.05: continue
                        tot+=w; h=bvh.ray_cast(o,d,raio)
                        if h[0] is not None: hit+=w*(1-h[3]/raio)
                    if s.nome[:3] not in('mao',) and co.z<1.2 and tot and n.z<.7: hit+=tot*.25*(1-max(co.z,0)/1.2)
                oc=1-(hit/tot if tot else 0); ex=sum(bvh.ray_cast(o+V((0,0,.03)),d,60)[0] is None for d in chuva)/3 if centro_chuva else 1
                if n.z<-.5: ex*=.3
                t,g=s.c[pi][j]; cs+=[t,g,ex,oc]
        col=me.color_attributes.new('Cor','FLOAT_COLOR','CORNER'); col.data.foreach_set('color',cs); me.color_attributes.active_color=col; me.color_attributes.render_color_index=0
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=rad(liso))
        ob=bpy.data.objects.new(nome,me); bpy.context.collection.objects.link(ob); 
        formas={n:{nv[i]:p for i,p in f.items() if i in nv} for n,f in s.formas.items()}
        if any(formas.values()):
            ob.shape_key_add(name='Basis')
            for n,f in formas.items():
                q=ob.shape_key_add(name=n); q.value=0
                for i,p in f.items(): q.data[i].co=p
            return
        w=ob.modifiers.new('n','WEIGHTED_NORMAL'); w.keep_sharp=True; w.weight=60
        if s.formas: d=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); d.name=nome; ob.data=d; d.color_attributes.render_color_index=0 # com formas, o exportador não aplica modificador
