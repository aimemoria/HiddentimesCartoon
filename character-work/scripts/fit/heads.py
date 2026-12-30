import bpy,sys,numpy as np,math
from mathutils import Vector
S=bpy.context.scene
def go(w,wire=False):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=f'/mnt/project-files/blender-film/asset-first/handoff/characters/source/{w}_approved_source.glb')
    bpy.data.objects.remove(bpy.data.objects['Icosphere']);o=bpy.data.objects['char1'];A=o.parent
    for x in bpy.data.objects:x.animation_data_clear()
    A.data.pose_position='REST'
    S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=640
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.55,1);W.node_tree.nodes['Background'].inputs[1].default_value=.6
    l=bpy.data.lights.new('k','AREA');l.energy=30;l.size=.8;k=bpy.data.objects.new('k',l);S.collection.objects.link(k);k.location=(-.8,-1.1,2.2)
    hz=1.62 if w=='Will' else 1.51;k.rotation_euler=(Vector((0,0,hz))-k.location).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',c);S.collection.objects.link(C);S.camera=C;c.lens=85
    for n,a in(('f',0),('q',40),('s',90)):
        a=math.radians(a);C.location=(math.sin(a)*1.05,-math.cos(a)*1.05,hz);C.rotation_euler=(Vector((0.01,0,hz))-C.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/h_{w}_{n}.png';bpy.ops.render.render(write_still=True)
for w in('Will','Ina'):go(w)
