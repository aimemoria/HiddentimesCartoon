import sys;sys.path[:0]=['/root/of','/root/v6','/root/v7'];import bpy
views=sys.argv[1].split(',');K=float(sys.argv[2]);spp=int(sys.argv[3]);bpy.ops.wm.open_mainfile(filepath='/root/of/out/w5_full.blend');import newhair;h=bpy.data.objects['w5_head'];newhair.apply(h)
from studio import *;c=[o for o in bpy.data.objects if o.type=='CAMERA'][0];bpy.context.scene.cycles.samples=spp
z=1.935;V=dict(front=(0,-3.2),tq=(-1.45,-2.85),tq2=(1.45,-2.85),side=(-3.2,.05),back=(.5,3.2))
for n in views:x,y=V[n];shot(c,(x,y+.05,z+.05),(0,.06,z),300,(int(800*K),int(800*K)),f'/tmp/hr_{n}.png');print(n,'ok',flush=True)
