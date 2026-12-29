"""O desenho do facho da lanterna velha: refletor amassado, anéis, miolo torto e a sombra do filamento. -> texturas/facho_velho.png"""
import numpy as np, os
from PIL import Image, ImageFilter
n=512; y,x=np.mgrid[0:n,0:n]/(n-1)*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); g=np.random.default_rng(5)
torto=r*(1+.035*np.sin(a*3+.6)+.02*np.sin(a*7+2)); miolo=.72*np.exp(-((np.hypot(x-.05,y+.04)*(1+.12*np.sin(a*2)))/.26)**2)
aneis=.10*np.cos(torto*30)*np.exp(-(torto-.42)**2/.05)+.13*np.exp(-((torto-.80)/.045)**2)+.07*np.exp(-((torto-.60)/.03)**2)
f=.30*np.clip(1-torto*.55,0,1)+miolo+aneis; f-=.20*np.exp(-((x-.02)/.035)**2-((y-.02)/.11)**2) # sombra do filamento
suja=np.asarray(Image.fromarray((g.random((24,24))*255).astype('u1')).resize((n,n),3),float)/255; f*=.80+.34*suja
f*=np.clip((.985-r)/.10,0,1); f=np.clip(f,0,1)
c=np.dstack([f,f*(.93+.05*miolo),f*(.80+.15*miolo)]); Image.fromarray((np.clip(c,0,1)**.8*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.6)).save(os.path.join(os.path.dirname(__file__),'..','..','texturas','facho_velho.png'))
