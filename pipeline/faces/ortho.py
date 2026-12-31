import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,numpy as np
from mathutils import Vector
SRC='/home/claude/aimemoria/hiddentimescartoon/plan-a-assets/characters/source/'
for w in('Will','Ina'):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC+w+'_approved_source.glb');O=bpy.data.objects;O.remove(O['Icosphere']);o=O['char1'];[x.animation_data_clear() for x in O];o.parent.data.pose_position='REST'
    m=o.data.materials[0];nt=m.node_tree;tx=[l.from_socket for l in nt.links if l.to_socket.name=='Base Color'][0];em=nt.nodes.new('ShaderNodeEmission');out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0];LT=np.load(f'/root/af/{w}_fitA.npz')['LT']
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.view_settings.view_transform='Standard';c=O.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.data.type='ORTHO';c.rotation_euler=(np.pi/2,0,0)
    wd=sc.world=bpy.data.worlds.new('w');wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[1].default_value=.25
    l=O.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;sc.collection.objects.link(l);l.rotation_euler=(.6,-.5,0)
    sf=[k for k in nt.links if k.to_node==out][0].from_socket;pb=sf.node;bc=pb.inputs['Base Color']
    eL=(LT[33]+LT[133])/2;eR=(LT[263]+LT[362])/2;mo=(LT[13]+LT[14])/2;print(w,'L',eL.round(4),eR.round(4),mo.round(4))
    for n,p,s in(('eR',eL,.044),('eL',eR,.044),('m',mo,.07)):
        c.location=(p[0],p[1]-.5,p[2]);c.data.ortho_scale=s;sc.render.resolution_x=700;sc.render.resolution_y=500
        nt.links.new(tx,em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0]);sc.render.filepath=f'/tmp/o_{w}_{n}_c.png';bpy.ops.render.render(write_still=True)
        nt.links.new(sf,out.inputs[0]);[nt.links.remove(k) for k in list(bc.links)];bc.default_value=(.5,.5,.5,1);sc.render.filepath=f'/tmp/o_{w}_{n}_g.png';bpy.ops.render.render(write_still=True);nt.links.new(tx,bc)
