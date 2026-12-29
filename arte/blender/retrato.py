"""Retrato rápido de um personagem montado, para julgar forma e caimento antes de ir ao jogo."""
import bpy,math,numpy as np,os
from mathutils import Vector as V
COR=dict(cabelo_june='4a2d1a',barba_cinza='a5a29b',cabelo_ellis='2b2119',la_clara='c9bd9e',la_escura='3a414d',brim='34414f',borracha_vermelha='8a1c16',borracha_preta='17181b',borracha_sola='2a2622',oleado='3f4230',casaco_pesado='2c333f',capa_gente='c4960f',metal_escuro='2a2b2d',latao='8a6a30',dentes='cfc4a8',mucosa='7a3a36',cilios='1c1512',pele_bicho='98a19c',dente='c4ccb4',membrana='6f7f7c',isca='fff0b0')
def faz(g,pasta,vistas,capa=True,pele={},res=(520,760)):
    D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','texturas')
    for m in bpy.data.materials:
        m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF'); n=m.name; lk=nt.links.new
        def tex(a,cs='sRGB'): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(a,check_existing=True); t.image.colorspace_settings.name=cs; t.image.alpha_mode='CHANNEL_PACKED'; return t
        if n.startswith(('pele_','olho_','mao_')) and n!='pele_bicho':
            n='pele_mao' if n[:4]=='mao_' else n; t=tex(f'{D}/{n}.png'); lk(t.outputs[0],b.inputs['Base Color'])
            if n[0]=='o': b.inputs['Roughness'].default_value=.06; continue
            nm=nt.nodes.new('ShaderNodeNormalMap'); lk(tex(f'{D}/{n}_n.png','Non-Color').outputs[0],nm.inputs['Color']); lk(nm.outputs[0],b.inputs['Normal']); lk(t.outputs[1],b.inputs['Roughness']); b.inputs['Subsurface Weight'].default_value=.22; b.inputs['Subsurface Radius'].default_value=(.009,.0032,.0016); b.inputs['Subsurface Scale'].default_value=1
            at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Cor'; sp=nt.nodes.new('ShaderNodeSeparateColor'); lk(at.outputs[0],sp.inputs[0]); mx=nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; lk(sp.outputs[0],mx.inputs[0]); lk(t.outputs[0],mx.inputs[1]); mx.inputs[2].default_value=(1.0,.66,.62,1); lk(mx.outputs[0],b.inputs['Base Color'])
            if n=='pele_mao': mt=nt.nodes.new('ShaderNodeMixRGB'); mt.blend_type='MULTIPLY'; mt.inputs[0].default_value=1; lk(mx.outputs[0],mt.inputs[1]); cb=g.R['tex']['cor']; mt.inputs[2].default_value=(*[(c/.80)**2.2 for c in cb],1); lk(mt.outputs[0],b.inputs['Base Color'])
        else:
            h=COR.get(n,'777777'); c=[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)]+[1]; b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=.35 if n in('capa_gente','borracha_vermelha','borracha_preta','oleado') else .75
            tx={'cabelo_june':'fio_longo','cabelo_ellis':'fio_curto','barba_cinza':'fio_curto'}.get(n)
            if tx: t=tex(f'{D}/{tx}.png'); mx=nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[1].default_value=[x*(3.2 if n=='barba_cinza' else 1.9) for x in c[:3]]+[1]; lk(t.outputs[0],mx.inputs[2]); lk(mx.outputs[0],b.inputs['Base Color']); lk(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.45
            if False: t=tex(f'{mh.RAIZ}/eyelashes/eyelashes01/eyelashes01.png'); lk(t.outputs[0],b.inputs['Base Color']); lk(t.outputs[1],b.inputs['Alpha'])
    for o in bpy.data.objects:
        if '_capa' in o.name: o.hide_render=not capa
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='AgX'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.40,.5,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    H=g.topo; al=V((0,g.oE[1]+.06*g.e,g.oE[2]-.012*g.e)); ce=V((0,g.oE[1]+.06,H*.52)); cm=bpy.data.cameras.new('c'); oc=bpy.data.objects.new('c',cm); sc.collection.objects.link(oc); sc.camera=oc; cm.lens=70
    for i,(az,el,d,q,*fo) in enumerate(vistas):
        for sk in bpy.data.shape_keys:
            for kb in sk.key_blocks: kb.value=(fo[0] if fo else {}).get(kb.name,0.)
        a=al if q=='rosto' else V((g.oE[0]*.6,g.oE[1]-.01,g.oE[2]-.022*g.e)) if q=='olho' else ce; k=H/1.78
        for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
        for e,pos,cor in((60 if q=='corpo' else 11,(-.8,-1.1,.8),(1,.84,.66)),(34 if q=='corpo' else 6,(1.,.5,.7),(.7,.85,1))):
            r=2.2*k if q=='corpo' else .95; l=bpy.data.lights.new('l','AREA'); l.energy=e*k*k; l.size=r*.45; l.color=cor; o=bpy.data.objects.new('l',l); o.location=a+V(pos)*r; sc.collection.objects.link(o); o.rotation_euler=(a-o.location).to_track_quat('-Z','Y').to_euler()
        az,el=math.radians(az),math.radians(el); dd=d*(k if q=='corpo' else g.e); oc.location=a+V((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*dd; oc.rotation_euler=(a-oc.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{pasta}/{g.nome}_{i}.png'; bpy.ops.render.render(write_still=True)
