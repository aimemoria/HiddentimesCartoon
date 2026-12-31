import bpy,math
from mathutils import Vector
def light(n,p,t,e,s,c):
    d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=s;d.color=c;o=bpy.data.objects.new(n,d);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def studio(z=1.6,spp=32,engine='CYCLES'):
    sc=bpy.context.scene;t=(0,0,z);light('key',(-1.1,-1.5,z+.55),t,30,.7,(1,.80,.58));light('fill',(1.5,-1.0,z+.15),t,9,1.3,(.62,.76,1));light('rim',(.9,1.3,z+.7),t,38,.6,(.60,.76,1));light('rim2',(-1.2,1.1,z+.4),t,16,.6,(1,.74,.5))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.05,.055,.07,1);b.inputs[1].default_value=.8
    sc.render.engine=engine;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [l.identifier for l in bpy.types.ColorManagedViewSettings.bl_rna.properties['look'].enum_items] else 'None';sc.view_settings.exposure=.35
    if engine=='CYCLES':sc.cycles.samples=spp;sc.cycles.use_denoising=True
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(c);sc.camera=c;return c
def shot(c,p,t,lens,wh,path,fstop=0):
    sc=bpy.context.scene;c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;sc.render.resolution_x,sc.render.resolution_y=wh;sc.render.resolution_percentage=100;sc.render.filepath=path;bpy.ops.render.render(write_still=True)
