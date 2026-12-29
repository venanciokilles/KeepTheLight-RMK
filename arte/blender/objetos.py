"""Natureza, cercas, objetos soltos e o que Ellis segura. Uso: blender -b --factory-startup --python arte/blender/objetos.py [-- nome ...]"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from estruturas import *
from estruturas import MODELOS as _E
O={}
def objeto(f): O[f.__name__]=f; return f

# ---------- rochas: esfera talhada por planos, com fendas de cunha do mar
def rocha(nome,sem,esc,planos=15,chato=1.):
    k=Peca(nome,sem); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1.); off=V((sem*7.1,sem*3.3,0))
    P=[(V((k.g(-1,1),k.g(-1,1),k.g(-.7,1))).normalized(),k.g(.5,.86)) for _ in range(planos)]; F=[(V((k.g(-1,1),k.g(-1,1),k.g(-.25,.25))).normalized(),k.g(-.35,.35)) for _ in range(2)]
    for v in bm.verts:
        c=v.co*(1+.22*noise.noise(v.co*1.1+off))
        for n,d in P:
            e=c.dot(n)-d
            if e>0: c-=n*e*.93
        for n,d in F: # fendas
            t=abs(c.dot(n)-d+.05*noise.noise(c*3+off)); 
            if t<.055: c*=1-.13*(1-t/.055)
        c+=c.normalized()*(.035*noise.noise(c*3.7+off)+.014*noise.noise(c*9+off)); v.co=V((c.x*esc[0],c.y*esc[1],c.z*esc[2]*chato))
    me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('t',me); bpy.context.collection.objects.link(o); x_=o.modifiers.new('v','REMESH'); x_.mode='VOXEL'; x_.voxel_size=.052*max(esc); x_.use_smooth_shade=False; d=o.modifiers.new('d','DECIMATE'); d.ratio=.40 # refaz a casca: sem isto as quinas dobravam sobre si e viravam lascas pretas
    dg=bpy.context.evaluated_depsgraph_get(); m2=o.evaluated_get(dg).to_mesh(); vs=[v.co.copy() for v in m2.vertices]; fs=[list(p.vertices) for p in m2.polygons]
    k.malha(vs,fs,'rocha',[[(vs[i].x+vs[i].y*.5,vs[i].z+vs[i].y*.5) for i in f] for f in fs],tom=.5)
    # colisão: casco convexo
    b2=bmesh.new(); [b2.verts.new(v) for v in vs[::9]]; h=bmesh.ops.convex_hull(b2,input=b2.verts); bmesh.ops.delete(b2,geom=[g for g in h['geom_interior'] if isinstance(g,bmesh.types.BMVert)],context='VERTS'); bmesh.ops.triangulate(b2,faces=b2.faces); b2.verts.index_update()
    k.colf([v.co.copy() for v in b2.verts],[[v.index for v in f.verts] for f in b2.faces]); b2.free(); k.salvar(liso=38,ao=16,raio=1.2,centro_chuva=False)
for _n,_e in dict(a=(1.2,.9,.8),b=(1.,1.1,1.05),c=(1.5,.8,.6),d=(.8,.9,1.3),e=(1.3,1.2,.7),f=(.9,.7,.75)).items(): O['pedra_'+_n]=(lambda n=_n,e=_e: rocha('pedra_'+n,ord(n)-90,e))
O['pedra_chata']=lambda: rocha('pedra_chata',33,(1.55,1.15,.62),10)

# ---------- formas macias: anéis costurados, cada anel com sua própria cintura
def costura(k,A,mat,tampas=True,vu=(1,1)):
    """A: anéis de pontos (mesmo número). mat: nome, ou função(anel) -> nome"""
    n=len(A[0]); ms={}; vs=[p for a in A for p in a]; L=[0]
    for a,b in zip(A,A[1:]): L.append(L[-1]+(V(a[0])-V(b[0])).length)
    for i in range(len(A)-1):
        m=mat(i) if callable(mat) else mat; F,U=ms.setdefault(m,([],[])); per=sum((V(A[i][j])-V(A[i][(j+1)%n])).length for j in range(n))
        for j in range(n): q=(j+1)%n; F.append([i*n+j,i*n+q,i*n+n+q,i*n+n+j]); U.append([(j/n*per*vu[0],L[i]*vu[1]),((j+1)/n*per*vu[0],L[i]*vu[1]),((j+1)/n*per*vu[0],L[i+1]*vu[1]),(j/n*per*vu[0],L[i+1]*vu[1])])
    if tampas:
        for i,rev in((0,1),(len(A)-1,0)): m=mat(min(i,len(A)-2)) if callable(mat) else mat; F,U=ms[m]; f=[i*n+j for j in range(n)]; F.append(f[::-1] if rev else f); U.append([(.0,.0)]*n)
    if len(ms)==1: m=next(iter(ms)); k.malha(vs,ms[m][0],m,ms[m][1],tom=.5); return
    for m,(F,U) in ms.items(): us=sorted({v for f in F for v in f}); d={v:i for i,v in enumerate(us)}; k.malha([vs[v] for v in us],[[d[v] for v in f] for f in F],m,U,tom=.5)
# ---------- vegetação queimada de sal, toda inclinada pelo vento
def tronco_(k,P,R,n):
    """tubo de casca: sulcos que torcem com o tronco e nós"""
    P=[V(p) for p in P]; vs=[]; uv=[]; fs=[]; L=0; Ls=[]; fase=k.g(0,6); torc=k.g(-1.2,1.2); px=None
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x=(px-t*px.dot(t)) if px else t.cross(V((0,1,.1))); x.normalize(); px=x; y=t.cross(x); L+=(p-P[i-1]).length if i else 0; Ls.append(L)
        for j in range(n): a=2*math.pi*j/n; q=a+torc*L; f=1+(.10*math.sin(3*q+fase)+.07*math.sin(5*q-fase*2)+.10*noise.noise(p*2.2+V((math.cos(a),math.sin(a),0))))*(1 if R[i]>.03 else .3); vs.append(p+(x*math.cos(a)+y*math.sin(a))*R[i]*f)
    for i in range(len(P)-1):
        for j in range(n): w=2*math.pi*max(R[i],.02)/n; q=(j+1)%n; fs.append([i*n+j,i*n+q,i*n+n+q,i*n+n+j]); uv.append([(Ls[i],j*w),(Ls[i],(j+1)*w),(Ls[i+1],(j+1)*w),(Ls[i+1],j*w)])
    fs.append([(len(P)-1)*n+j for j in range(n)]); uv.append([(0,0)]*n); k.malha(vs,fs,'casca',uv,tom=.5)
VENTO=V((.95,.31,0))
def galho(k,p,d,r,L,prof,cima=.0):
    """cada nó cede mais um pouco para sotavento; a copa vira bandeira"""
    n=max(4,int(L/(.15 if prof>1 else .13))); pts=[p.copy()]; rs=[r]; q=p.copy(); d=d.normalized(); jog=V((0,0,0))
    for i in range(n):
        jog=jog*.55+V((k.g(-.26,.26),k.g(-.26,.26),k.g(-.16,.16))); d=(d+jog*.42+VENTO*(.10 if prof==4 else .19 if prof>1 else .14)+V((0,0,.05-.05*(prof<2)))).normalized()
        if q.z>cima: d.z=min(d.z,.10) # o sal corta o que passa da altura das outras
        q=q+d*L/n; pts.append(q.copy()); rs.append(max(r*(1-.60*((i+1)/n)**1.1),.0035))
    tronco_(k,pts,rs,14 if prof==4 else 9 if prof==3 else 6 if prof==2 else 4)
    if prof:
        m={4:6,3:5,2:4,1:3}[prof]
        for c in range(m):
            f=(c+1)/m; j=min(n,max(1,int(n*((.45 if prof==4 else .25)+(.55 if prof==4 else .75)*f)+k.g(-.6,.6)))); a=k.g(0,6.28); s=V((math.cos(a),math.sin(a),k.g(-.15,.75))); galho(k,pts[j],d*.45+s*.75+VENTO*.35,max(rs[j]*k.g(.62,.8),.004),L*k.g(.42,.66)*(1.15 if prof==4 else 1),prof-1,cima+k.g(-.1,.12))
def arvore(nome,sem,h):
    k=Peca(nome,sem)
    for i in range(7): a=rad(51*i+k.g(-20,20)); e=k.g(.8,1.2); tronco_(k,[(.02*math.cos(a),.02*math.sin(a),.42),(.12*math.cos(a),.12*math.sin(a),.20),(.25*math.cos(a+.1)*e,.25*math.sin(a+.1)*e,.0),(.44*math.cos(a+.25)*e,.44*math.sin(a+.25)*e,-.16),(.66*math.cos(a+.2)*e,.66*math.sin(a+.2)*e,-.42)],[.12,.10,.07,.045,.02],7)
    galho(k,V((0,0,-.35)),V((.25,.08,1)),.185,h,4,h*.95); k.col((.32,.32,2.),(.12,.03,1)); k.salvar(ao=6,centro_chuva=False,raio=.6,liso=60)
O['arvore_a']=lambda: arvore('arvore_a',2,2.3); O['arvore_b']=lambda: arvore('arvore_b',9,1.8); O['arvore_c']=lambda: arvore('arvore_c',17,2.7)
def folha_(k,p,d,L,w,mat,n=3,cai=.6):
    """lâmina em fita que verga; UV.y = altura, usada pelo vento"""
    d=V(d).normalized(); lado=d.cross(V((0,0,1))); lado=lado.normalized() if lado.length>.01 else V((1,0,0)); a=k.g(-.7,.7); lado=(lado*math.cos(a)+d.cross(lado)*math.sin(a)); vs=[]; q=V(p); 
    for i in range(n+1): t=i/n; vs+=[q-lado*w*(1-t)**.7*.5,q+lado*w*(1-t)**.7*.5] if i<n else [q]; d=(d+V((d.x*cai,d.y*cai,-cai*.55))*(1/n)).normalized(); q=q+d*L/n
    fs=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)]+[[2*n-2,2*n-1,2*n]]; uv=[[(0,i/n),(1,i/n),(1,(i+1)/n),(0,(i+1)/n)] for i in range(n-1)]+[[(0,(n-1)/n),(1,(n-1)/n),(.5,1)]]; k.malha(vs,fs,mat,uv)
def tufo(nome,sem,n,h,ab,mat,seg=3,esp=.022):
    k=Peca(nome,sem)
    for i in range(n): a=k.g(0,6.28); r=k.g(0,.1); b=k.g(.08,ab); folha_(k,(r*math.cos(a),r*math.sin(a),-.03),(math.cos(a)*b,math.sin(a)*b,1),h*k.g(.55,1.15),esp*k.g(.7,1.3),mat,seg,k.g(.3,1.))
    k.salvar(ao=0,centro_chuva=False,liso=80)
O['relva_a']=lambda: tufo('relva_a',1,17,.34,.75,'relva'); O['relva_b']=lambda: tufo('relva_b',2,13,.52,.55,'relva'); O['relva_seca']=lambda: tufo('relva_seca',3,9,.42,.9,'relva_seca'); O['junco']=lambda: tufo('junco',4,15,1.05,.38,'relva_seca',4,.018)
def arbusto(nome,sem):
    k=Peca(nome,sem)
    for i in range(8): 
        a=k.g(0,6.28); d=V((math.cos(a)*.7+.3,math.sin(a)*.7,k.g(.5,1.1))); p=V((0,0,-.05)); pts=[p]; 
        for j in range(5): d=(d+V((k.g(-.25,.25),k.g(-.25,.25),k.g(-.12,.12)))).normalized(); p=p+d*.17; pts.append(p)
        k.tubo(pts,[.016,.014,.011,.009,.006,.003],5,'casca')
        for j in range(16): q=pts[k.r.randint(2,5)]+V((k.g(-.04,.04),k.g(-.04,.04),k.g(-.03,.03))); folha_(k,q,(k.g(-1,1),k.g(-1,1),k.g(-.1,.9)),k.g(.07,.13),.03,'folhagem',2,.4)
    k.salvar(ao=6,centro_chuva=False,raio=.5,liso=80)
O['arbusto_a']=lambda: arbusto('arbusto_a',5); O['arbusto_b']=lambda: arbusto('arbusto_b',8)

# ---------- cercas, cemitério
def cerca(nome,sem,mat,q=False,ripas=False):
    k=Peca(nome,sem); L=2.2 if not ripas else 1.9; k.caixa((.11,.11,1.35),(-L/2,0,.42),(k.g(-3,3),k.g(-3,3),k.g(-9,9)),mat,ch=.016,torto=.01)
    if ripas:
        for z,t in((.28,1.),(.72,-1.4)): k.caixa((L,.035,.075),(0,.05,z),(0,t,0),mat,torto=.004)
        for i in range(9):
            if k.r.random()<.12: continue
            x=-L/2+.12+i*.205; h=k.g(.9,1.02) if k.r.random()>.1 else .5; k.caixa((.085,.022,h),(x,0,h/2+.02),(k.g(-1.5,1.5),k.g(-3,3) if k.r.random()>.12 else 13,0),mat,ch=.006,torto=.004,forma=lambda v: (v.x*(.45 if v.z>0 else 1),v.y,v.z))
    elif not q:
        for z in(.38,.82): k.caixa((L+.1,.045,.13),(0,.06,z+k.g(-.03,.03)),(k.g(-2,2),k.g(-2.5,2.5),0),mat,ch=.012,torto=.008)
    else: k.caixa((L*.96,.045,.13),(0,.06,.35),(0,k.g(-4,4),0),mat,ch=.012,torto=.008); k.caixa((L*.7,.045,.13),(.1,.16,.3),(12,24,4),mat,ch=.012,torto=.01)
    k.col((L,.14,1.1),(0,.03,.55)); k.salvar(centro_chuva=False)
O['cerca_velha']=lambda: cerca('cerca_velha',3,'madeira_velha'); O['cerca_quebrada']=lambda: cerca('cerca_quebrada',5,'madeira_velha',True); O['cerca_branca']=lambda: cerca('cerca_branca',6,'madeira_branca',ripas=True)
@objeto
def cruz():
    k=Peca('cruz',7); k.caixa((.12,.07,1.35),(0,0,.5),mat='madeira_velha',ch=.014,torto=.008); k.caixa((.72,.06,.12),(0,-.02,.82),(0,4,0),'madeira_velha',ch=.014,torto=.008)
    for i in range(4): k.torno([(.075+.004*i,-.012),(.092+.004*i,0),(.075+.004*i,.012)],10,(0,0,.79+i*.02),'corda')
    monte(k); k.col((.4,.2,1.2),(0,0,.6)); k.salvar(centro_chuva=False)
def monte(k):
    for i in range(13): a=2*math.pi*i/13; s=k.g(.13,.24); k.caixa((s,s*.8,s*.6),(.42*math.cos(a),-.85+.95*math.sin(a),.02),(k.g(-20,20),k.g(-20,20),k.g(0,90)),'pedra_fund',ch=.03,torto=.03)
def lapide(nome,sem,t):
    k=Peca(nome,sem); n=12; a=.3; h=.82; pr=[(-a,0),(a,0)]+([(a*math.cos(rad(q)),h-.3+.3*math.sin(rad(q))) for q in range(0,181,18)] if t else [(a,h*.9),(a*.55,h),(-a*.2,h*.93),(-a,h*.72)])
    bm=bmesh.new(); v=[bm.verts.new((x,-.06,z)) for x,z in pr]; f=bm.faces.new(v); e=bmesh.ops.extrude_face_region(bm,geom=[f]); [setattr(w,'co',w.co+V((0,.12,0))) for w in e['geom'] if isinstance(w,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    k._bm(bm,'granito',M.Translation((0,0,-.02))@M.Rotation(rad(-4),4,'X'),k._uvcaixa((.6,.12,.8)),.5,.018)
    for i in range(3): k.caixa((.36-.07*i,.006,.014),(0,-.066+.0*i,.5-.09*i),(-4,0,0),'metal_escuro',ch=0)
    k.caixa((.86,.36,.14),(0,0,-.02),mat='granito',ch=.025,torto=.012); monte(k); k.col((.7,.25,.9),(0,0,.4)); k.salvar(centro_chuva=False)
O['lapide_a']=lambda: lapide('lapide_a',2,True); O['lapide_b']=lambda: lapide('lapide_b',4,False)

# ---------- objetos soltos
@objeto
def barril():
    k=Peca('barril',1); n=14; h=.92; R=lambda t: .27+.06*math.sin(math.pi*t)
    for i in range(n): a0,a1=2*math.pi*i/n,2*math.pi*(i+.95)/n; vs=[]; [vs.extend([((R(t)-e)*math.cos(a),(R(t)-e)*math.sin(a),t*h) for a in(a0,a1) for e in(0,.03)]) for t in(0,.25,.5,.75,1)]; fs=[]; uv=[]; o=k.g(0,9); [(fs.append([4*j,4*j+2,4*j+6,4*j+4]),uv.append([(j*.23+o,0),(j*.23+o,.13),(j*.23+.23+o,.13),(j*.23+.23+o,0)])) for j in range(4)]; fs+=[[17,16,18,19][::1],[0,1,3,2]]; uv+=[[(0,0),(.03,0),(.03,.1),(0,.1)]]*2; k.malha(vs,fs,'madeira_velha',uv)
    for z in(.06,.27,.65,.86): r=R(z/h)+.004; k.torno([(r-.01,z-.025),(r+.006,z-.022),(r+.006,z+.022),(r-.01,z+.025)],20,mat='metal_ferrugem')
    ri=.252; tampa=lambda x0: (lambda v: (v.x,math.copysign(math.sqrt(max(ri*ri-(x0+v.x)**2,.0009)),v.y),v.z))
    for i in range(5): x0=-.200+i*.100; k.caixa((.097,.4,.025),(x0,0,.875),mat='madeira_velha',ch=.005,forma=tampa(x0)) # tábuas serradas no redondo
    k.col((.56,.56,.92),(0,0,.46)); k.salvar(centro_chuva=False)
@objeto
def caixa():
    k=Peca('caixa',2); w,d,h=.78,.56,.5
    for s in(-1,1):
        for i in range(3): k.caixa((w,.022,h/3-.012),(0,s*d/2,.02+h*(i+.5)/3),(0,k.g(-.5,.5),0),'madeira_velha',ch=.005,torto=.003); k.caixa((.022,d-.03,h/3-.012),(s*(w/2-.012),0,.02+h*(i+.5)/3),mat='madeira_velha',ch=.005,torto=.003)
        for t in(-1,1): k.caixa((.06,.03,h),(s*(w/2-.05),t*(d/2+.02),.02+h/2),mat='madeira_velha',ch=.006)
        k.tubo([(s*(w/2+.01),-.09,.36),(s*(w/2+.06),-.05,.3),(s*(w/2+.06),.05,.3),(s*(w/2+.01),.09,.36)],.012,6,'corda')
    for i in range(4): k.caixa((w+.03,d/4-.01,.022),(0,-d/2+d*(i+.5)/4,h+.03),(k.g(-1,1),0,k.g(-1.5,1.5)),'madeira_velha',ch=.005,torto=.004)
    k.col((w,d,h),(0,0,h/2)); k.salvar(centro_chuva=False)
@objeto
def covo():
    k=Peca('covo',3); L=.8; r=.27
    for x in(-L/2,0,L/2): k.tubo([(x,r*math.cos(rad(a)),.03+r*1.25*math.sin(rad(a))) for a in range(0,181,18)],.014,6,'madeira_velha'); k.caixa((.04,2*r+.04,.03),(x,0,.02),mat='madeira_velha',ch=.006)
    for a in range(0,181,20): y,z=(r+.016)*math.cos(rad(a)),.03+(r*1.25+.016)*math.sin(rad(a)); k.caixa((L+.06,.032,.012),(0,y,z),(90-a if a else 90,0,0),'madeira_velha',ch=.003,torto=.003)
    for i in range(5): k.caixa((L+.04,.05,.014),(0,-.2+i*.1,.035),mat='madeira_velha',ch=.004)
    for s in(-1,1):
        for i in range(7): k.entre((s*L/2,-r+i*r/3.,.04),(s*L/2,0+(i-3)*.03,.04+math.sqrt(max(0,1-((i-3)/3.2)**2))*r*1.2),.004,n=4,mat='corda')
        for z in(.12,.2,.28): k.entre((s*L/2,-r*math.sqrt(max(0,1-(z/.36)**2)),z),(s*L/2,r*math.sqrt(max(0,1-(z/.36)**2)),z),.004,n=4,mat='corda')
    k.tubo([(.3,.1,.36),(.5,.3,.03),(.75,.25,.02),(.7,0,.02),(.95,-.1,.02)],.011,6,'corda'); k.col((L,2*r,.38),(0,0,.19)); k.salvar(centro_chuva=False)
@objeto
def ancora():
    k=Peca('ancora',4); k.base=M.Translation((0,0,.16))@M.Rotation(rad(78),4,'X')@M.Rotation(rad(12),4,'Z'); k.entre((0,0,0),(0,0,1.35),.045,.035,n=8,mat='metal_ferrugem'); k.tubo([(.62*math.cos(rad(a)),0,.55+.6*math.sin(rad(a))) for a in range(195,346,15)],[.02,.035,.045,.05,.055,.06,.055,.05,.045,.035,.02],8,'metal_ferrugem')
    for s in(-1,1): k.caixa((.05,.22,.26),(s*.57,0,.47),(0,s*28,0),'metal_ferrugem',ch=.01,forma=lambda v: (v.x,v.y*(.2 if v.z>0 else 1),v.z))
    k.entre((0,-.42,1.18),(0,.42,1.18),.028,n=8,mat='metal_ferrugem'); k.tubo([(.09*math.cos(rad(a)),0,1.44+.09*math.sin(rad(a))) for a in range(0,361,30)],.016,6,'metal_ferrugem'); k.base=M.Identity(4)
    for i in range(16): k.torno([(.03,-.01),(.042,0),(.03,.01),(.022,0),(.03,-.01)],8,mat='metal_ferrugem',T=M.Translation((.12+.35*math.sin(i*.35),-1.45-i*.045,.03))@M.Rotation(rad(90*(i%2)+15),4,'Y'))
    k.col((1.1,1.4,.4),(0,-.6,.15)); k.salvar(centro_chuva=False)
@objeto
def rolo_corda():
    k=Peca('rolo_corda',5); P=[]; o=[k.g(0,6) for _ in range(6)]
    for i in range(0,8*24+1): t=i/24; c=int(t)//3; a=2*math.pi*t; r=(.30-.052*(t%3)+(.012*math.sin(a*2+o[int(t)%6])+.010*math.sin(a+o[c%6]*2))); P.append((r*math.cos(a)+.012*math.sin(c*2.1),r*math.sin(a)+.014*math.cos(c*1.7),.026+c*.046+.006*math.sin(a*3+t)))
    x,y,z=P[-1]; P+=[(x+.03,y+.10,z+.004),(x+.02,y+.20,z*.72),(.30,.30,.05),(.38,.33,.026),(.47,.27,.026),(.52,.15,.026),(.50,.03,.026)]
    corda_(k,P,.025); k.tubo([(.503,.055,.026),(.496,.005,.026)],.029,9,'tecido_claro') # ponta amarrada
    k.col((.62,.62,.16),(0,0,.08)); k.salvar(centro_chuva=False,ao=10,raio=.3)
@objeto
def boia():
    """boia de covo solta: deitada de lado, com um resto de cabo"""
    k=Peca('boia',6); r=.125; k.base=M.Translation((0,0,r))@M.Rotation(rad(12),4,'Y')@M.Rotation(rad(86),4,'X'); boia_(k,(0,0,0),r,'madeira_vermelha',gancho=False); k.base=M.Identity(4)
    P=[V(p) for p in((.01,-.205,.115),(.03,-.245,.060),(.07,-.27,.014),(.16,-.26,.012),(.24,-.31,.012),(.22,-.40,.012),(.12,-.43,.012),(.05,-.39,.012))]
    P=[P[0]]+P+[P[-1]]; corda_(k,[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(P,P[1:],P[2:],P[3:]) for t in(0,.2,.4,.6,.8)],.0075); k.salvar(centro_chuva=False,ao=14,raio=.4)
@objeto
def boia_mar():
    """boia de sino: casco rebitado, sino com quatro badalos soltos que a onda bate, gaiola de ripas e lanterna"""
    k=Peca('boia_mar',16); C=lambda r,a,z: (r*math.cos(rad(a)),r*math.sin(rad(a)),z); aro=lambda r,z,e,m='metal_ferrugem',n=24: k.tubo([C(r,360*i/n,z) for i in range(n+1)],e,6,m)
    k.torno([(1e-5,-.90),(.45,-.86),(.88,-.55),(1.,-.24)],30,mat='metal_ferrugem'); k.torno([(1.,-.24),(1.006,-.10),(1.004,.05)],30,mat='craca'); k.torno([(1.004,.05),(1.,.28),(1.065,.295),(1.065,.350),(1.,.365),(.55,.44),(1e-5,.46)],30,mat='metal_vermelho')
    for i in range(20): k.torno([(1e-5,.022),(.018,.018),(.022,0)],6,C(1.03,18*i+4,.350),'metal_ferrugem')
    for a in(20,200): k.tubo([C(.86,a-9,.37),C(.88,a-8,.47),C(.88,a+8,.47),C(.86,a+9,.37)],.018,7,'metal_ferrugem')
    k.torno([(.17,.42),(.19,.47),(.16,.485),(1e-5,.485)],18,C(.62,110,0),'metal_vermelho')
    for i in range(4): # pernas em cantoneira, arqueadas
        a=90*i+45; P=[C(.76,a,.38),C(.60,a,.74),C(.44,a,1.22),C(.31,a,2.12)]
        for j in range(3): k.viga(P[j],P[j+1],.055,.055,mat='metal_vermelho' if j<2 else 'ferro_preto',ch=.006)
        k.viga(C(.66,a,.60),C(.40,a+90,1.26),.030,.012,mat='metal_vermelho',ch=.002) # travessa
        k.caixa((.15,.15,.02),(P[0][0],P[0][1],.395),(0,0,a),'metal_ferrugem',ch=.004)
    aro(.445,1.22,.020); aro(.325,2.05,.018)
    for s_ in(0,90): k.entre(C(.43,45+s_,1.21),C(.43,225+s_,1.21),.022,n=8,mat='metal_ferrugem')
    k.torno([(.245,.640),(.272,.622),(.285,.640),(.262,.700),(.215,.800),(.185,.920),(.172,1.020),(.140,1.085),(.060,1.110),(.050,1.200)],28,mat='latao'); k.torno([(.050,1.10),(.150,1.03),(.172,.92),(.200,.80),(.245,.640)],20,mat='metal_escuro') # sino por fora e por dentro
    k.torno([(.268,.690),(.274,.697),(.265,.705)],28,mat='latao')
    for i in range(4): a=90*i; b=k.g(-.02,.03); k.entre(C(.445,a,1.21),C(.372+b,a,.735),.013,n=8,mat='metal_ferrugem'); k.torno([(1e-5,-.052),(.034,-.040),(.050,0),(.034,.040),(1e-5,.052)],14,C(.368+b,a,.700),'metal_ferrugem'); k.torno([(.024,-.02),(.030,0),(.024,.02)],10,C(.445,a,1.215),'metal_escuro')
    for i in range(14): # ripas do sinal de dia; algumas o mar levou
        if i not in(3,4,10): a=360*i/14; k.caixa((.010,.075,.62+(-.2 if i==9 else 0)),C(.345,a,1.70),(0,k.g(-1.5,1.5)+6,a),'metal_vermelho',ch=.002,torto=.003)
    aro(.375,1.44,.014); aro(.330,1.97,.014)
    k.torno([(1e-5,2.10),(.33,2.10),(.34,2.12),(.33,2.14),(1e-5,2.14)],24,mat='ferro_preto'); k.torno([(.13,2.14),(.13,2.16),(.105,2.18),(.105,2.27),(.120,2.28),(.120,2.30),(1e-5,2.30)],20,mat='ferro_preto')
    k.torno([(.080,2.30)]+[(.092+(.007 if i%2 else 0),2.31+i*.018) for i in range(11)]+[(.080,2.50)],20,mat='vidro_lampiao',tom=.5); k.torno([(.108,2.495),(.112,2.515),(.080,2.545),(.030,2.560),(.022,2.600),(1e-5,2.605)],20,mat='ferro_preto')
    for i in range(6): k.tubo([C(.155,60*i,2.14),C(.150,60*i,2.46),C(.105,60*i,2.525)],.0065,6,'metal_ferrugem')
    aro(.153,2.34,.006); k.tubo([C(.36,8,.44),C(.42,8,1.2),C(.34,8,2.1)],.011,6,'ferro_preto') # cabo da lanterna
    k.salvar(centro_chuva=False,ao=16,raio=.9)
@objeto
def barco(nome='barco',remos=True):
    k=Peca(nome,8); L=3.7; n=12; S=lambda t: (max(.02,(1-abs(2*t-1)**2.6))*.68 if t>.5 else (.42+.26*(1-(1-2*t)**2)),.62+.22*(2*t-1)**2) # meia boca, borda
    linhas=7; vs=[]
    for e in(0,.03):
        for i in range(n+1):
            t=i/n; b,h=S(t)
            for j in range(linhas+1): u=j/linhas; a=u*math.pi/2; vs.append(((t-.5)*L,(b-e)*math.sin(a)**.75,(h*(1-math.cos(a))**.9)+e*.6+.12*(2*t-1)**4))
    q=(n+1)*(linhas+1)
    for s in(1,-1):
        V_=[(x,y*s,z) for x,y,z in vs]
        for j in range(linhas): # cada fiada é uma tábua
            fs=[];uv=[]; o=k.g(0,9)
            for i in range(n):
                a=i*(linhas+1)+j; f=[a,a+linhas+1,a+linhas+2,a+1]; g=[x+q for x in f]; u=[(i*.31+o,0),(i*.31+.31+o,0),(i*.31+.31+o,.14),(i*.31+o,.14)]; fs+=[f if s>0 else f[::-1],g[::-1] if s>0 else g]; uv+=[u if s>0 else u[::-1],u[::-1] if s>0 else u]
            k.malha(V_,fs,'madeira_barco' if j>3 else 'madeira_velha',uv,tom=k.g(0,1))
        k.tubo([((i/n-.5)*L,S(i/n)[0]*s,S(i/n)[1]+.12*(2*i/n-1)**4) for i in range(n+1)],.03,7,'madeira_moldura')
    
    def meia(t,z): # meia boca por dentro, na altura z
        b,h=S(t); c=1-max(0,min(1,(z-.12*(2*t-1)**4)/h))**(1/.9); return b*max(0,1-c*c)**.375
    b,h=S(0); pr=[((b-.004)*math.sin(math.pi/2*i/14)**.75,h*(1-math.cos(math.pi/2*i/14))**.9+.12) for i in range(15)]; pr=[(-y,z) for y,z in pr[:0:-1]]+pr; m_=len(pr) # popa: a tábua acompanha o casco inteiro
    vs2=[(x,y,z) for x in(-L/2-.008,-L/2+.034) for y,z in pr]; F2=[list(range(m_))[::-1],[m_+i for i in range(m_)]]+[[i,(i+1)%m_,m_+(i+1)%m_,m_+i] for i in range(m_)]; k.malha(vs2,F2,'madeira_barco',[[(vs2[q][1]*.9+vs2[q][0],vs2[q][2]*.9) for q in f] for f in F2],tom=.4)
    for x in(-1.1,-.1,.95): k.caixa((.26,2*min(meia((x+d)/L+.5,.40) for d in(-.13,.13))-.075,.035),(x,0,.42),mat='madeira_velha',torto=.004)
    for i in range(9): t=.12+i*.09; b,h=S(t); k.tubo([((t-.5)*L,(b-.035)*math.sin(a)**.75*1.,h*(1-math.cos(a))**.9+.03) for a in [math.pi/2*u/8 for u in range(-0,9)]],.013,5,'madeira_velha'); k.tubo([((t-.5)*L,-(b-.035)*math.sin(a)**.75,h*(1-math.cos(a))**.9+.03) for a in [math.pi/2*u/8 for u in range(0,9)]],.013,5,'madeira_velha')
    k.caixa((L*.9,.06,.1),(0,0,-.02),mat='madeira_velha'); 
    for s in(-1,1) if remos else (): k.entre((-1.45,s*.30,.47),(.62,s*.19,.465),.022,n=8,mat='madeira_moldura'); k.caixa((.5,.13,.018),(.84,s*.175,.465),(0,0,-s*3),'madeira_moldura',ch=.006)
    for s in(-1,1) if not remos else (): # forquilha de ferro na borda
        b,h=S(.5-.45/L); k.caixa((.16,.05,.03),(-.45,s*(b-.005),h+.012),mat='madeira_moldura',ch=.006); k.cil(.009,.05,(-.45,s*b,h+.03),n=8,mat='metal_ferrugem'); k.tubo([(-.45+.033*math.sin(a),s*b,h+.105-.040*math.cos(a)) for a in [-2.5+5.*i/10 for i in range(11)]],.0065,7,'metal_ferrugem')
    k.col((L*.9,1.2,.6),(0,0,.3)); k.salvar(centro_chuva=False,liso=40)
@objeto
def barco_remo():
    """o mesmo barco, com as forquilhas livres: os remos vão nas mãos de quem rema"""
    barco('barco_remo',False)
@objeto
def remo():
    """origem na forquilha; +X = para fora, para a pá; -X = punho"""
    k=Peca('remo',9); k.torno([(1e-5,-.72),(.0165,-.72),(.0185,-.70),(.0165,-.60),(.0225,-.57),(.0265,-.2),(.0265,.2),(.021,1.0),(.018,1.18)],12,(0,0,0),'madeira_moldura',T=M.Rotation(rad(90),4,'Y')); k.torno([(.0285,-.09),(.0305,-.085),(.0305,.085),(.0285,.09)],14,(0,0,0),'couro',T=M.Rotation(rad(90),4,'Y'))
    vs=[];n=8
    for sx in(1,-1):
        for i in range(n+1):
            u=i/n; w=.018+.062*min(1,u*2.2)**.7*(1 if u<.94 else .82); [vs.append((1.05+u*.62,v*w,sx*(.016*(1-abs(v)*.55)*(1-u*.62)))) for v in(-1,-.5,0,.5,1)]
    fs=[]
    for q in(0,1):
        for i in range(n):
            for v in range(4): a=q*(n+1)*5+i*5+v; f=[a,a+5,a+6,a+1]; fs.append(f if q else f[::-1])
    m=(n+1)*5
    for i in range(n): fs+=[[i*5,i*5+5,m+i*5+5,m+i*5][::-1],[i*5+4,i*5+9,m+i*5+9,m+i*5+4]]
    for v in range(4): a=n*5+v; fs.append([a,a+1,m+a+1,m+a][::-1])
    k.malha(vs,fs,'madeira_moldura',[[(vs[x][0]*.8,vs[x][1]*.8) for x in f] for f in fs]); k.salvar(centro_chuva=False,ao=0,liso=40)
@objeto
def radio_mao():
    """rádio de mão dos anos 80, tijolo de plástico em estojo de couro: grade, botão de falar, dois botões em cima e antena de borracha"""
    k=Peca('radio_mao',14); k.caixa((.068,.040,.128),(0,0,.064),mat='couro',ch=.006,seg=2); k.caixa((.064,.037,.060),(0,0,.156),mat='plastico',ch=.005,seg=2); k.caixa((.0695,.0415,.007),(0,0,.126),mat='couro',ch=.002)
    for i in range(6): k.caixa((.046,.0030,.0030),(0,-.0190,.139+i*.0066),mat='metal_limpo',ch=.0008)
    k.caixa((.050,.0010,.043),(0,-.0184,.1555),mat='vazio',ch=0); k.caixa((.022,.0012,.006),(-.008,-.0190,.181),mat='latao',ch=.0004)
    for x,r in((-.004,.0075),(.019,.0062)): k.torno([(r,0),(r,.010),(r-.001,.0125),(1e-5,.0125)],14,(x,.002,.186),'plastico')
    k.torno([(.0085,0),(.0085,.010),(.0060,.014),(.0058,.118),(.0045,.124),(1e-5,.125)],14,(-.022,.003,.186),'borracha_preta'); k.caixa((.0060,.017,.036),(.0345,0,.150),mat='plastico',ch=.002,seg=2)
    [k.torno([(.0034,0),(.0024,.0016),(1e-5,.002)],10,(x,-.0205,z),'latao',T=M.Translation((x,-.0200,z))@M.Rotation(rad(90),4,'X')@M.Translation((-x,.0205,-z))) for x,z in((-.024,.112),(.024,.112))]
    k.tubo([(-.030,.010,.187),(-.045,.018,.150),(-.050,.022,.080),(-.030,.030,.020),(.010,.034,.004),(.044,.024,.040),(.046,.016,.120),(.030,.010,.187)],.0028,6,'couro'); k.torno([(.0026,0),(.0026,.002),(1e-5,.0024)],8,(.006,-.012,.186),'esmalte_vermelho'); k.salvar(centro_chuva=False,ao=8,raio=.1,liso=45)
@objeto
def chave():
    """chave comprida do cadeado, com um pedaço de barbante"""
    k=Peca('chave',15); k.tubo([(.012*math.cos(a),.012*math.sin(a),.004) for a in [2*math.pi*i/14 for i in range(15)]],.0024,7,'latao'); k.entre((.012,0,.004),(.062,0,.004),.0023,n=8,mat='latao'); [k.caixa((.0038,h,.0022),(x,-h/2-.001,.004),mat='latao',ch=.0004) for x,h in((.060,.010),(.053,.007),(.047,.009))]
    k.tubo([(-.012,.0,.004),(-.022,.004,.003),(-.030,-.004,.002),(-.044,.002,.002),(-.050,.012,.002),(-.040,.016,.002),(-.028,.008,.003),(-.014,.004,.006)],.0012,5,'corda'); k.salvar(centro_chuva=False,ao=0,liso=45)
@objeto
def machado():
    """o machado com que ele cortou os cabos, largado no chão"""
    k=Peca('machado',16); k.tubo([(-.42,0,.018),(-.2,.012,.018),(.1,.004,.020),(.34,0,.024)],.0165,9,'madeira_moldura'); k.caixa((.052,.060,.038),(.335,0,.026),mat='metal_ferrugem',ch=.004)
    vs=[(.312,.028,.010),(.358,.028,.010),(.312,.028,.042),(.358,.028,.042),(.288,.150,.024),(.384,.150,.024),(.288,.150,.028),(.384,.150,.028)]; k.malha(vs,[[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3],[4,6,7,5]],'metal_limpo',[[(vs[i][0]*3,vs[i][1]*3) for i in f] for f in [[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3],[4,6,7,5]]]); k.salvar(centro_chuva=False,liso=35)
@objeto
def lenha():
    k=Peca('lenha',9)
    for j in range(5):
        for i in range(9-j%2): r=k.g(.06,.085); k.cil(r,.42+k.g(-.04,.04),(-.21,-.7+i*.165+(j%2)*.08,.08+j*.142),r*.95,7,'casca',T=M.Translation((-.21,-.7+i*.165+(j%2)*.08,.08+j*.142))@M.Rotation(rad(90),4,'Y'),ch=.006)
    for y in(-.82,.76): k.caixa((.07,.07,.95),(0,y,.45),mat='madeira_velha')
    k.col((.45,1.6,.8),(0,0,.4)); k.salvar(centro_chuva=False)
@objeto
def balde():
    """balde de zinco: três frisos, fundo cravado, alça de arame caída de lado"""
    k=Peca('balde',10); R=lambda z: .098+.052*z/.285; n=36; F=[(1e-5,.012),(.092,.012),(.094,.0),(.101,.0),(.1035,.012),(R(.03),.03)]
    for z in(.185,.21,.235): F+=[(R(z)-.0002,z-.009),(R(z)+.0045,z),(R(z)-.0002,z+.009)]
    F+=[(R(.28),.28),(.156,.284),(.1565,.291),(.152,.295),(.147,.290)]
    for z in(.235,.21,.185): F+=[(R(z)-.004,z+.009),(R(z)+.0005,z),(R(z)-.004,z-.009)]
    F+=[(.099,.022),(1e-5,.020)]; k.torno(F,n,mat='metal_zinco'); k.caixa((.004,.012,.25),(R(.14)+.001,0,.147),(0,10.3,0),'metal_zinco',ch=.0015)
    for s in(-1,1):
        k.caixa((.034,.006,.036),(0,s*.1515,.272),(s*-10,0,0),'metal_zinco',ch=.002); k.torno([(.009,-.002),(.013,0),(.009,.002)],14,mat='metal_zinco',T=M.Translation((0,s*.156,.284))@M.Rotation(rad(90),4,'X'))
    A=[(.17*math.sin(rad(a))*.96,-.158*math.cos(rad(a)),.284-.052*math.sin(rad(a))) for a in range(0,181,9)]; k.tubo(A,.0032,7,'metal_escuro'); k.entre(V(A[9])*1.0,V(A[11]),.012,n=12,mat='madeira_movel',ch=.003); k.salvar(centro_chuva=False,ao=14,raio=.3)
@objeto
def galao():
    """galão de 20 litros: duas metades estampadas com X, costura de solda em volta, três alças e tampa de alavanca"""
    k=Peca('galao',11); W,H,D=.172,.212,.080; N=44; f=8
    def ponto(i,j,s_):
        t=[2*q/N-1 for q in(i,j)]; u,v=[math.copysign(1-(1-abs(q))**1.5,q) for q in t]; m=max(abs(u),abs(v),1e-6); a,b=u/m,v/m; r=(abs(a)**f+abs(b)**f+1e-30)**(-1/f) if m>1e-5 else 0.; x,z=u*r,v*r
        y=D*min(1,(1-m)/.17)**.34 if m<1 else 0.; e=abs(abs(x)*W-abs(z)*H*W/H)/1.4; q=max(abs(x)*W,abs(z)*W); g=0.
        if .040<q<.128: g=math.exp(-(e/.0085)**2)*min(1,(q-.040)/.012,(.128-q)/.016) # os sulcos do X
        c=max(0,1-abs(q-.040)/.008); return (x*W,s_*(y-.0085*max(g,c*.8)),H+z*H)
    for s_ in(-1,1):
        vs=[ponto(i,j,s_) for j in range(N+1) for i in range(N+1)]; n=N+1; fs=[([j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] if s_<0 else [j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1]) for j in range(N) for i in range(N)]
        k.malha(vs,fs,'metal_vermelho',[[(vs[v][0]+.3*s_,vs[v][2]) for v in q] for q in fs],tom=.5)
    B=[ponto(i,0,1) for i in range(N)]+[ponto(N,j,1) for j in range(N)]+[ponto(N-i,N,1) for i in range(N)]+[ponto(0,N-j,1) for j in range(N+1)]; k.tubo([(x*1.008,0,H+(z-H)*1.006) for x,_,z in B],.0042,6,'metal_vermelho')
    for y in(-.040,0,.040): k.tubo([(-.118,y,.408),(-.112,y,.440),(-.095,y,.458),(.020,y,.462),(.036,y,.446),(.042,y,.410)],.0082,8,'metal_vermelho')
    for x,z in((-.100,.452),(.028,.452)): k.caixa((.010,.094,.016),(x,0,z),mat='metal_vermelho',ch=.003)
    k.base=M.Translation((.118,0,.408))@M.Rotation(rad(24),4,'Y'); k.torno([(.036,-.010),(.036,.012),(.031,.018),(.031,.030)],18,mat='metal_vermelho'); k.torno([(.037,.028),(.038,.040),(.030,.047),(1e-5,.049)],18,mat='metal_escuro')
    k.caixa((.078,.016,.007),(-.006,0,.054),(0,-4,0),'metal_escuro',ch=.002); k.cil(.0045,.062,(.036,.031,.036),rot=(90,0,0),n=8,mat='metal_limpo',ch=.001); [k.caixa((.030,.005,.016),(.030,y,.032),mat='metal_escuro',ch=.0015) for y in(-.027,.027)]; k.base=M.Identity(4)
    k.salvar(centro_chuva=False,ao=12,raio=.25,liso=50)
@objeto
def lata_june():
    """lata de guardar tesouro: folha litografada gasta, tampa com beirada virada, dobradiças, trinco e os adesivos de uma criança"""
    k=Peca('lata_june',12); k.caixa((.200,.130,.066),(0,0,.034),mat='lata_azul',ch=.014,seg=3); k.caixa((.207,.137,.026),(0,0,.080),mat='lata_azul',ch=.012,seg=3); k.caixa((.180,.110,.003),(0,0,.0935),mat='lata_azul',ch=.0014)
    R=lambda w,d,z,c=.014: [(sx*(w/2)-sx*c*(1-math.cos(rad(a)) if q else 1-math.sin(rad(a))),sy*(d/2)-sy*c*(1-math.sin(rad(a)) if q else 1-math.cos(rad(a))),z) for sx,sy,q in((1,1,1),(-1,1,0),(-1,-1,1),(1,-1,0)) for a in(0,30,60,90)]
    for w,d,z,e in((.2085,.1385,.0675,.0016),(.2015,.1315,.0045,.0014)): P=R(w,d,z); k.tubo(P+P[:1],e,6,'metal_ferrugem')
    for x in(-.055,.055): k.cil(.0032,.026,(x-.013,.0705,.066),rot=(0,90,0),n=8,mat='metal_escuro',ch=.0005); k.caixa((.024,.002,.018),(x,.0690,.076),mat='metal_escuro',ch=.0006); k.caixa((.024,.002,.018),(x,.0660,.056),mat='metal_escuro',ch=.0006)
    k.caixa((.026,.0025,.030),(0,-.0700,.074),mat='latao',ch=.001); k.caixa((.020,.0025,.016),(0,-.0665,.052),mat='latao',ch=.001); k.tubo([(-.007,-.0690,.056),(-.007,-.0735,.054),(-.006,-.0745,.047),(.006,-.0745,.047),(.007,-.0735,.054),(.007,-.0690,.056)],.0014,6,'latao')
    k.tubo([(-.040,0,.0935),(-.040,0,.100),(-.032,.012,.1025),(.032,.012,.1025),(.040,0,.100),(.040,0,.0935)],.0018,7,'metal_ferrugem'); [k.caixa((.010,.012,.0015),(x,0,.0955),mat='metal_ferrugem',ch=.0004) for x in(-.040,.040)]
    def chapa(P,z,m): vs=[(x,y,z) for x,y in P]; k.malha(vs,[list(range(len(P)))],m,[[(x*3,y*3) for x,y in P]])
    estrela=lambda x,y,r,g_: [(x+r*(1 if i%2 else .45)*math.cos(rad(36*i+g_)),y+r*(1 if i%2 else .45)*math.sin(rad(36*i+g_))) for i in range(10)]
    chapa(estrela(-.066,-.026,.017,8),.0953,'giz_amarelo'); chapa(estrela(.071,.030,.011,30),.0953,'giz_vermelho'); chapa([(.058+.019*math.cos(rad(a)),-.026+.014*math.sin(rad(a))) for a in range(0,360,20)],.0953,'louca'); chapa([(.052+.007*math.cos(rad(a)),-.026+.005*math.sin(rad(a))) for a in range(0,360,30)]+[],.0956,'giz_azul'); chapa([(.058,-.026),(.067,-.031),(.067,-.021)],.0956,'giz_azul') # um peixinho
    k.salvar(centro_chuva=False,ao=12,raio=.15,liso=50)
@objeto
def toca_fitas():
    """gravador portátil dos anos 70, deitado: grade do alto-falante, porta da fita com janela, teclas de piano, contador e alça"""
    k=Peca('toca_fitas',13); k.caixa((.137,.252,.022),(0,0,.013),mat='plastico',ch=.006,seg=2); k.caixa((.134,.249,.030),(0,0,.036),mat='plastico',ch=.007,seg=3); k.caixa((.1375,.2525,.0022),(0,0,.0245),mat='metal_limpo',ch=.0006)
    [k.cil(.006,.004,(x,y,-.0005),n=10,mat='vazio',ch=.001) for x in(-.05,.05) for y in(-.10,.10)]
    k.caixa((.118,.098,.0012),(0,-.068,.0513),mat='vazio',ch=0) # alto-falante atrás da grade
    for i in range(13): k.caixa((.116,.0042,.0036),(0,-.113+i*.0075,.0528),mat='metal_limpo',ch=.0009)
    for x in(-.0595,.0595): k.caixa((.004,.100,.0046),(x,-.068,.0530),mat='metal_limpo',ch=.001)
    for y in(-.1185,-.0175): k.caixa((.123,.004,.0046),(0,y,.0530),mat='metal_limpo',ch=.001)
    k.caixa((.030,.008,.0012),(-.038,-.0245,.0550),mat='latao',ch=.0004) # marca
    # porta da fita: moldura, janela funda, os dois carretéis e a etiqueta
    k.caixa((.112,.0100,.0050),(0,-.0070,.0530),mat='plastico',ch=.0015); k.caixa((.112,.0225,.0050),(0,.0505,.0530),mat='plastico',ch=.0015); [k.caixa((.0190,.044,.0050),(x,.0190,.0530),mat='plastico',ch=.0015) for x in(-.0465,.0465)]
    k.caixa((.076,.042,.0010),(0,.0190,.0512),mat='vazio',ch=0)
    for x,r in((-.0212,.0175),(.0212,.0125)): k.torno([(r,0),(r,.0012),(1e-5,.0012)],24,(x,.0190,.0514),'couro'); k.torno([(.0036,.0016),(.0062,.0020),(.0062,.0012)],16,(x,.0190,.0514),'louca'); [k.caixa((.0022,.0012,.0010),(x+.0042*math.cos(rad(a)),.0190+.0042*math.sin(rad(a)),.0532),(0,0,a),'louca',ch=0) for a in range(12,372,60)]
    k.caixa((.082,.0125,.0006),(0,.0512,.0558),(0,0,1.2),'papel',ch=0); [k.caixa((l,.0009,.0003),(x,.0512+y,.0562),(0,0,1.2),'tinta_preta',ch=0) for x,y,l in((-.012,.0026,.046),(-.018,-.0016,.032))]
    k.caixa((.0215,.0100,.0024),(.0400,.0725,.0520),mat='plastico',ch=.0008); [k.caixa((.0050,.0066,.0006),(.0340+i*.0060,.0725,.0533),mat='louca',ch=0) for i in range(3)] # contador
    k.torno([(1e-5,.0014),(.0042,.0014),(.0052,0)],14,(-.0500,.0725,.0510),'esmalte_vermelho'); k.caixa((.026,.0085,.0014),(-.0230,.0725,.0515),mat='papel',ch=.0003)
    for i in range(6): # teclas; a de tocar ficou abaixada
        x=-.0475+i*.0190; b=-.0030 if i==3 else 0.; k.caixa((.0172,.0330,.0105),(x,.1010,.0545+b),(-9,0,0),'esmalte_vermelho' if i==0 else 'metal_limpo',ch=.0022,seg=2)
        k.caixa((.0060,.0014,.0004),(x,.1050,.0594+b),(-9,0,0),'tinta_preta',ch=0)
    for y,r in((.052,.0125),(.082,.0125)): k.torno([(1e-5,.0030),(r-.001,.0030),(r,.0018),(r,-.004)],22,mat='plastico',T=M.Translation((.0670,y,.0380))@M.Rotation(rad(90),4,'Y')) # volume e tom
    k.tubo([(-.0665,.108,.0245),(-.0665,.146,.0245),(-.0600,.1535,.0245),(.0600,.1535,.0245),(.0665,.146,.0245),(.0665,.108,.0245)],.0034,8,'metal_limpo'); k.caixa((.078,.0135,.0115),(0,.1535,.0245),mat='plastico',ch=.004,seg=2)
    k.salvar(centro_chuva=False,ao=12,raio=.12,liso=45)
@objeto
def bolsa():
    """saco de marinheiro: lona encerada que cede, correias de couro que dão a volta e viram alça"""
    k=Peca('bolsa',14); n=36; N=30; A=[]; L=.66
    def corpo(t,a,folga=0.):
        e=(1-abs(2*t-1)**5)**.34; w=(.165+.012*math.sin(t*9))*e; h=(.150-.030*math.exp(-((t-.42)/.16)**2))*e; c,q=math.cos(a),math.sin(a); f=2.5; r=(abs(c)**f+abs(q)**f)**(-1/f)
        rug=.0085*noise.noise(V((t*9,c*2.2,q*2.2)))+.0045*math.sin(t*46+3*math.sin(a*2))*max(0,q+.3)*(1-e*.4)+.004*noise.noise(V((t*24,c*5,q*5))); x=(t-.5)*L; z=.012+h*(1+r*q); return V((x,(w*r+rug+folga)*c,max(z+(rug+folga)*q,.004 if folga==0 else .002)))
    A=[[corpo(.004+.992*i/N,2*math.pi*j/n) for j in range(n)] for i in range(N+1)]; costura(k,A,'tecido_oleado',vu=(1,1))
    for t in(.27,.73): # correias
        for d in(-.030,.030): k.tubo([corpo(t+d/L*.9,2*math.pi*j/24,.0045) for j in range(25)],.0016,4,'corda') # pesponto
        B=[corpo(t,2*math.pi*j/40,.004) for j in range(41)]; vs=[]; fs=[]; uv=[]
        for j,b in enumerate(B): c=(b-V((b.x,0,.13))).normalized(); vs+=[b+V((-.022,0,0)),b+c*.004+V((-.02,0,0)),b+c*.004+V((.02,0,0)),b+V((.022,0,0))]
        for j in range(40):
            for q in range(3): fs.append([j*4+q,j*4+q+1,j*4+q+5,j*4+q+4]); uv.append([(j*.03,q*.015),(j*.03,q*.015+.015),(j*.03+.03,q*.015+.015),(j*.03+.03,q*.015)])
        k.malha(vs,[f[::-1] for f in fs],'couro',[u[::-1] for u in uv]); f=corpo(t,rad(30),.010); k.caixa((.052,.008,.036),tuple(f),(-60,0,0),'latao',ch=.003)
    for s in(-1,1): # alças caídas
        a,b=corpo(.27,rad(62) if s>0 else rad(118),.006),corpo(.73,rad(62) if s>0 else rad(118),.006); m=(a+b)/2; g=lambda u: a.lerp(b,u)+V((0,s*(.045+.03*(s>0))*math.sin(math.pi*u)**.8,(.075 if s<0 else .035)*math.sin(math.pi*u)**.7)); k.tubo([g(u/14) for u in range(15)],[.0085+.0035*math.sin(math.pi*u/14) for u in range(15)],8,'couro')
    k.tubo([corpo(.08+.84*i/30,rad(90+3*math.sin(i)),.003) for i in range(31)],.0045,6,'latao'); k.tubo([corpo(.86,rad(90),.006),corpo(.875,rad(78),.012),corpo(.885,rad(66),.008)],[.005,.004,.007],6,'couro')
    k.salvar(centro_chuva=False,ao=14,raio=.4,liso=70)
@objeto
def lampiao_solto(): k=Peca('lampiao_solto',15); lampiao(k,(0,0,0),1.1); k.salvar(centro_chuva=False)

# ---------- a capa amarela: aberta na pedra, como se esperasse alguém entrar nela
@objeto
def capa(): _capa('capa')
@objeto
def capa_aberta():
    """a mesma capa, segura pela gola: vazia, o pano cai em dobras, as mangas pendem e o capuz fica de boca aberta"""
    from mathutils.bvhtree import BVHTree
    k=Peca('capa_aberta',24); n=112; ip=lambda T,y: next((a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0]) for a,b in zip(T,T[1:]) if a[0]<=y<=b[0]),T[-1][1]); nz=lambda *p: noise.noise(V(p))
    LW=[(-.60,.318),(-.40,.292),(-.10,.250),(.15,.226),(.30,.226),(.38,.205),(.44,.150),(.49,.098),(.52,.088)]; LD=[(-.60,.086),(-.10,.060),(.20,.052),(.36,.050),(.52,.046)]
    def corpo(y,a):
        c,s=math.cos(a),math.sin(a); f=2.3; r=(abs(c)**f+abs(s)**f)**(-1/f); u=max(0,(.34-y)/.92)
        d=(.003+.026*u**1.15)*(math.sin(a*7+1.9*nz(c*1.3,s*1.3,y*1.1)+.4)*.75+.35*math.sin(a*12+2.6*nz(c*2,s*2,y*2+4)))+.006*nz(c*3,s*3,y*7)+.0045*math.sin((y*1.0+s*.55)*38)*max(0,1-abs(y-.30)/.22) # pregas que saem da gola
        return V((ip(LW,y)*r*s+d*.55*s,y+.010*math.sin(a*5+1)*(y<-.55),.062+(ip(LD,y)*r+d)*c))
    N=44; A=[[corpo(-.585+1.095*i/N,2*math.pi*j/n) for j in range(n)] for i in range(N+1)]; costura(k,A,'capa_amarela',False)
    k.malha([(p.x*.97,-.555,.062+(p.z-.062)*.94) for p in A[0]],[list(range(n))[::-1]],'vazio',tom=.2)
    for s in(-1,1): # mangas vazias
        P=[V(p) for p in((s*.165,.375,.060),(s*.222,.310,.062),(s*.262,.205,.066),(s*.283,.085,.072),(s*.300,-.035,.070),(s*.306,-.130,.066))]; R=[]; m=30; c=36
        for i in range(m+1):
            t=i/m*(len(P)-1); q=min(int(t),len(P)-2); g=t-q; g2=g*g*(3-2*g); p=P[q].lerp(P[q+1],g); T=(P[q+1]-P[q]).lerp((P[min(q+2,len(P)-1)]-P[min(q+1,len(P)-2)]),g2*.5).normalized(); U_=V((-T.y,T.x,0)); w=.058+.014*i/m; e=.034+.006*i/m; anel=[]
            for j in range(c): a=2*math.pi*j/c; f=1+.10*nz(math.cos(a)*1.5,math.sin(a)*1.5,i*.16+s*7)+.05*math.sin(i*.9+a*2)*max(0,1-abs(i/m-.42)/.3)+(.07 if i>=m-3 else 0); anel.append(p+U_*w*f*math.cos(a)+V((0,0,e*f*math.sin(a))))
            R.append(anel)
        costura(k,R,'capa_amarela',False); ce=sum(R[-1],V((0,0,0)))/c; k.malha([ce+(p-ce)*.93+V((0,.02,0)) for p in R[-1]],[list(range(c))],'vazio',tom=.2)
    # capuz: do fundo para a boca, e de volta para dentro no escuro
    C=V((0,.632,.052)); m=16; c=64; H=[]
    def boca(q,a,f=1.):
        x,y=math.cos(a),math.sin(a); ph=math.pi*(.03+.60*q); r=math.sin(min(ph,math.pi/2))*(1-.13*max(0,(q-.78)/.22)); z=-math.cos(ph)*.105; d=1+.055*math.sin(a*5+q*4+1)*q+.10*nz(x*1.6,y*1.6,q*2.4)
        return C+V((x*.128*r*d*f,(y*.150-.012*max(0,y)*q*2)*r*d*f-.030*q*(y>0)*y,z+.022*y*q-.020*(1-abs(x))*(y>0)*q))
    for i in range(m+1): H.append([boca(i/m,2*math.pi*j/c) for j in range(c)])
    dentro=[[boca(1-.9*i/5,2*math.pi*j/c,.93)+V((0,0,.004 if i==0 else 0)) for j in range(c)] for i in range(6)]
    costura(k,H+dentro,lambda i: 'capa_amarela' if i<=m else 'vazio',False); k.tubo(H[-1]+[H[-1][0]],.0060,8,'capa_amarela',tom=.35)
    k.tubo([V((.098*math.sin(a),.505+.012*math.cos(a),.062+.056*math.cos(a))) for a in [2*math.pi*j/40 for j in range(41)]],[.013]*41,8,'capa_amarela',tom=.4) # gola
    vv=[p for a in A for p in a]; ff=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(N) for j in range(n)]; B=BVHTree.FromPolygons(vv,ff)
    def alt(x,y): h=B.ray_cast(V((x,y,1)),V((0,0,-1)))[0]; return h.z if h else .1
    def retalho(x0,x1,y0,y1,e,tom,nx=5,ny=24,rz=0.): # pano aplicado que acompanha as dobras de baixo
        vs=[]; W=nx+3; HH=ny+3
        for j in range(HH):
            for i in range(W): u=min(1,max(0,(i-1)/nx)); v=min(1,max(0,(j-1)/ny)); x=x0+(x1-x0)*u; y=y0+(y1-y0)*v+rz*(u-.5); b=i in(0,W-1) or j in(0,HH-1); vs.append((x,y,alt(x,y)+(-.004 if b else e)))
        fs=[[j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i] for j in range(HH-1) for i in range(W-1)]; k.malha(vs,fs,'capa_amarela',[[(vs[q][0],vs[q][1]) for q in f] for f in fs],tom=tom)
    retalho(-.030,.024,-.575,.485,.0042,.36,4,60)
    for s in(-1,1): retalho(s*.150-.066,s*.150+.066,-.330,-.175,.0045,.40,8,10); retalho(s*.150-.071,s*.150+.071,-.205,-.160,.0085,.30,8,4,s*.004)
    for i,y in enumerate((.40,.24,.08,-.08,-.24,-.40)):
        h=alt(-.003,y)+.0045; mt='madeira_escura' if i==1 else 'metal_escuro'; k.torno([(.0125,-.003),(.0130,.0018),(.0100,.0040),(1e-5,.0036)],18,(-.003,y,h),mt)
        if i==1: [k.caixa((.0105,.0016,.0014),(-.003,y,h+.0044),(0,0,g),'la_vermelha',ch=.0004) for g in(45,135)] # o que o pai pregou
        else: k.caixa((.030,.0014,.0012),(.010,y,h-.0006),mat='tinta_preta',ch=0)
    k.salvar(centro_chuva=False,liso=70,ao=12,raio=.2)
@objeto
def capa_dobrada():
    """a capa dobrada em quatro, com o capuz por cima e o botão que o pai pregou"""
    k=Peca('capa_dobrada',23); cam=[(.170,.125,0.,.030),(.163,.120,.028,.028),(.166,.116,.054,.026),(.120,.088,.078,.024)]
    for q,(a,b,z0,h) in enumerate(cam):
        n=72; m=14; vs=[]; fs=[]; uv=[]; ox=.006*math.sin(q*2.1); oy=.005*math.cos(q*1.7)+(.022 if q==3 else 0)
        def P(t,r):
            c,s_=math.cos(t),math.sin(t); e=.30; x=math.copysign(abs(c)**e,c)*a; y=math.copysign(abs(s_)**e,s_)*b; w=1+.035*noise.noise(V((c*1.6,s_*1.6,q*3.3)))
            return x*w+ox,y*w+oy
        for j in range(m+1): # borda de baixo, barriga da dobra, topo
            f=j/m
            if f<.45: g=f/.45; r=.94+.06*math.sin(g*math.pi); z=z0+h*(.5-.5*math.cos(g*math.pi))
            else: g=(f-.45)/.55; r=(1-g)**.9*.94+1e-3; z=z0+h
            for i in range(n):
                t=2*math.pi*i/n; x,y=P(t,r); x=(x-ox)*r+ox; y=(y-oy)*r+oy; k_=min(1,max(0,(f-.2)/.3)); d=k_*(.0075*noise.noise(V((x*13+q*5,y*8,q)))+.0045*abs(noise.noise(V((x*30,y*17+q*3,1.7))))); vs.append((x,y,z+d))
        for j in range(m):
            for i in range(n): a_=j*n+i; b_=j*n+(i+1)%n; fs.append([a_,b_,b_+n,a_+n]); uv.append([(vs[v][0]*1.6,vs[v][1]*1.6+vs[v][2]*2) for v in fs[-1]])
        k.malha(vs,fs,'capa_amarela',uv,tom=.42+.05*(q%2))
    # carcela, botões e um que não é igual aos outros, preso com linha vermelha
    k.caixa((.030,.150,.003),(-.030,.022,.1045),(0,0,2),'capa_amarela',ch=.0014,tom=.3)
    for i,y in enumerate((-.030,.022,.074)):
        mt='metal_escuro' if i!=1 else 'madeira_escura'; k.torno([(.0105,-.002),(.0110,.0015),(.0085,.0032),(1e-5,.0030)],16,(-.030,y,.1075),mt)
        if i==1:
            for a_ in(45,135): k.caixa((.0085,.0013,.0012),(-.030,y,.1112),(0,0,a_),'la_vermelha',ch=.0004)
    k.salvar(centro_chuva=False,liso=70,ao=10,raio=.15)
def _capa(nome,cai=True):
    from mathutils.bvhtree import BVHTree
    k=Peca(nome,20); bpy.ops.import_scene.gltf(filepath=f'{SAIDA}/pedra_chata.glb') # a pedra de baixo, para o pano cair por cima dela
    R=M.Translation((0,0,-.77))@M.Rotation(rad(-15),4,'Z'); vv=[]; ff=[]
    for o in bpy.context.selected_objects:
        if o.type=='MESH' and 'colisao' not in o.name: q=len(vv); vv+=[R@(o.matrix_world@v.co) for v in o.data.vertices]; ff+=[[q+i for i in f.vertices] for f in o.data.polygons]
    pedra=BVHTree.FromPolygons(vv,ff)
    pol=[(-.13,.5),(-.21,.45),(-.36,.3),(-.53,.13),(-.5,.06),(-.44,.03),(-.33,.12),(-.23,.21),(-.24,-.1),(-.28,-.4),(-.31,-.55),(-.1,-.585),(.1,-.58),(.31,-.54),(.27,-.35),(.235,-.1),(.22,.22),(.34,.13),(.45,.05),(.52,.08),(.54,.14),(.37,.31),(.21,.45),(.13,.5),(.155,.58),(.15,.67),(.09,.76),(0,.785),(-.09,.76),(-.15,.67),(-.155,.58)]
    def dentro(x,y):
        c=False; n=len(pol)
        for i in range(n):
            (a,b),(e,f)=pol[i],pol[i-1]
            if (b>y)!=(f>y) and x<(e-a)*(y-b)/(f-b)+a: c=not c
        return c
    def perto(x,y):
        d=9; m=None
        for i in range(len(pol)):
            a=V((*pol[i],0)); b=V((*pol[i-1],0)); p=V((x,y,0)); t=max(0,min(1,(p-a).dot(b-a)/(b-a).length_squared)); q=a.lerp(b,t)
            if (p-q).length<d: d=(p-q).length; m=q
        return d,m
    def chao(x,y):
        h=pedra.ray_cast(V((x,y,2)),V((0,0,-1)))[0] if cai else V((0,0,0)); return h.z if h else -.6
    s=.02; cel={(i,j) for i in range(-30,30) for j in range(-32,42) if dentro((i+.5)*s,(j+.5)*s)}; idx={}; xy=[]; fs=[]
    for i,j in sorted(cel): fs.append([idx.setdefault(q,len(idx)) for q in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    inv={v:q for q,v in idx.items()}; zs=[]
    for n in range(len(inv)):
        i,j=inv[n]; x,y=i*s,j*s; beira=not all((i-a,j-b) in cel for a in(0,1) for b in(0,1)); d,m=perto(x,y)
        if beira: x,y=m.x,m.y; d=0
        xy.append((x,y,d))
    viz={n:set() for n in inv}
    for f in fs:
        for a,b in zip(f,f[1:]+f[:1]): viz[a].add(b); viz[b].add(a)
    base=[max(chao(x+a,y+b) for a in(-.02,0,.02) for b in(-.02,0,.02)) for x,y,d in xy]; z=list(base)
    for _ in range(26): # estica o pano sobre as saliências; nunca entra na pedra
        z=[max(base[n],z[n]*.35+.65*sum(z[m] for m in viz[n])/len(viz[n])-.0012) for n in range(len(z))]
    vs=[]
    for n,(x,y,d) in enumerate(xy):
        o=V((x*4,y*4,2)); g=min(d,.05)/.05; dobra=abs(math.sin(x*24*(1-.25*y)+3.2*noise.noise(o*.7))); h=.012+.022*g+.020*dobra*g*(.55+.45*min(1,max(0,.5-y)))+.012*noise.noise(o*2)
        if abs(x+.012*math.sin(y*9))<.014 and -.56<y<.47: h-=.012
        if y>.5: h+=.045*math.sin((y-.5)/.285*math.pi)*g
        vs.append((x,y,z[n]+h+(0 if cai else .05*g*max(0,1-abs(x)*2.6)*(.6+.4*math.sin((y+.6)*3)))))
    if cai is False: # sem o chão embaixo, as mangas pendem ao lado do corpo
        for q,(x,y,z_) in enumerate(vs):
            l=1 if x>0 else -1; w=min(1,max(0,(abs(x)-.215)/.09))*min(1,max(0,(y+.02)/.05)) if abs(x)>.215 else 0
            if w>0:
                a=rad(-34*w)*l; px,py=l*.20,.36; dx,dy=x-px,y-py; vs[q]=(px+dx*math.cos(a)-dy*math.sin(a),py+dx*math.sin(a)+dy*math.cos(a),z_+.03*w)
    if cai is False: # as costas da capa, para não se ver através
        qv=[(x,y,-.02) for x,y,z_ in vs]; k.malha(qv,[f[::-1] for f in fs],'capa_amarela',[[(vs[q][0],vs[q][1]) for q in f[::-1]] for f in fs],tom=.2)
    k.malha(vs,fs,'capa_amarela',[[(vs[q][0],vs[q][1]) for q in f] for f in fs],tom=.5); E={}
    for f in fs:
        for a,b in zip(f,f[1:]+f[:1]): E[(a,b)]=1
    for a,b in [e for e in E if (e[1],e[0]) not in E]: # barra dobrada
        p,q=vs[a],vs[b]; k.malha([p,q,(q[0]*.985,q[1]*.985,z[b]-.004),(p[0]*.985,p[1]*.985,z[a]-.004)],[[1,0,3,2]],'capa_amarela',tom=.4)
    alt=lambda x,y: min(((v[0]-x)**2+(v[1]-y)**2,v[2]) for v in vs)[1]
    for y in(.38,.22,.06,-.1,-.26): h=alt(.035,y); k.torno([(1e-5,.008),(.010,.007),(.014,.003),(.014,-.004)][::-1],14,(.035,y,h),'metal_escuro'); k.caixa((.042,.012,.004),(.012,y,h+.002),mat='metal_escuro',ch=.0015)
    for s_ in(-1,1): h=alt(s_*.14,-.22); k.caixa((.125,.05,.007),(s_*.14,-.2,h+.004),(0,0,s_*4),'capa_amarela',ch=.003,tom=.25)
    k.salvar(centro_chuva=False,liso=70,ao=10,raio=.2)

@objeto
def figura():
    """o que se vê da galeria: uma capa amarela em pé, sem rosto"""
    k=Peca('figura',21)
    def pano(perfil,n,cy=0,fundo=.74,dobras=9,tomb=0.,fase=0.):
        """perfil (raio, altura, quanto dobra); costura vertical e barra irregular"""
        vs=[]; fs=[]; uv=[]; m=len(perfil)
        for r,h,q in perfil:
            for i in range(n):
                t=2*math.pi*i/n; w=1+q*(.6*abs(math.sin(t*dobras/2+fase+.8*noise.noise(V((math.cos(t)*1.3,math.sin(t)*1.3,h*2)))))-.3)+.03*noise.noise(V((math.cos(t)*2,math.sin(t)*2,h*4))); vs.append((r*w*math.cos(t),cy+tomb*h+r*w*fundo*math.sin(t),h+q*.10*noise.noise(V((math.cos(t)*2,math.sin(t)*2,9)))))
        for j in range(m-1):
            for i in range(n): a=j*n+i; b=j*n+(i+1)%n; fs.append([a,b,b+n,a+n]); uv.append([(i/n*1.6,j/m),((i+1)/n*1.6,j/m),((i+1)/n*1.6,(j+1)/m),(i/n*1.6,(j+1)/m)])
        k.malha(vs,fs,'capa_amarela',uv,tom=.5)
    pano([(.27,.23,.5),(.305,.20,.5),(.295,.32,.44),(.275,.45,.36),(.25,.6,.26),(.228,.74,.16),(.212,.86,.08),(.185,.94,.04),(.13,1.0,.02),(.085,1.045,0),(.07,1.08,0)],56)
    # capuz: casca com a boca aberta e nada dentro
    n=36; m=20; C=V((0,.015,1.185)); vs=[]; fs=[]; uv=[]; ab=lambda t,p: math.sin(p)*math.cos(t+math.pi/2)
    for j in range(m+1):
        p=.16+(math.pi-.16)*j/m # 0 na boca, pi na nuca
        for i in range(n):
            t=2*math.pi*i/n; r=.62+.38*min(1,(p-.16)/.95); x=math.sin(max(p,.62))*math.cos(t)*.128*(1+.05*noise.noise(V((math.cos(t)*2,p*2,1)))); z=math.sin(max(p,.62))*math.sin(t)*.158; y=-math.cos(max(p,.62))*.15+(.05*(1-p/.62) if p<.62 else 0)
            if z>0 and p>1.6: z+=.02*math.sin((p-1.6)*1.8)
            vs.append((C.x+x,C.y+y,C.z+z))
    for j in range(m):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; fs.append([a,b,b+n,a+n]); uv.append([(i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m)])
    k.malha(vs,fs,'capa_amarela',uv,tom=.5)
    q=[C+V((math.cos(2*math.pi*i/n)*.076,-.119,math.sin(2*math.pi*i/n)*.094)) for i in range(n+1)]; k.tubo(q,.0075,7,'capa_amarela',tom=.35)
    k.malha([tuple(p+V((0,.035,0))) for p in q[:-1]]+[tuple(C+V((0,.06,0)))],[[i,(i+1)%n,n] for i in range(n)],'vazio',tom=.5)
    for s_ in(-1,1): # mangas compridas demais, vazias na ponta
        k.tubo([(s_*.13,0,.965),(s_*.185,.005,.9),(s_*.225,-.005,.8),(s_*.245,-.02,.69),(s_*.255,-.04,.58),(s_*.262,-.055,.5),(s_*.258,-.058,.47)],[.05,.062,.06,.057,.062,.07,.06],16,'capa_amarela',tom=.5)
        k.torno([(1e-5,0),(.055,.0),(.06,.03),(.05,.09),(.052,.22),(.056,.3),(1e-5,.3)],16,(s_*.085,0,-.04),'metal_vermelho',tom=.3); k.caixa((.1,.2,.05),(s_*.085,-.04,-.02),mat='metal_vermelho',ch=.02,seg=2)
    for h in(.9,.78,.66,.54): k.torno([(1e-5,.006),(.011,.005),(.014,0)][::-1],12,T=M.Translation((.03,-(.17+(.9-h)*.10),h))@M.Rotation(rad(90),4,'X'),mat='metal_escuro')
    k.salvar(centro_chuva=False,liso=80,ao=14,raio=.25)
# ---------- achados: coisas pequenas, fora do caminho
def folha_arte(k,w,h,mat,curva=.012,n=12,dobra=()):
    """folha com a arte inteira; cantos levantam, vincos marcam"""
    f=lambda x,y: .003+curva*(abs(2*x-1)**3*(.35+.65*y)+.35*abs(2*y-1)**4)+.0022*noise.noise(V((x*3,y*3,k.nome.__len__())))+sum(.0035*max(0,1-abs(y-d)*14) for d in dobra); vs=[(-w/2+w*i/n,-h/2+h*j/n,f(i/n,j/n)) for j in range(n+1) for i in range(n+1)]; fs=[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(n) for i in range(n)]
    k.malha(vs,fs,mat,[[((q%(n+1))/n,(q//(n+1))/n) for q in g] for g in fs],tom=0.); k.malha([(x,y,z-.0012) for x,y,z in vs],[g[::-1] for g in fs],'papel',[[(vs[q][0]*3,vs[q][1]*3) for q in g] for g in fs],tom=.5)
def folha_papel(k,w,h,p=(0,0,0),rz=0,mat='papel',curva=.012):
    b=k.base; k.base=b@M.Translation(p)@rot2(rz); n=6; vs=[(-w/2+w*i/n,-h/2+h*j/n,.003+curva*(abs(i/n-.5)*2)**2*(j/n)+k.g(0,.0015)) for j in range(n+1) for i in range(n+1)]
    fs=[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(n) for i in range(n)]; k.malha(vs,fs,mat,[[(vs[q][0]*3,vs[q][1]*3) for q in f] for f in fs],tom=.6); k.malha([(x,y,z-.0015) for x,y,z in vs],[f[::-1] for f in fs],mat,tom=.5); k.base=b
def linhas(k,w,h,n,z=.012,mat='tinta_preta'):
    for i in range(n): L=w*k.g(.55,.86); k.caixa((L,.0022,.0006),(-w*.43+L/2,h*.4-i*h*.8/n,z),mat=mat,ch=0)
@objeto
def papel(): k=Peca('papel',41); folha_arte(k,.15,.21,'arte_papel',.010,dobra=(.36,.68)); k.salvar(centro_chuva=False,ao=0,liso=80)
@objeto
def postal(): k=Peca('postal',42); folha_arte(k,.15,.10,'arte_postal',.004); k.salvar(centro_chuva=False,ao=0,liso=80)
@objeto
def jornal(): k=Peca('jornal',43); folha_arte(k,.30,.40,'arte_jornal',.018,dobra=(.5,)); k.salvar(centro_chuva=False,ao=0,liso=80)
@objeto
def garrafa():
    k=Peca('garrafa',44); k.base=M.Translation((0,0,.043))@M.Rotation(rad(86),4,'X'); k.torno([(1e-5,.014),(.024,.010),(.036,.001),(.040,.002),(.0425,.010),(.0425,.165),(.040,.182),(.031,.202),(.020,.218),(.0145,.232),(.0135,.285),(.0165,.287),(.0170,.296),(.0140,.300),(.0110,.300)],32,mat='vidro_garrafa',tom=.5)
    k.torno([(1e-5,.268),(.0108,.268),(.0118,.302),(.0112,.312),(1e-5,.313)],14,mat='madeira_interna'); P=[]; vs=[]; N=34 # o bilhete enrolado
    for i in range(N+1): a=i*.42; r=.007+.00032*i; P.append((r*math.cos(a)+.010,r*math.sin(a)-.018))
    for z in(.035,.175): vs+=[(x,y,z) for x,y in P]
    fs=[[i,i+1,i+N+2,i+N+1] for i in range(N)]; uv=[[(i/N,.1),((i+1)/N,.1),((i+1)/N,.9),(i/N,.9)] for i in range(N)]; k.malha(vs,fs,'arte_papel',uv,tom=0.); k.malha([(x*.998,y*.998,z) for x,y,z in vs],[f[::-1] for f in fs],'papel',uv,tom=.5); k.tubo([(.010+.0185*math.cos(rad(a)),-.018+.0185*math.sin(rad(a)),.105) for a in range(0,361,30)],.0011,5,'la_vermelha')
    k.salvar(centro_chuva=False)
@objeto
def mala():
    k=Peca('mala',45); k.caixa((.62,.42,.18),(0,0,.09),mat='couro',ch=.03,seg=2,torto=.006); k.caixa((.63,.43,.012),(0,0,.115),mat='metal_escuro',ch=.003)
    for s in(-1,1): k.caixa((.05,.44,.19),(s*.19,0,.092),mat='madeira_escura',ch=.006); k.caixa((.04,.012,.05),(s*.19,-.222,.115),mat='latao',ch=.003)
    k.tubo([(-.08,-.215,.09),(-.06,-.26,.09),(.06,-.26,.09),(.08,-.215,.09)],.011,6,'couro'); folha_papel(k,.14,.07,(.02,.03,.186),14); folha_papel(k,.14,.07,(.05,-.05,.19),-9); k.salvar(centro_chuva=False)
@objeto
def pipa():
    """pipa de lençol e papel de presente, varetas amarradas, rabiola de retalho: feita em casa, voa torta"""
    k=Peca('pipa',61); n=8; A=[V((0,0,.46)),V((.34,0,.10)),V((0,0,-.52)),V((-.34,0,.10))]; c=V((0,.035,.08))
    for i,m in enumerate(('tecido_claro','la_vermelha','tecido_claro','tecido_azul')): # quatro panos, barriga de vento
        a,b=A[i],A[(i+1)%4]; vs=[]; fs=[]
        for r in range(n+1):
            for t in range(n+1): q=a.lerp(b,t/n); u=r/n; pt=c.lerp(q,u); vs.append(tuple(pt+V((0,.030*math.sin(math.pi*u)*math.sin(math.pi*t/n)+k.g(-.0015,.0015),0))))
        for r in range(n):
            for t in range(n): x=r*(n+1)+t; fs.append([x,x+1,x+n+2,x+n+1])
        k.malha(vs,fs,m); k.malha([(x,y+.004,z) for x,y,z in vs],[f[::-1] for f in fs],m) # frente e avesso
    k.entre((0,-.004,.47),(0,-.004,-.53),.0042,n=8,mat='madeira_movel'); k.entre((-.35,-.010,.10),(.35,-.010,.10),.0040,n=8,mat='madeira_movel')
    k.tubo([A[0],A[1],A[2],A[3],A[0]],.0022,6,'corda'); [k.tubo([V((.012*math.cos(a),-.007+.012*math.sin(a),.10+.004*math.sin(3*a))) for a in [j*.7 for j in range(10)]],.0016,5,'corda') for _ in range(2)]
    P=[V((.10*math.sin(i*.55)*min(i/5,1),.05*math.sin(i*.4),-.52-i*.085)) for i in range(20)]; k.tubo(P,.0022,6,'corda')
    for i in range(2,20,3): # laços de retalho
        o=P[i]; m=('la_vermelha','tecido_azul','tecido_claro')[i%3]
        for sx in(-1,1): vs=[tuple(o+V(q)) for q in((0,0,0),(sx*.055,.012,.026),(sx*.062,-.010,-.022))]; k.malha(vs,[[0,1,2]],m); k.malha([(x,y+.002,z) for x,y,z in vs],[[2,1,0]],m)
    k.salvar(ao=4,centro_chuva=False,raio=.4,liso=60,recalc=False)
O['pipa']=pipa
def barquinho():
    """lata de conserva dobrada à mão, vela de lençol, dois bonecos de mãos dadas"""
    k=Peca('barquinho',46); n=20; L=.29
    def sec(t,off=0.): # t 0 popa, 1 proa
        w=(.050*(1-max(0,(t-.35)/.65)**2.4)*(1-.28*max(0,(.35-t)/.35)**2)+.0004); s=.022*max(0,t-.45)**2*3.3; x=(t-.5)*L; pf=[(-1,.058+s),(-.93,.034+s*.8),(-.72,.013+s*.5),(-.30,.003+s*.3),(.30,.003+s*.3),(.72,.013+s*.5),(.93,.034+s*.8),(1,.058+s)]; return [(x,y*max(w-off,.0002)+.0008*math.sin(t*37+y*5),z+off*.6) for y,z in pf]
    for off,m,rev in((0,'metal_zinco',0),(.0014,'metal_ferrugem',1)):
        vs=[p for i in range(n+1) for p in sec(i/n,off)]; fs=[[i*8+j,i*8+j+1,i*8+j+9,i*8+j+8] for i in range(n) for j in range(7)]+[[7-j for j in range(8)]]; fs=[f[::-1] if rev else f for f in fs]; k.malha(vs,fs,m,[[(vs[q][0]*3,vs[q][1]*3+vs[q][2]*3) for q in f] for f in fs],tom=.5)
    k.tubo([sec(i/n)[0] for i in range(n+1)]+[sec(i/n)[7] for i in range(n,-1,-1)]+[sec(0)[0]],.0017,7,'metal_zinco') # borda enrolada
    for i in(3,9,15): [k.torno([(1e-5,.0015),(.0022,.001),(.0026,0)],8,mat='metal_escuro',T=M.Translation(V(sec(i/n)[6 if s>0 else 1])+V((0,s*.0008,.006)))@M.Rotation(rad(-90*s),4,'X')) for s in(-1,1)]
    k.caixa((.05,.074,.004),(-.055,0,.034),mat='madeira_movel',ch=.001); k.cil(.0032,.185,(.030,0,.005),.0022,10,'madeira_movel',ch=.0005,torto=.001); k.entre((.032,0,.052),(-.075,0,.060),.0022,n=8,mat='madeira_movel') # mastro e retranca
    N=12; g=lambda u,v: V((.027-(.098-.074*v)*u,.016*math.sin(math.pi*u)*math.sin(math.pi*(.15+.75*v))+.0016*math.sin(u*19+v*7),.064+.112*v+.008*u*(1-v))); vs=[g(i/N,j/N) for j in range(N+1) for i in range(N+1)]; fs=[[j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i] for j in range(N) for i in range(N)]; uv=[[(vs[q].x*2,vs[q].z*2) for q in f] for f in fs]; k.malha(vs,fs,'tecido_claro',uv,tom=.5); k.malha([v+V((0,-.0006,0)) for v in vs],[f[::-1] for f in fs],'tecido_claro',uv,tom=.5)
    for i in range(5): z=.068+i*.025; k.tubo([(.030+.0042*math.cos(rad(a)),.0042*math.sin(rad(a)),z) for a in range(0,361,45)],.0007,4,'corda')
    k.tubo([(.030,0,.186),(.085,0,.120),(L/2-.004,0,.077)],.0007,4,'corda'); k.tubo([(.030,0,.186),(-.06,.028,.115),(-.115,.044,.060)],.0007,4,'corda')
    for y,h,m in((-.0135,.062,'esmalte_azul'),(.0135,.044,'la_vermelha')): # o pai e a filha, talhados a canivete
        x=-.058; b=.036; k.torno([(1e-5,0),(.0088,0),(.0094,.004),(.0070,h*.45),(.0078,h*.62),(.0040,h*.70),(1e-5,h*.71)],12,(x,y,b),m,tom=.5); k.torno([(1e-5,h*.66),(.0048,h*.71),(.0066,h*.82),(.0056,h*.93),(1e-5,h*.99)],12,(x,y,b),'madeira_interna',tom=.9); k.torno([(.0070,h*.86),(.0066,h*.94),(.0040,h*1.02),(1e-5,h*1.04)],10,(x,y,b),'madeira_movel')
    k.tubo([(-.058,-.0075,.074),(-.055,-.002,.060),(-.055,.002,.059),(-.058,.0075,.065)],.0021,6,'madeira_interna'); k.tubo([(-.0535,-.0015,.0625),(-.0525,.0005,.057)],.0009,5,'latao') # a cola no corte
    k.salvar(centro_chuva=False,ao=14,raio=.1,liso=55)
@objeto
def conchas():
    k=Peca('conchas',47)
    def leque(x,y,r,rz,mat):
        R=11; n=R*4; m=9; T=M.Translation((x,y,.001))@rot2(rz); vs=[]
        for i in range(m+1):
            t=i/m
            for j in range(n+1): a=rad(-78+156*j/n); c=.5+.5*math.cos(2*math.pi*R*j/n); q=r*(.05+.95*t)*(1+.045*c*t)*(1-.10*(abs(a)/1.36)**4); z=r*.34*math.sin(math.pi*min(1,.10+.88*(1-t)**.62))*math.cos(a*.92)**.6+c*r*.032*t+.0006; vs.append((q*math.sin(a),q*math.cos(a)-r*.5,z))
        fs=[[i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1] for i in range(m) for j in range(n)]; uv=[[(vs[q][0]*2,vs[q][1]*2) for q in f] for f in fs]; k.malha(vs,fs,mat,uv,T=T); k.malha([(a,b,max(c-.0012,0)) for a,b,c in vs],[f[::-1] for f in fs],'louca',uv,T=T)
        for s in(-1,1): k.malha([T@V(p) for p in((0,-r*.52,.003),(s*r*.36,-r*.50,.0015),(s*r*.27,-r*.22,.003),(0,-r*.30,r*.10))],[[0,1,2,3] if s>0 else [3,2,1,0]],mat,[[(0,0),(.1,0),(.1,.1),(0,.1)]])
    def caracol(x,y,r,rz,mat):
        P=[]; Q=[]; v=4.6
        for i in range(int(v*22)+1): t=i/(v*22); f=(1-t)**1.25; a=2*math.pi*v*t; P.append(V((r*.52*f*math.cos(a),r*.52*f*math.sin(a),r*1.9*(1-f)))); Q.append(max(r*.50*f,.0007))
        b=k.base; k.base=b@M.Translation((x,y,r*.80))@rot2(rz)@M.Rotation(rad(78),4,'Y'); k.tubo(P,Q,12,mat); k.base=b
    for i in range(9):
        r=.013+i*.0038; x=-.36+i*.076+i*i*.0014; (caracol if i in(2,6) else leque)(x,k.g(-.006,.006),r*(.62 if i in(2,6) else 1),k.g(-22,22)+(180 if i%4==1 else 0),('concha_creme','concha_rosa','concha_creme','louca')[i%4])
    # o grampo da June
    q=k.base; k.base=q@M.Translation((.475,0,.004))@rot2(24); k.tubo([(-.029,.0035,.001),(.022,.0035,.0025),(.028,0,.002),(.022,-.0035,.0015),(-.029,-.0035,.001)],.0013,7,'esmalte_vermelho'); k.caixa((.034,.0095,.0035),(-.008,0,.0035),mat='esmalte_vermelho',ch=.0014,seg=2); k.base=q
    k.salvar(centro_chuva=False,ao=10,raio=.05,liso=70)
@objeto
def luvinha():
    """luva de criança, lã grossa: punho sanfonado e esticado, faixa clara, remendo de linha de pesca no polegar"""
    k=Peca('luvinha',48); n=40; A=[]; Y=[-.062,-.056,-.048,-.040,-.032,-.024,-.016,-.008,0,.006,.014,.022,.030,.038,.046,.054,.062,.070,.078,.086,.093,.099,.1035,.106]
    def meia(y): 
        if y<0: t=-y/.062; return .0255+.0055*t+.004*math.sin(y*160)*t, .0085+.002*t
        if y<.05: return .0265+.0095*min(1,y/.035)**.8, .0105+.0035*min(1,y/.03)
        t=(y-.05)/.0565; return .036*(1-t**2.6)**.5+.0006, .014*(1-t**2.4)**.6+.0006
    for i,y in enumerate(Y):
        w,h=meia(y); a_=[]
        for j in range(n): a=2*math.pi*j/n; f=1+(.085*math.cos(a*16) if y<-.002 else .018*noise.noise(V((math.cos(a)*3,y*60,math.sin(a)*3)))); a_.append((w*f*math.cos(a)+.006*math.sin(y*14),y,max(h*f*(1+math.sin(a))+.0015*math.sin(y*70+a),.0006)))
        A.append(a_)
    costura(k,[a[::-1] for a in A],lambda i: 'la_creme' if Y[i] in(.030,.046) else 'la_vermelha')
    for i in range(9): x=-.027+i*.0068; z=.029-.0035*(abs(i-4)/4)**2*4; [k.caixa((.0030,.0030,.0012),(x+d*.0024+.005,.0415+q*.0024,z),(0,0,45),'la_creme',ch=0) for d,q in((0,1),(1,0),(-1,0),(0,-1))]
    P=[(.026,.012,.013),(.038,.020,.014),(.050,.033,.014),(.057,.047,.013),(.059,.057,.012),(.0595,.0625,.0115)]; k.tubo(P,[.010,.0125,.0128,.0112,.0075,.002],14,'la_vermelha')
    for i in range(5): t=i/4; x,y=.0475+.007*t,.0315+.013*t; k.tubo([(x-.0065,y+.004,.0245),(x,y,.0268),(x+.0065,y-.004,.0245)],.0005,4,'louca') # linha de pesca
    k.tubo([(.030,-.060,.006),(.040,-.070,.002),(.036,-.083,.002),(.047,-.092,.0025)],.0011,5,'la_vermelha'); k.salvar(centro_chuva=False,ao=16,raio=.06,liso=80)
@objeto
def marcas():
    """sulcos longos na madeira; encosta na parede, frente = -Y"""
    k=Peca('marcas',49)
    for i in range(4):
        x=-.12+i*.075; P=[]; 
        for j in range(12): t=j/11; P.append((x+.05*t+.012*math.sin(t*5+i)+k.g(-.003,.003),1.0-t*(.95-.12*abs(i-1.5))))
        for (a,b),(c,d) in zip(P,P[1:]): w=.013*(1-.45*abs((b-.5)*1.6)); w2=w*k.g(1.5,2.3); k.malha([(a-w,-.0045,b),(a+w,-.0045,b),(c+w,-.0045,d),(c-w,-.0045,d)],[[3,2,1,0]],'sulco'); [k.malha([(a+s*w,-.004,b),(a+s*w2,-.002,b),(c+s*w2,-.002,d),(c+s*w,-.011,d)],[[3,2,1,0] if s>0 else [0,1,2,3]],'reboco_interno',tom=.9) for s in(-1,1)]
    k.salvar(centro_chuva=False,ao=0)
@objeto
def desenho_june():
    """o Senhor Farol, em giz de cera (arte em arte/python/artes.py); frente = -Y"""
    k=Peca('desenho_june',50); T=k.base; k.base=T@M.Rotation(rad(90),4,'X'); folha_arte(k,.3,.42,'arte_desenho',.010,dobra=(.33,.66)); [k.torno([(1e-5,.0055),(.0035,.0045),(.0045,.002),(1e-5,-.004)],10,(x,.20,.014),'latao') for x in(-.138,.138)]; k.base=T; k.salvar(centro_chuva=False,ao=0,liso=80)
# ---------- primeira pessoa: o lampião do barco e a mão de luva
@objeto
def mao_direita(): import mao; mao.mao_direita() # está em mao.py
@objeto
def mao_lampiao(): import mao; mao.mao_lampiao()
@objeto
def mao_lanterna(): import mao; mao.mao_lanterna()
@objeto
def lanterna_velha(): import mao; mao.lanterna_velha()

if __name__=='__main__':
    T_={**_E,**O}; p=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(O)
    for n in p: T_[n]()
