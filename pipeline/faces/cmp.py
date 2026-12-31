import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,numpy as np,bmesh,time
who=sys.argv[1];bpy.ops.wm.open_mainfile(filepath=f'/root/v6/out/{who}_dressed.blend')
import orig;from studio import *
O=bpy.data.objects
for x in[x for x in O if x.type in('LIGHT','CAMERA')]:O.remove(x)
for x in O:
    if x.name.startswith('WGT'):x.hide_render=True
g,W,Y=orig.load(who);b=bmesh.new();b.from_mesh(g.data);b.free()
at=g.data.attributes.new('zz','FLOAT','POINT');at.data.foreach_set('value',Y[:,2].astype(np.float32))
# only head and neck are ever drawn: everything lower is made transparent and hidden by the clothes
ch=1.545 if who=='w5' else 1.53
m=g.data.materials[0];nt=m.node_tree;pb=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='zz';c_=nt.nodes.new('ShaderNodeMath');c_.operation='GREATER_THAN';c_.inputs[1].default_value=ch-.06;nt.links.new(a.outputs['Fac'],c_.inputs[0]);nt.links.new(c_.outputs[0],pb.inputs['Alpha'])
V6=1
ours=[o for o in O if o.name in(who+'_body','hair_shell','hair0','brows','lash','fuzz','stubble')]
print('ours',[o.name for o in ours])
c=studio(1.77,20);sc=bpy.context.scene
def pick(k):
    for o in ours:o.hide_render=(k!='ours') or o.name=='fuzz'
    g.hide_render=(k=='ours')
L=85;z=1.745;V=dict(front=(0,-1.5,z),tq=(.62,-1.32,z),side=(1.42,-.1,z))
def go(n,view='tq',lens=L,wh=(420,520),dist=1.):
    p=Vector(V[view]);t=Vector((0,.06,z-.02));p=t+(p-t)*dist;shot(c,p,t,lens,wh,f'/tmp/cmp_{who}_{n}.png')
for k in('orig','ours'):
    pick(k)
    for v in('front','tq','side'):go(k+'_'+v,v)
pick('orig');vs=sc.view_settings
go('lens35','tq',35,dist=35/85.)
vt,lk,ex=vs.view_transform,vs.look,vs.exposure;vs.look='None';vs.view_transform='Standard';vs.exposure=-.3;go('standard');vs.view_transform,vs.look,vs.exposure=vt,lk,ex
pb.inputs['Subsurface Weight'].default_value=.55;pb.inputs['Subsurface Radius'].default_value=(1,.52,.38);pb.inputs['Subsurface Scale'].default_value=.0028;go('ourskin')
