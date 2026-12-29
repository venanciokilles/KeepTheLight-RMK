"""Baixa texturas CC0 do Poly Haven e empacota (cor + rugosidade no alfa, normal OpenGL). Uso: python3 arte/python/baixar_texturas.py <pasta temporária>"""
import json,sys,os,urllib.request
from PIL import Image, ImageEnhance
T=sys.argv[1]; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','texturas'); os.makedirs(T,exist_ok=True)
USO=dict(pedra=('lichen_rock',.75,1.15),terra=('brown_mud_02',.85,1.),grama=('sparse_grass',.6,1.05),areia=('damp_beach_sand_02',.8,1.),reboco=('grey_plaster_02',.5,1.15),metal=('rust_coarse_01',.95,.9),tecido=('rough_linen',.0,1.35))
def get(u):
    r=urllib.request.Request(u,headers={'User-Agent':'game-asset-script'}); return urllib.request.urlopen(r,timeout=120).read()
for nome,(slug,sat,luz) in USO.items():
    f=json.loads(get('https://api.polyhaven.com/files/'+slug)); im={}
    for m,k in(('Diffuse','d'),('Rough','r'),('nor_gl','n')):
        p=f'{T}/{slug}_{k}.jpg'
        if not os.path.exists(p): open(p,'wb').write(get(f[m]['2k']['jpg']['url']))
        im[k]=Image.open(p)
    c=ImageEnhance.Brightness(ImageEnhance.Color(im['d'].convert('RGB')).enhance(sat)).enhance(luz); c.putalpha(im['r'].convert('L')); c.save(f'{OUT}/{nome}_cor.png'); im['n'].convert('RGB').save(f'{OUT}/{nome}_normal.png'); print(nome,'<-',slug,c.size)
open(OUT+'/CREDITOS.txt','w').write('Texturas de Poly Haven (polyhaven.com), licença CC0:\n'+'\n'.join(f'{n}: {s[0]}' for n,s in USO.items())+'\nmadeira e mascara: geradas por arte/python/texturas.py\n')
