# a fully dressed character in a natural standing pose: python3 dress.py will|ina -> /root/v7/out/<who>_dressed.blend
import sys,time;sys.path.insert(0,'/root/v7');import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True)
from human import *;from studio import *;from rig import *;from pose import *;import clothes as C
os.makedirs('out',exist_ok=True);who=sys.argv[1];o,S,W=make(who,True);r=generate(W,who);bind(o,r);fk(r)
sk=C.skinmask();col=C.collider(W,r,sk,'collider');g=(C.man if who[0]=='w' else C.woman)(o,W,r,who)
sc=bpy.context.scene;ctl=[b for b in r.pose.bones if b.name.endswith(('_fk.L','_fk.R')) or b.name in('torso','chest','neck','head','hips') or b.name[:4] in('f_in','f_mi','f_ri','f_pi','thum')]
def key(f):
    for b in ctl:
        b.keyframe_insert('location',frame=f);b.keyframe_insert('rotation_euler' if b.rotation_mode!='QUATERNION' else 'rotation_quaternion',frame=f)
for b in ctl:
    if b.name.startswith(('f_','thumb')):b.rotation_mode='XYZ'
key(1);sc.frame_set(1)
for s,k in(('L',1),('R',-1)):curl(r,s,RELAX if s=='L' else tuple(tuple(x*1.15 for x in y) for y in RELAX))
for s,k in(('L',1),('R',-1)):rotw(r,f'upper_arm_fk.{s}',(0,1,0),(9 if who[0]=='w' else 0)*k);rotw(r,f'forearm_fk.{s}',(1,0,0),-13 if who[0]=='w' else -20);rotw(r,f'forearm_fk.{s}',(0,1,0),5*k)
key(22);simulate_end=38;C.simulate(simulate_end);C.freeze(g,W);col.hide_viewport=True;EXTRA=C.accessories(who,W,g)
for x in bpy.data.objects:
    if x.name=='petticoat':x.hide_viewport=True
    if x.name.startswith('WGT'):x.hide_render=True
from hair import *
from designs import CFG
D_=CFG[who];hm=hairmat('hair',*D_['hairc'],rough=.40);bm_=hairmat('brow',*[tuple(x*(.75 if who[0]=='w' else .6) for x in y) for y in D_['hairc']],.6,.2)
t_=C.tree_of(*[g[k][0] for k in('bodice','shawl') if k in g],*[x for x in EXTRA if x.name.startswith('collar')]) if who[0]=='i' else None
if who in AF:   # approved sculpted hair, with real strands over it; the approved brows are part of the face colours
    import srchair,strands;hs_=srchair.hair(who,W);hs_.name='hair_shell';curves('hair0',strands.strands(hs_,who),.00016,.00004,hairmat('hairs',*D_['hairc'],rough=.42))
else:
    for i_,H in enumerate(groom(W,S,who,body=t_)):curves(f'hair{i_}',H,.00021,.00006,hm)
    curves('brows',brows(W,who),.00020,.00005,bm_)
curves('lash',lashes(o,W,who),.00015,.00003,hairmat('lash',(.01,.007,.006),(.015,.01,.008),.5,.2));curves('fuzz',fuzz(W,who),.000028,.000010,hairmat('fuzz',(.55,.42,.32),(.75,.6,.48),.5,.3))
if D_['beard']>=2:curves('beard',fullbeard(W,S),.00016,.00005,hm)
elif D_['beard']:curves('stubble',stubble(W,int(8000*D_['beard'])),.00008,.00004,bm_)
for k in('hair','brows','lash','stubble'):
    if k in bpy.data.objects:bpy.data.objects[k]['skin']=1
bpy.ops.wm.save_as_mainfile(filepath=f'/root/v7/out/{who}_dressed.blend')
for x in bpy.data.objects:   # every piece must have a real position
    if x.type=='MESH' and len(x.data.vertices):
        q=np.zeros(len(x.data.vertices)*3);x.data.vertices.foreach_get('co',q)
        if not np.isfinite(q).all():print('Error NOT FINITE',x.name)
print('saved',who)
