# apara_sons.py <pasta dos originais> <pasta de saída>: tira o silêncio antes da batida, acerta o pico e refaz as emendas dos laços
import sys,subprocess as sp,numpy as np
E,S=sys.argv[1:3]; R=44100
def le(n,c=1): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f'{E}/{n}.ogg','-f','f32le','-ac',str(c),'-ar',str(R),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,c).astype(float)
def grava(n,x,q='96k',pico=-1.5):
    p=np.abs(x).max(); x=x*min(1,10**(pico/20)/p); sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac',str(x.shape[1]),'-i','-','-c:a','libvorbis','-b:a',q,f'{S}/{n}.ogg'],input=x.astype(np.float32).tobytes(),check=True); print(f'{n:20s} {len(x)/R:6.2f}s pico {20*np.log10(np.abs(x).max()):.1f}')
s=lambda t:int(t*R)
def beira(x,a=.004,b=.02): x=x.copy(); k=s(a); x[:k]*=np.linspace(0,1,k)[:,None]; k=s(b); x[-k:]*=np.linspace(1,0,k)[:,None]; return x
def ataque(x,fr=.5): e=np.abs(x).max(1); return int(np.argmax(e>fr*e.max()))
def junta(a,b,c): k=s(c); t=np.linspace(0,np.pi/2,k)[:,None]; return np.vstack([a[:-k],a[-k:]*np.cos(t)+b[:k]*np.sin(t),b[k:]])
def laco(x,c): # o fim passa por cima do começo: a volta não se ouve
    k=s(c); t=np.linspace(0,np.pi/2,k)[:,None]; return np.vstack([x[-k:]*np.cos(t)+x[:k]*np.sin(t),x[k:-k]])
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
for n,antes in(('porta_bate',.03),('interruptor',.015),('grito',.22)): x=le(n); i=ataque(x); grava(n,beira(x[max(i-s(antes),0):])); print('   ataque estava em',round(i/R,2))
for n in('gerador_partida','apagao','cadeado','lampiao_acende'): grava(n,le(n))
# porta: o rangido dura o que a porta leva para abrir e o trinco cai junto
x=le('porta'); t=s(2.0)+ataque(x[s(2.0):],.6); print('   trinco em',round(t/R,2)); grava('porta',beira(junta(x[:s(1.02)],x[t-s(.06):],.05)))
y=beira(x[t-s(.03):t+s(.22)],.004,.10); v=np.zeros((s(.62),1)); v[:len(y)]+=y*.7; v[s(.17):s(.17)+len(y)]+=y; v[s(.36):s(.36)+len(y)]+=y*.55; grava('porta_trancada',v,pico=-3)
# queima: cresce uma vez e depois fica, sem voltar ao silêncio
x=le('queima'); m=x[s(5.4):s(8.3)]; m=m/10**(db(m)/20); base=db(x[s(7.2):s(8.3)]); g=np.array([db(m[i:i+s(.2)]) for i in range(0,len(m)-s(.2),s(.1))]); env=np.interp(np.arange(len(m)),np.arange(len(g))*s(.1)+s(.1),10**(-g/20)); m=m*env[:,None]*10**(base/20)
z=x[:s(8.2)]; r=np.random.default_rng(3)
while len(z)<s(62): p=m[::-1] if r.random()<.5 else m; k=int(r.integers(0,s(.5))); z=junta(z,p[k:],.6)
grava('queima',beira(z,.01,.5))
x=le('musica_despedida'); e=[db(x[i:i+s(.5)]) for i in range(0,len(x)-s(.5),s(.5))]; f=max(i for i,v in enumerate(e) if v>-52)*.5+.5; print('   despedida ouve-se até',f); grava('musica_despedida',laco(x[:s(f)],3.0))
x=le('musica_perseguicao').copy(); d=db(x[:s(.6)])-db(x[-s(.6):]); k=s(2.2); x[-k:]*=10**(np.linspace(0,d,k)/20)[:,None]; grava('musica_perseguicao',beira(x,.002,.002),pico=-2) # tem compasso: o tamanho não muda, só o fim chega no volume do começo
grava('mar_aberto',laco(le('mar_aberto',2),.8),'160k')
