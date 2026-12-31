# clay head-only sheet: what each facial slider does (nothing below the neck is loaded)
import sys;sys.path.insert(0,'/root/v7');import bpy,numpy as np,os
bpy.ops.wm.read_factory_settings(use_empty=True)
from human import *;from studio import *
part,nn=int(sys.argv[1]),int(sys.argv[2])
S=[f[:-4] for f in sorted(os.listdir(R+'morphs/L2')) if f.startswith(('Cheeks','Chin_Ant','Chin_Mentalis','Eyes_EyeBrows','Eyes_EyeSocket','Eyes_Eyebrows','Eyes_EyelidsAngle','Face','Jaw','Mouth','Nose','Head_Front','Head_Temporal','Race_White','Race_Middle','Race_Hisp','Race_Asian','Generic_Sty','Generic_Smooth'))]
fem=morph('L2/Body_FemaleNew');fs=[f for f,m in zip(F,MI) if SL[m] in('Face','Sclera_Cornea')]
m,_,_,b=mat('clay',(.55,.42,.35),.55);c=studio(1.66,6);bpy.context.scene.cycles.use_denoising=True
jobs=[('base',0,0),('base',0,1)]+[(s,v,g) for s in S for v,g in((1,0),(-1,0))]
for i,(s,v,g) in enumerate(jobs):
    if i%nn!=part:continue
    V=BASE+(morph('L2/'+s)*v if v else 0)+(fem if g else 0);me=bpy.data.meshes.new('h');me.from_pydata([tuple(p) for p in V],[],fs);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o);x=o.modifiers.new('s','SUBSURF');x.render_levels=1
    e=V[EYE][:,2].mean();shot(c,(.55,-1.1,e),(0,.03,e-.03),120,(180,220),f'/tmp/m/{i:03d}_{s}_{v}_{g}.png');bpy.data.objects.remove(o)
