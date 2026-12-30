import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy
who,K,spp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]);bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{who}_dressed.blend');import ohead;h=ohead.attach(who)
from studio import *;O=bpy.data.objects
for x in O:
    if x.name.startswith('WGT') or x.name in('collider','laybody','petticoat'):x.hide_render=True
for x in[x for x in O if x.type in('LIGHT','CAMERA')]:O.remove(x)
c=studio(.95,spp);light('low',(-1.6,-2.6,.5),(0,0,.25),26,1.2,(1,.88,.74));light('low2',(1.8,-2.2,.9),(0,0,.6),14,1.2,(.8,.88,1));bpy.ops.wm.save_as_mainfile(filepath=f'/root/of/out/{who}_full.blend')
V=dict(full0=((0,-6,1.05),(0,.05,.93),104,(620,1120)),full1=((3.6,-4.8,1.1),(0,.05,.93),104,(620,1120)),full2=((1.6,5.8,1.15),(0,.05,.93),104,(620,1120)),
 torso=((.75,-2.6,1.42),(0,0,1.25),105,(1000,1200)),hem=((.9,-2.4,.45),(0,0,.20),85,(860,560)),cloth=((.35,-1.0,1.35),(.05,0,1.22),85,(760,760)))
for n in sys.argv[4:]:p,t,l,r=V[n];shot(c,p,t,l,(int(r[0]*K),int(r[1]*K)),f'/tmp/g_{who}_{n}.png');print(n,'ok',flush=True)
