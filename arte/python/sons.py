"""Prepara os sons gerados (sons/fonte/*.mp3): nivela, corta os passos um a um e exporta em OGG."""
import subprocess,numpy as np,glob,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sons'); SR=44100
def ler(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def gravar(n,a,mono=False): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-ac','1' if mono else '2','-c:a','libvorbis','-q:a','5',f'{R}/{n}.ogg'],input=a.astype(np.float32).tobytes(),check=True)
def nivel(a,rms_db,pico=.92):
    a=a*(10**(rms_db/20)/max(np.sqrt((a**2).mean()),1e-6)); return np.tanh(a/pico)*pico
# passos_neve: pé na neve; nevasca: vento com grão
MONO={'gerador','farol_motor','cais_range','ondas_pedra','praia_areia','porta','interruptor','vento_assobio'}
def trechos(a,junta=.14,corte=.055,minimo=.10):
    """acha cada som separado por silêncio: [(início, fim)] em amostras"""
    j=int(.012*SR); e=np.sqrt(np.convolve((a**2).mean(1),np.ones(j)/j,'same')); L=max(np.percentile(e,8)*3.5,e.max()*corte); on=np.flatnonzero(e>L); r=[]
    for q in on:
        if r and q-r[-1][1]<junta*SR: r[-1][1]=q
        else: r.append([q,q])
    return [(x,y) for x,y in r if y-x>minimo*SR]
def recorte(a,x,y,prox,maxi,rms_db,peso=0.,cauda=.10,brilho=0.):
    x=max(0,x-int(.010*SR)); y=min(y+int(cauda*SR),prox-int(.01*SR),x+int(maxi*SR),len(a)); s=a[x:y].mean(1).copy(); s-=s.mean(); n=len(s)
    if brilho: z=np.fft.rfft(s); q=np.fft.rfftfreq(n,1/SR); s=np.fft.irfft(z*10**(brilho/20*(q**2/(q**2+850.**2))),n).astype(np.float32) # clareia acima de 850 Hz
    s[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR)); m=min(int(.11*SR),n//3); s[-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2
    corpo=lambda z: np.sqrt((z[:int(.38*SR)]**2).mean()); s*=10**(rms_db/20)/max(corpo(s),1e-6)
    if peso: # o peso do corpo chegando no pé: um grave curto, sentido mais do que ouvido
        t=np.arange(n)/SR; s+=peso*10**(rms_db/20)*np.sin(2*np.pi*(46*t+1.5*(1-np.exp(-t*30))))*np.exp(-t*20)*np.minimum(t/.008,1)
    teto=.62; s=np.where(np.abs(s)>teto*.6,np.sign(s)*(teto*.6+teto*.4*np.tanh((np.abs(s)-teto*.6)/(teto*.4))),s) # amansa o estalo, não o corpo
    return np.stack([s,s],1)
def crista(s): z=s[:,0]; return np.abs(z).max()/max(np.sqrt((z**2).mean()),1e-6)
def familia(nome,fontes,quantos,maxi,rms_db,peso=0.,brilho=0.,**kw):
    c=[]
    for f in fontes:
        a=ler(f); T=trechos(a,**kw)
        for k,(x,y) in enumerate(T): c.append(((y-x)/SR,recorte(a,x,y,T[k+1][0] if k+1<len(T) else len(a),maxi,rms_db,peso,brilho=brilho)))
    d=np.median([q for q,_ in c]); c=[z for z in c if .45*d<z[0]<2.2*d]; c.sort(key=lambda z: crista(z[1])); c=c[:quantos]
    for k,(q,z) in enumerate(c): gravar(f'{nome}_{k}',z,True)
    print(nome,len(c),'sons, duração',[round(len(z)/SR,2) for _,z in c])
F=lambda n: sorted(glob.glob(f'{R}/fonte/{n}*.mp3'))
for t,q,peso,rms,br in(('neve',14,.55,-23,0),('terra',14,.55,-23,2),('madeira',14,.0,-21,11),('pedra',14,.25,-23,0),('areia',12,.45,-23,0)): familia('passos_'+t,F('passos_'+t),q,.85,rms,peso,br)
familia('casaco',F('casaco'),8,.6,-27,junta=.09,corte=.16); familia('alca',F('alca'),8,.45,-27,junta=.07,corte=.10,minimo=.015)
for f in F(''):
    n=os.path.basename(f)[:-4]; a=ler(f)
    if n.startswith('passos_') or n in('casaco','alca'): continue
    if n in('lampiao_acende','lampiao_apaga'): e=np.sqrt(np.convolve((a**2).mean(1),np.ones(900)/900,'same')); a=a*(np.maximum(e,e.max()*.06)[:,None]/e.max())**-.55 # o estalo do metal não cobre o fósforo e o sopro
    a=nivel(a,dict(mar_aberto=-19,ondas_pedra=-20,gerador=-20,interruptor=-20,porta=-22,trovao_perto=-17,trovao_longe=-20,lampiao_acende=-25,lampiao_apaga=-26,chave_velha=-24).get(n,-22)); gravar(n,a,n in MONO|{'lampiao_acende','lampiao_apaga','chave_velha'})
print('ok')
