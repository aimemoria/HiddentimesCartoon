import sys;sys.path.insert(0,'/root/v7');kind=sys.argv[1]
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np,shoes,math
from human import mat;from mathutils import Vector
W=np.load(f'/tmp/W_{kind}5.npy') if __import__('os').path.exists(f'/tmp/W_{kind}5.npy') else None
z=np.load(f'/tmp/foot_{kind}5.npy');W=np.r_[z,z*[-1,1,1]];G=dict(hand=np.zeros(len(W)));b,s=shoes.boots_of(W,G,np.ones(len(W),bool),kind);ex=[];lm=shoes.details(ex,kind);b.data.materials.clear();b.data.materials.append(lm);s.data.materials.append(mat('sole',(.030,.016,.010),.5)[0])
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=28;sc.cycles.use_denoising=True;sc.render.threads_mode='FIXED';sc.render.threads=2;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.11,.13,1);bpy.ops.mesh.primitive_plane_add(size=4);bpy.context.object.data.materials.append(mat('fl',(.16,.15,.15),.7)[0])
for p,e,sz in(((-.5,-.9,.9),14,.4),((.9,.1,.7),9,.3),((0,.9,1.),6,.6)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,0,.05))-Vector(p)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.data.angle=math.radians(24);sc.render.resolution_x,sc.render.resolution_y=960,600;sc.view_settings.view_transform='AgX'
for i,p in enumerate(((-.75,-1.15,.62),(1.25,-.25,.30))):c.location=p;c.rotation_euler=(Vector((0,.03,.07))-Vector(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'/tmp/sh_{kind}{i}.png';bpy.ops.render.render(write_still=True)
