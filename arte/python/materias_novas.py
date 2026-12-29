"""Neve e couro (ambientCG, CC0) e náilon ripstop feito à mão. Uso: python3 arte/python/materias_novas.py <zip da neve> <zip do couro>"""
import sys,zipfile,io,os,numpy as np
from PIL import Image
AQ=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(AQ,'..','..','texturas'); N=1024
s=open(AQ+'/texturas.py').read(); g={'__file__':AQ+'/texturas.py'}; exec(compile(s[:s.index("for f in (madeira")],'t','exec'),g); ruido,warp,ss,cor,salvar=(g[k] for k in('ruido','warp','ss','cor','salvar')); xx,yy=g['xx'],g['yy']
def le(z,fim): z=zipfile.ZipFile(z); n=[x for x in z.namelist() if x.endswith(fim)][0]; return Image.open(io.BytesIO(z.read(n))).convert('RGB').resize((N,N),Image.LANCZOS)
# neve: xy do relevo + claridade num canal só, usada por todos os shaders
n=np.asarray(le(sys.argv[1],'NormalGL.jpg'),np.float32); c=np.asarray(le(sys.argv[1],'Color.jpg'),np.float32).mean(-1); a=np.asarray(le(sys.argv[1],'Displacement.jpg'),np.float32).mean(-1); c=(c-c.mean())/c.std(); a=(a-a.mean())/a.std()
Image.fromarray(np.dstack([n[...,0],n[...,1],np.clip(128+26*c+24*a,0,255)]).astype(np.uint8)).save(R+'/neve.png')
l=np.asarray(le(sys.argv[2],'Color.jpg'),np.float32).mean(-1); l=np.clip(150+(l-l.mean())/l.std()*26,40,250); r=np.asarray(le(sys.argv[2],'Roughness.jpg'),np.float32).mean(-1)
Image.fromarray(np.dstack([l,l*.99,l*.97,r]).astype(np.uint8),'RGBA').save(R+'/borracha_cor.png'); le(sys.argv[2],'NormalGL.jpg').save(R+'/borracha_normal.png')
# náilon: fio fino, quadriculado ripstop de 7 mm e tecido amassado
q=14; u=xx/N*q; v=yy/N*q; fio=.5+.25*np.sin(2*np.pi*xx/N*112)+.25*np.sin(2*np.pi*yy/N*112); d=np.minimum(np.abs((u%1)-.5),np.abs((v%1)-.5)); rip=np.exp(-(d/.055)**2)
w1=ruido(101,1.5); am=1-np.abs(2*warp(ruido(102,1.45),(w1-.5)*90,(ruido(103,1.5)-.5)*90)-1); am2=1-np.abs(2*ruido(104,1.3)-1); f=ruido(105,.6)
h=.55*am**2.2+.28*am2**2+.09*rip+.04*fio; t=np.clip(.44+.20*(am-.5)+.15*(w1-.5)+.12*rip+.09*(fio-.5)+.12*(f-.5),0,1); salvar('nailon',cor(t,(0,(70,72,76)),(.5,(152,153,154)),(1,(232,230,226))),h,.72+.18*f-.10*rip,8)
# lã batida de caban: sarja na diagonal, fio irregular e bolinhas de uso
k1=ruido(201,1.1); k2=ruido(202,.45); k3=ruido(203,1.7); dg=(xx+yy)/N*64+(k1-.5)*1.1; sj=.5+.5*np.sin(2*np.pi*dg); fio2=.5+.5*np.sin(2*np.pi*((xx-yy)/N*96+(k1-.5)*1.4)); bol=np.clip((k2-.62)*5,0,1)*np.clip((k1-.5)*4,0,1)
h=.40*sj*(.6+.4*fio2)+.30*k2+.45*bol+.20*(1-np.abs(2*k3-1)); t=np.clip(.30+.26*sj*(.55+.45*fio2)+.30*(k3-.5)+.32*(k2-.5)+.22*bol,0,1); salvar('la',cor(t,(0,(44,46,50)),(.45,(128,128,128)),(1,(226,222,214))),h,.93+.05*k2,9)
