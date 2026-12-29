"""O olho da June: castanho claro, branco limpo, pupila macia e um brilho vivo. Uso: python olho_june.py <pasta das texturas>"""
import sys
import numpy as np
from PIL import Image
N=1024; y,x=np.mgrid[0:N,0:N]/N*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); g=np.random.default_rng(7); s=lambda e0,e1,v:(lambda t:t*t*(3-2*t))(np.clip((v-e0)/(e1-e0),0,1))
fib=sum(np.sin(a*k+g.uniform(0,6.3)+r*g.uniform(-3,3))*w for k,w in ((23,.30),(41,.28),(67,.24),(97,.18)))
R=.49; t=np.clip(r/R,0,1); baixo=.5+.5*np.sin(a) # a luz entra por cima e acende a metade de baixo da íris
iris=np.array([.31,.205,.115])+(np.array([.58,.42,.25])-np.array([.31,.205,.115]))*(np.clip(.22+.55*baixo*s(.35,.8,t)+.16*fib,0,1))[...,None]
iris=iris*(1-.62*s(.80,1.,t))[...,None]; branco=np.array([.88,.85,.82])*(1-.16*s(.55,1.25,r))[...,None]+np.array([.03,-.015,-.015])*s(.7,1.2,r)[...,None]
c=branco+(iris-branco)*(1-s(R-.035,R+.030,r))[...,None]; c=c*(1-.975*(1-s(.165,.205,r)))[...,None]
bri=1-s(.055,.095,np.hypot((x+.17),(y+.20)*1.1)); b2=(1-s(.02,.05,np.hypot(x-.16,y-.20)))*.35; c=c+(1-c)*np.clip(bri+b2,0,1)[...,None]
Image.fromarray((np.clip(c,0,1)*255).astype('u1')).resize((512,512),3).save(sys.argv[1]+'/olho_june.png')
