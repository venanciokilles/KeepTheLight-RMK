# Retratos rápidos de modelos/<nome>.glb com as expressões e uma pose de teste
import bpy,sys,math,numpy as np
from mathutils import Vector as V,Quaternion,Matrix
A=sys.argv[sys.argv.index('--')+1:]; n=A[0]; capa='capa' in A; R=__file__.rsplit('/arte',1)[0]; S='/tmp/claude-1000/s/862772450995/scratchpad/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/modelos/{n}.glb'); oa=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==oa]
for m in bpy.data.materials:
    m.use_nodes=True; nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value=.6; k=m.name.split('.')[0]
    t={'meshy_'+n:f'meshy_{n}.png','olho_june_meshy':'olho_june_meshy.png'}.get(k)
    if t: 
        i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{R}/texturas/{t}'); i.image.alpha_mode='CHANNEL_PACKED'; nt.links.new(i.outputs[0],b.inputs['Base Color'])
        if k.startswith('meshy'): j=nt.nodes.new('ShaderNodeTexImage'); j.image=bpy.data.images.load(f'{R}/texturas/meshy_{n}_n.png'); j.image.colorspace_settings.name='Non-Color'; q=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(j.outputs[0],q.inputs['Color']); nt.links.new(q.outputs[0],b.inputs['Normal'])
        else: b.inputs['Roughness'].default_value=.1
    else:
        [nt.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value={'mucosa':(.12,.02,.02,1),'dentes':(.75,.70,.6,1),'capa_gente':(.8,.55,.05,1)}.get(k,(.1,.1,.1,1))
for o in ms: o.hide_render=o.name.endswith('_capa') and not capa
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.52,.58,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
for e,rx,rz in((2.3,50,35),(.7,60,-70)): l=bpy.data.lights.new('s','SUN'); l.energy=e; q=bpy.data.objects.new('s',l); q.rotation_euler=(math.radians(rx),0,math.radians(rz)); sc.collection.objects.link(q)
cam=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cam); sc.collection.objects.link(c); sc.camera=c; cam.lens=70
H=max((o.matrix_world@v.co).z for o in ms for v in o.data.vertices); cb=oa.data.bones['cabeca'].head_local.z; yc=(H+cb)/2-.02; dist=(H-cb)*3.6
def forma(**k):
    for o in ms:
        if o.data.shape_keys:
            for s in o.data.shape_keys.key_blocks[1:]: s.value=k.get(s.name,0)
def gira(osso,e): # graus nos eixos do jogo
    pb=oa.pose.bones[osso]; r=pb.bone.matrix_local.to_3x3(); a,b,g=[math.radians(x) for x in e]; Rj=Matrix.Rotation(b,3,V((0,0,1)))@Matrix.Rotation(a,3,V((1,0,0)))@Matrix.Rotation(-g,3,V((0,1,0))); pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(r.inverted()@Rj@r).to_quaternion()
def foto(i,alvo,d,g,rx=500,ry=500,z=0): r=math.radians(g); c.location=V(alvo)+V((math.sin(r)*d,-math.cos(r)*d,z)); c.rotation_euler=(V(alvo)-c.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=rx; sc.render.resolution_y=ry; sc.render.filepath=f'{S}mf_{n}_{i}.png'; bpy.ops.render.render(write_still=True)
al=(0,0,yc)
if 'perto' in A:
    from PIL import Image as I
    e=(.052 if n=='june' else .037,0,cb+(.118 if n=='june' else .08)); b=(0,0,cb+(.035 if n=='june' else -.003)); L=[({},e,10),({'pisca':.5},e,10),({'pisca':1},e,10),({'pisca':1},e,60),({'fala':.5},b,10),({'fala':1},b,25),({'sorriso':1},b,10),({'sorriso':.6,'fala':.4},b,70)]
    for i,(k,a,g) in enumerate(L): forma(**k); foto(i,a,dist*.34,g)
    o=I.new('RGB',(2000,1000)); [o.paste(I.open(f'{S}mf_{n}_{i}.png').convert('RGB'),((i%4)*500,(i//4)*500)) for i in range(8)]; o.save(f'{S}mf_{n}_p.jpg',quality=93); sys.exit()
for i,(k,g) in enumerate([({},0),({'sorriso':1},0),({'sorriso':1},35),({'sorriso':.7,'fala':.6},15),({'fala':1},0),({'pisca':1},0),({'dor':1},0),({'medo':1},0)]): forma(**k); foto(i,al,dist,g)
forma()
if n=='june': [gira(b,(0,14,0)) for b in('olho.E','olho.D')]
foto(8,al,dist,0); [gira(b,(0,0,0)) for b in ('olho.E','olho.D') if n=='june']
foto(9,(0,0,H*.5),H*2.35,0,500,750); foto(10,(0,0,H*.5),H*2.35,150,500,750)
s=1
for l,s in(('E',1),('D',-1)): gira('braco.'+l,(-20 if s>0 else 25,0,-38*s)); gira('antebraco.'+l,(-55,0,0)); gira('coxa.'+l,(-45 if s>0 else 20,0,0)); gira('canela.'+l,(60 if s>0 else 25,0,0))
for l in 'ED':
    for d in(1,2,3,4): [gira(f'dedo{d}{k}.{l}',(0,0,(-45 if l=='E' else 45))) for k in 'ABC']
gira('cabeca',(8,28,0)); gira('coluna',(8,0,0)); foto(11,(0,0,H*.5),H*2.35,25,500,750); foto(12,(0,0,H*.5),H*2.35,110,500,750)
from PIL import Image as I
o=I.new('RGB',(2000,1750+0)); [o.paste(I.open(f'{S}mf_{n}_{i}.png').convert('RGB'),((i%4)*500,(i//4)*500)) for i in range(8)]; [o.paste(I.open(f'{S}mf_{n}_{i}.png').convert('RGB'),(k*500,1000)) for k,i in enumerate((9,10,11,12))]; o.save(f'{S}mf_{n}.jpg',quality=92)
