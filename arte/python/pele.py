"""Pele de gente, pele do bicho e fio de cabelo. Uso: python3 arte/python/pele.py"""
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
AQ=os.path.dirname(os.path.abspath(__file__)); s=open(AQ+'/texturas.py').read(); g={'__file__':AQ+'/texturas.py'}; exec(compile(s[:s.index("for f in (madeira")],'t','exec'),g); ruido,warp,ss,cor,salvar,worley=(g[k] for k in('ruido','warp','ss','cor','salvar','worley')); xx,yy=g['xx'],g['yy']; N=1024
def pele(): # poros, riscos finos e sangue por baixo, em manchas
    f1,f2,_=worley(201,70); poro=np.clip((f2-f1)*2.2,0,1); b=ruido(202,1.7); c=ruido(203,2.1); f=ruido(204,.7); r=1-np.abs(2*warp(ruido(205,1.2),(b-.5)*40,(c-.5)*40)-1)
    h=.35*poro+.35*b+.25*r**3+.10*f; t=np.clip(.52+.26*(b-.5)+.22*(c-.5)+.10*(f-.5)+.08*(poro-.5),0,1); q=cor(t,(0,(178,120,104)),(.4,(214,176,158)),(.7,(232,204,188)),(1,(246,228,214))); q*=1-.10*(ruido(206,2.)[...,None]>.72)*np.array([0,1.,.8]); salvar('pele',q,h,.50+.16*f-.12*poro+.10*(b-.5),4)
def bicho(): # pele que nunca viu o sol: veias, manchas roxas e muco
    b=ruido(211,1.9); c=ruido(212,2.2); d=ruido(213,1.2); v=np.zeros((N,N)); dx=(ruido(218,2.2)-.5)*70; dy=(ruido(219,2.2)-.5)*70
    for i,l in enumerate((.020,.013)): w=warp(ruido(214+i,2.3),dx,dy); v=np.maximum(v,np.exp(-((w-.5)/l)**2)*(1-.35*i)) # poucas veias, finas
    v*=ss(.42,.75,ruido(220,2.)); f1,f2,idd=worley(221,60); poro=np.clip((f2-f1)*2.4,0,1); man=ss(.45,.95,.65*ruido(222,2.1)+.35*ruido(224,1.5)); pinta=ss(.84,.93,ruido(223,1.0))*ss(.5,.65,b)
    t=np.clip(.60+.16*(b-.5)+.09*(d-.5),0,1); q=cor(t,(0,(150,148,150)),(.5,(192,194,188)),(1,(222,220,208))); q=q*(1-.34*man[...,None])+np.array([92.,84.,104.])*.34*man[...,None]; q=q*(1-.30*v[...,None])+np.array([86.,60.,88.])*.30*v[...,None]; q*=1-.22*pinta[...,None]
    salvar('bicho',q,.42*b+.14*v+.20*poro*ss(.3,.8,c)+.16*d,np.clip(.22+.18*d+.12*(1-poro),0,1),5)
def fio(): # fios ao longo de V, em mechas, com um ou outro mais claro
    a=ruido(231,.55,1,26); b=ruido(232,1.3,1,14); c=ruido(233,1.9,1,5); a2=ruido(234,.3,1,40); h=.45*a+.35*b+.25*a2; t=np.clip(.45+.34*(a-.5)+.36*(b-.5)+.24*(c-.5)+.22*(a2-.5),0,1); salvar('fio',cor(t,(0,(58,54,52)),(.5,(150,146,142)),(1,(248,242,232))),h,.52+.22*(1-a),9)
def desenhos():
    import artes as T
    from PIL import Image
    from artes import folha,Giz,arco,vinco
    VM,AZ,AM,PR,VD,RS,MR,CZ=(158,44,36),(44,78,128),(214,168,44),(44,42,48),(62,104,62),(206,140,112),(104,66,40),(96,100,108)
    def pes(g,x,y,e,roupa,cab,gorro=None): # gente de palito com roupa
        g.passa([arco(x,y,27*e,29*e)],PR,8,.85); g.risca(arco(x,y,23*e,25*e),RS,40,9,9,.45); g.risca([(x-13*e,y+30*e),(x+13*e,y+30*e),(x+40*e,y+118*e),(x-40*e,y+118*e)],roupa,75,10,12,.72); g.passa([[(x-13*e,y+30*e),(x-40*e,y+118*e),(x+40*e,y+118*e),(x+13*e,y+30*e)]],PR,7,.8); g.passa([[(x-9*e,y-3*e),(x-8*e,y)],[(x+9*e,y-3*e),(x+10*e,y)]],PR,8,.95); g.passa([arco(x,y+5*e,11*e,9*e,20,160,8)],PR,6,.9)
        if gorro: g.risca([(x-29*e,y-8*e),(x-22*e,y-34*e),(x+22*e,y-34*e),(x+29*e,y-8*e)],gorro,10,8,11,.75)
        if cab: g.passa([[(x-26*e,y-18*e),(x-34*e,y+24*e)],[(x+26*e,y-18*e),(x+34*e,y+24*e)],arco(x,y-6*e,28*e,27*e,190,350,12)],cab,14,.85)
    def fim(a,g,n): vinco(a,[.5],[.34,.67]); a=np.clip(a,0,255).astype(np.uint8); Image.fromarray(a).resize((450,630),Image.LANCZOS).save(os.path.join(AQ,'..','..','interface',f'desenho_{n}.png'))
    estrela=lambda g,L:[g.passa([[(x-11,y),(x+11,y)],[(x,y-11),(x,y+11)]],AM,8,.75) for x,y in L]
    # 1: o farol aceso, muito forte, e a menina de amarelo dando tchau
    a=folha(900,1260,(206,198,174),.12); g=Giz(a); [g.passa([[(300+190*np.cos(t)*.6,330+190*np.sin(t)*.6),(300+820*np.cos(t),330+820*np.sin(t))]],AM,20,.62) for t in np.linspace(-2.9,.95,17)]
    for i,y in enumerate(range(420,930,85)): P=[(248-i*5,y),(352+i*5,y),(357+i*5,y+85),(243-i*5,y+85)]; (g.risca(P,VM,70+i*8,11,12,.66) if i%2==0 else None); g.passa([P+[P[0]]],PR,8,.75)
    g.risca([(256,320),(344,320),(344,418),(256,418)],AM,60,8,13,.85); g.passa([[(246,420),(246,318),(300,250),(354,318),(354,420),(246,420)]],PR,9,.8); g.risca([(10,945),(890,925),(890,1240),(10,1240)],VD,12,15,15,.55); pes(g,640,830,1.25,AM,MR); g.passa([[(675,880),(742,800),(752,770)],[(605,880),(560,940)]],PR,10,.85); fim(a,g,1)
    # 2: o barco com os dois e a luzinha lá embaixo
    a=folha(900,1260,(206,198,174),.12); g=Giz(a); g.risca([(10,20),(890,20),(890,560),(10,575)],(46,54,88),8,17,15,.5); estrela(g,((90,90),(240,190),(420,80),(600,170),(790,110),(700,330),(150,340))); pes(g,390,440,1.15,(38,46,66),None,(60,66,82)); pes(g,520,500,.82,AM,MR); g.passa([[(430,500),(485,545)]],PR,10,.85)
    g.risca([(200,600),(710,590),(620,700),(290,705)],MR,8,13,14,.72); g.passa([[(190,598),(715,588),(622,706),(288,710),(190,598)]],PR,10,.85); g.risca([(10,690),(890,680),(890,1240),(10,1240)],AZ,4,16,16,.62); [g.passa([[(x,y+(9 if i%2 else -9)) for i,x in enumerate(range(20,890,36))]],(24,46,88),9,.7) for y in(730,820,920,1030,1150)]; g.risca(arco(455,1080,26,28),AM,30,7,11,.9); [g.passa([[(455+44*np.cos(t),1080+44*np.sin(t)),(455+74*np.cos(t),1080+74*np.sin(t))]],AM,8,.8) for t in np.linspace(0,6.28,10)[:-1]]; fim(a,g,2)
    # 3: dois sentados nas pedras: um enorme e torto, o outro de gorro
    a=folha(900,1260,(206,198,174),.12); g=Giz(a); g.risca([(10,20),(890,20),(890,640),(10,650)],(46,54,88),8,17,15,.45); estrela(g,((110,120),(330,70),(560,140),(800,90))); g.risca([(720,300),(760,300),(775,640),(705,640)],CZ,80,10,11,.6); g.passa([[(720,300),(705,640)],[(760,300),(775,640)],[(712,300),(712,262),(768,262),(768,300)]],PR,8,.8)
    g.risca([(60,1240),(120,960),(330,880),(640,900),(850,1010),(890,1240)],CZ,20,14,16,.62); g.passa([[(60,1240),(120,960),(330,880),(640,900),(850,1010),(890,1240)]],PR,9,.8); C=(150,160,158); g.risca([(250,900),(215,690),(270,560),(360,540),(410,640),(400,905)],C,75,11,14,.7); g.passa([[(250,900),(212,690),(270,556),(362,536),(414,640),(402,905)],[(232,720),(150,860),(170,985)],[(404,690),(486,800),(520,850)]],PR,10,.85); g.risca(arco(330,480,78,66),C,30,10,12,.7); g.passa([arco(330,480,80,68),[(272,502),(300,520),(335,512),(365,522),(392,500)]],PR,9,.85); g.passa([arco(302,466,9,10),arco(360,464,9,10)],PR,9,.9); g.passa([[(330,412),(350,345),(400,330)]],PR,9,.85); g.risca(arco(408,342,17,18),AM,30,6,10,.95)
    pes(g,560,740,1.25,(38,46,66),None,(60,66,82)); g.risca([(10,1150),(890,1140),(890,1245),(10,1245)],AZ,4,15,15,.6); fim(a,g,3)
if __name__=='__main__':
    sys.path.insert(0,AQ)
    with ProcessPoolExecutor(4) as e: [x.result() for x in [e.submit(f) for f in(pele,bicho,fio,desenhos) if len(sys.argv)<2 or f.__name__ in sys.argv]]
