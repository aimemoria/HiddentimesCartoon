import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,os
who=sys.argv[1];K=float(sys.argv[2]);spp=int(sys.argv[3]);want=sys.argv[4:];f=f'/root/of/out/{who}_new.blend'
if want[0]=='build':
    bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{who}_dressed.blend');import ohead;ohead.attach(who)
    for x in bpy.data.objects:
        if x.name.startswith('WGT') or x.name in('collider','laybody','petticoat'):x.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=f);want=want[1:]
else:bpy.ops.wm.open_mainfile(filepath=f)
from studio import *;O=bpy.data.objects
for x in[x for x in O if x.type in('LIGHT','CAMERA')]:O.remove(x)
h=O[who+'_head'];b=O[who+'_body'];c=studio(1.77,spp);z=1.745
from exprs import EX
def face(e):
    for o in(h,b):
        ks=o.data.shape_keys.key_blocks
        for k in ks[1:]:k.slider_max=2;k.value=0
        for k,v in e.items():
            if k=='g':continue
            for q in(k,k+'Left',k+'Right'):
                if q in ks:ks[q].value=v
    g=e.get('g',(0,0));h['gazeL']=[g[0],0.,g[1]];h['gazeR']=[g[0],0.,g[1]];h.update_tag()
    for m in h.data.materials:m.node_tree.update_tag()
TG=''
V=dict(cu=(.30,-1.44,z-.01),front=(0,-1.5,z),tq=(.62,-1.32,z),side=(1.42,-.1,z),sm=(.45,-1.4,z),mo=(.35,-1.42,z-.07),ey=(.2,-1.45,z+.02))
for w_ in want:
    if w_.startswith('skin='):h['skin_detail']=float(w_[5:]);h.update_tag();[m.node_tree.update_tag() for m in h.data.materials];TG='' if h['skin_detail'] else '_orig';continue
    n,_,v=w_.partition(':');v=v or 'sm';face(EX[n]);t=Vector((0,.06,z+{'mo':-.075,'ey':.015}.get(v,0)));p=Vector(V[v]);shot(c,p,t,{'sm':150,'mo':420,'ey':330,'cu':240}.get(v,85),(int((420)*K),int(520*K)),f'/tmp/f_{who}_{n}_{v}{TG}.png');print(w_,'ok')
