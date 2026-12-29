# Traz um personagem do Meshy para o jogo: malha leve, um mapa só, boca e pálpebras que abrem, o esqueleto e as expressões do Corpo.
# blender -b --python arte/blender/meshy.py -- <nome> <bruto.glb> [rascunho]
import bpy,bmesh,sys,os,math,time,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ)
from meshy_marcas import G
A=sys.argv[sys.argv.index('--')+1:]; n,bruto=A[0],A[1]; RASC='rascunho' in A; g=G[n]; RAIZ=os.path.abspath(AQ+'/../..'); T0=time.time(); TAM=2048 if RASC else 4096
def diz(*a): print(f'[{n} {time.time()-T0:.0f}s]',*a,flush=True)
DED=[f'dedo{i}{k}.{l}' for l in 'ED' for i in(1,2,3,4) for k in 'ABC']; OL=['olho.E','olho.D'] if n=='june' else []
NOMES=['quadril','coluna','peito','pescoco','cabeca']+[a+'.'+l for l in 'ED' for a in('ombro','braco','antebraco','mao','polegar','polegarB','coxa','canela','pe')]+DED+OL
PAI=dict(quadril=None,coluna='quadril',peito='coluna',pescoco='peito',cabeca='pescoco')
for l in 'ED':
    for a,b in(('ombro','peito'),('braco','ombro.'),('antebraco','braco.'),('mao','antebraco.'),('polegar','mao.'),('polegarB','polegar.'),('coxa','quadril'),('canela','coxa.'),('pe','canela.'),('olho','cabeca')): PAI[a+'.'+l]=b+l if b.endswith('.') else b
    for i in(1,2,3,4):
        for k,p in zip('ABC',('mao','A','B')): PAI[f'dedo{i}{k}.{l}']='mao.'+l if k=='A' else f'dedo{i}{p}.{l}'
def liso(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
norm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
# ---- proporção: a June vem com cabeça de boneca e perna curta
def molda(P):
    P=np.array(P,float).reshape(-1,3); 
    if n!='june': return P
    def f(y): return y+.22*(np.interp(y,GY,GI))
    y=P[:,1]; s=1-.09*liso(.945,1.0,y); q=P.copy(); q[:,0]*=s; q[:,2]*=s; h=np.where(y>.955,.955+(y-.955)*.91,y); q[:,1]=f(h); return q*KJ
GY=np.linspace(0,1.4,800); GI=np.cumsum(liso(.08,.16,GY)*(1-liso(.44,.52,GY)))*(GY[1]-GY[0]); KJ=1.
if n=='june': KJ=1.29/molda([[0,1.277,0]])[0,1]
co=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1) # jogo -> blender
def jg(P): P=np.asarray(P); return np.stack([P[:,0],P[:,2],-P[:,1]],1)
def verts(me): a=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def poe(me,P): me.vertices.foreach_set('co',np.asarray(P,'f4').reshape(-1)); me.update()
# ---- 1. o bruto, na altura certa
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=bruto); hi=[o for o in bpy.data.objects if o.type=='MESH'][0]; sc=bpy.context.scene
P=np.array([list(r) for r in np.array(hi.matrix_world)])[:3]; X=verts(hi.data); X=X@P[:,:3].T+P[:,3]; lo,top=X[:,2].min(),X[:,2].max(); X=(X-[0,0,lo])*(g['alt']/(top-lo)); Q=jg(X); Q0=Q.copy()
Q=molda(Q); hi.parent=None; hi.matrix_world.identity(); poe(hi.data,co(Q)); hi.name='alto'
for o in [o for o in bpy.data.objects if o!=hi]: bpy.data.objects.remove(o)
J={k:molda([p])[0] for k,p in g['J'].items()}
faixa=lambda c:molda([[x,y,0] for x,y in c])[:,:2] if len(c) else np.zeros((0,2))
boca=faixa(g['boca']); cima=[faixa(c) for c in g['cima']]; baixo=[faixa(c) for c in g['baixo']]; esc=molda([[0,g['sobr'][1]+.01,0]])[0,1]-molda([[0,g['sobr'][1]-.01,0]])[0,1]; esc/=.02
for lst in(cima,baixo):
    for i,c in enumerate(lst): lst[i]=c[np.argsort(c[:,0])]
yq=molda([[0,g['queixo'],0]])[0,1]; sob=molda([[g['sobr'][0],g['sobr'][1],0]])[0]
# ---- 2. malha leve
low=hi.copy(); low.data=hi.data.copy(); low.name=n; sc.collection.objects.link(low); me=low.data; bm=bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
if n=='june': # a alça de cabelo no cocuruto
    yt=molda([[0,1.2775,0]])[0,1]; vs=[v for v in bm.verts if v.co.z>yt-.0005]; diz('alça',len(vs))
for u in list(bm.loops.layers.uv): bm.loops.layers.uv.remove(u)
bm.to_mesh(me); bm.free(); me.materials.clear(); nf=len(me.polygons); m=low.modifiers.new('d','DECIMATE'); m.ratio=g['tris']/nf; bpy.context.view_layer.objects.active=low; bpy.ops.object.modifier_apply(modifier='d'); diz('leve',nf,'->',len(me.polygons))
bvh=BVHTree.FromPolygons([tuple(p) for p in co(Q)],[tuple(p.vertices) for p in hi.data.polygons])
# ---- 3. esqueleto e pesos, com a malha ainda fechada
def dentro(pol,x,y): # ponto em polígono, sem depender de nada
    r=np.zeros(len(x),bool); a=pol; b=np.roll(pol,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b): c=(y0>y)!=(y1>y); r^=c&(x<(x1-x0)*(y-y0)/np.where(abs(y1-y0)<1e-12,1e-12,y1-y0)+x0)
    return r
conts=[np.concatenate([c,b[::-1][1:-1]]) for c,b in zip(cima,baixo)]; esf=[]
zf=J['cabeca'][2]+.03
for c in conts: # superfície do olho no bruto, e a esfera que melhor a veste
    k=(abs(Q[:,0]-c[:,0].mean())<.05)&(Q[:,2]>zf)&(Q[:,1]>c[:,1].min())&(Q[:,1]<c[:,1].max()); q=Q[k]; q=q[dentro(c.mean(0)+(c-c.mean(0))*.94,q[:,0],q[:,1])]; s=np.linalg.lstsq(np.c_[2*q,np.ones(len(q))],(q**2).sum(1),rcond=None)[0]; ce=s[:3]; R=math.sqrt(s[3]+ce@ce); esf.append((ce,R,q)); diz('olho',np.round(ce,4),'R',round(R,4),'erro',round(float(abs(np.linalg.norm(q-ce,axis=1)-R).max()),5),len(q))
if n=='june':
    lad=max(min(e[1] for e in esf),.030); lad=min(lad,.044); novos=[]
    for ce,R,q in esf: # raio de olho de verdade, encostado no mesmo plano
        m_=q.mean(0); d=norm(m_-ce); d=norm(d*[1,.4,1]); t=np.percentile((q-m_)@d,90); novos.append((m_+d*t-d*lad,lad,q))
    esf=novos; J['olho.E'],J['olho.D']=esf[0][0],esf[1][0]
arm=bpy.data.armatures.new('Armature'); oa=bpy.data.objects.new('Armature',arm); sc.collection.objects.link(oa); bpy.context.view_layer.objects.active=oa; bpy.ops.object.mode_set(mode='EDIT')
fl={'cabeca':np.array([0,.18,0]),'quadril':np.array([0,.06,0])}; Jb={k:co(np.array([v]))[0] for k,v in J.items()}
for b in NOMES:
    f=[m_ for m_ in NOMES if PAI[m_]==b and not m_.startswith('olho')]; a=Jb[b]
    if b in fl: c=a+[0,0,fl[b][1]]
    elif b.startswith('mao'): c=Jb['dedo2A.'+b[-1]]
    elif b.startswith('pe.'): c=a+[0,-.10*J['cabeca'][1]/1.6,-.05*J['cabeca'][1]/1.6]
    elif b.startswith('olho'): c=a+[0,-.02,0]
    elif f: c=Jb[f[0]]
    else: c=a+(a-Jb[PAI[b]])*.9
    e=arm.edit_bones.new(b); e.head=a; e.tail=c if np.linalg.norm(c-a)>.004 else a+[0,-.03,0]; e.roll=0; e.parent=arm.edit_bones[PAI[b]] if PAI[b] else None
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.bones: b.use_deform=not b.name.startswith('olho')
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); oa.select_set(True); bpy.context.view_layer.objects.active=oa; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); diz('pesos',len(low.vertex_groups))
def pesos(o):
    W=np.zeros((len(o.data.vertices),len(NOMES))); ix={vg.index:NOMES.index(vg.name) for vg in o.vertex_groups}
    for v in o.data.vertices:
        for x in v.groups: W[v.index,ix[x.group]]=x.weight
    return W
# ---- 4. rosto fino onde mexe, e os cortes da boca e do olho
bm=bmesh.new(); bm.from_mesh(me); Bz=lambda p:-p.y
def perto(f,cx,cy,rx,ry): c=f.calc_center_median(); return -c.y>zf and abs(c.x-cx)<rx and abs(c.z-cy)<ry and f.normal.y<.3
areas=[]
if len(boca): areas.append((0,boca[:,1].mean(),abs(boca[:,0]).max()+.012,.020))
for c in conts: areas.append((c[:,0].mean(),c[:,1].mean(),np.ptp(c[:,0])/2+.008,np.ptp(c[:,1])/2+.013))
for passo in range(4):
    es=set()
    for f in bm.faces:
        if any(perto(f,*a) for a in areas): es.update(e for e in f.edges if e.calc_length()>(.0022 if n!='june' else .0026))
    if not es: break
    bmesh.ops.subdivide_edges(bm,edges=list(es),cuts=1,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
for v in bm.verts:
    if any(-v.co.y>zf and abs(v.co.x-a[0])<a[2]+.004 and abs(v.co.z-a[1])<a[3]+.004 for a in areas): r=bvh.find_nearest(v.co,.01); v.co=r[0] if r[0] is not None else v.co
def corta(L,fecha):
    L=[V((x,0,y)) for x,y in L]; pr=[(L[i],L[(i+1)%len(L)]) for i in range(len(L) if fecha else len(L)-1)]
    for a,b in pr:
        d=b-a; no=V((-d.z,0,d.x)).normalized(); x0,x1=min(a.x,b.x)-1e-5,max(a.x,b.x)+1e-5; y0,y1=min(a.z,b.z)-1e-5,max(a.z,b.z)+1e-5
        fs=[f for f in bm.faces if -f.verts[0].co.y>zf and min(v.co.x for v in f.verts)<=x1 and max(v.co.x for v in f.verts)>=x0 and min(v.co.z for v in f.verts)<=y1 and max(v.co.z for v in f.verts)>=y0 and f.normal.y<.35]
        bmesh.ops.bisect_plane(bm,geom=list({e for f in fs for e in f.edges}|{v for f in fs for v in f.verts})+fs,dist=1e-5,plane_co=a,plane_no=no)
    def em(p):
        for a,b in pr:
            d=b-a; L2=d.length_squared; t=max(0,min(1,((p.x-a.x)*d.x+(p.z-a.z)*d.z)/L2)); q=a+d*t
            if abs(q.x-p.x)<3e-5 and abs(q.z-p.z)<3e-5: return True
        return False
    return [e for e in bm.edges if all(-v.co.y>zf and em(v.co) for v in e.verts) and any(f.normal.y<.35 for f in e.link_faces)]
def curva(c,k=26): # passa liso pelos pontos
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; u=np.linspace(0,t[-1],k); 
    m_=np.gradient(c,t,axis=0); i=np.clip(np.searchsorted(t,u,'right')-1,0,len(t)-2); h=(t[i+1]-t[i])[:,None]; s=((u-t[i])[:,None])/h; return (2*s**3-3*s**2+1)*c[i]+(s**3-2*s**2+s)*h*m_[i]+(-2*s**3+3*s**2)*c[i+1]+(s**3-s**2)*h*m_[i+1]
if len(boca):
    boca=curva(boca,24); ar=corta(boca,False); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]); bmesh.ops.split_edges(bm,edges=[e for e in ar if e.is_valid]); diz('boca',len(ar))
if n=='june':
    for c,cc,bb in zip(range(2),cima,baixo):
        a=curva(cc,30); b=curva(bb,26); pol=np.concatenate([a,b[::-1][1:-1]]); conts[c]=pol; cima[c]=a; baixo[c]=b; corta(pol,True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        fs=[f for f in bm.faces if -f.verts[0].co.y>zf and f.normal.y<.35]; cs=np.array([f.calc_center_median() for f in fs]); k=dentro(pol,cs[:,0],cs[:,2]); bmesh.ops.delete(bm,geom=[f for f,x in zip(fs,k) if x],context='FACES'); diz('olho aberto',int(k.sum()))
else:
    for c in range(len(cima)): cima[c]=curva(cima[c],24); baixo[c]=curva(baixo[c],24)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
if areas: bmesh.ops.dissolve_degenerate(bm,dist=2.2e-4,edges=[e for e in bm.edges if -e.verts[0].co.y>zf]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
if n=='june':
    zt=yt
    fora=[f for f in bm.faces if max(v.co.z for v in f.verts)>zt+.0015]; bmesh.ops.delete(bm,geom=fora,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    be=[e for e in bm.edges if e.is_boundary and e.verts[0].co.z>zt-.03]; bmesh.ops.holes_fill(bm,edges=be,sides=0); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]); diz('alça tirada',len(fora),len(be))
bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
# ---- 5. mapa novo, com o rosto maior, e a passada de cor, relevo e aspereza
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active=low; mt=bpy.data.materials.new('meshy_'+n); me.materials.append(mt); me.uv_layers.new(name='UVMap')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0,area_weight=0.,correct_aspect=True,scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); lv=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',lv); PL=jg(verts(me)); ls=np.array([p.loop_start for p in me.polygons]); cf=PL[lv[ls[:,None]+np.arange(3)]].mean(1); rosto=(cf[:,1]>yq-.02)&(cf[:,2]>zf-.03)&(abs(cf[:,0])<g['larg']*esc*1.1)
from collections import defaultdict
chave=np.round(uv,6); pai=np.arange(len(me.polygons)); d=defaultdict(list)
for f in range(len(me.polygons)):
    for k in range(3): d[(lv[ls[f]+k],chave[ls[f]+k][0],chave[ls[f]+k][1])].append(f)
def raiz(a):
    while pai[a]!=a: pai[a]=pai[pai[a]]; a=pai[a]
    return a
for fs in d.values():
    for f in fs[1:]: pai[raiz(f)]=raiz(fs[0])
R_=np.array([raiz(f) for f in range(len(pai))]); 
for r in np.unique(R_):
    k=np.where(R_==r)[0]; s=1+1.35*rosto[k].mean(); 
    if s>1.05: li=(ls[k][:,None]+np.arange(3)).ravel(); uv[li]*=s
me.uv_layers[0].data.foreach_set('uv',uv.reshape(-1)); diz('ilhas',len(np.unique(R_)))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0022,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); diz('mapa pronto')
sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.device='CPU'; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.006; b.max_ray_distance=.014; b.margin=10; b.use_clear=True
nt=mt.node_tree or None; mt.use_nodes=True; nt=mt.node_tree; no=nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active=no
hm=hi.data.materials[0]; ht=hm.node_tree; bs=[x for x in ht.nodes if x.type=='BSDF_PRINCIPLED'][0]; out=[x for x in ht.nodes if x.type=='OUTPUT_MATERIAL'][0]; em=ht.nodes.new('ShaderNodeEmission')
def assa(nome,tipo,fonte=None,cor=False):
    im=bpy.data.images.new(nome,TAM,TAM,alpha=False,float_buffer=False); im.colorspace_settings.name='sRGB' if cor else 'Non-Color'; no.image=im
    if fonte is not None: [ht.links.remove(l) for l in list(em.inputs['Color'].links)]; ht.links.new(fonte,em.inputs['Color']); ht.links.new(em.outputs[0],out.inputs['Surface'])
    else: ht.links.new(bs.outputs[0],out.inputs['Surface'])
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active=low; bpy.ops.object.bake(type=tipo); a=np.empty(TAM*TAM*4,'f4'); im.pixels.foreach_get(a); diz('assou',nome); return a.reshape(TAM,TAM,4)
cor=assa('cor','EMIT',bs.inputs['Base Color'].links[0].from_socket,True); rl=bs.inputs['Roughness'].links; rug=assa('rug','EMIT',rl[0].from_socket)[:,:,0] if rl else np.full((TAM,TAM),.85); nor=assa('nor','NORMAL')
# ---- 6. grava para a etapa seguinte
W=pesos(low); np.savez(os.path.expanduser(f'~/.cache/keepthelight_oficina/meshy/meio_{n}.npz'),P=jg(verts(me)),F=np.array([list(p.vertices) for p in me.polygons]),UV=uv if False else np.array([list(u.uv) for u in me.uv_layers[0].data]),W=W,NOMES=NOMES,PAI=[PAI[x] or '' for x in NOMES],J=np.array([J[x] for x in NOMES]),cor=(np.clip(cor[:,:,:3],0,1)*255+.5).astype('u1'),rug=(np.clip(rug,0,1)*255+.5).astype('u1'),nor=(np.clip(nor[:,:,:3],0,1)*255+.5).astype('u1'),boca=boca,cima=np.array(cima),baixo=np.array(baixo),esf=np.array([[*e[0],e[1]] for e in esf]),olhos=np.array([e[2][np.linspace(0,len(e[2])-1,3000).astype(int)] for e in esf]) if esf else np.zeros((0,3000,3)),sob=sob,yq=yq,esc=esc,zf=zf,larg=g['larg'],KJ=KJ)
diz('pronto',len(me.vertices),len(me.polygons))
