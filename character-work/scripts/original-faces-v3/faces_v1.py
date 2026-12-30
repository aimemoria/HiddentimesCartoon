import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,os
who=sys.argv[1];K=float(sys.argv[2]);spp=int(sys.argv[3]);want=sys.argv[4:];f=f'/root/of/out/{who}_new.blend'
if want[0]=='build':
    bpy.ops.wm.open_mainfile(filepath=f'/root/v6/out/{who}_dressed.blend');import ohead;ohead.attach(who)
    for x in bpy.data.objects:
        if x.name.startswith('WGT'):x.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=f);want=want[1:]
else:bpy.ops.wm.open_mainfile(filepath=f)
from studio import *;O=bpy.data.objects
for x in[x for x in O if x.type in('LIGHT','CAMERA')]:O.remove(x)
h=O[who+'_head'];b=O[who+'_body'];c=studio(1.77,spp);z=1.745
EX=dict(rest={},blink=dict(eyeBlink=1),half=dict(eyeBlink=.5),lookL=dict(g=(.0036,0)),lookR=dict(g=(-.0036,0)),down=dict(g=(0,-.0030),eyeLookDown=1),up=dict(g=(0,.0022),eyeLookUp=1),
 smile=dict(mouthSmile=.9,cheekSquint=.6,eyeSquint=.5),talk=dict(jawOpen=.35,mouthLowerDown=.4,mouthUpperUp=.3),oh=dict(jawOpen=.30,mouthFunnel=.7,mouthPucker=.3),laugh=dict(jawOpen=.38,mouthSmile=1.,cheekSquint=.8,eyeSquint=.8,mouthUpperUp=.4),
 worried=dict(browInnerUp=1.1,mouthFrown=.7,eyeWide=.4),angry=dict(browDown=1.2,eyeSquint=.8,noseSneer=.7,mouthFrown=.7,mouthPress=.5),shock=dict(eyeWide=1.2,browInnerUp=1.,browOuterUp=1.,jawOpen=.45),jaw=dict(jawOpen=1.))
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
V=dict(front=(0,-1.5,z),tq=(.62,-1.32,z),side=(1.42,-.1,z),sm=(.45,-1.4,z),mo=(.35,-1.42,z-.07),ey=(.2,-1.45,z+.02))
for w_ in want:
    n,_,v=w_.partition(':');v=v or 'sm';face(EX[n]);t=Vector((0,.06,z+{'mo':-.075,'ey':.015}.get(v,0)));p=Vector(V[v]);shot(c,p,t,{'sm':150,'mo':420,'ey':330}.get(v,85),(int((420)*K),int(520*K)),f'/tmp/f_{who}_{n}_{v}.png');print(w_,'ok')
