"""Cloth physics for the skirt over the whole performance -> skirt.npy (frames, vertices, 3) in world metres"""
import sys,time,os;sys.path.insert(0,'/root/s1');from drive import *;sys.path.insert(0,'/root/v7');import os
PRE=26;SK0=int(os.environ.get('SK0','478'));SK1=int(os.environ.get('SK1','828'));bpy.ops.wm.open_mainfile(filepath='/root/s1/i3f_actor.blend');ob=bpy.data.objects;A=ob['i3_actor'];sc=bpy.context.scene;keep={'i3_actor','collider','skirt','petticoat','boots'}
for o in list(ob):
    if o.name not in keep:bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active=A;bpy.ops.object.mode_set(mode='EDIT');e=A.data.edit_bones.new('skirt');e.head=(0,0,0);e.tail=(0,1,0);e.matrix=Matrix.Identity(4);bpy.ops.object.mode_set(mode='OBJECT')
R,D,P,dn,T=bones('i3');apply(A,'i3',('skirt',upright(R,D,P)),0);NF=SK1-SK0+PRE;n=400;K=84
sk=ob['skirt'];pet=ob['petticoat'];col=ob['collider'];bt=ob['boots']
sk.modifiers.clear();sk.vertex_groups.clear();pet.modifiers.clear();pet.vertex_groups.clear()
def grp(o,lo=1.02,hi=1.12):
    z=np.array([v.co.z for v in o.data.vertices]);w=ss((z-lo)/(hi-lo));a=o.vertex_groups.new(name='DEF-spine');b=o.vertex_groups.new(name='skirt')
    for i,x in enumerate(w):
        if x>.001:a.add([i],float(x),'REPLACE')
        if x<.999:b.add([i],float(1-x),'REPLACE')
    m=o.modifiers.new('a','ARMATURE');m.object=A;o.scale=(R.k,)*3;return z
z=grp(sk);grp(pet);col.scale=bt.scale=(R.k,)*3
g=sk.vertex_groups.new(name='pin');i=np.arange(len(z))//n;zr=z.reshape(-1,n).mean(1);dep=(zr[0]-zr)[i];w=np.where(i<=1,1.,.012+.988*(1-ss((dep-.13)/.20)))   # the dress keeps the shape of her hips; below them the cloth is free
for a,x in enumerate(w):g.add([a],float(x),'REPLACE')
# petticoat shrinks a little so the stiff cone never pushes the folds flat
v=pet.data.vertices;q=np.zeros(len(v)*3);v.foreach_get('co',q);q=q.reshape(-1,3);c=q.mean(0)*[1,1,0];t_=np.clip((q[:,2].max()-q[:,2]-.10)/.35,0,1);sc_=(.965-.055*t_)[:,None];q=(q-c)*np.c_[sc_,sc_,np.ones(len(q))]+c;q[:,2]=np.maximum(q[:,2],.25+0*q[:,2])*1;v.foreach_set('co',q.ravel())
m=sk.modifiers.new('cloth','CLOTH');s=m.settings;s.quality=6;s.mass=.45;s.tension_stiffness=s.compression_stiffness=15;s.shear_stiffness=6;s.bending_stiffness=1.6;s.tension_damping=s.compression_damping=8;s.air_damping=.9;s.vertex_group_mass='pin';s.pin_stiffness=1.;c_=m.collision_settings;c_.collision_quality=3;c_.distance_min=.004;c_.use_self_collision=False;m.point_cache.frame_start=SK0-PRE;m.point_cache.frame_end=SK1
def solid(o,t=.004,fr=5):o.modifiers.new('c','COLLISION');o.collision.thickness_outer=t;o.collision.cloth_friction=fr;o.collision.damping=.2
for o in(pet,col,bt):solid(o)
# only the legs matter for the skirt
import bmesh
b=bmesh.new();b.from_mesh(col.data);bmesh.ops.delete(b,geom=[x for x in b.verts if x.co.z>.95 or abs(x.co.x)>.26],context='VERTS');b.to_mesh(col.data);b.free()
def box(a,b_):bpy.ops.mesh.primitive_cube_add(size=1,location=[(x+y)/2 for x,y in zip(a,b_)],scale=[y-x for x,y in zip(a,b_)]);solid(bpy.context.object,.006,2)
box((-.40,-.83,0),(-.33,-.76,.7));box((-.45,-.90,.60),(.45,.86,.74));box((.34,-.83,0),(.41,-.76,.7));box((-3,-3.2,-.05),(3,4.6,.004))
sc.frame_start=SK0-PRE;sc.frame_end=SK1;out=np.lib.format.open_memmap(os.environ.get('SKOUT','/root/s1/skirt.npy'),'w+',np.float32,(NF-PRE,len(z),3));t=time.time()
for f in range(NF):
    sc.frame_set(f+SK0-PRE)
    if f>=PRE:
        me=sk.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;a=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);out[f-PRE]=a.reshape(-1,3)*R.k
    if f%20==0:print(f,round(time.time()-t,1),flush=True);out.flush()
out.flush();print('SKIRT DONE',round(time.time()-t))
