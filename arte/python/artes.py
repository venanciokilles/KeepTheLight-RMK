"""Pinta o que é papel no jogo: o desenho da June, o jornal, o cartão-postal e as folhas escritas. Uso: python3 arte/python/artes.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','texturas'); LS='/usr/share/fonts/liberation/LiberationSerif-%s.ttf'
rn=random.Random(7); nr=np.random.default_rng(7)
def ruido(w,h,r,rep=1):
    a=np.asarray(Image.fromarray((nr.random((max(2,int(h/r)),max(2,int(w/r))))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255; return a
def folha(w,h,cor,mancha=.16):
    g=ruido(w,h,1.6)*.5+ruido(w,h,5)*.5; n=ruido(w,h,190)*.6+ruido(w,h,60)*.4; y,x=np.mgrid[0:h,0:w]; b=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))/w; borda=np.exp(-b*22)
    v=1-.10*(g-.5)-mancha*np.clip((n-.45)*2,0,1)-.30*borda*(.5+n); a=np.array(cor,float)[None,None]*v[...,None]; a[...,1]*=1-.10*borda; a[...,2]*=1-.26*borda-.10*np.clip(n-.4,0,1); return a # amarela para o marrom, não para o verde
def vinco(a,xs,ys):
    h,w=a.shape[:2]
    for x in xs: q=np.exp(-((np.arange(w)-x*w)/2.2)**2); s=np.exp(-((np.arange(w)-x*w-5)/7)**2); a*= (1-.20*s+.10*q)[None,:,None]
    for y in ys: q=np.exp(-((np.arange(h)-y*h)/2.2)**2); s=np.exp(-((np.arange(h)-y*h-5)/7)**2); a*= (1-.20*s+.10*q)[:,None,None]
def salvar(a,n,rug=235): a=np.clip(a,0,255).astype(np.uint8); Image.fromarray(np.dstack([a,np.full(a.shape[:2],rug,np.uint8)]),'RGBA').save(f'{R}/{n}.png')

# ---------------------------------------------------------------- giz de cera
class Giz:
    def __init__(s,a): s.a=a; s.h,s.w=a.shape[:2]; s.grao=ruido(s.w,s.h,2.1)*.55+ruido(s.w,s.h,4.5)*.45; s.grao=(s.grao-s.grao.min())/(s.grao.max()-s.grao.min())
    def passa(s,linhas,cor,larg=11,forca=.62):
        m=Image.new('L',(s.w,s.h)); d=ImageDraw.Draw(m)
        for P in linhas:
            Q=[]
            for (x0,y0),(x1,y1) in zip(P,P[1:]):
                n=max(1,int(math.hypot(x1-x0,y1-y0)/5)); Q+=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n)]
            Q.append(P[-1]); jx=jy=0; L=larg*rn.uniform(.85,1.15); f=rn.uniform(.8,1)
            for x,y in Q: jx=jx*.92+rn.gauss(0,.45); jy=jy*.92+rn.gauss(0,.45); q=L/2*rn.uniform(.85,1.1); d.ellipse((x+jx-q,y+jy-q,x+jx+q,y+jy+q),fill=int(255*f))
        m=np.asarray(m.filter(ImageFilter.GaussianBlur(1.1)),float)/255; al=np.clip((s.grao-(1-forca*m*1.25))*6+.5,0,1)*(m>.05); al=np.clip(al*.9+m*.16,0,1)[...,None]; s.a[:]=s.a*(1-al)+np.array(cor,float)*al*(.55+.45*s.a/235)
    def risca(s,poli,cor,ang=60,passo=13,larg=12,forca=.55,folga=8):
        """pinta por dentro como criança: vai e volta, escapa da borda"""
        c,q=math.cos(math.radians(ang)),math.sin(math.radians(ang)); U=[(x*c+y*q,-x*q+y*c) for x,y in poli]; v=min(p[1] for p in U)+passo*.4; fim=max(p[1] for p in U); P=[]; lado=0; L=[]
        while v<fim:
            xs=sorted(a[0]+(v-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a,b in zip(U,U[1:]+U[:1]) if (a[1]<=v)!=(b[1]<=v))
            if len(xs)>=2:
                e=[xs[0]-rn.uniform(-folga*.4,folga),xs[-1]+rn.uniform(-folga*.4,folga)]; e=e[::-1] if lado else e; lado^=1; P+=[(e[0]*c-v*q,e[0]*q+v*c),(e[1]*c-v*q,e[1]*q+v*c)]
            if len(P)>rn.randint(8,16): L.append(P); P=P[-1:]
            v+=passo*rn.uniform(.75,1.25)
        L.append(P); s.passa([l for l in L if len(l)>1],cor,larg,forca)
def arco(cx,cy,rx,ry,a0=0,a1=360,n=26): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def desenho():
    w,h=900,1260; a=folha(w,h,(206,198,174),.12); g=Giz(a); VM,AZ,AM,PR,VD,RS,MR=(158,44,36),(44,78,128),(214,168,44),(44,42,48),(62,104,62),(206,140,112),(104,66,40)
    g.risca([(20,30),(880,30),(880,235),(20,250)],(52,60,92),8,17,14,.44); [g.passa([[(x-13,y),(x+13,y)],[(x,y-13),(x,y+13)],[(x-9,y-9),(x+9,y+9)]],AM,8,.7) for x,y in((90,110),(215,205),(690,92),(812,190),(775,300))]
    g.risca(arco(120,250,44,44),AM,40,11,11,.6); # lua
    # os fachos: a luz que ela conta da janela
    g.risca([(480,300),(880,205),(880,420)],AM,-6,17,15,.55,2); g.risca([(395,300),(20,330),(20,520)],AM,9,17,15,.55,2)
    # mar em ondas
    g.risca([(10,1015),(890,1000),(890,1235),(10,1235)],AZ,3,18,15,.5); [g.passa([[(x,y+(9 if (i%2) else -9)) for i,x in enumerate(range(20,890,34))]],(28,52,98),9,.7) for y in(1008,1075,1140,1200)]
    g.risca([(230,1010),(300,935),(600,930),(690,1010)],MR,20,13,12,.6) # a pedra
    # o Senhor Farol, alto, listrado, sorrindo
    T=lambda y: 58+(y-395)*.075 # meia largura
    for i,(y0,y1) in enumerate(zip(range(395,935,90),range(485,1025,90))):
        P=[(437-T(y0),y0),(437+T(y0),y0),(437+T(y1),y1),(437-T(y1),y1)]
        if i%2==0: g.risca(P,VM,70+i*9,11,12,.66)
        g.passa([[P[3],P[2]]],PR,7,.7)
    g.passa([[(437-T(395),395),(437-T(935),935)],[(437+T(395),395),(437+T(935),935)],[(350,395),(524,395)],[(350,395),(350,372),(524,372),(524,395)]],PR,9,.75)
    g.passa([[(390,372),(390,290),(484,290),(484,372)],[(372,290),(437,222),(502,290),(372,290)]],PR,9,.75); g.risca([(378,288),(437,228),(496,288)],VM,20,10,11,.7); g.risca([(394,294),(480,294),(480,368),(394,368)],AM,80,9,12,.75)
    g.passa([arco(408,530,17,21),arco(468,528,17,21)],PR,8,.85); g.passa([arco(410,534,5,6),arco(466,532,5,6)],PR,10,.95); g.passa([arco(438,556,48,44,18,162)],PR,10,.85); g.risca(arco(384,586,16,13),RS,30,8,9,.6); g.risca(arco(494,584,16,13),RS,30,8,9,.6)
    g.passa([[(505,640),(560,700),(600,775)],[(368,650),(318,690),(292,640)]],PR,10,.8) # braços: um dá a mão, o outro acena
    [g.passa([[(292,640),(292+dx,640-dy)]],PR,8,.8) for dx,dy in((-16,20),(0,26),(15,20))]
    # June, a pequena
    g.passa([arco(650,760,30,32)],PR,8,.8); g.risca(arco(650,760,27,29),(222,176,140),40,9,10,.5); g.passa([[(622,745),(616,800),(624,822)],[(678,745),(686,800),(676,824)],[(624,742),(640,726),(662,726),(677,742)]],MR,13,.8); g.passa([[(668,730),(684,738)]],VM,12,.95)
    g.passa([[(640,757),(641,759)],[(661,757),(662,759)]],PR,8,.95); g.passa([arco(651,766,12,10,20,160,8)],PR,6,.85); g.risca([(636,794),(666,794),(698,888),(606,888)],(128,60,110),75,10,12,.68); g.passa([[(636,794),(606,888),(698,888),(666,794)],[(634,808),(600,775)],[(668,808),(712,835)],[(636,888),(634,930)],[(668,888),(670,930)]],PR,8,.8)
    # o pai, no barco, longe
    g.risca([(742,1012),(872,1008),(850,1052),(766,1054)],VM,10,10,11,.66); g.passa([[(740,1012),(874,1008),(850,1054),(766,1056),(740,1012)],[(805,1010),(805,962)],[(805,975),(838,960)],[(805,975),(782,992)],[(838,960),(884,900)],arco(805,946,13,14)],PR,7,.8); g.passa([[(884,900),(887,1060)]],PR,4,.7)
    # a janela dela
    g.passa([[(60,700),(60,860),(200,860),(200,700),(130,620),(60,700)],[(100,735),(165,735),(165,800),(100,800),(100,735)],[(132,735),(132,800)],[(100,767),(165,767)]],PR,8,.75); g.risca([(103,738),(162,738),(162,797),(103,797)],AM,50,10,10,.7); g.risca([(64,698),(130,624),(196,698)],VD,30,11,11,.6)
    g.risca([(10,862),(250,862),(235,1000),(10,1008)],VD,80,14,13,.5)
    vinco(a,[.5],[.34,.67]); salvar(a,'arte_desenho')

# ---------------------------------------------------------------- impressos
def tinta(a,m,cor,f=1.): # tinta que o papel bebeu
    h,w=m.shape; al=(m*f*(1-.45*np.clip((ruido(w,h,2)*.6+ruido(w,h,30)*.4-.42)*2,0,1)))[...,None]; a[:]=a*(1-al)+np.array(cor,float)*al
def camada(w,h): m=Image.new('L',(w,h)); return m,ImageDraw.Draw(m)
def arr(m,b=.5): return np.asarray(m.filter(ImageFilter.GaussianBlur(b)),float)/255
def rabisco(d,x,y,larg,alt,esp=2): # letra corrida que não se lê de longe: laços, hastes e pontos, inclinada para a direita
    fx=x; h=alt*.42
    while fx<x+larg:
        P=[]; by=y+rn.uniform(-2,2)
        for _ in range(rn.randint(2,8)):
            t=rn.choice('ooeennmiill,gt'); W=h*dict(m=1.5,n=1.05,i=.55,l=.6,t=.6).get(t,.85); H=h*(2.2 if t in 'lt' else 1.); D=h*1.1 if t=='g' else 0
            if t in 'oeg': P+=[(fx+W*(.5+.42*math.cos(a)),by-h*(.5+.5*math.sin(a))) for a in [math.pi*1.9-q*math.pi/5 for q in range(11)]]; P+=[(fx+W*.95,by+D),(fx+W*.45,by+D*.85),(fx+W,by-h*.1)] if D else [(fx+W,by-h*.12)]
            else:
                for b in range(2 if t=='m' else 1): u=fx+W*b*.5; w=W*(.5 if t=='m' else 1); P+=[(u+w*(.08+.55*q),by-H*math.sin(math.pi*(.06+.94*q))**.7) for q in [k/7 for k in range(8)]]; P.append((u+w,by-h*.12))
                if t=='i': d.ellipse((fx+W*.6,by-h*1.6,fx+W*.6+esp,by-h*1.6+esp),fill=235)
                if t=='t': d.line((fx,by-h*1.35,fx+W*1.1,by-h*1.45),fill=235,width=esp)
            fx+=W
        d.line([(a+(y-b)*.28,b) for a,b in P],fill=235,width=esp,joint='curve'); fx+=h*rn.uniform(.8,1.2)
def jornal():
    w,h=1056,1408; a=folha(w,h,(186,174,142),.22); m,d=camada(w,h); f=lambda t,n: ImageFont.truetype(LS%n,t)
    d.text((w/2,58),'O Correio do Litoral',font=f(74,'BoldItalic'),fill=255,anchor='mm'); d.line((50,104,w-50,104),fill=255,width=4); d.text((56,121),'21 de outubro de 1985',font=f(22,'Regular'),fill=255,anchor='lm'); d.text((w-56,121),'Ano LXII',font=f(22,'Regular'),fill=255,anchor='rm'); d.line((50,138,w-50,138),fill=255,width=2)
    d.text((w/2,196),'BARCO DE PESCA AFUNDA',font=f(75,'Bold'),fill=255,anchor='mm'); d.text((w/2,272),'PERTO DE CARROW ROCK',font=f(75,'Bold'),fill=255,anchor='mm'); d.text((w/2,330),'Menina de oito anos continua desaparecida',font=f(36,'Italic'),fill=255,anchor='mm'); d.line((50,362,w-50,362),fill=255,width=2)
    T=('Um pescador foi resgatado na noite de sábado por um cargueiro. A filha dele, de oito anos, continua desaparecida. "A gente só viu por causa da lanterna", contou um marinheiro. "Ele não largava. Já no convés, tivemos que abrir os dedos dele." As buscas seguiram até o amanhecer, com mar grosso e vento norte. A guarda costeira não encontrou destroços. O faroleiro de Carrow Rock informou que a luz esteve acesa durante toda a noite. ').split()
    C=[(56,820),(382,820),(708,382)]; F=f(21,'Regular'); i=0
    for cx,y in C:
        while y<(h-70 if cx<700 else h-245):
            l=''
            while d.textlength(l+T[i%len(T)],font=F)<290: l+=T[i%len(T)]+' '; i+=1
            p=l.split(); s=(292-sum(d.textlength(q,font=F) for q in p))/max(1,len(p)-1); x=cx
            for q in p: d.text((x,y),q,font=F,fill=235); x+=d.textlength(q,font=F)+s
            y+=25
        if cx<700: d.line((cx+309,820,cx+309,h-70),fill=150,width=1)
    # a foto: o farol, de longe, em retícula
    W,H=618,410; y,x=np.mgrid[0:H,0:W]; n=ruido(W,H,60)*.6+ruido(W,H,18)*.4; ph=.55+.25*(n-.5)+.18*np.exp(-((x-400)**2+(y-128)**2)/9000); mar=y>285; ph=np.where(mar,.34+.30*(ruido(W,H,9)*(.5+.5*ruido(W,H,26))),ph); ped=y>300-70*np.exp(-((x-400)/130)**2)-14*ruido(W,H,14); ph=np.where(ped&(np.abs(x-400)<240),.12+.12*n,ph); tor=(np.abs(x-400)<13+(y-130)*.055)&(y>135)&(y<262); ph=np.where(tor,.72-.35*(x>402),ph); cab=(np.abs(x-400)<15)&(y>112)&(y<=135); ph=np.where(cab,.97,ph); ph=np.where((np.abs(x-400)<17-(112-y)*.9)&(y>94)&(y<=112),.08,ph)
    c=5.; u,v=(x+y)/c*math.pi,(x-y)/c*math.pi; ret=(np.cos(u)*np.cos(v)*.5+.5); M=arr(m,.6); M[388:388+H,56:56+W]=np.clip((ret-ph)*5+.5,0,1)*.92; m2,d2=camada(w,h); d2.text((58,803),'Carrow Rock, vista do continente.',font=f(17,'Italic'),fill=230); M=np.maximum(M,arr(m2,.5)); tinta(a,M,(34,31,28),.92)
    m,d=camada(w,h); rabisco(d,0,-50,10,10); q=Image.new('L',(420,120)); dq=ImageDraw.Draw(q); dq.text((8,8),'oito anos.',font=f(50,'Italic'),fill=230); dq.text((36,58),'oito anos.',font=f(50,'Italic'),fill=255); q=q.rotate(7,expand=True,resample=Image.BICUBIC); m.paste(q,(655,h-228)); g=ruido(w,h,2.); tinta(a,arr(m,.9)*np.clip(g*1.7,0,1),(48,48,54),.95); vinco(a,[.5],[.5]); salvar(a,'arte_jornal')
def postal():
    w,h=960,640; a=folha(w,h,(214,206,184),.10); y,x=np.mgrid[0:h,0:w]; hz=250+10*np.sin(x/150)+6*np.sin(x/47); t=np.clip(y/250,0,1)[...,None]; ceu=np.array((112,146,160))*(1-t)+np.array((222,206,164))*t; nv=np.clip((ruido(w,h,120)*.6+ruido(w,h,36)*.4-.5)*3.4,0,1)[...,None]; ceu=ceu*(1-nv*.6)+np.array((236,226,204))*nv*.6; p=ceu
    morro=(y>hz-26-16*np.sin(x/190+1))[...,None]; p=np.where(morro,np.array((116,124,104)),p); p=np.where((y>hz)[...,None],np.array((176,134,58))*(.8+.35*ruido(w,h,26)[...,None]),p); im=Image.fromarray(p.astype(np.uint8)); d=ImageDraw.Draw(im)
    for px in(706,730,762): d.ellipse((px-17,196,px+17,246),fill=(70,84,62)); d.rectangle((px-2,236,px+2,254),fill=(56,48,38))
    d.polygon([(812,250),(812,226),(836,210),(860,226),(860,250)],fill=(120,64,50)); d.polygon([(806,228),(836,205),(866,228)],fill=(74,60,56))
    for i in range(15000):
        yy=262+(1-(rn.random())**.6)*395; f=(yy-250)/390; xx=rn.uniform(0,w); L=6+58*f; ld=L*(.22+.10*math.sin(xx/90+yy/70)); cl=rn.uniform(.62,1.16)*(.72+.34*math.sin(xx/120+yy/46)**2); c=tuple(int(min(255,q*cl)) for q in(218,170,78)); d.line((xx,yy,xx+ld,yy-L),fill=c,width=max(1,int(2.4*f)))
        if f>.12: ex,ey=xx+ld,yy-L; d.line((ex,ey,ex+ld*.35,ey-L*.24),fill=tuple(min(255,int(q*1.12)) for q in c),width=max(2,int(6*f)))
    p=np.asarray(im.filter(ImageFilter.GaussianBlur(.7)),float); g=p.mean(2,keepdims=True); p=(p*.72+g*.28)*np.array((1.02,.98,.88)); p=p*(.94+.12*ruido(w,h,1.7)[...,None]); b=34; a[b:h-b,b:w-b]=p[b:h-b,b:w-b]*.93+12; vinco(a,[.93],[.08]); n=ruido(w,h,70); a*=(1-.12*np.clip(n-.5,0,1)*2)[...,None]; salvar(a,'arte_postal',200)
def escrito():
    w,h=720,1008; a=folha(w,h,(204,194,164),.20); m,d=camada(w,h); y=110
    for i in range(9):
        L=rn.uniform(.45,.92)*(w-150); rabisco(d,72,y,L,40,3); y+=62
    tinta(a,arr(m,.8),(40,44,62),.9); m,d=camada(w,h); rabisco(d,150,h-150,w-330,44,3); rabisco(d,190,h-88,w-420,44,3); tinta(a,arr(m,1.)*np.clip(ruido(w,h,2)*1.6,0,1),(62,58,58),.9); vinco(a,[],[.36,.68]); salvar(a,'arte_papel')
def grao(): # relevo de papel
    g=np.asarray(Image.fromarray((nr.random((512,512))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4)),float)/255; dx=(np.roll(g,-1,1)-np.roll(g,1,1))*2.2; dy=(np.roll(g,-1,0)-np.roll(g,1,0))*2.2; n=np.dstack([-dx,dy,np.ones_like(g)]); n/=np.linalg.norm(n,axis=2,keepdims=True); Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(R+'/arte_normal.png')
if __name__=='__main__':
    for f in(desenho,jornal,postal,escrito,grao): f()
    print('ok')
