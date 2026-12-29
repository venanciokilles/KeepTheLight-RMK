"""Procura coisa voando. Uso: blender -b --python arte/blender/voando.py -- pecas modelo.glb...   |   -- mundo lugares.json
pecas: dentro de cada modelo, pedaços que não encostam em nada. mundo: objetos do mapa que não encostam no chão nem em outro objeto."""
import bpy,sys,json,os,math,numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); arg=sys.argv[sys.argv.index('--')+1:]
def ler(arq):
    """vértices soldados (eixos do Godot: y para cima), triângulos e material"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=arq); vs=[]; fs=[]; mt=[]; idx={}
    for o in bpy.data.objects:
        if o.type!='MESH' or 'colonly' in o.name or 'colisao' in o.name: continue
        w=o.matrix_world; P=[w@v.co for v in o.data.vertices]; mapa=[]
        for p in P:
            q=(round(p.x,4),round(p.z,4),round(-p.y,4)); mapa.append(idx.setdefault(q,len(idx)))
        ms=[m.name if m else '' for m in o.data.materials]
        for p in o.data.polygons: fs.append([mapa[v] for v in p.vertices]); mt.append(ms[p.material_index] if ms else '')
    vs=list(idx); return np.array(vs,float),fs,mt
def grupos(n,fs):
    pai=list(range(n))
    def r(a):
        while pai[a]!=a: pai[a]=pai[pai[a]]; a=pai[a]
        return a
    for f in fs:
        a=r(f[0])
        for v in f[1:]: pai[r(v)]=a
    return [r(i) for i in range(n)]
def pecas(arq,tol=.008):
    vs,fs,mt=ler(arq); nome=os.path.basename(arq)[:-4]; g=grupos(len(vs),fs); C={}
    for i,f in enumerate(fs): C.setdefault(g[f[0]],[]).append(i)
    L=[]
    for k,F in C.items():
        us=sorted({v for i in F for v in fs[i]}); q={v:n for n,v in enumerate(us)}; P=vs[us]; ar={(min(a,b),max(a,b)) for i in F for a,b in zip(fs[i],fs[i][1:]+fs[i][:1])}; ex=[vs[a]+(vs[b]-vs[a])*x/t for a,b in ar for t in[min(60,int(np.linalg.norm(vs[b]-vs[a])/.03))] for x in range(1,t)]; L.append(dict(P=np.vstack([P,ex]) if ex else P,b=BVHTree.FromPolygons([V(p) for p in P],[[q[v] for v in fs[i]] for i in F]),lo=P.min(0),hi=P.max(0),m=mt[F[0]]))
    n=len(L); LO=np.array([c['lo'] for c in L]); HI=np.array([c['hi'] for c in L]); pai=list(range(n+1))
    def r(a):
        while pai[a]!=a: pai[a]=pai[pai[a]]; a=pai[a]
        return a
    def dist(a,b):
        if a['b'].overlap(b['b']): return 0
        def d(x,y):
            P=x['P']; k=(P>=y['lo']-.05).all(1)&(P<=y['hi']+.05).all(1); m=9
            for p in P[k][:1500]: m=min(m,y['b'].find_nearest(V(p),.05)[3] or 9 if y['b'].find_nearest(V(p),.05)[0] else 9)
            return m
        return min(d(a,b),d(b,a))
    chao=[c['lo'][1]<=.012 for c in L]
    if not any(chao): chao[int(np.argmax([np.prod(c['hi']-c['lo']+.01) for c in L]))]=True
    for i in range(n):
        if chao[i]: pai[r(i)]=r(n)
    for i in range(n):
        for j in np.where((LO<=HI[i]+tol).all(1)&(HI>=LO[i]-tol).all(1))[0]:
            if j>i and r(i)!=r(j) and dist(L[i],L[j])<=tol: pai[r(i)]=r(j)
    S={}
    for i in range(n):
        if r(i)!=r(n): S.setdefault(r(i),[]).append(i)
    preso=[c for i,c in enumerate(L) if r(i)==r(n)]
    for k,I in S.items():
        lo=LO[I].min(0); hi=HI[I].max(0); d=9.
        for c in preso:
            if (c['lo']<=hi+.4).all() and (c['hi']>=lo-.4).all():
                for i in I:
                    for p in L[i]['P'][::max(1,len(L[i]['P'])//60)]:
                        q=c['b'].find_nearest(V(p),.4)
                        if q[0]: d=min(d,q[3])
        print(f"PECA {nome}: {L[I[0]]['m']} x{len(I)} centro {np.round((lo+hi)/2,2).tolist()} tam {np.round(hi-lo,3).tolist()} vao {'>0.4' if d>1 else round(d,3)}")
    print(f'FEITO {nome}: {n} pecas, {len(S)} soltas')
def mundo(arq):
    D=json.load(open(arq)); H=np.fromfile(R+'/mundo/alturas.bin','<f4').reshape(401,401); LADO=320
    def alt(P):
        u=np.clip((P[:,0]/LADO+.5)*400,0,399.99); v=np.clip((P[:,2]/LADO+.5)*400,0,399.99); i=u.astype(int); j=v.astype(int); a=u-i; b=v-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
    G={}; I=[]
    for o in D:
        a=o['arq']
        if a not in G: vs,fs,mt=ler(R+a.replace('res:/','')); G[a]=(vs,BVHTree.FromPolygons([V(p) for p in vs],fs))
        T=M(o['t']); vs=G[a][0]; A=np.array(T); P=vs@A[:3,:3].T+A[:3,3]; I.append(dict(o=o,P=P,T=T,inv=T.inverted(),b=G[a][1],lo=P.min(0),hi=P.max(0),e=T.to_scale().x))
    LO=np.array([c['lo'] for c in I]); HI=np.array([c['hi'] for c in I]); ruim=0
    for i,c in enumerate(I):
        P=c['P']; f=P[:,1]-alt(P); chao=f.min(); nome=os.path.basename(c['o']['arq'])[:-4]
        # quanto da base, a faixa mais baixa do modelo, está fora do chão
        l=G[c['o']['arq']][0]; base=l[:,1]<l[:,1].min()+.05*max(1,1/c['e']); vb=f[base].max(); d=9.
        if chao>.0 or vb>.05:
            for j in np.where((LO<=HI[i]+.3).all(1)&(HI>=LO[i]-.3).all(1))[0]:
                if j==i or I[j]['o'].get('grupo')==c['o'].get('grupo')!=None: continue
                y=I[j]; Q=P[(P>=y['lo']-.3).all(1)&(P<=y['hi']+.3).all(1)]; Q=Q[np.argsort(Q[:,1])][:900]
                for p in Q:
                    r=y['b'].find_nearest(y['inv']@V(p),.3/y['e'])
                    if r[0]: d=min(d,r[3]*y['e'])
                    if d<.002: break
        if chao>.012 and d>.012:
            ruim+=1; q=9. # quanto precisa descer até o primeiro apoio logo abaixo
            for j in np.where((LO<=HI[i]+.02).all(1)&(HI>=LO[i]-.9).all(1))[0]:
                if j==i: continue
                y=I[j]; dn=(y['inv'].to_3x3()@V((0,-1,0))).normalized()
                for p in P[P[:,1]<P[:,1].min()+.02][:400]:
                    r=y['b'].ray_cast(y['inv']@V((p[0],p[1]+.0005,p[2])),dn,2.)
                    if r[0]: q=min(q,r[3]*y['e'])
            print(f"VOA {c['o']['nome']} ({nome}) em {np.round(A_(c),2)} acima do chao {chao:.3f}, apoio mais perto {'-' if d>1 else round(d,3)}, descer {round(min(q,chao),3)}")
        elif chao<=.012 and vb>.06 and d>.012 and nome[:5]!='pedra': ruim+=1; print(f"BEIRA {c['o']['nome']} ({nome}) em {np.round(A_(c),2)} um lado fica {vb:.2f} fora do chao")
        elif nome[:5]=='pedra' and chao>-.06: ruim+=1; print(f"PEDRA {c['o']['nome']} ({nome}) em {np.round(A_(c),2)} so {-chao:.2f} enterrada")
    print(f'FEITO mundo: {len(I)} objetos, {ruim} com problema')
A_=lambda c: np.array(c['T'])[:3,3]
if arg[0]=='pecas':
    for a in arg[1:]: pecas(a)
else: mundo(arg[1])
