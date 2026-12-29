"""Farol, casas, cais, postes e antena. Uso: blender -b --factory-startup --python arte/blender/estruturas.py [-- nome ...]"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
MODELOS={}
def modelo(f): MODELOS[f.__name__]=f; return f
def rot2(a): return M.Rotation(rad(a),4,'Z')

# ---------- paredes: trabalham num plano local x (comprimento), z (altura), y=0 face externa, y>0 para dentro
def livres(a,b,cortes):
    """subtrai intervalos"""
    seg=[(a,b)]
    for c,d in cortes:
        n=[]
        for p,q in seg:
            if d<=p or c>=q: n.append((p,q)); continue
            if c>p: n.append((p,c))
            if d<q: n.append((d,q))
        seg=n
    return [(p,q) for p,q in seg if q-p>.03]
def parede(k,T,w,h,vaos,estilo,mat,mat_int,esp=.16,pico=0.,falhas=.03,col=True):
    """vaos: (x0,x1,z0,z1). pico: altura extra do oitão no meio."""
    ant=k.base; k.base=ant@T; topo=lambda x: h+(pico*(1-abs(x)/(w/2)) if pico else 0)
    # miolo e colisão em colunas
    xs=sorted({-w/2,w/2,*[v[0] for v in vaos],*[v[1] for v in vaos],*([0.] if pico else [])})
    for a,b in zip(xs,xs[1:]):
        m=(a+b)/2; z0s=[(v[2],v[3]) for v in vaos if v[0]<=m<=v[1]]
        for p,q in livres(0,h,z0s):
            k.caixa((b-a+.002,esp-.05,q-p),(m,esp/2,(p+q)/2),mat='madeira_escura' if estilo!='reboco' else mat,ch=0)
            if col: k.col((b-a,esp+.04,q-p),(m,esp/2,(p+q)/2))
        if pico: # triângulo do oitão
            za,zb=topo(a)-h,topo(b)-h; y0,y1=.03,esp-.03; k.malha([(a,y0,h),(b,y0,h),(b,y0,h+zb),(a,y0,h+za),(a,y1,h),(b,y1,h),(b,y1,h+zb),(a,y1,h+za)],[[0,1,2,3],[5,4,7,6]],'madeira_escura' if estilo!='reboco' else mat,[[(a,0),(b,0),(b,zb),(a,za)],[(b,0),(a,0),(a,za),(b,zb)]])
    if estilo=='horizontal':
        z=0.; al=.17
        while z<h+pico-.05:
            zt=z+al; x_lim=w/2 if z<h else (w/2)*(1-(z-h)/pico); x_top=w/2 if zt<=h else max(0,(w/2)*(1-(zt-h)/pico))
            for a,b in livres(-x_lim,x_lim,[(v[0],v[1]) for v in vaos if v[2]<zt-.05 and v[3]>z+.05]):
                x=a
                while x<b-.02:
                    e=min(b,x+k.g(1.1,3.2)); e=b if b-e<.5 else e
                    if k.r.random()>falhas:
                        fa=(x_lim-x_top) if x==a and a<=-x_lim+.001 else 0; fb=(x_lim-x_top) if e==b and b>=x_lim-.001 else 0; L=e-x
                        solta=k.g(1.5,4) if k.r.random()<.05 else 0
                        k.caixa((L-.006,.026,al+.025),((x+e)/2,-.018,z+al/2),(-5,solta*k.r.choice((-1,1)),0),mat,ch=.006,torto=.004,forma=(lambda v,L=L,fa=fa,fb=fb: (v.x+(fa if v.x<0 else -fb)*(v.z>0),v.y,v.z)) if fa or fb else None)
                    x=e
            z+=al
    elif estilo=='cedro': # telhas de cedro nas paredes
        al=.155; nr=int((h+pico)/al)
        for r_ in range(nr):
            z=r_*al; lim=w/2 if z+al<=h else (w/2)*max(0,1-(z+al*.7-h)/max(pico,.01)); 
            for a,b in livres(-lim,lim,[(v[0],v[1]) for v in vaos if v[2]<z+al-.03 and v[3]>z+.03]):
                x=a-(.07 if r_%2 else 0)
                while x<b-.03:
                    l=k.g(.1,.22); p_=max(x,a); q=min(x+l,b); x+=l
                    if q-p_<.035 or k.r.random()<falhas: continue
                    k.caixa((q-p_-.006,.014,al+.05+k.g(-.012,.012)),((p_+q)/2,-.022,z+al/2+k.g(-.006,.006)),(-4.5,k.g(-1.1,1.1) if k.r.random()>.02 else k.g(5,12),0),mat,ch=0,torto=.003)
    elif estilo=='vertical':
        x=-w/2
        while x<w/2-.01:
            l=min(k.g(.15,.23),w/2-x); m=x+l/2
            for p,q in livres(-.05,topo(m)-.02,[(v[2],v[3]) for v in vaos if v[0]<m<v[1]]):
                if k.r.random()<falhas: continue
                d=(topo(x)-topo(x+l))/2 if q>h else 0; baixo=k.g(0,.06) if p<0 else 0
                k.caixa((l-.007,.028,q-p-baixo),(m,-.016,(p+q+baixo)/2),(k.g(-.4,.4),0,k.g(-1.5,1.5)),mat,ch=.006,torto=.003,forma=(lambda v,d=d: (v.x,v.y,v.z+(d if v.x<0 else -d)*(v.z>0))) if d else None)
            x+=l
    elif estilo=='reboco':
        xs2=sorted({-w/2,w/2,*[v[0] for v in vaos],*[v[1] for v in vaos]})
        for a,b in zip(xs2,xs2[1:]):
            for p,q in livres(0,h,[(v[2],v[3]) for v in vaos if v[0]<=(a+b)/2<=v[1]]): k.caixa((b-a+.004,.05,q-p+.004),((a+b)/2,-.005,(p+q)/2),mat=mat,ch=0,tom=.5)
    # interior em tábuas verticais
    if mat_int:
        x=-w/2+.05
        while x<w/2-.06:
            l=min(k.g(.13,.2),w/2-.05-x); m=x+l/2
            for p,q in livres(0,topo(m)-.02,[(v[2],v[3]) for v in vaos if v[0]<m<v[1]]): k.caixa((l-.005,.02,q-p),(m,esp+.006,(p+q)/2),mat=mat_int,ch=.005,torto=.002)
            x+=l
    k.base=ant
def janela(k,T,x,z,w,h,mat='madeira_moldura',esp=.16,vidro='vidro_janela',folhas=(2,2),grade=False,empeno=0):
    ant=k.base; k.base=ant@T@M.Translation((x,0,z))@M.Rotation(rad(empeno),4,'Y'); f=.09
    for sx in(-1,1): k.caixa((f,.09,h+.1),(sx*(w/2+f/2-.02),-.045,0),(0,k.g(-.6,.6),0),mat,torto=.004); k.caixa((.05,esp+.1,h),(sx*(w/2-.02),esp/2+.02,0),mat=mat,ch=.006); k.caixa((f,.04,h+.1),(sx*(w/2+f/2),esp+.03,0),mat=mat)
    k.caixa((w+.34,.12,.1),(0,-.055,h/2+.07),(0,k.g(-1,1),0),mat,torto=.004); k.caixa((w+.32,.17,.055),(0,-.08,-h/2-.03),(7,0,0),mat,torto=.003); k.caixa((w+.24,.05,.09),(0,esp+.03,h/2+.05),mat=mat); k.caixa((w+.26,.13,.04),(0,esp+.05,-h/2-.02),mat=mat)
    for i in range(1,folhas[0]): k.caixa((.032,.045,h),(-w/2+w*i/folhas[0],.045,0),mat=mat,ch=.006)
    for i in range(1,folhas[1]): k.caixa((w,.04,.032),(0,.045,-h/2+h*i/folhas[1]),mat=mat,ch=.006)
    for sx in(-1,1): k.caixa((.05,.05,h),(sx*(w/2-.05),.045,0),mat=mat,ch=.006)
    for sz in(-1,1): k.caixa((w,.05,.05),(0,.045,sz*(h/2-.025)),mat=mat,ch=.006)
    y=.05; k.quad([(-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2)],vidro,.5); k.quad([(w/2,y+.006,-h/2),(-w/2,y+.006,-h/2),(-w/2,y+.006,h/2),(w/2,y+.006,h/2)],vidro,.5)
    if grade:
        for i in range(5): k.entre((-w/2+w*(i+.5)/5,-.03,-h/2-.02),(-w/2+w*(i+.5)/5,-.03,h/2+.02),.014,n=6,mat='metal_ferrugem')
        k.entre((-w/2,-.03,0),(w/2,-.03,0),.012,n=6,mat='metal_ferrugem')
    k.col((w,.08,h),(0,.06,0)); k.base=ant
def batente(k,T,x,w,h,mat='madeira_moldura',esp=.16):
    ant=k.base; k.base=ant@T@M.Translation((x,0,0))
    for s in(-1,1): k.caixa((.11,.07,h+.06),(s*(w/2+.045),-.04,h/2),mat=mat,torto=.004); k.caixa((.04,esp+.06,h),(s*(w/2-.005),esp/2,h/2),mat=mat,ch=.006); k.caixa((.1,.04,h),(s*(w/2+.045),esp+.03,h/2),mat=mat)
    k.caixa((w+.36,.09,.13),(0,-.05,h+.07),(0,k.g(-1,1),0),mat,torto=.004); k.caixa((w,esp+.06,.04),(0,esp/2,h-.01),mat=mat); k.caixa((w+.2,.04,.1),(0,esp+.03,h+.05),mat=mat); k.caixa((w,esp+.1,.04),(0,esp/2,.0),mat='madeira_escura'); k.base=ant
def telhado(k,w,p,h,pico,beiral=.42,mat='telha',buracos=(),falta=.035,forro=True,oitao=.36):
    """duas águas com cumeeira em X; w comprimento, p profundidade"""
    dy=p/2+beiral; q=pico/(p/2); inc=math.atan(q); L=dy/math.cos(inc); W=w+2*oitao; ztopo=h+pico+.05
    for lado in(-1,1):
        R=M.Translation((0,0,ztopo))@M.Rotation(0 if lado<0 else math.pi,4,'Z')@M.Rotation(inc,4,'X') # y local negativo desce
        n=int(W/.26); cx=[-W/2+W*(i+.5)/n for i in range(n)]
        for i in range(int(W/.62)+1): # caibros
            x=-W/2+.06+(W-.12)*i/int(W/.62); k.caixa((.055,L,.09),T=R@M.Translation((x,-L/2,-.075)),mat='madeira_escura',ch=.006)
        fil=int(L/.17)
        for j in range(fil): # ripado, com frestas reais nos buracos
            y=-L*(j+.5)/fil
            segs=livres(-W/2,W/2,[(bx-br,bx+br) for bl,bx,by,br in buracos if bl==lado and abs(y+by)<br*.6]) 
            for a,b in segs: k.caixa((b-a,L/fil-.008,.02),T=R@M.Translation(((a+b)/2,y,-.02)),mat='madeira_escura',ch=0)
        nf=int(L/.2)
        for j in range(nf):
            y=-L+(j+.5)*L/nf-.02; x=-W/2+(-.13 if j%2 else 0)
            while x<W/2-.04:
                l=k.g(.2,.31); a=max(x,-W/2-.02); b=min(x+l,W/2+.02); m=(a+b)/2; x+=l
                fora=any(bl==lado and math.hypot(m-bx,(y+by)*1.1)<br*k.g(.8,1.25) for bl,bx,by,br in buracos)
                if fora or k.r.random()<falta or b-a<.05: continue
                t=k.g(-1.2,1.2); 
                if k.r.random()<.03: t=k.g(6,18)*k.r.choice((-1,1))
                k.caixa((b-a-.01,.31+k.g(-.02,.03),.018),T=R@M.Translation((m,y,.018+k.g(0,.006)))@M.Rotation(rad(-3.6),4,'X')@M.Rotation(rad(t),4,'Z'),mat=mat,ch=0,torto=.005)
        for x in(-1,1): k.caixa((.035,L+.02,.17),T=R@M.Translation((x*(W/2+.01),-L/2,-.045)),mat='madeira_moldura',torto=.004) # tabeira
        k.caixa((W,.03,.14),T=R@M.Translation((0,-L-.005,-.05)),mat='madeira_moldura',torto=.005)
        k.col((W,L,.12),T=R@M.Translation((0,-L/2,-.03)))
        k.caixa((W+.04,.17,.022),T=R@M.Translation((0,-.075,.055)),mat=mat,torto=.004) # cumeeira
def assoalho(k,w,p,z,mat='madeira_piso',folga=.006,col=True):
    y=-p/2
    while y<p/2-.01:
        l=min(k.g(.13,.19),p/2-y); x=-w/2
        while x<w/2-.01:
            e=min(w/2,x+k.g(1.2,3.)); e=w/2 if w/2-e<.4 else e; k.caixa((e-x-.004,l-folga,.03),((x+e)/2,y+l/2,z-.015),mat=mat,ch=.004,torto=.0025); x=e
        y+=l
    k.caixa((w,p,.02),(0,0,z-.045),mat='madeira_escura',ch=0)
    if col: k.col((w,p,.3),(0,0,z-.15))
def fundacao(k,w,p,h,mat='pedra_fund'):
    """pedras empilhadas; do lado +x a areia foi levada e a base aparece mais"""
    for (a,b,ny) in(((-w/2,-p/2),(w/2,-p/2),0),((w/2,-p/2),(w/2,p/2),90),((w/2,p/2),(-w/2,p/2),0),((-w/2,p/2),(-w/2,-p/2),90)):
        A=V((*a,0)); B=V((*b,0)); L=(B-A).length; z=-.55; f=0
        while z<h-.02:
            al=min(k.g(.17,.26),h-z); x=-(f%2)*.2; f+=1
            while x<L:
                l=k.g(.28,.55); m=max(0,x)+(min(L,x+l)-max(0,x))/2; d=min(L,x+l)-max(0,x); x+=l
                if d<.05 or (z>-.2 and k.r.random()<.025): continue
                c=A.lerp(B,m/L); s=(d-.012,.3+k.g(-.02,.05),al-.012); k.caixa(s if ny==0 else (s[1],s[0],s[2]),(c.x,c.y,z+al/2),(k.g(-1.5,1.5),k.g(-1.5,1.5),k.g(-2,2)),mat,ch=.028,torto=.02)
            z+=al
    k.col((w+.3,p+.3,h+.6),(0,0,h/2-.3))
def escora(k,x,y,h): k.viga((x+.9,y,-.2),(x,y,h),.11,.09,mat='madeira_escura',torto=.01)
def cantos(k,w,p,h,z0,mat='madeira_moldura'):
    for x in(-1,1):
        for y in(-1,1): k.caixa((.13,.13,h+.05),(x*(w/2+.005),y*(p/2+.005),z0+h/2),mat=mat,torto=.006)
def quatro(w,p,z): # matrizes das paredes: frente, direita, trás, esquerda
    return [M.Translation((0,-p/2,z)),M.Translation((w/2,0,z))@rot2(90),M.Translation((0,p/2,z))@rot2(180),M.Translation((-w/2,0,z))@rot2(-90)]
def folha(k,w,h,mat,ferro=True,x=False):
    """folha de porta com dobradiça na origem, abre em +X"""
    n=max(4,round(w/.17)); 
    for i in range(n): k.caixa((w/n-.006,.032,h-k.g(0,.03)),(w*(i+.5)/n,0,h/2),mat=mat,ch=.006,torto=.003)
    for z in(.22,h-.25)+((h*.52,) if not x else ()): k.caixa((w-.05,.03,.13),(w/2,-.03,z),mat=mat,torto=.003)
    a,b=((.08,-.03,.3),(w-.08,-.03,h*.5)) ; k.viga(a,b,.03,.1,mat=mat,torto=.003)
    if ferro:
        for z in(.22,h-.25): k.caixa((w*.55,.012,.045),(w*.27,-.052,z),mat='metal_ferrugem',ch=.004); k.cil(.018,.12,(0,-.03,z-.06),n=8,mat='metal_ferrugem',ch=.003)
        for s in(-1,1): k.cil(.012,.045,(w-.09,s*.02,h*.47),rot=(90 if s<0 else -90,0,0),n=8,mat='metal_ferrugem',ch=.002); k.torno([(1e-5,-.03),(.024,-.02),(.032,0),(.024,.02),(1e-5,.03)],10,(w-.09,s*.075,h*.47),'latao')
    k.col((w,.07,h),(w/2,0,h/2))

def varanda(k,w,p,h,z):
    """varanda coberta na frente inteira, com um poste cedido e guarda-corpo quebrado"""
    f=1.75; y0=-p/2-.03; y1=y0-f; a=k.base; k.base=a@M.Translation((0,0,z))
    x=-w/2
    while x<w/2-.02:
        l=min(k.g(.13,.18),w/2-x); 
        if k.r.random()>.03: k.caixa((l-.01,f+k.g(-.02,.05),.035),(x+l/2,(y0+y1)/2,-.03),(k.g(-.4,.4),k.g(-.6,.6),0),'madeira_piso',ch=.006,torto=.004)
        x+=l
    for y in(y0-.15,(y0+y1)/2,y1+.1): k.caixa((w,.1,.14),(0,y,-.12),mat='madeira_molhada',torto=.008)
    xs=[-w/2+.1,-3.15,-1.6,1.0,w/2-.1]
    for i,x in enumerate(xs):
        t=2.6 if i==4 else k.g(-.6,.6); k.cil(.17,.8,(x,y1+.12,-.95),.15,9,'pedra_fund',ch=.02); k.caixa((.12,.12,2.2),(x,y1+.12,1.06),(0,t,0),'madeira_moldura',torto=.005); k.caixa((.17,.17,.05),(x,y1+.12,2.1),(0,t,0),'madeira_moldura',torto=.004)
        for s in(-1,1):
            if abs(x+s*.4)<w/2: k.viga((x+s*.04,y1+.12,1.78),(x+s*.36,y1+.12,2.1),.05,.05,mat='madeira_moldura')
    # guarda-corpo
    for a_,b_ in((xs[0],xs[1]),(xs[2],xs[3]),(xs[3],xs[4])):
        cai=.16 if b_==xs[4] else 0; k.viga((a_,y1+.12,.86),(b_,y1+.12,.86-cai),.06,.08,mat='madeira_moldura',torto=.004); k.viga((a_,y1+.12,.12),(b_,y1+.12,.12),.05,.06,mat='madeira_moldura'); n=int((b_-a_)/.17)
        for i in range(1,n):
            if k.r.random()<.86: k.caixa((.03,.03,.72-cai*i/n),(a_+(b_-a_)*i/n,y1+.12,.49-cai*i/n/2),(0,k.g(-1.5,1.5) if k.r.random()>.06 else 14,0),'madeira_moldura',ch=.004)
        k.col((b_-a_,.1,1.),((a_+b_)/2,y1+.12,.5))
    for sx in(-1,1): k.viga((sx*(w/2-.1),y1+.12,.86),(sx*(w/2-.1),y0,.86),.06,.08,mat='madeira_moldura'); k.col((.1,f,1.),(sx*(w/2-.1),(y0+y1)/2,.5)); [k.caixa((.03,.03,.74),(sx*(w/2-.1),y1+.3+i*.17,.49),mat='madeira_moldura',ch=.004) for i in range(9)]
    # cobertura baixa
    T=M.Translation((0,y0+.02,h+.1))@M.Rotation(rad(12),4,'X'); L=f+.45; W=w+.5
    for i in range(12): k.caixa((.05,L,.08),T=T@M.Translation((-W/2+.1+(W-.2)*i/11,-L/2,-.06)),mat='madeira_escura',ch=.006)
    k.caixa((W,L,.02),T=T@M.Translation((0,-L/2,-.01)),mat='madeira_escura',ch=0)
    for j in range(10):
        x=-W/2+(-.13 if j%2 else 0)
        while x<W/2-.04:
            l=k.g(.2,.31); a_=max(x,-W/2); b_=min(x+l,W/2); x+=l
            if k.r.random()<.05 or b_-a_<.05: continue
            k.caixa((b_-a_-.01,.31,.018),T=T@M.Translation(((a_+b_)/2,-L+(j+.5)*L/10,.02))@M.Rotation(rad(-3.6),4,'X')@M.Rotation(rad(k.g(-1.5,1.5)),4,'Z'),mat='telha',ch=0,torto=.005)
    k.caixa((W,.03,.13),T=T@M.Translation((0,-L-.005,-.04)),mat='madeira_moldura',torto=.005); k.col((W,L,.1),T=T@M.Translation((0,-L/2,0)))
    k.viga((-w/2,y1+.12,2.17),(w/2,y1+.12,2.14),.1,.12,mat='madeira_moldura',torto=.005)
    # degraus de madeira e piso
    for i in range(3): k.caixa((1.35,.3,.045),(-2.38,y1-.16-i*.28,-.2-i*.17),(k.g(-1,1),k.g(-1,1),k.g(-1,1)),'madeira_piso',ch=.01,torto=.006)
    for s in(-1,1): k.viga((-2.38+s*.62,y1-.02,-.12),(-2.38+s*.62,y1-.95,-.72),.05,.2,mat='madeira_molhada')
    k.col((w,f,.25),(0,(y0+y1)/2,-.14)); k.colf([(-3.1,y1-1.35,-.85),(-1.65,y1-1.35,-.85),(-1.65,y1+.05,.0),(-3.1,y1+.05,.0)],[[0,1,2,3]],True)
    # cadeira de balanço, botas e sino de vento
    b=k.base; k.base=b@M.Translation((3.1,y0-.75,0))@rot2(-24)
    for s in(-1,1): k.tubo([(s*.24,.45*math.sin(rad(q)),.5-.48*math.cos(rad(q))) for q in range(-52,58,10)],.018,6,'madeira_moldura'); k.entre((s*.24,-.22,.07),(s*.24,-.24,.66),.018,n=6,mat='madeira_moldura'); k.entre((s*.22,.2,.07),(s*.2,.4,1.15),.018,n=6,mat='madeira_moldura'); k.caixa((.06,.52,.025),(s*.25,0,.67),mat='madeira_moldura')
    k.caixa((.48,.46,.03),(0,0,.42),(4,0,0),'madeira_moldura'); [k.viga((-.16+i*.08,.24,.44),(-.15+i*.075,.4,1.1),.04,.012,mat='madeira_moldura') for i in range(5)]; k.caixa((.46,.03,.1),(0,.41,1.12),(-14,0,0),'madeira_moldura'); k.base=b
    for i,(x_,r_) in enumerate(((-1.45,8),(-1.28,-14))):
        q=k.base; k.base=q@M.Translation((x_,y0-.2,-.01))@rot2(r_); k.caixa((.1,.27,.08),(0,-.05,.04),mat='metal_escuro',ch=.03,seg=2); k.cil(.055,.24,(0,.03,.06),.062,10,'metal_escuro',ch=.01); k.base=q
    k.base=a

@modelo
def casa():
    k=Peca('casa',11); k.grupos={'brasa':'_brasa','vidro_janela':'_janela_vidro','mostrador':'_mostrador_vidro'}; w,p,h=8.2,5.8,2.55; z=.5; k.base=M.Rotation(rad(1.15),4,'Y')@M.Rotation(rad(-.4),4,'X') # recalque: lado leste cedeu
    fundacao(k,w,p,z-.05); assoalho(k,w-.3,p-.3,z); F,D,T_,E_=quatro(w,p,z); pico=1.75
    vF=[(-2.9,-1.9,0,2.32),(.2,2.6,.75,1.95)]; vD=[(-.6,.6,.9,1.9)]; vT=[(1.2,2.4,.9,1.9)]; vE=[(-.55,.55,.95,1.85)]
    for T,W,v,pc in((F,w,vF,0),(D,p,vD,pico),(T_,w,vT,0),(E_,p,vE,pico)): parede(k,T,W,h,v,'cedro','cedro_cinza','madeira_caiada',pico=pc,falhas=.03)
    batente(k,F,-2.4,1,2.32); janela(k,F,1.4,1.35,2.4,1.2,folhas=(6,2),empeno=.8); janela(k,D,0,1.4,1.2,1.0,folhas=(3,2),empeno=-1); janela(k,T_,1.8,1.4,1.2,1.0,folhas=(3,2)); janela(k,E_,0,1.4,1.1,.9,folhas=(3,2))
    varanda(k,w,p,h,z)
    cantos(k,w,p,h,z); k.base=k.base@M.Translation((0,0,z)); telhado(k,w,p,h,pico,buracos=((-1,2.7,2.2,.42),(-1,-1.2,.9,.24),(1,-2.2,1.6,.5)))
    # teto interno (tábuas) e vigas
    for i in range(6): k.caixa((.1,p-.3,.15),(-w/2+.5+i*(w-1)/5,0,h-.02),mat='madeira_escura',torto=.004)
    y=-p/2+.17
    while y<p/2-.2: k.caixa((w-.3,.2,.02),(0,y+.1,h+.07),mat='madeira_caiada',ch=.004,torto=.003); y+=.205
    # chaminé de pedra
    cx,cy=2.7,1.3; zz=h+.4
    while zz<h+pico+1.0:
        for i,(ox,oy) in enumerate(((-.17,-.17),(.17,-.17),(.17,.17),(-.17,.17))): k.caixa((.33+k.g(-.03,.05),.33+k.g(-.03,.05),.2),(cx+ox,cy+oy,zz),(0,0,k.g(-4,4)),'pedra_fund',ch=.025,torto=.018)
        zz+=.2
    k.caixa((.86,.86,.09),(cx,cy,zz),(1,2,3),'pedra_fund',ch=.02,torto=.02); k.cil(.13,.35,(cx,cy,zz),n=10,mat='metal_ferrugem')
    # ---- interior: a mesa posta, a cadeira puxada
    def mesa(x,y,w_,d,h_,mat='madeira_movel'):
        for s in(-1,1):
            for t in(-1,1): k.caixa((.07,.07,h_-.04),(x+s*(w_/2-.07),y+t*(d/2-.07),(h_-.04)/2),mat=mat)
        for i in range(5): k.caixa((w_,d/5-.004,.035),(x,y-d/2+d*(i+.5)/5,h_),mat=mat,torto=.002)
        for t in(-1,1): k.caixa((w_-.16,.025,.09),(x,y+t*(d/2-.07),h_-.07),mat=mat)
        k.col((w_,d,h_),(x,y,h_/2))
    def cadeira(x,y,a):
        b=k.base; k.base=b@M.Translation((x,y,0))@rot2(a)
        for s in(-1,1): k.caixa((.04,.04,.45),(s*.18,-.18,.225),mat='madeira_movel'); k.caixa((.04,.04,.95),(s*.18,.19,.475),(-4,0,0),'madeira_movel')
        k.caixa((.42,.42,.035),(0,0,.46),mat='madeira_movel',torto=.003)
        for i in range(3): k.caixa((.36,.02,.07),(0,.205+.012*i,.6+i*.13),mat='madeira_movel')
        for t in(-.18,.18): k.caixa((.34,.022,.03),(0,t,.2),mat='madeira_movel')
        k.base=b
    mesa(-.4,.2,1.5,.85,.76); cadeira(-.05,-.75,200); cadeira(-.6,1.0,3)
    k.torno([(1e-5,.0),(.07,.002),(.12,.02),(.125,.026),(.07,.012),(1e-5,.012)],20,(-.1,.0,.78),'louca'); k.caixa((.018,.19,.004),(.07,.0,.782),(0,0,4),'metal_limpo',ch=0); k.caixa((.02,.18,.004),(-.27,.0,.782),(0,0,-3),'metal_limpo',ch=0)
    k.torno([(1e-5,0),(.04,0),(.043,.09),(.039,.09),(.036,.01),(1e-5,.01)],14,(.15,.22,.78),'louca'); k.caixa((.12,.17,.02),(-.9,.3,.785),(0,0,14),'livro')
    # rádio na bancada
    mesa(3.35,-1.0,.7,1.7,.78); b=k.base; k.base=b@M.Translation((3.42,-1.0,.8))@rot2(-90)
    k.caixa((.62,.34,.36),(0,0,.18),mat='metal_verde',ch=.02,seg=2); k.caixa((.56,.02,.3),(0,-.172,.18),mat='metal_escuro',ch=.006); k.torno([(1e-5,.0),(.085,0),(.09,.012),(.075,.012),(.07,.006)],22,(-.15,-.18,.21),'latao',T=M.Translation((-.15,-.18,.21))@M.Rotation(rad(90),4,'X'))
    k.torno([(1e-5,0),(.072,0)],20,mat='mostrador',T=M.Translation((-.15,-.189,.21))@M.Rotation(rad(90),4,'X')); ponteiro(k,M.Translation((-.15,-.189,.21))@M.Rotation(rad(90),4,'X'),.072,-38)
    for i,(x,zz,r_) in enumerate(((.06,.26,.022),(.14,.26,.022),(.22,.26,.022),(.1,.13,.035),(.2,.13,.035))): k.cil(r_,.03,(x,-.18,zz),rot=(90,0,0),n=12,mat='metal_escuro',ch=.004)
    for i in range(6): k.caixa((.1,.006,.008),(-.15,-.185,.055+i*.014),mat='metal_limpo',ch=0)
    k.caixa((.06,.045,.1),(.42,-.1,.05),(0,0,20),'metal_escuro',ch=.012); pts=[(.42+.03*math.sin(t*1.5)*0+.02*math.cos(t*2.5),-.08+.02*math.sin(t*2.5),.02+.0*t) for t in range(3)]; k.tubo([(.42,-.07,.02),(.44,.0,.012),(.36,.04,.014),(.3,-.05,.05)],.006,6,'metal_escuro'); k.base=b
    # cama
    b=k.base; k.base=b@M.Translation((-3.1,1.95,0)); k.caixa((1.9,.95,.08),(0,0,.32),mat='madeira_movel')
    for x in(-.95,.95): k.caixa((.05,1.0,.75 if x<0 else .5),(x,0,.375 if x<0 else .25),mat='madeira_movel')
    k.caixa((1.84,.9,.16),(0,0,.43),mat='tecido_claro',ch=.05,seg=3,torto=.01); k.caixa((1.25,.96,.1),(.28,0,.485),(0,0,1),'tecido_azul',ch=.045,seg=3,torto=.02); almofada(k,.38,.64,.17,(-.68,0,.57),(0,-9,3)); k.col((1.9,1,.5),(0,0,.25)); k.base=b
    # fogão a lenha com cano
    b=k.base; k.base=b@M.Translation((2.7,1.75,0)); k.caixa((1.3,1.1,.05),(0,.1,.025),mat='pedra_fund',ch=.015)
    for x in(-1,1):
        for y in(-1,1): k.caixa((.05,.05,.16),(x*.27,y*.2,.12),(0,0,45),'metal_escuro')
    k.caixa((.72,.55,.5),(0,0,.45),mat='metal_escuro',ch=.03,seg=2); k.caixa((.8,.62,.04),(0,0,.72),mat='metal_escuro',ch=.012); k.caixa((.34,.03,.26),(-.1,-.285,.46),mat='metal_escuro',ch=.012); k.caixa((.24,.01,.1),(-.1,-.302,.5),mat='brasa',ch=0)
    for x in(-.18,.18): k.torno([(.11,.0),(.11,.008),(1e-5,.008)],14,(x,-.05,.74),'metal_escuro')
    k.cil(.075,1.9,(0,.17,.74),n=12,mat='metal_escuro'); k.torno([(1e-5,0),(.1,.01),(.12,.08),(.1,.15),(.105,.16),(1e-5,.16)],14,(.19,-.05,.75),'metal_verde'); k.tubo([(.28,-.05,.86),(.36,-.05,.9),(.38,-.05,.93)],[.02,.014,.012],8,'metal_verde'); k.col((.8,.65,.75),(0,0,.37)); k.base=b
    # prateleira, livros, quadro, capote no gancho, tapete
    for j,zz in enumerate((1.45,1.8)):
        k.caixa((1.5,.2,.03),(.55,p/2-.3,zz),mat='madeira_movel'); x=-.15
        while x<1.2:
            if k.r.random()<.72: l=k.g(.025,.05); a=k.g(.16,.23); k.caixa((l,.14,a),(x,p/2-.3,zz+.015+a/2),(0,k.g(-5,5),0),k.r.choice(['livro','livro','couro','tecido_la','la_vermelha','tecido_azul']),ch=.004); [k.caixa((l+.002,.004,.006),(x,p/2-.372,zz+.015+a*q),mat='latao',ch=0) for q in((.2,.8) if k.r.random()<.6 else ())]; x+=l+.004
            else: x+=k.g(.06,.16)
        for s in(-.1,1.2): k.viga((s,p/2-.2,zz-.2),(s,p/2-.38,zz-.02),.02,.025,mat='metal_ferrugem',ch=0)
    for i in range(15): k.caixa((.165,1.62+k.g(-.02,.02),.014),(-1.56+i*.166,.1,.012),(0,0,k.g(-.5,.5)),('tecido_la','tecido_azul','couro','tecido_azul','tecido_la')[i%5],ch=.004) # tapete de tiras
    for s in(-1,1): [k.tubo([(-1.62+i*.06,.1+s*.8,.012),(-1.62+i*.06+k.g(-.012,.012),.1+s*k.g(.86,.9),.006)],.004,4,'corda') for i in range(41)]
    k.caixa((.05,.05,.02),(-.85,-p/2+.2,1.75),mat='metal_escuro'); 
    # lampião do teto
    k.viga((-.4,-p/2+.06,h-.03),(-.4,p/2-.06,h-.03),.11,.15,mat='madeira_escura',torto=.004); k.entre((-.4,.2,h-.09),(-.4,.2,1.98),.006,n=5,mat='metal_escuro') # o lampião entra no jogo solto, para não fazer sombra nele mesmo
    k.salvar(liso=40)
def lampiao(k,p,e=1.,mat='metal_escuro',vidro='vidro_lampiao',chama='chama'):
    """lampião com base em p, uns 32 cm"""
    a=k.base; k.base=a@M.Translation(p)@M.Scale(e,4)
    k.torno([(1e-5,0),(.080,0),(.086,.004),(.088,.014),(.084,.030),(.070,.038),(.048,.043),(.036,.050),(.036,.058),(.050,.061),(.050,.066),(.030,.070),(1e-5,.070)],24,mat=mat); k.torno([(.044,.066),(.052,.080),(.060,.105),(.0605,.130),(.053,.160),(.044,.185),(.043,.200)],24,mat=vidro,tom=.5)
    k.torno([(1e-5,.068),(.010,.070),(.010,.082),(1e-5,.083)],12,mat='latao'); k.torno([(1e-5,.080),(.0065,.086),(.0100,.098),(.0080,.114),(.0035,.134),(1e-5,.146)],12,mat=chama,tom=.5)
    k.torno([(.046,.196),(.062,.199),(.066,.205),(.050,.214),(.036,.222),(.034,.240),(.044,.246),(.046,.252),(.030,.262),(.012,.268),(1e-5,.269)],24,mat=mat)
    for s in(-1,1): k.tubo([(s*.070,0,.032),(s*.090,0,.050),(s*.092,0,.12),(s*.090,0,.185),(s*.074,0,.212),(s*.044,0,.226)],.0072,9,mat)
    for z,r_ in((.100,.0625),(.150,.0600)): k.tubo([(r_*math.cos(rad(i*18)),r_*math.sin(rad(i*18)),z) for i in range(21)],.0016,5,mat)
    k.tubo([(.092*math.cos(rad(i*10)),.004*math.sin(rad(i*20)),.200+.150*math.sin(rad(i*10))) for i in range(19)],.0026,6,mat); k.base=a
def porta_casa(): k=Peca('porta_casa',2); folha(k,.96,2.28,'madeira_verde'); k.salvar(centro_chuva=False)
@modelo
def porta_galpao(): k=Peca('porta_galpao',3); folha(k,1.45,2.2,'madeira_velha'); k.salvar(centro_chuva=False)
@modelo
def porta_sirene():
    k=Peca('porta_sirene',4); folha(k,.98,2.29,'metal_vermelho'); 
    k.caixa((.16,.02,.07),(.86,-.05,1.18),mat='metal_ferrugem',ch=.004); k.salvar(centro_chuva=False)
@modelo
def porta_farol(): k=Peca('porta_farol',6); folha(k,1.62,2.74,'madeira_escura'); k.salvar(centro_chuva=False)
@modelo
def cadeado():
    """cadeado novo de latão maciço: corpo arredondado, miolo, haste de aço"""
    k=Peca('cadeado',5); n=40; A=[]
    for y,f in((-.0165,.90),(-.0145,.965),(-.011,1.),(.011,1.),(.0145,.965),(.0165,.90)):
        a_=[]
        for j in range(n): a=2*math.pi*j/n; c,s=math.cos(a),math.sin(a); q=(abs(c)**3.6+abs(s)**3.6)**(-1/3.6); a_.append((.037*q*c*f,y,-.050+.036*q*s*f+(.004*(1-abs(c)) if s<0 else 0)*-1))
        A.append(a_)
    vs=[p for a in A for p in a]; fs=[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(5) for j in range(n)]+[[j for j in range(n)],[5*n+j for j in range(n)][::-1]]; k.malha(vs,fs,'latao',[[(vs[q][0]*2,vs[q][2]*2) for q in f] for f in fs],tom=.6)
    for s in(-1,1): k.torno([(.0082,-.002),(.0096,.0),(.0082,.004)],18,mat='metal_limpo',T=M.Translation((s*.0225,0,-.0145))) # buchas da haste
    k.tubo([(-.0225,0,-.02),(-.0225,0,.022)]+[(.0225*math.cos(rad(a)),0,.022+.0225*math.sin(rad(a))) for a in range(180,-1,-15)]+[(.0225,0,.022),(.0225,0,-.02)],.0056,12,'metal_limpo')
    k.torno([(1e-5,.0002),(.0105,.0002),(.0118,.0012),(.0105,.0022),(.0092,.0014),(1e-5,.0014)],24,mat='latao',T=M.Translation((0,-.0160,-.058))@M.Rotation(rad(90),4,'X')); k.caixa((.0022,.0012,.0095),(0,-.0176,-.058),mat='vazio',ch=0); k.caixa((.044,.0009,.0016),(0,-.0164,-.030),mat='metal_escuro',ch=0); k.caixa((.036,.0009,.0016),(0,-.0164,-.035),mat='metal_escuro',ch=0)
    k.salvar(centro_chuva=False,ao=14,raio=.06,liso=50)

@modelo
def galpao():
    k=Peca('galpao',21); w,p,h,z=5.4,4.4,2.45,.12; pico=1.25; k.base=M.Rotation(rad(-.8),4,'Y')
    k.caixa((w+.3,p+.3,.5),(0,0,z-.27),mat='concreto',ch=.03,torto=.01,col=True); F,D,T_,E_=quatro(w,p,z)
    parede(k,F,w,h,[(-1.5,1.5,0,2.25)],'vertical','madeira_velha','madeira_velha',falhas=.02); parede(k,D,p,h,[(-.5,.5,1.1,1.8)],'vertical','madeira_velha','madeira_velha',pico=pico,falhas=.03); parede(k,T_,w,h,[],'vertical','madeira_velha','madeira_velha',falhas=.03); parede(k,E_,p,h,[],'vertical','madeira_velha','madeira_velha',pico=pico,falhas=.03)
    batente(k,F,0,3.0,2.25); janela(k,D,0,1.45,1.,.7,vidro='vidro_sujo',empeno=2); cantos(k,w,p,h,z,'madeira_velha'); k.base=k.base@M.Translation((0,0,z)); telhado(k,w,p,h,pico,.3,buracos=((1,1.2,1.3,.45),(-1,-1.6,1.9,.3)),falta=.06)
    for x in(-1.4,0,1.4): k.caixa((.1,p-.2,.14),(x,0,h),mat='madeira_escura')
    # bancada no fundo, painel de ferramentas (como no jogo original)
    y=p/2-.55
    for i in range(4): k.caixa((3.6,.17,.045),(-.5,y-.27+i*.175,.86),mat='madeira_interna',torto=.004)
    for x in(-2.2,-.5,1.2):
        for q in(-.25,.25): k.caixa((.08,.08,.84),(x,y+q,.42),mat='madeira_interna')
    k.caixa((3.4,.55,.03),(-.5,y,.25),mat='madeira_interna'); k.col((3.6,.72,.88),(-.5,y,.44))
    Y=p/2-.21
    for zz in(1.42,1.78): # prateleiras com potes e latas
        k.caixa((1.7,.2,.03),(-1.35,Y-.1,zz),mat='madeira_interna',torto=.004); x=-2.1
        while x<-.6:
            r_=k.g(.035,.06); a=k.g(.08,.17)
            if k.r.random()<.8: k.cil(r_,a,(x,Y-.1+k.g(-.02,.02),zz+.015),n=12,mat=k.r.choice(['metal_ferrugem','vidro_sujo','louca','metal_verde','metal_escuro']),ch=.005)
            x+=r_*2+k.g(.01,.07)
    k.caixa((2.,.04,.09),(.75,Y-.01,1.85),mat='madeira_escura',torto=.004) # régua de ganchos
    for i,x in enumerate((-.1,.28,.62,.98,1.35,1.62)):
        k.tubo([(x,Y-.03,1.86),(x,Y-.09,1.84),(x,Y-.1,1.87)],.007,6,'metal_ferrugem')
        if i in(0,4): [k.torno([(.014,-.004),(.02,0),(.014,.004),(.01,0),(.014,-.004)],8,mat='metal_ferrugem',T=M.Translation((x+.01*math.sin(q),Y-.09,1.82-q*.03))@M.Rotation(rad(90*(q%2)),4,'Z')@M.Rotation(rad(90),4,'X')) for q in range(16)]
        elif i==1:
            corda_(k,[(x+(.115+.010*math.sin(t*.021)+.006*k.g(-1,1))*math.cos(rad(t)),Y-.075-.010*(t//360)-.012*math.sin(rad(t*.5))**2,1.64+(.20+.012*math.cos(t*.013))*math.sin(rad(t))) for t in range(90,90+360*6,18)],.0125); [corda_(k,[(x+.115*math.cos(rad(b))+.036*math.cos(rad(a))*math.cos(rad(b)),Y-.105+.045*math.sin(rad(a)),1.64+.20*math.sin(rad(b))+.036*math.cos(rad(a))*math.sin(rad(b))) for a in range(0,361,40)],.007) for b in(-88,-94,-100)]
        elif i==2: k.caixa((.05,.03,.62),(x,Y-.08,1.53),mat='madeira_interna',ch=.012); k.caixa((.2,.03,.13),(x-.06,Y-.08,1.8),(0,8,0),'metal_ferrugem',ch=.01)
        elif i==3: lampiao(k,(x,Y-.11,1.5),1.,vidro='vidro_sujo',chama='corda')
        else: oleado_pendurado(k,x,Y-.10,1.86)
    k.caixa((.5,.24,.2),(-1.7,y+.05,.99),(0,0,8),'metal_vermelho',ch=.012); k.tubo([(-1.88,y+.02,1.09),(-1.86,y+.02,1.16),(-1.54,y+.07,1.16),(-1.52,y+.07,1.09)],.009,6,'metal_escuro')
    for i in range(5): k.cil(k.g(.03,.055),k.g(.07,.14),(.4+i*.13,y+.18,.885),n=10,mat=k.r.choice(['metal_ferrugem','metal_verde','louca']),ch=.004)
    # luz de emergência vermelha numa gaiola, bem visível da porta
    b=k.base; k.base=b@M.Translation((0,Y-.02,2.32)); k.torno([(1e-5,0),(.1,0),(.1,.03),(1e-5,.03)],14,mat='metal_escuro',T=M.Rotation(rad(90),4,'X')); k.torno([(.065,.03),(.07,.09),(.055,.15),(.02,.175),(1e-5,.177)],14,mat='vidro_emergencia',tom=.5,T=M.Rotation(rad(90),4,'X'))
    for i in range(6): t=rad(i*60); k.tubo([(.085*math.cos(t),-.03,.085*math.sin(t)),(.088*math.cos(t),-.1,.088*math.sin(t)),(.06*math.cos(t),-.17,.06*math.sin(t)),(0,-.195,0)],.005,5,'metal_escuro')
    k.base=b
    for a,c in(((.8,Y,2.32),(2.5,Y,2.3)),((2.5,Y,2.3),(2.5,Y,.6))): k.entre(a,c,.012,n=6,mat='metal_escuro')
    # tambores
    for x,yy in((-2.25,-1.5),(-2.2,-.85)): tambor(k,x,yy,0)
    k.salvar(liso=40)
def tambor(k,x,y,z,mat='metal_verde',tomb=0):
    a=k.base; k.base=a@M.Translation((x,y,z))@rot2(k.g(0,360)); r=.28
    k.torno([(1e-5,.02),(r-.02,.02),(r-.015,0),(r,0),(r,.28),(r+.012,.29),(r+.012,.31),(r,.32),(r,.56),(r+.012,.57),(r+.012,.59),(r,.6),(r,.86),(r-.015,.86),(r-.02,.84),(1e-5,.84)],20,mat=mat); k.cil(.03,.02,(.15,.05,.84),n=10,mat='metal_escuro',ch=.004); k.col((r*1.8,r*1.8,.86),(0,0,.43)); k.base=a
@modelo
def gerador():
    k=Peca('gerador',22); k.grupos={'mostrador':'_mostrador_vidro'};
    for s in(-1,1): k.caixa((1.7,.1,.09),(0,s*.3,.045),mat='metal_ferrugem',ch=.008)
    for x in(-.7,0,.7): k.caixa((.08,.7,.06),(x,0,.11),mat='metal_ferrugem',ch=.008)
    k.caixa((.72,.5,.5),(-.35,0,.4),mat='metal_verde',ch=.03,seg=2)
    for i in range(9): k.caixa((.62,.56,.014),(-.35,0,.3+i*.042),mat='metal_escuro',ch=.003)
    k.caixa((.5,.38,.16),(-.35,0,.74),mat='metal_verde',ch=.03,seg=2)
    k.cil(.27,.62,(.05,0,.42),rot=(0,90,0),n=20,mat='metal_verde',ch=.03); 
    for i in range(6): k.torno([(.275,0),(.29,.005),(.29,.02),(.275,.025)],20,mat='metal_escuro',T=M.Translation((.12+i*.08,0,.42))@M.Rotation(rad(90),4,'Y'))
    k.cil(.31,.05,(-.80,0,.42),rot=(0,90,0),n=22,mat='metal_ferrugem',ch=.01); k.cil(.07,.09,(-.86,0,.42),rot=(0,90,0),n=12,mat='metal_escuro') # volante da corda
    k.tubo([(-.84,.08,.45),(-.9,.16,.55),(-.88,.3,.62)],.008,6,'corda'); k.caixa((.03,.13,.03),(-.88,.33,.63),(20,0,0),'madeira_interna')
    k.cil(.17,.66,(-.68,0,1.05),rot=(0,90,0),n=18,mat='metal_vermelho',ch=.03); k.cil(.045,.05,(-.35,0,1.2),n=12,mat='latao'); 
    for x in(-.6,-.1): k.caixa((.04,.3,.2),(x,0,.87),mat='metal_ferrugem')
    k.tubo([(-.2,.24,.7),(-.1,.36,.8),(-.05,.4,1.1),(-.05,.4,1.75),(-.05,.55,1.95),(-.05,1.2,2.0)],.045,10,'metal_ferrugem')
    k.caixa((.3,.12,.42),(.5,-.28,.8),mat='metal_escuro',ch=.012); k.torno([(1e-5,0),(.05,0)],16,mat='mostrador',T=M.Translation((.45,-.345,.92))@M.Rotation(rad(90),4,'X')); ponteiro(k,M.Translation((.45,-.345,.92))@M.Rotation(rad(90),4,'X'),.05,-118); k.caixa((.03,.05,.1),(.57,-.36,.9),(-25,0,0),'metal_vermelho',ch=.005)
    k.cil(.012,.02,(.42,-.34,.75),rot=(90,0,0),n=8,mat='metal_vermelho',ch=.003); k.col((1.8,.75,1.1),(0,0,.55)); k.salvar(centro_chuva=False)

@modelo
def casa_barcos():
    k=Peca('casa_barcos',31); w,p,h,z=7.,9.,3.,.3; pico=1.9; k.base=M.Rotation(rad(-1.6),4,'Y')@M.Rotation(rad(-.7),4,'X') # afundando para um lado
    for x in(-w/2+.1,0,w/2-.1):
        for y in(-p/2+.2,-1.5,1.5,p/2-.1): k.cil(.15,2.42,(x,y,-2.2),.14,10,'madeira_molhada',ch=.02)
        k.caixa((.16,p,.18),(x,0,z-.16),mat='madeira_molhada',torto=.01)
    assoalho(k,w-.2,p-.2,z,'madeira_piso',folga=.014); F,D,T_,E_=quatro(w,p,z)
    parede(k,F,w,h,[(-2.6,-1.5,0,2.36)],'vertical','madeira_azul','madeira_velha',pico=pico,falhas=.03); parede(k,D,p,h,[(-2.,-1.,1.,1.8),(1.2,2.2,1.,1.8)],'vertical','madeira_azul','madeira_velha',falhas=.035); parede(k,T_,w,h,[(-1.8,1.8,0,2.7)],'vertical','madeira_azul','madeira_velha',pico=pico,falhas=.03); parede(k,E_,p,h,[(-.5,.5,1.,1.8)],'vertical','madeira_azul','madeira_velha',falhas=.035)
    batente(k,F,-2.05,1.1,2.36); batente(k,T_,0,3.6,2.7)
    for T,x,e in((D,-1.5,2),(D,1.7,-1),(E_,0,1)): janela(k,T,x,1.4,1,.8,vidro='vidro_sujo',empeno=e)
    cantos(k,w,p,h,z,'madeira_azul')
    b=k.base; k.base=b@M.Translation((0,0,z))@rot2(90); telhado(k,p,w,h,pico,.4,buracos=((-1,-2.8,2.,.6),(1,1.5,1.4,.5),(1,3.4,3.1,.35)),falta=.06); k.base=b@M.Translation((0,0,z))
    for y in(-3,-1,1,3): k.caixa((w-.2,.13,.18),(0,y,h),mat='madeira_escura',torto=.006); k.caixa((.12,.12,pico-.2),(0,y,h+pico/2-.1),mat='madeira_escura')
    k.tubo([(.3,1,h-.07),(.3,1,h-.15),(.318,1,h-.180),(.3,1,h-.198),(.284,1,h-.182)],.005,7,'metal_ferrugem') # gancho do lampião
    # portas grandes, uma quase caindo
    for s,a,t in((-1,155,0),(1,-128,3.5)):
        q=k.base; k.base=q@M.Translation((s*1.8,p/2+.05,.03))@rot2(180-a if s>0 else a-180+0)@M.Rotation(rad(t),4,'Y')
        n=9
        for i in range(n): k.caixa((.19,.035,2.6-k.g(0,.12)),(-s*(.1+i*.195),0,1.3),mat='madeira_azul',ch=.006,torto=.004)
        for zz in(.3,2.3): k.caixa((1.75,.035,.14),(-s*.88,-.035,zz),mat='madeira_azul',torto=.004); k.caixa((.8,.014,.05),(-s*.4,-.06,zz),mat='metal_ferrugem',ch=.004)
        k.viga((-s*.1,-.035,.4),(-s*1.65,-.035,2.2),.03,.13,mat='madeira_azul'); k.col((1.75,.09,2.6),(-s*.88,0,1.3)); k.base=q
    # bancada com o galão e a lata ficam aqui
    for i in range(4): k.caixa((.17,3.2,.045),(w/2-.38-i*.175,-1.6,.88),mat='madeira_interna',torto=.004)
    for yy in(-3.1,-1.6,-.1):
        for x in(w/2-.4,w/2-.9): k.caixa((.08,.08,.86),(x,yy,.43),mat='madeira_interna')
    k.col((.75,3.2,.9),(w/2-.65,-1.6,.45))
    # cavaletes para o barco, redes e boias penduradas, remos
    for yy in(-.6,1.7):
        k.caixa((1.5,.1,.12),(-.9,yy,.62),mat='madeira_velha')
        for s in(-1,1): 
            for t in(-1,1): k.viga((-.9+s*.6,yy,.6),(-.9+s*.75,yy+t*.28,.0),.07,.05,mat='madeira_velha')
    for i in range(5): boia_(k,(-w/2+.35,-2.8+i*.36+k.g(-.05,.05),1.9+k.g(-.2,.2)),.11,('madeira_vermelha','madeira_amarela','madeira_azul')[i%3])
    for i in range(3): k.viga((w/2-.32,.12+i*.14,.02),(w/2-.24,.14+i*.16,2.5),.035,.035,mat='madeira_velha',ch=.01); k.caixa((.02,.13,.5),(w/2-.24,.14+i*.16,2.6),mat='madeira_velha',ch=.008)
    for i in range(3): # cordas nas paredes
        c=V((-w/2+.24,1.05+i*.62,1.75)); k.tubo([(-w/2+.1,c.y,c.z+.27),(-w/2+.3,c.y,c.z+.25),(-w/2+.33,c.y,c.z+.31)],.009,6,'metal_ferrugem')
        P=[]; f=k.g(0,6) # voltas compridas, puxadas pelo peso, com o rabicho amarrado no meio
        for q in range(5*26+1): a=2*math.pi*q/26; t=q/26; g=.115+.018*math.sin(t*2.3+f); P.append((c.x-.035+.026*(t%2.5)+.006*math.sin(a*2+f),c.y+g*math.cos(a)+.012*math.sin(t*4),c.z-.10+(.33+.02*math.sin(t*3+f))*math.sin(a)*(1 if math.sin(a)>0 else 1.25)))
        corda_(k,P,.012,passo=.02,lados=4); corda_(k,[(c.x+.045*math.cos(rad(a))-.0,c.y+.125*math.sin(rad(a)),c.z+.10+.012*a/360) for a in range(0,1081,30)],.011,passo=.02,lados=4)
    casco_virado(k,(-.9,.55,.69),3.5,.66,.46)
    for x,y,zz,a in((-2.75,2.6,.02,4),(-2.7,3.35,.02,-6),(-2.72,2.95,.42,12)): q=k.base; k.base=q@M.Translation((x,y,zz))@rot2(90+a); covo_(k); k.base=q
    k.col((.9,1.6,.8),(-2.72,2.97,.4))
    rede_(k,[(-w/2+.16,-3.9,2.35),(-w/2+.2,-3.1,2.05),(-w/2+.17,-2.3,2.4)],1.75) # rede secando na parede
    for zz in(1.55,1.95): # tintas, vidros de prego, estopa
        k.caixa((.24,2.6,.03),(w/2-.2,-1.7,zz),mat='madeira_velha',torto=.005); [k.viga((w/2-.09,yy,zz-.2),(w/2-.28,yy,zz-.02),.03,.035,mat='madeira_velha') for yy in(-2.8,-.6)]
        y=-2.85
        while y<-.55:
            t=k.r.random(); ra=k.g(.045,.075); 
            if t<.42: k.cil(ra,ra*k.g(1.5,2.1),(w/2-.2+k.g(-.03,.03),y,zz+.015),n=18,mat=k.r.choice(('metal_zinco','metal_ferrugem','metal_verde')),ch=.006); k.torno([(ra-.004,ra*1.5-.02),(ra+.004,ra*1.5-.012),(ra-.004,ra*1.5-.004)],18,(w/2-.2,y,zz+.015),'metal_escuro')
            elif t<.62: k.torno([(1e-5,0),(.04,0),(.043,.012),(.043,.085),(.034,.10),(.034,.115),(1e-5,.118)],18,(w/2-.2,y,zz+.015),'vidro_garrafa',tom=.5)
            elif t<.75: k.caixa((.14,.18,.1),(w/2-.2,y,zz+.066),(0,0,k.g(-9,9)),'madeira_caiada',ch=.006)
            y+=ra*2+k.g(.03,.16)
    # ferramentas na bancada: torno de mesa, plaina, serrote pendurado
    k.caixa((.16,.12,.1),(w/2-.92,-2.7,.955),mat='metal_escuro',ch=.015); k.caixa((.05,.15,.13),(w/2-1.02,-2.7,.985),mat='metal_ferrugem',ch=.01); k.cil(.014,.2,(w/2-1.22,-2.7,.96),rot=(0,90,0),n=10,mat='metal_limpo'); k.entre((w/2-1.2,-2.8,.96),(w/2-1.2,-2.6,.96),.007,n=8,mat='metal_limpo')
    k.caixa((.07,.24,.06),(w/2-.7,-2.15,.935),(0,0,20),'madeira_movel',ch=.012); k.caixa((.05,.05,.07),(w/2-.72,-2.2,.985),(20,0,20),'madeira_movel',ch=.015); [k.tubo([(w/2-.6+k.g(-.2,.1)+.02*math.cos(t*.9),-1.95+k.g(-.02,.02)+.02*math.sin(t*.9)+i*.05,.912+.004*t) for t in range(9)],.004,4,'madeira_caiada') for i in range(5)] # fitas de plaina
    k.salvar(liso=40)
def almofada(k,w,p,h,pos,rot=(0,0,0),mat='tecido_claro'):
    """travesseiro de pena: cantos em ponta, barriga funda onde a cabeça ficou"""
    n=22; T=M.Translation(pos)@M.Rotation(rad(rot[2]),4,'Z')@M.Rotation(rad(rot[1]),4,'Y'); V_=[]; F=[]; U=[]
    for s in(1,-1):
        o=len(V_)
        for j in range(n+1):
            for i in range(n+1):
                u,v=2*i/n-1,2*j/n-1; g=max(0,(1-abs(u)**3.2)*(1-abs(v)**3.2))**.55; q=1-.06*(1-u*u)*abs(v)**3-.06*(1-v*v)*abs(u)**3; r=noise.noise(V((u*2.3,v*2.9,s*1.7+w*9)))*.13+abs(noise.noise(V((u*5,v*4,s*3.1))))*.10
                z=s*h/2*g*(1+r-(.42*math.exp(-(u*u*2.2+(v-.1)**2*3.4)) if s>0 else 0)); V_.append(T@V((u*q*w/2,v*q*p/2,z)))
        for j in range(n):
            for i in range(n): a=o+j*(n+1)+i; f=[a,a+1,a+n+2,a+n+1]; f=f if s>0 else f[::-1]; F.append(f); U.append([((x-o)%(n+1)/n*w,(x-o)//(n+1)/n*p) for x in f])
    k.malha(V_,F,mat,U,tom=.5)
def lajeado(k,R,z,n=40,m=9):
    """piso redondo de pedra com a textura assentada em planta, não enrolada"""
    vs=[(0,0,z)]+[(R*j/m*math.cos(2*math.pi*i/n),R*j/m*math.sin(2*math.pi*i/n),z+(.006*noise.noise(V((R*j/m*math.cos(2*math.pi*i/n)*1.7,R*j/m*math.sin(2*math.pi*i/n)*1.7,3))) if j<m else 0)) for j in range(1,m+1) for i in range(n)]
    fs=[[0,1+i,1+(i+1)%n] for i in range(n)]+[[1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n] for j in range(m-1) for i in range(n)]
    k.malha(vs,fs,'piso_pedra',[[(vs[q][0],vs[q][1]) for q in f] for f in fs],tom=.5)
def oleado_pendurado(k,x,y,z):
    """capa de chuva esquecida no gancho: pende da gola, em dobras fundas, com as mangas caídas"""
    n=56; L=.84; Q=[]
    for i in range(23):
        t=i/22; a=.035+.150*min(1,t/.16)**.7+.045*t; b=.030+.030*min(1,t/.2)+.018*t; q=[]
        for j in range(n):
            g=-2*math.pi*j/n; c,s=math.cos(g),math.sin(g); d=(.010+.030*t)*math.sin(g*6+2.2*noise.noise(V((c*1.4,s*1.4,t*1.6)))+.8)+.007*noise.noise(V((c*4,s*4,t*9)))+.006*math.sin(t*16+g*2)*max(0,1-t*2)
            q.append((x+(a+d*.7)*c,min(y+(b+d)*s,y+.085),z-.03-L*t+.012*math.sin(g*3+1)*(t>.95)))
        Q.append(q)
    vs=[p for q in Q for p in q]; fs=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(22) for j in range(n)]; uv=[[(f_%n/n*1.3+(1.3 if (c in(1,2) and f_%n==0) else 0),f_//n/22*L) for c,f_ in enumerate(f)] for f in fs]
    k.malha(vs,fs,'tecido_oleado',uv,tom=.5); k.malha(Q[-1],[list(range(n))],'vazio',tom=.2)
    for s in(-1,1): k.tubo([(x+s*.13,y-.02,z-.13),(x+s*.185,y-.035,z-.20),(x+s*.205,y-.045,z-.33),(x+s*.198,y-.040,z-.45),(x+s*.207,y-.046,z-.55),(x+s*.203,y-.044,z-.60)],[.040,.047,.040,.044,.041,.047],14,'tecido_oleado',tom=.4)
    k.tubo([(x-.045,y-.045,z-.045),(x-.02,y-.062,z-.030),(x+.02,y-.062,z-.030),(x+.045,y-.045,z-.045),(x+.04,y+.02,z-.02),(x-.04,y+.02,z-.02),(x-.045,y-.045,z-.045)],.014,8,'tecido_oleado',tom=.35); k.tubo([(x,y+.06,z-.03),(x,y+.02,z+.015),(x,y+.06,z+.05)],.004,5,'corda')
def corda_(k,P,r,mat='corda',passo=None,lados=5):
    """três cordões torcidos seguindo o caminho"""
    P=[V(p) for p in P]; passo=passo or r*.9; Q=[P[0]]
    for a,b in zip(P,P[1:]): m=max(1,round((b-a).length/passo)); Q+=[a.lerp(b,i/m) for i in range(1,m+1)]
    d=0; C=[[],[],[]]; up=V((0,0,1)); px=None
    for i,p in enumerate(Q):
        t=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized(); x=(px-t*px.dot(t)) if px else t.cross(up if abs(t.z)<.9 else V((1,0,0))); x.normalize(); px=x; y=t.cross(x); d+=(p-Q[max(i-1,0)]).length
        for c in range(3): a=2*math.pi*(d/(r*7.5)+c/3); C[c].append(p+(x*math.cos(a)+y*math.sin(a))*r*.5)
    for c in C: k.tubo(c,r*.56,lados,mat)
def casco_virado(k,p,L,W,H):
    """bote de tábuas sobrepostas, de cabeça para baixo; quilha para cima, proa em +Y"""
    x0,y0,z0=p; n=26; T=7; forma=lambda t: (max(0.,1-max(0,(t-.42)/.58)**2.3)*(1-.32*max(0,(.42-t)/.42)**2)) # t 0 popa, 1 proa
    def pt(t,j,fora=0.):
        a=j/T; w=W*forma(t); sobe=.16*max(0,t-.5)**2*4; x=w*(1-a**2.1)**.62 if a<1 else 0.; z=H*(a**.8)*(1-.18*max(0,(t-.8)/.2)**2)-sobe*(1-a); return V((x+fora*.9,y0+(t-.5)*L+(.10*(a) *-1 if t>.9 else 0),z0+max(z,0)+fora*.6))
    for s in(-1,1):
        for j in range(T): # cada tábua cobre a de baixo, um dedo
            falta=(s==1 and j==3); vs=[]; m=n if not falta else 15
            for i in range(m+1):
                t=i/n; A=pt(t,j+1.0,.004); B=pt(t,max(j-.13,0),.016); 
                for q in(A,B,B-V((.012,0,.010)),A-V((.012,0,.010))): vs.append((x0+s*max(q.x,0),q.y,q.z))
            fs=[]; uv=[]
            for i in range(m):
                for q in range(4):
                    e=i*4+q; f=i*4+(q+1)%4; F=[e,f,f+4,e+4]; fs.append(F if s>0 else F[::-1]); U=[(i*L/n,q*.09+j*.31),(i*L/n,(q+1)*.09+j*.31),((i+1)*L/n,(q+1)*.09+j*.31),((i+1)*L/n,q*.09+j*.31)]; uv.append(U if s>0 else U[::-1])
            fs+=[[0,1,2,3],[m*4+3,m*4+2,m*4+1,m*4]]; uv+=[[(0,0),(.1,0),(.1,.1),(0,.1)]]*2; k.malha(vs,fs,'madeira_barco',uv)
        k.tubo([(x0+s*(pt(i/n,0).x+.012),pt(i/n,0).y,pt(i/n,0).z+.004) for i in range(n+1)],.02,8,'madeira_velha') # verdugo
        for i in range(3,n-2,3): k.tubo([(x0+s*max(pt(i/n,j/2).x-.03,0),pt(i/n,j/2).y,pt(i/n,j/2).z-.022) for j in range(0,T*2+1)],.013,5,'madeira_velha') # cavernas: aparecem na tábua que falta
    k.tubo([(x0,y0+(i/n-.5)*L,pt(i/n,T).z+.016) for i in range(n+1)],.026,8,'madeira_velha')
    w=W*forma(0); k.malha([(x0-w,y0-L/2,z0),(x0+w,y0-L/2,z0),(x0+w*.8,y0-L/2,z0+H*.7),(x0,y0-L/2,z0+H+.01),(x0-w*.8,y0-L/2,z0+H*.7)]+[(x0-w,y0-L/2+.03,z0),(x0+w,y0-L/2+.03,z0),(x0+w*.8,y0-L/2+.03,z0+H*.7),(x0,y0-L/2+.03,z0+H+.01),(x0-w*.8,y0-L/2+.03,z0+H*.7)],[[0,1,2,3,4],[9,8,7,6,5]]+[[i,i+5,(i+1)%5+5,(i+1)%5] for i in range(5)],'madeira_barco',[[(q[0],q[1]) for q in((0,0),(1.2,0),(1.1,.3),(.6,.45),(.1,.3))]]*2+[[(0,0),(.03,0),(.03,.5),(0,.5)]]*5)
    k.col((W*1.9,L*.94,H+.1),(x0,y0,z0+H*.45))
def covo_(k,L=.8,r=.24):
    for x in(-L/2,0,L/2): k.tubo([(x,r*math.cos(rad(a)),.03+r*1.25*math.sin(rad(a))) for a in range(0,181,18)],.013,6,'madeira_velha'); k.caixa((.04,2*r+.04,.03),(x,0,.02),mat='madeira_velha',ch=.006)
    for a in range(0,181,20): y,z=(r+.014)*math.cos(rad(a)),.03+(r*1.25+.014)*math.sin(rad(a)); k.caixa((L+.06,.03,.011),(0,y,z),(90-a if a else 90,0,0),'madeira_velha',ch=.003,torto=.003)
    for s in(-1,1):
        for i in range(-4,5): y=i*r/4.4; k.entre((s*L/2,y,.03),(s*L/2,y,.03+r*1.2*math.sqrt(max(0,1-(y/r)**2))),.003,n=4,mat='corda'); 
        for j in range(1,5): z=j*r*.25; y=r*math.sqrt(max(0,1-(z/(r*1.25))**2)); k.entre((s*L/2,-y,.03+z),(s*L/2,y,.03+z),.003,n=4,mat='corda')
def rede_(k,G,alt,passo=.11):
    """rede pendurada em pregos: malha de losangos que cai em barriga"""
    def topo(u):
        q=u*(len(G)-1); i=min(int(q),len(G)-2); t=q-i; a,b=V(G[i]),V(G[i+1]); c=a.lerp(b,t); c.z-=.16*math.sin(math.pi*t); return c
    n=int(sum((V(b)-V(a)).length for a,b in zip(G,G[1:]))/passo); m=int(alt/passo); P=[[None]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        for j in range(m+1): c=topo(i/n); f=j/m; c.z-=alt*f*(.78+.22*math.sin(i*.7+1)); c.x+=.03+.05*math.sin(i*1.15+j*.22)*f+.05*f; c.y+=.05*math.sin(i*.9)*f*-1; P[i][j]=c
    for i in range(n+1): k.tubo([P[min(max(i+(1 if (j%2) else 0),0),n)][j] for j in range(m+1)],.0032,4,'corda'); k.tubo([P[min(max(i+(0 if (j%2) else 1),0),n)][j] for j in range(m+1)],.0032,4,'corda')
    k.tubo([P[i][0] for i in range(n+1)],.009,6,'corda'); k.tubo([P[i][m] for i in range(n+1)],.007,6,'corda')
    for i in range(1,n,4): k.torno([(1e-5,-.035),(.022,-.03),(.028,0),(.022,.03),(1e-5,.035)],10,tuple(P[i][0]),'madeira_velha')
    for g in G: k.entre((g[0]-.1,g[1],g[2]),(g[0]+.05,g[1],g[2]+.03),.006,n=6,mat='metal_ferrugem')
def ponteiro(k,T,r,graus):
    """escala e ponteiro de um mostrador redondo; T: disco virado para +Z"""
    for i in range(17): a=-120+15*i; l=.20 if i%2==0 else .11; k.caixa((r*(.050 if i%2==0 else .03),r*l,.0006),T=T@M.Rotation(rad(-a),4,'Z')@M.Translation((0,r*(.90-l/2),.0010)),mat='louca',ch=0)
    k.caixa((r*.055,r*.92,.0008),T=T@M.Rotation(rad(-graus),4,'Z')@M.Translation((0,r*.30,.0024)),mat='esmalte_vermelho',ch=0); k.torno([(1e-5,.0036),(r*.09,.0030),(r*.11,.0008)],12,mat='latao',T=T)
def boia_(k,p,r,mat,mat2='madeira_branca',gancho=True):
    """boia de covo da Nova Inglaterra: corpo de cedro em bala, faixas de tinta do dono, haste para pegar com a mão. Pendurada pelo nariz"""
    X=M.Translation(p); q=lambda L,m,n=22: k.torno([(max(a*r,1e-5),z*r) for a,z in L[::-1]],n,mat=m,T=X)
    q([(0,1.52),(.20,1.50),(.42,1.40),(.68,1.18),(.88,.86),(.97,.52)],mat); q([(.97,.52),(1.,.30),(1.,.02)],mat2); q([(1.,.02),(1.,-.62),(.98,-.98),(.93,-1.16),(.80,-1.24),(.22,-1.26),(0,-1.26)],mat)
    q([(.17,-1.2),(.165,-2.6),(.18,-3.05)],'madeira_velha',10); q([(.18,-3.05),(.195,-3.35),(.17,-3.55),(0,-3.60)],mat2,10)
    k.tubo([(p[0]+r*(.30*math.cos(rad(a))),p[1],p[2]+r*(1.40+.34*math.sin(rad(a)))) for a in range(-20,201,20)],r*.055,6,'corda')
    if gancho: k.tubo([(p[0],p[1],p[2]+r*1.72),(p[0]-.02,p[1]+.01,p[2]+r*2.5),(p[0]-.15,p[1],p[2]+r*3.4)],.007,5,'corda'); k.tubo([(p[0]-.25,p[1],p[2]+r*3.4),(p[0]-.13,p[1],p[2]+r*3.4),(p[0]-.12,p[1],p[2]+r*3.7)],.008,6,'metal_ferrugem')

@modelo
def casa_sirene():
    k=Peca('casa_sirene',41); w,p,h,z=5.2,4.8,2.9,.2; k.base=M.Rotation(rad(.9),4,'Y')
    k.caixa((w+.5,p+.5,.7),(0,0,z-.35),mat='concreto',ch=.05,torto=.015,col=True); F,D,T_,E_=quatro(w,p,z); vj=[(-.45,.45,1.25,1.95)]
    for T,W,v in((F,w,[(-.5,.5,0,2.32)]),(D,p,vj),(T_,w,[]),(E_,p,[])): parede(k,T,W,h,v,'reboco','reboco_branco','madeira_interna',esp=.24)
    batente(k,F,0,1.,2.32,'metal_vermelho',.24); janela(k,D,0,1.6,.9,.7,esp=.24,grade=True,vidro='vidro_sujo')
    # cunhais de pedra e reboco caído mostrando concreto e vergalhão
    for x in(-1,1):
        for y in(-1,1):
            q=0
            while q<h-.05:
                l=k.g(.3,.36); s=.44 if int(q/.33)%2 else .3; k.caixa((s,.74-s,l-.014),(x*(w/2-s/2+.05),y*(p/2-(.74-s)/2+.05),z+q+l/2),mat='pedra_fund',ch=.022,torto=.01); q+=l
    lascado(k,(1.75,-p/2-.02,z+.55),.55,.75); lascado(k,(-w/2-.02,.9,z+1.7),.5,.6,90); lascado(k,(w/2+.02,-1.5,z+.5),.45,.5,90)
    # laje de concreto com beiral quebrado
    k.caixa((w+.7,p+.7,.22),(0,0,z+h+.11),mat='concreto',ch=.03,torto=.02,col=True); k.caixa((w+.45,p+.45,.1),(0,0,z+h+.26),mat='concreto',ch=.02)
    for i in range(4): k.tubo([(w/2+.2,-p/2+.1-.0+i*.13,z+h+.1),(w/2+.42,-p/2+.1+i*.13,z+h+.09),(w/2+.56,-p/2+.1+i*.13+k.g(-.05,.05),z+h+k.g(-.04,.03))],.009,6,'metal_ferrugem')
    # a sirene: três cornetas viradas para o mar (norte, +Y)
    k.caixa((1.6,1.2,.6),(0,.3,z+h+.6),mat='metal_vermelho',ch=.03,torto=.004); k.cil(.4,.5,(0,-.55,z+h+.3),n=18,mat='metal_ferrugem',ch=.03)
    for x,a in((-.5,-22),(0,0),(.5,22)):
        X=M.Translation((x,.75,z+h+.72))@rot2(-a)@M.Rotation(rad(-90),4,'X'); k.torno([(.09,0),(.1,.35),(.14,.7),(.22,1.0),(.36,1.25),(.5,1.38),(.52,1.4),(.49,1.4),(.34,1.24),(.2,.98),(.11,.6),(.02,.3)],22,mat='metal_vermelho',T=X)
        k.torno([(.11,.32),(.13,.33),(.13,.38),(.11,.39)],18,mat='latao',T=X)
    k.tubo([(-.6,-.2,z+h+.8),(-1.6,-.4,z+h+.8),(-w/2-.2,-.4,z+h+.75),(-w/2-.22,-.4,z+.4),(-w/2-.3,-.4,-.2)],.045,10,'metal_ferrugem')
    assoalho(k,w-.5,p-.5,z+.02); k.base=k.base@M.Translation((0,0,z+.02))
    # dentro: a cama e milhares de risquinhos, até onde uma criança alcança
    k.caixa((1.7,.8,.07),(-1.35,1.6,.33),mat='madeira_movel'); 
    for x in(-2.18,-.52): k.caixa((.05,.84,.6),(x,1.6,.3),mat='madeira_interna')
    k.caixa((1.6,.76,.13),(-1.35,1.6,.42),mat='tecido_claro',ch=.045,seg=3,torto=.012); k.caixa((.95,.82,.08),(-1.05,1.6,.47),(0,0,2),'tecido_azul',ch=.035,seg=3,torto=.02); almofada(k,.34,.54,.15,(-1.93,1.6,.545),(0,-9,4))
    par=BVHTree.FromPolygons(k.v,k.f)
    def riscos(T,W,vao=None,n=11,baixo=9):
        a=k.base; k.base=a@T; v0=len(k.v); fora=(k.base.to_3x3()@V((0,-1,0))).normalized()
        for j in range(n):
            zz=.18+j*.125; x=-W/2+.15
            while x<W/2-.15:
                if k.r.random()<.05: x+=k.g(.05,.2)
                if not(vao and zz>baixo and vao[0]-.10<x<vao[1]+.03 or vao and baixo==9 and vao[0]-.05<x<vao[1]+.25):
                    for q in range(4): 
                        t=k.g(-.006,.006); X=x+q*.018; k.malha([(X+t,-.002,zz),(X+.004+t,-.002,zz),(X+.004,-.002,zz+k.g(.055,.075)),(X,-.002,zz+k.g(.055,.075))],[[0,1,2,3]],'giz',tom=.5)
                    k.malha([(x-.01,-.003,zz+.015),(x-.01,-.003,zz+.02),(x+.066,-.003,zz+.055),(x+.066,-.003,zz+.05)],[[0,1,2,3]],'giz',tom=.5)
                x+=.105
        for i in range(v0,len(k.v)): # cada risco desce até a tábua em que foi feito
            h=par.ray_cast(k.v[i]+fora*.12,-fora,.3)
            if h[0] is not None: k.v[i]=h[0]+fora*.0016
        k.base=a
    e=.24+.03; riscos(M.Translation((0,p/2-e,0)),w-.6); riscos(M.Translation((-w/2+e,0,0))@rot2(90),p-.6); riscos(M.Translation((w/2-e,0,0))@rot2(-90),p-.6,(-.66,.66),baixo=.98); riscos(M.Translation((0,-p/2+e,0))@rot2(180),w-.6,(-.62,.4))
    k.salvar(liso=40)
def lascado(k,c,a,b,r=0):
    """câncer do concreto: pedaço de parede que caiu, vergalhão enferrujado à mostra"""
    q=k.base; k.base=q@M.Translation(c)@rot2(r if c[0]>0 else -r); n=11; vs=[]; 
    R=[1+k.g(-.3,.22) for _ in range(n)]; N=44 # contorno quebradiço: os 11 pontos dão a forma, o resto é farelo
    def raio(i): t=i/N*n; j=int(t); f=t-j; f=f*f*(3-2*f); return R[j%n]*(1-f)+R[(j+1)%n]*f+.045*math.sin(i*2.9+c[0]*7)+.035*math.sin(i*5.3+c[2]*3)+.03*(i%3-1)
    R=[raio(i) for i in range(N)]; n=N
    for e,y in((1.,-.021),(.93,-.004)): vs+=[(math.cos(2*math.pi*i/n)*a*.5*R[i]*e,y,math.sin(2*math.pi*i/n)*b*.5*R[i]*e) for i in range(n)]
    k.malha(vs,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],'reboco',[[(i*.03,0),(i*.03+.03,0),(i*.03+.03,.03),(i*.03,.03)] for i in range(n)],tom=.16); k.malha([(x,-.006,z) for x,_,z in vs[n:]],[list(range(n))],'concreto',[[(x,z) for x,_,z in vs[n:]]],tom=.1)
    for i in range(3): x=(-.28+.28*i)*a; k.entre((x,-.018,-b*.36),(x+k.g(-.01,.01),-.018,b*.36),.009,n=6,mat='metal_ferrugem')
    for i in range(2): zz=(-.17+.36*i)*b; k.entre((-a*.38,-.028,zz),(a*.38,-.028,zz),.007,n=6,mat='metal_ferrugem')
    for i in range(6): s=k.g(.03,.09); k.caixa((s,s*.7,s*.6),(k.g(-a*.6,a*.6),-k.g(.06,.3),-c[2]+.02),(k.g(0,90),k.g(0,90),k.g(0,90)),'concreto',ch=.006,torto=s*.15)
    k.base=q

@modelo
def farol():
    k=Peca('farol',51); k.fora={'reboco_branco','reboco_preto','granito','ferro_preto','telha'}; H=22.4; N=32; Re=lambda z: 4.6-1.5*(z/H)**.85; Ri=lambda z: 3.85-1.25*(z/H)**.85
    nz=32; zs=[H*i/nz for i in range(nz+1)]; faixa=lambda z: 'reboco_preto' if 13.3<z<16.8 else 'reboco_branco'
    # aberturas em células: (segmento, linha). segmento 0 começa em -90°-largura
    a0=-90-360/N; cel=360/N; por=set((s,l) for s in(0,1) for l in range(0,4)) ; h_por=zs[4]; jan=[(12,8,10),(26,14,16),(8,20,22),(22,26,28)]
    vaz=set(por)|{(s,l) for s,b,t in jan for l in range(b,t)}
    P=lambda R,s,l: (R(zs[l])*math.cos(rad(a0+cel*s)),R(zs[l])*math.sin(rad(a0+cel*s)),zs[l])
    for R,rev,mt in((Re,0,None),(Ri,1,'reboco_interno')):
        fs={}
        for l in range(nz):
            for s in range(N):
                if (s,l) in vaz: continue
                q=[P(R,s,l),P(R,s+1,l),P(R,s+1,l+1),P(R,s,l+1)]; c=.9; uv=[(s*c,zs[l]),((s+1)*c,zs[l]),((s+1)*c,zs[l+1]),(s*c,zs[l+1])]
                m=mt or faixa((zs[l]+zs[l+1])/2); fs.setdefault(m,[]).append((q[::-1],uv[::-1]) if rev else (q,uv))
        for m,L in fs.items(): # solda vértices para normais lisas
            idx={}; vs=[]; F=[]; U=[]
            for q,uv in L:
                f=[]
                for p in q:
                    kk=tuple(round(x,4) for x in p)
                    if kk not in idx: idx[kk]=len(vs); vs.append(p)
                    f.append(idx[kk])
                F.append(f); U.append(uv)
            k.malha(vs,F,m,U,tom=.5); k.colf(vs,F,True)
    def borda(s0,s1,l0,l1,mat):
        for s in(s0,s1): q=[P(Re,s,l0),P(Ri,s,l0),P(Ri,s,l1),P(Re,s,l1)]; q=q if s==s1 else q[::-1]; k.quad(q,mat,uv=[(0,0),(.7,0),(.7,1),(0,1)]); k.colf(q,[[0,1,2,3]],True)
        for s in range(s0,s1):
            for l,r in((l0,0),(l1,1)): q=[P(Re,s,l),P(Re,s+1,l),P(Ri,s+1,l),P(Ri,s,l)]; k.quad(q[::-1] if r else q,mat)
    borda(0,2,0,4,'reboco_interno')
    for s,b,t in jan:
        borda(s,s+1,b,t,'reboco_interno'); a=a0+cel*(s+.5); z=(zs[b]+zs[t])/2; r=Re(z)*math.cos(rad(cel/2)); X=rot2(a+90)@M.Translation((0,-r,0)); wj=2*Re(z)*math.sin(rad(cel/2)); hj=zs[t]-zs[b]
        janela(k,X@M.Translation((0,0,z))@M.Rotation(rad(-3),4,'X'),0,0,wj-.09,hj-.10,'madeira_moldura',.3,'vidro_farol')
    # batente da porta em pedra
    r=Re(1)*math.cos(rad(cel)); k.caixa((2.2,.36,.3),(0,-r+.03,h_por+.2),mat='pedra_fund',ch=.01)
    for s in(-1,1):
        k.caixa((.24,.38,h_por),(s*1.02,-r+.03,h_por/2),mat='pedra_fund',ch=.01) # fundo, para não haver fresta entre as pedras
        for i in range(8): k.caixa((.3 if i%2 else .4,.5,h_por/8-.012),(s*(.98),-r+.03,(i+.5)*h_por/8),(k.g(-1,1),0,k.g(-1,1)),'pedra_fund',ch=.025,torto=.012)
    for i in range(5): k.caixa((.46,.52,.42),(-.94+i*.47,-r+.02,h_por+.17+.05*math.cos((i-2)*.7)),(0,(i-2)*5,0),'pedra_fund',ch=.03,torto=.012)
    # embasamento de pedras
    for j in range(17):
        q,qf=(-90+15.2,270-15.2) if j<10 else (k.g(0,9),361.)
        while q<qf-1:
            da=k.g(8,14); da=qf-q if qf-q-da<5 else da; m=q+da/2; q+=da
            zc=-.35+j*.4; rr=Re(max(zc,0))+.12; k.caixa((2*rr*math.sin(rad(da/2))-.018,.4,.385),T=rot2(m+90)@M.Translation((0,-rr+.1,zc))@M.Rotation(rad(k.g(-1.5,1.5)),4,'Z'),mat='granito',ch=.04,torto=.022)
    k.colf([((4.8)*math.cos(rad(-90+a)),(4.8)*math.sin(rad(-90+a)),z) for z in(-.6,2.2) for a in range(18,343,9)],[[i,i+1,i+1+37,i+37] for i in range(36)],True)
    k.caixa((2.1,.7,.18),(0,-Re(0)-.3,-.03),(1,0,0),'pedra_fund',ch=.03,torto=.015); lajeado(k,3.95,.034); k.col((9.,9.,.5),(0,0,-.23)); k.colf([(-1.1,-Re(0)-1.1,-.2),(1.1,-Re(0)-1.1,-.2),(1.1,-Re(0)+.6,.03),(-1.1,-Re(0)+.6,.03)],[[0,1,2,3]],True)
    # escada em espiral presa na parede
    n=112; da=360/22; ini=-42; sub=H/n; col=[]; ci=[]
    for i in range(n):
        a=ini+i*da; z=(i+1)*sub; ro=Ri(z)+.05; ri=Ri(z)-1.18; b=a+da*1.12; q=[]
        for zz in(z-.055,z): q+=[(ri*math.cos(rad(a)),ri*math.sin(rad(a)),zz),(ro*math.cos(rad(a)),ro*math.sin(rad(a)),zz),(ro*math.cos(rad(b)),ro*math.sin(rad(b)),zz),(ri*math.cos(rad(b)),ri*math.sin(rad(b)),zz)]
        bm=bmesh.new(); vv=[bm.verts.new(x) for x in q]
        for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([vv[x] for x in f])
        u=V((math.cos(rad(a+da/2)),math.sin(rad(a+da/2)),0)); t=V((-u.y,u.x,0)); o=k.g(0,9); k._bm(bm,'madeira_piso',None,lambda c,nn,u=u,t=t,o=o: (c.dot(u)+o,c.dot(t)+c.z),None,.012)
        m=a+da/2; k.entre((ri*math.cos(rad(m)),ri*math.sin(rad(m)),z-.1),(ri*math.cos(rad(m)),ri*math.sin(rad(m)),z+.92),.013,n=6,mat='metal_ferrugem')
        k.viga((ro*math.cos(rad(m)),ro*math.sin(rad(m)),z-.38),((ri+.15)*math.cos(rad(m)),(ri+.15)*math.sin(rad(m)),z-.075),.03,.04,mat='metal_ferrugem',ch=0)
    pc=[]; pi_=[]
    for i in range(n+1):
        a=rad(ini+i*da); z=i*sub+.02; ro=Ri(z); ri=ro-1.18; pc+=[(ri*math.cos(a),ri*math.sin(a),z),(ro*math.cos(a),ro*math.sin(a),z)]; pi_+=[(ri*math.cos(a),ri*math.sin(a),z-.1),(ri*math.cos(a),ri*math.sin(a),z+1.15)]
    fr=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n)]; k.colf(pc,fr,True); k.colf(pi_,fr,True)
    k.tubo([((Ri(i*sub/2)-1.18)*math.cos(rad(ini+i*da/2)),(Ri(i*sub/2)-1.18)*math.sin(rad(ini+i*da/2)),i*sub/2+.98) for i in range(2*n+1)],.026,8,'madeira_moldura')
    # piso da sala da lâmpada, com o vão da escada
    fim=(ini+n*da)%360; g0=fim-172; rb=1.42; Rt=Ri(H)+.1
    def setor(r0,r1,a,b,z,mat,esp=.12,m=24):
        vs=[]; 
        for zz in(z-esp,z):
            for i in range(m+1): t=rad(a+(b-a)*i/m); vs+=[(r0*math.cos(t),r0*math.sin(t),zz),(r1*math.cos(t),r1*math.sin(t),zz)]
        q=2*(m+1); F=[]; U=[]
        for i in range(m):
            j=2*i; F+=[[q+j,q+j+1,q+j+3,q+j+2],[j,j+2,j+3,j+1],[j,j+q,j+q+2,j+2],[j+1,j+3,j+3+q,j+1+q]]; 
            for f in F[-4:]: U.append([(vs[x][0],vs[x][1]+vs[x][2]) for x in f])
        for j,rv in((0,0),(2*m,1)): f=[j,j+1,j+1+q,j+q]; F.append(f[::-1] if rv else f); U.append([(vs[x][0],vs[x][2]) for x in f])
        k.malha(vs,F,mat,U,tom=.5); k.colf(vs,F,True)
    setor(.0001,rb,0,360,H,'metal_chapa',m=32); setor(rb,Rt,fim,g0+360,H,'metal_chapa',m=20)
    for i in range(13): t=rad(g0+172*i/12); k.entre((rb*math.cos(t),rb*math.sin(t),H),(rb*math.cos(t),rb*math.sin(t),H+.95),.014,n=6,mat='metal_ferrugem')
    for zz in(.5,.95): k.tubo([(rb*math.cos(rad(g0+172*i/20)),rb*math.sin(rad(g0+172*i/20)),H+zz) for i in range(21)]+[(Rt*math.cos(rad(g0)),Rt*math.sin(rad(g0)),H+zz)] [::1],.02,7,'metal_ferrugem') if zz<.6 else k.tubo([(Rt*math.cos(rad(g0)),Rt*math.sin(rad(g0)),H+zz)]+[(rb*math.cos(rad(g0+172*i/20)),rb*math.sin(rad(g0+172*i/20)),H+zz) for i in range(21)],.024,8,'metal_ferrugem')
    v=[(Rt*math.cos(rad(g0)),Rt*math.sin(rad(g0)))]+[(rb*math.cos(rad(g0+172*i/16)),rb*math.sin(rad(g0+172*i/16))) for i in range(17)]; k.colf([(x,y,H+zz) for x,y in v for zz in(0,1.1)],[[2*i,2*i+2,2*i+3,2*i+1] for i in range(len(v)-1)],True)
    # galeria externa
    Rg=4.35; setor(Re(H)-.35,Rg,0,360,H,'metal_chapa',.1,40); k.torno([(Re(H-1.6)-.02,H-1.6),(Re(H)+.1,H-1.25),(Re(H)+.35,H-.75),(Rg-.35,H-.2),(Rg-.3,H-.09)],32,mat='reboco_branco',tom=.5)
    for i in range(16): a=22.5*i; k.viga((3.25*math.cos(rad(a)),3.25*math.sin(rad(a)),H-1.5),((Rg-.08)*math.cos(rad(a)),(Rg-.08)*math.sin(rad(a)),H-.16),.07,.1,mat='metal_ferrugem')
    for i in range(32):
        a=rad(11.25*i); x,y=(Rg-.06)*math.cos(a),(Rg-.06)*math.sin(a); k.entre((x,y,H-.05),(x,y,H+1.08),.02,n=6,mat='metal_ferrugem'); k.torno([(1e-5,1.13),(.03,1.11),(.035,1.09),(.02,1.06)][::-1],8,(x,y,H),'metal_ferrugem')
    for zz,rr in((.35,.012),(.7,.012),(1.05,.024)): k.tubo([((Rg-.06)*math.cos(rad(7.5*i)),(Rg-.06)*math.sin(rad(7.5*i)),H+zz+(.02*math.sin(i))) for i in range(49)],rr,7,'metal_ferrugem')
    k.colf([((Rg-.06)*math.cos(rad(9*i)),(Rg-.06)*math.sin(rad(9*i)),H+zz) for i in range(41) for zz in(-.1,1.25)],[[2*i,2*i+2,2*i+3,2*i+1] for i in range(40)],True)
    # lanterna: 16 lados; a porta da galeria fica a oeste
    Rl=2.78; pt=7; C=lambda i,z,r=Rl: (r*math.cos(rad(22.5*i)),r*math.sin(rad(22.5*i)),z)
    for i in range(16):
        porta=i==pt; m=rot2(22.5*(i+.5)+90); L=2*Rl*math.sin(rad(11.25)); rm=Rl*math.cos(rad(11.25))
        k.entre(C(i,H),C(i,H+3.25),.05,n=8,mat='ferro_preto')
        if not porta:
            k.caixa((L,.1,.85),T=m@M.Translation((0,-rm,H+.42)),mat='ferro_preto',ch=.012); k.caixa((L,.2,.05),T=m@M.Translation((0,-rm,H+.87)),mat='ferro_preto',ch=.01); k.col((L,.14,3.2),T=m@M.Translation((0,-rm,H+1.6)))
            k.quad([C(i,H+.9,Rl-.01),C(i+1,H+.9,Rl-.01),C(i+1,H+3.15,Rl-.01),C(i,H+3.15,Rl-.01)],'vidro_farol',.5)
            for zz in(1.65,2.4): k.caixa((L,.04,.03),T=m@M.Translation((0,-rm,H+zz)),mat='ferro_preto',ch=.005)
        else:
            k.caixa((L,.1,.95),T=m@M.Translation((0,-rm,H+2.75)),mat='ferro_preto',ch=.012); X=m@M.Translation((-L/2+.05,-rm-.06,H+.03))@rot2(-105); q=k.base; k.base=X
            k.caixa((.94,.045,.95),(.47,0,.48),mat='ferro_preto',ch=.01); k.caixa((.94,.04,.08),(.47,0,2.12),mat='ferro_preto',ch=.01)
            for s in(.04,.9): k.caixa((.08,.04,1.2),(s,0,1.55),mat='ferro_preto',ch=.01)
            k.quad([(.08,.0,.95),(.86,0,.95),(.86,0,2.1),(.08,0,2.1)],'vidro_farol',.5); k.base=q
    k.torno([(Rl+.08,H+3.15),(Rl+.1,H+3.3),(Rl+.42,H+3.33),(Rl+.44,H+3.4),(Rl+.2,H+3.55),(2.2,H+4.1),(1.45,H+4.65),(.62,H+5.0),(.42,H+5.05),(.4,H+5.4),(.5,H+5.44),(.5,H+5.5),(.3,H+5.75),(1e-5,H+5.85)],16,mat='ferro_preto',tom=.5,a0=0); k.torno([(.16,H+4.86),(1.4,H+4.5),(2.15,H+3.95),(Rl,H+3.2)][::1],48,mat='metal_escuro',tom=.3); k.torno([(1e-5,H+4.70),(.2,H+4.72),(.24,H+4.8),(.2,H+4.9)],20,mat='metal_ferrugem',tom=.4)
    for i in range(16): k.tubo([(r*math.cos(rad(22.5*i)),r*math.sin(rad(22.5*i)),H+z) for r,z in((Rl+.22,3.56),(2.22,4.12),(1.47,4.67),(.64,5.02))],.03,6,'ferro_preto')
    k.cil(.02,1.9,(0,0,H+5.8),.008,8,'metal_ferrugem'); k.torno([(1e-5,-.09),(.07,-.05),(.09,0),(.07,.05),(1e-5,.09)],12,(0,0,H+6.2),'latao')
    # pedestal da lente e painel com o interruptor e a alavanca
    k.torno([(.62,H),(.62,H+.08),(.5,H+.12),(.46,H+.55),(.56,H+.6),(.6,H+.7),(1e-5,H+.7)],20,mat='metal_verde',tom=.4); k.colf([(.72*math.cos(rad(30*i)),.72*math.sin(rad(30*i)),H+zz) for i in range(13) for zz in(0,2.9)],[[2*i,2*i+2,2*i+3,2*i+1] for i in range(12)],True)
    # cabide, prancha e baú no térreo
    k.caixa((1.3,.5,.5),(-1.9,1.8,.27),(0,0,-46),'madeira_azul',ch=.02,torto=.005); k.caixa((1.34,.54,.1),(-1.9,1.8,.56),(0,0,-46),'madeira_azul',ch=.03,seg=2); k.col((1.3,.5,.6),(-1.9,1.8,.3),-46)
    for i in range(3): k.torno([(.2+.02*i,.0),(.23+.02*i,.025),(.2+.02*i,.05),(.17+.02*i,.025),(.2+.02*i,0)],18,(2.2,1.3,.03+i*.05),'corda')
    k.salvar(liso=30,ao=14,raio=1.8)
@modelo
def painel_farol():
    k=Peca('painel_farol',52); k.grupos={'mostrador':'_mostrador_vidro'}; k.caixa((.5,.3,.95),(0,0,.475),mat='metal_verde',ch=.015); k.caixa((.56,.36,.05),(0,0,.97),(14,0,0),'metal_escuro',ch=.01)
    k.caixa((.17,.022,.30),(-.14,-.160,.77),mat='reboco_preto',ch=.005)
    for sx in(-.035,.035):
        for zz,h in((.75,.030),(.868,.034)): # articulação embaixo, garra em cima
            k.caixa((.026,.006,.040),(-.14+sx,-.173,zz),mat='latao',ch=.002); [k.caixa((.0035,h,.026),(-.14+sx+d,-.173-h/2,zz),mat='latao',ch=.001) for d in(-.0055,.0055)]; k.torno([(1e-5,.004),(.0045,.003),(.0055,0)],10,mat='latao',T=M.Translation((-.14+sx,-.176,zz-.028 if zz<.8 else zz+.028))@M.Rotation(rad(90),4,'X'))
        k.cil(.009,.05,(-.14+sx,-.168,.885),n=12,mat='louca',ch=.003); k.tubo([(-.14+sx,-.168,.93),(-.14+sx,-.165,.965),(-.14+sx*.7,-.155,.985)],.006,8,'metal_escuro')
    for sx in(-1,1):
        for zz in(.635,.905): k.torno([(1e-5,.004),(.005,.003),(.006,0)],8,mat='metal_escuro',T=M.Translation((-.14+sx*.073,-.171,zz))@M.Rotation(rad(90),4,'X'))
    k.torno([(1e-5,0),(.05,0)],16,mat='mostrador',T=M.Translation((.1,-.157,.8))@M.Rotation(rad(90),4,'X')); ponteiro(k,M.Translation((.1,-.157,.8))@M.Rotation(rad(90),4,'X'),.05,-118); k.torno([(.05,0),(.058,.012),(.05,.014)],16,mat='latao',T=M.Translation((.1,-.152,.8))@M.Rotation(rad(90),4,'X'))
    F=lambda x,z,y=-.150: M.Translation((x,y,z))@M.Rotation(rad(90),4,'X') # disco virado para quem opera
    k.torno([(1e-5,0),(.030,0)],16,mat='mostrador',T=F(.195,.70,-.157)); ponteiro(k,F(.195,.70,-.157),.030,-118); k.torno([(.030,0),(.036,.010),(.030,.012)],16,mat='latao',T=F(.195,.70,-.152))
    k.caixa((.42,.012,.44),(0,-.154,.315),mat='metal_verde',ch=.004) # porta com venezianas, dobradiças e trinco
    for i in range(6): k.caixa((.24,.018,.020),(-.03,-.162,.14+i*.034),(38,0,0),'metal_verde',ch=.002)
    for z in(.18,.46): k.cil(.009,.06,(-.214,-.160,z-.03),n=10,mat='metal_escuro',ch=.002)
    k.torno([(1e-5,.022),(.010,.020),(.014,.010),(.022,.003),(.024,0)],16,mat='latao',T=F(.165,.34,-.160)); k.caixa((.012,.012,.060),(.165,-.186,.34),(0,24,0),'latao',ch=.004,seg=2)
    k.caixa((.13,.004,.040),(.10,-.152,.615),mat='latao',ch=.0015); [k.caixa((l,.0012,.0035),(.10,-.1545,.615+z),mat='tinta_preta',ch=0) for l,z in((.085,.009),(.105,0),(.06,-.009))]
    for x in(-.225,.225):
        for z in(.03,.58,.92): k.torno([(1e-5,.004),(.006,.003),(.008,0)],8,mat='metal_escuro',T=F(x,z))
    # setor dentado da alavanca, na lateral: a trava cai nos dentes
    A=[rad(a) for a in range(-52,53,4)]; vs=[]; fs=[]; n=len(A)
    for x in(.268,.276):
        for i,a in enumerate(A): c,q=math.cos(a),math.sin(a); e=.170-(.012 if i%2 else 0); vs+=[(x,-.04-q*.128,.62+c*.128),(x,-.04-q*e,.62+c*e)]
    for i in range(n-1): a,b=2*i,2*n+2*i; fs+=[[a,a+1,a+3,a+2],[b,b+2,b+3,b+1],[a+1,b+1,b+3,a+3],[a,a+2,b+2,b]]
    fs+=[[0,2*n,2*n+1,1],[2*n-2,2*n-1,4*n-1,4*n-2]]; k.malha(vs,fs,'metal_escuro',[[(vs[v][1],vs[v][2]) for v in f] for f in fs])
    for a in(-46,0,46): k.viga((.262,-.04,.62),(.262,-.04-math.sin(rad(a))*.135,.62+math.cos(rad(a))*.135),.010,.022,mat='metal_escuro',ch=.002)
    k.tubo([(.2,.1,.3),(.35,.15,.1),(.6,.2,.03),(.9,.1,.02)],.022,8,'metal_escuro'); k.col((.5,.3,1.),(0,0,.5)); k.salvar(centro_chuva=False)
@modelo
def interruptor():
    """as duas lâminas de cobre e o punho; gira em X no pé das lâminas (origem). Deitada = desligada"""
    k=Peca('interruptor',53)
    for s in(-.035,.035): k.caixa((.0065,.018,.150),(s,-.022,.066),mat='latao',ch=.0015); k.cil(.004,.022,(s-.011,-.022,.0),rot=(0,90,0),n=10,mat='metal_escuro',ch=.001)
    k.caixa((.092,.016,.020),(0,-.024,.148),mat='madeira_escura',ch=.004,seg=2); [k.torno([(1e-5,.003),(.004,.002),(.005,0)],8,mat='latao',T=M.Translation((s,-.032,.148))@M.Rotation(rad(90),4,'X')) for s in(-.035,.035)]
    k.torno([(1e-5,.030),(.007,.030),(.009,.036),(.0075,.044),(.0095,.060),(.0135,.080),(.0140,.096),(.0105,.108),(1e-5,.112)],20,mat='madeira_movel',T=M.Translation((0,0,.148))@M.Rotation(rad(90),4,'X')); k.salvar(centro_chuva=False,ao=12,raio=.1,liso=50)
@modelo
def alavanca():
    """alavanca de manobra, como as de cabine ferroviária: lâmina de ferro, chapa esmaltada, punho polido pelo uso e gatilho que solta a trava"""
    k=Peca('alavanca',54); k.cil(.034,.075,(-.050,0,0),rot=(0,90,0),n=18,mat='metal_escuro',ch=.004); k.torno([(1e-5,.012),(.012,.012),(.014,.008),(.014,0)],6,mat='metal_ferrugem',T=M.Translation((.024,0,0))@M.Rotation(rad(90),4,'Y'))
    k.base=M.Rotation(rad(6.2),4,'X'); fino=lambda v: (v.x,v.y*(1.25 if v.z<0 else .80),v.z)
    k.caixa((.013,.044,.47),(0,0,.225),mat='metal_escuro',ch=.003,forma=fino); k.caixa((.018,.042,.150),(0,0,.345),mat='esmalte_vermelho',ch=.004,seg=2)
    k.caixa((.0035,.026,.058),(.0105,0,.350),mat='latao',ch=.0015); [k.caixa((.001,l,.003),(.0125,0,.350+z),mat='tinta_preta',ch=0) for l,z in((.016,.014),(.019,.004),(.013,-.008))]
    for z in(.285,.405): k.torno([(1e-5,.004),(.005,.003),(.006,0)],8,mat='metal_escuro',T=M.Translation((.009,0,z))@M.Rotation(rad(90),4,'Y'))
    k.torno([(.010,.440),(.017,.452),(.017,.462),(.0125,.470),(.0140,.520),(.0148,.580),(.0135,.640),(.0125,.672),(.0165,.684),(.0165,.696),(.0100,.706),(1e-5,.708)],18,mat='metal_limpo')
    k.tubo([(0,.018,.440),(0,.030,.470),(0,.040,.520),(0,.043,.575),(0,.037,.622),(0,.042,.640)],.0048,8,'metal_limpo'); k.cil(.005,.030,(-.015,.020,.445),rot=(0,90,0),n=10,mat='metal_escuro',ch=.001)
    k.tubo([(0,.027,.455),(0,.027,.30),(0,.029,.185)],.0034,7,'metal_limpo'); [k.caixa((.016,.016,.014),(0,.026,z),mat='metal_escuro',ch=.002) for z in(.42,.24)]; k.caixa((.012,.016,.036),(0,.029,.176),mat='metal_escuro',ch=.002)
    k.salvar(centro_chuva=False,ao=12,raio=.2,liso=45)
@modelo
def lente():
    """lente de Fresnel com dois olhos de boi; origem no topo do pedestal, gira em Z. O facho sai em ±Y"""
    k=Peca('lente',55); R=.62; h=1.75
    for i in range(12): # painéis de prismas empilhados
        a=30*i; f=i in(3,9); T=rot2(a-90+0)
        for j in range(13):
            z=.1+j*(h-.2)/12
            if f and .45<z<1.3: continue
            d=.028+.025*abs(j-6)/6; k.caixa((2*R*math.tan(rad(15))-.03,d,.132),T=rot2(a+90)@M.Translation((0,-R*(1-.10*((j-6)/6)**2),z))@M.Rotation(rad(-(j-6)*5),4,'X'),mat='vidro_lente',ch=.012,tom=.5)
        t=rad(a+15); q=R/math.cos(rad(15)); k.tubo([(q*(.92)*math.cos(t),q*.92*math.sin(t),.02),(q*1.01*math.cos(t),q*1.01*math.sin(t),h/2),(q*.92*math.cos(t),q*.92*math.sin(t),h-.02)],.014,7,'latao')
    for s in(0,180): # olho de boi: anéis concêntricos
        X=rot2(s)@M.Translation((0,-R-.0,h/2))@M.Rotation(rad(90),4,'X')
        for r0,r1,e in((0.,.13,.075),(.14,.19,.055),(.2,.25,.05),(.26,.31,.045),(.32,.37,.04)): k.torno([(max(r0,1e-5),0),(max(r0,1e-5),e if r0==0 else .02),((r0+r1)/2 if r0 else .08,e*.9),(r1,.012),(r1,0)],24,mat='vidro_lente',T=X,tom=.5)
        k.torno([(.375,-.02),(.41,-.02),(.415,.03),(.375,.03)],24,mat='latao',T=X)
    for z,r in((0,.6),(h,.6)): k.torno([(r-.09,z-.02),(r+.02,z-.02),(r+.03,z+.0),(r+.02,z+.03),(r-.09,z+.03)],24,mat='latao')
    k.torno([(.6,h+.03),(.45,h+.18),(.2,h+.28),(.1,h+.3),(.1,h+.42),(1e-5,h+.44)],20,mat='latao'); k.torno([(1e-5,.0),(.1,.0),(.1,.45),(.05,.5)],12,mat='metal_escuro'); k.torno([(.045,.5),(.11,.7),(.13,.88),(.1,1.05),(1e-5,1.12)],14,mat='filamento',tom=.5)
    k.salvar(liso=35,ao=0,centro_chuva=False)

@modelo
def cais():
    k=Peca('cais',61); L=30; w=3.2; z=1.72; y=4.
    # tábuas do piso, algumas faltando ou empenadas
    while y>-L+4:
        l=k.g(.17,.23); 
        if k.r.random()>.035 or y>2: k.caixa((w+k.g(-.08,.14),l-.018,.05),(k.g(-.04,.04),y-l/2,z-.025+k.g(-.006,.006)),(k.g(-.8,.8),k.g(-.5,.5),k.g(-1.,1.)),'madeira_cais',ch=.01,torto=.006)
        y-=l
    fim=y
    for x in(-1.2,0,1.2): k.caixa((.14,L,.2),(x,4-L/2,z-.15),mat='madeira_molhada',torto=.012)
    y=1.
    while y>fim-.2:
        for x in(-1.55,1.55):
            alto=k.g(.75,1.15); t=k.g(-2.5,2.5); T=M.Translation((x,y,-3.6))@M.Rotation(rad(t),4,'Y')@M.Rotation(rad(k.g(-2,2)),4,'X'); hh=3.6+z+alto; r=k.g(.125,.16)
            k.cil(r*1.06,hh,n=12,mat='madeira_molhada',T=T,ch=.03,r2=r*.95); k.torno([(r*1.02,0),(r*1.12,.015),(r*1.1,.05),(1e-5,.1)],12,mat='metal_ferrugem',T=T@M.Translation((0,0,hh-.03)))
            for j in range(3): # cracas
                for q in range(5): a=k.g(0,360); s=k.g(.03,.06); k.torno([(s,0),(s*.6,s*.8),(s*.35,s*.85)],6,mat='craca',T=T@M.Translation((r*math.cos(rad(a)),r*math.sin(rad(a)),3.6+k.g(-.5,.45)))@M.Rotation(rad(a),4,'Z')@M.Rotation(rad(90),4,'Y'))
            if k.r.random()<.6:
                zz=hh-k.g(.2,.35)
                for j in range(4): k.torno([(r*1.0,-.014),(r+.03,0),(r*1.0,.014)],12,mat='corda',T=T@M.Translation((0,0,zz+j*.026)))
        k.caixa((3.5,.16,.18),(0,y,z-.33),mat='madeira_molhada',torto=.01); k.viga((-1.5,y,-1.2),(1.5,y,1.1),.06,.14,mat='madeira_molhada'); y-=3.2
    # corda bamba entre estacas do lado leste
    ys=[1-3.2*i for i in range(9)]
    for a,b in zip(ys,ys[1:]):
        if k.r.random()<.25: continue
        k.tubo([(1.55,a+(b-a)*t/8,z+.62-.28*(1-(t/4-1)**2)) for t in range(9)],.018,6,'corda')
    # ponta em T
    for i in range(16): k.caixa((.2,3.,.05),(-1.6+i*.0 -.0+ (i-16)*.21,-L+5.6,z-.025),(0,0,k.g(-1,1)),'madeira_cais',ch=.01,torto=.006)
    for x in(-4.7,-3.2): 
        for q in(-L+4.3,-L+6.9): k.cil(.15,6.1,(x,q,-3.6),.14,12,'madeira_molhada',ch=.03)
    k.caixa((3.5,.16,.18),(-3.2,-L+4.5,z-.2),mat='madeira_molhada'); k.caixa((3.5,.16,.18),(-3.2,-L+6.7,z-.2),mat='madeira_molhada')
    for yy in(-8,-16,-24): # cabeços
        k.torno([(.12,z),(.1,z+.03),(.075,z+.1),(.08,z+.2),(.14,z+.25),(.14,z+.3),(.06,z+.33),(1e-5,z+.33)],14,(-1.25,yy,0),'metal_ferrugem')
    for i in range(7): k.entre((1.62,-20.2,z-.2-i*.32),(1.62,-20.75,z-.2-i*.32),.02,n=6,mat='metal_ferrugem')
    for q in(-20.2,-20.75): k.entre((1.62,q,z+.5),(1.62,q,-1.5),.025,n=6,mat='metal_ferrugem')
    k.col((w,L,.3),(0,4-L/2,z-.15)); k.col((3.6,3.,.3),(-3.3,-L+5.6,z-.15))
    for x in(-1.72,1.72): # guarda invisível para ninguém cair
        k.col((.1,L-9 if x<0 else L-3,1.2),(x,(4-L/2+(3. if x<0 else -1.5)) if x<0 else 1-(L-3)/2,z+.6))
    k.col((w,.1,1.2),(0,4-L-.05,z+.6)); k.col((3.6,.1,1.2),(-3.3,-L+4.05,z+.6)); k.col((3.6,.1,1.2),(-3.3,-L+7.15,z+.6)); k.col((.1,3.2,1.2),(-5.05,-L+5.6,z+.6)); k.colf([(-1.6,6.5,1.35),(1.6,6.5,1.35),(1.6,3.9,z),(-1.6,3.9,z)],[[0,1,2,3]],True)
    k.salvar(ao=14)

@modelo
def poste_meio():
    """poste de passagem: só levanta o fio onde o morro sobe"""
    k=Peca('poste_meio',72); k.cil(.105,3.9,(0,0,-.5),.07,12,'madeira_mastro',ch=.02,torto=.012); k.torno([(.07,3.36),(.092,3.37),(.092,3.41),(.05,3.47),(1e-5,3.52)],12,mat='metal_ferrugem')
    for z in(.7,2.3): k.torno([(.098,z),(.112,z+.005),(.112,z+.05),(.098,z+.055)],12,mat='metal_ferrugem')
    for x in(-.16,.16): k.torno([(.02,0),(.032,.02),(.02,.04),(.032,.06),(.018,.085),(1e-5,.09)],10,(x,.0,3.24),'louca')
    k.caixa((.42,.05,.05),(0,0,3.21),mat='madeira_escura'); k.viga((.0,.62,-.25),(0,.03,1.55),.06,.06,mat='madeira_mastro')
    for i in range(6): a=k.g(0,360); s_=k.g(.1,.22); k.caixa((s_,s_*.8,s_*.7),(math.cos(rad(a))*.2,math.sin(rad(a))*.2,.02),(k.g(-20,20),k.g(-20,20),a),'pedra_fund',ch=.03,torto=.025)
    k.col((.2,.2,3.8),(0,0,1.7)); k.salvar(liso=40,centro_chuva=False)
@modelo
def poste():
    """mastro de navio reaproveitado, com luminária de prato esmaltado; o braço aponta para -Y"""
    k=Peca('poste',71); k.cil(.115,3.9,(0,0,-.5),.075,12,'madeira_mastro',ch=.02,torto=0); k.torno([(.075,3.36),(.1,3.37),(.1,3.41),(.05,3.47),(.055,3.52),(1e-5,3.56)],12,mat='metal_ferrugem')
    for z in(.55,1.55,2.55): k.torno([(.1,z),(.122-z*.008,z+.005),(.122-z*.008,z+.05),(.1,z+.055)],12,mat='metal_ferrugem') # cintas de ferro
    for j in range(5): k.torno([(.1,1.02+j*.026),(.128,1.033+j*.026),(.1,1.046+j*.026)],12,mat='corda')
    P=[(0,-.06,3.0),(0,-.16,3.1),(0,-.32,3.17),(0,-.5,3.15),(0,-.62,3.05),(0,-.66,2.93)]; k.tubo(P,.022,8,'metal_ferrugem'); k.tubo([(0,-.07,2.62),(0,-.2,2.72),(0,-.33,2.95),(0,-.34,3.15)],.012,6,'metal_ferrugem')
    q=k.base; k.base=q@M.Translation((0,-.66,2.9))@M.Rotation(rad(5),4,'Y')
    k.torno([(.03,.05),(.05,.03),(.06,-.03),(.11,-.05),(.21,-.1),(.235,-.13),(.23,-.135),(.2,-.108),(.1,-.065),(1e-5,-.06)],18,mat='esmalte_escuro') # prato
    k.torno([(.05,-.06),(.062,-.1),(.066,-.16),(.055,-.215),(.03,-.24),(1e-5,-.247)],14,mat='vidro_lampiao',tom=.5); k.torno([(1e-5,-.09),(.022,-.11),(.028,-.15),(.018,-.185),(1e-5,-.195)],8,mat='chama',tom=.5)
    for i in range(6): t=rad(60*i); k.tubo([(.075*math.cos(t),.075*math.sin(t),-.07),(.08*math.cos(t),.08*math.sin(t),-.16),(.055*math.cos(t),.055*math.sin(t),-.235),(0,0,-.268)],.0045,5,'metal_escuro')
    k.tubo([(.082*math.cos(rad(i*30)),.082*math.sin(rad(i*30)),-.15) for i in range(13)],.0045,5,'metal_escuro'); k.base=q
    k.caixa((.12,.09,.18),(0,.12,1.5),mat='metal_escuro',ch=.012); k.tubo([(0,.13,1.6),(.03,.1,2.3),(0,.09,3.05),(0,-.05,3.06)],.009,6,'metal_escuro'); k.tubo([(0,.13,1.42),(.02,.13,.7),(0,.12,-.1)],.012,6,'metal_escuro')
    for x in(-.16,.16): k.torno([(.02,0),(.032,.02),(.02,.04),(.032,.06),(.018,.085),(1e-5,.09)],10,(x,.0,3.24),'louca')
    k.caixa((.42,.05,.05),(0,0,3.21),mat='madeira_escura')
    for i in range(6): a=k.g(0,360); s_=k.g(.1,.22); k.caixa((s_,s_*.8,s_*.7),(math.cos(rad(a))*.2,math.sin(rad(a))*.2,.02),(k.g(-20,20),k.g(-20,20),a),'pedra_fund',ch=.03,torto=.025)
    k.col((.2,.2,3.2),(0,0,1.6)); k.salvar(centro_chuva=False)

@modelo
def antena():
    """torre treliçada caída: base de concreto rachada, dois trechos no chão, cabos cortados"""
    k=Peca('antena',81); k.caixa((1.7,1.7,.7),(0,0,.1),(1,-2,0),'concreto',ch=.05,torto=.03,col=True); k.caixa((.8,.5,.5),(1.15,.7,.05),(18,-25,20),'concreto',ch=.03,torto=.06)
    lados=[(math.cos(rad(a))*.42,math.sin(rad(a))*.42) for a in(90,210,330)]
    for i in range(7): a=k.g(0,360); r_=.62+k.g(0,.25); x,y=r_*math.cos(rad(a)),r_*math.sin(rad(a)); k.tubo([(x,y,.35),(x*1.08,y*1.08,.6),(x*(1.2+k.g(0,.2)),y*1.25,.72+k.g(0,.2))],.011,6,'metal_ferrugem')
    def trecho(T,n,passo=.8,torce=0,amassa=0):
        q=k.base; k.base=q@T; F=lambda i,j: V((lados[j][0]+amassa*math.sin(i*.9+j)*.12,lados[j][1]+amassa*math.cos(i*1.3)*.1,i*passo))
        for i in range(n):
            for j in range(3):
                k.entre(F(i,j),F(i+1,j),.032,n=7,mat='metal_antena'); 
                if k.r.random()>.06: k.entre(F(i,j),F(i,(j+1)%3),.015,n=5,mat='metal_antena')
                if k.r.random()>.1: k.entre(F(i,j) if i%2 else F(i+1,j),F(i+1,(j+1)%3) if i%2 else F(i,(j+1)%3),.014,n=5,mat='metal_antena')
        for j in range(3): k.entre(F(n,j),F(n,(j+1)%3),.015,n=5,mat='metal_antena')
        k.col((.95,.9,n*passo),(0,0,n*passo/2)); k.base=q
    trecho(M.Translation((0,0,.4)),1,amassa=.6); trecho(M.Translation((.75,0,1.05))@M.Rotation(rad(96.5),4,'Y'),9,amassa=.8); trecho(M.Translation((8.6,-.5,.4))@rot2(-17)@M.Rotation(rad(90.5),4,'Y'),8,amassa=.4)
    # bandeja do topo e dipolo quebrado
    k.entre((14.5,-2.3,.4),(17.2,-3.3,.35),.03,n=8,mat='metal_antena')
    for i in range(4): k.entre((15.2+i*.5,-2.6-i*.19-.6,.20),(15.2+i*.5,-2.6-i*.19+.7,.56),.012,n=5,mat='metal_antena')
    k.torno([(1e-5,0),(.08,0),(.08,.14),(.05,.18),(1e-5,.19)],12,(14.6,-2.337,.425),'vidro_emergencia_off')
    for A,B in(((0,.10,.41),(-6,5,.05)),((.4,-.2,.8),(4,-6,.05)),((-.3,-.3,.8),(-5,-5,.05)),((6,-.35,.42),(7.5,4.5,.05))):
        A=V(A); B=V(B); k.tubo([A.lerp(B,t/10)+V((.35*math.sin(t*1.1+A.x),.35*math.cos(t*.9),0))+V((0,0,.03-.8*(t/10)*(1-t/10) if t<4 else 0)) if t<3 else V((A.lerp(B,t/10).x+.35*math.sin(t*1.1),A.lerp(B,t/10).y+.35*math.cos(t*.9),.04)) for t in range(11)],.012,6,'metal_escuro')
    k.salvar(ao=12,centro_chuva=False)

if __name__=='__main__':
    pedidos=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(MODELOS)
    for n in pedidos: MODELOS[n]()
