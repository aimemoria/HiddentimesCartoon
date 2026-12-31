import bpy,sys,numpy as np
for w in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{w}_dressed.blend');o=bpy.data.objects[w+'_body'];r=bpy.data.objects[w+'_rig'];sc=bpy.context.scene
    for x in(o,r):x.hide_viewport=False
    g=lambda:np.array([v.co[:] for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]);r.animation_data_clear();bpy.context.view_layer.update();a=g();bad=[]
    names=[b.name for b in r.pose.bones if b.name.split('.')[0] in('f_index','f_middle','f_ring','f_pinky','thumb') or (b.name.startswith(('f_','thumb')) and '.0' in b.name and b.name.count('.')==2 and 'master' not in b.name and not b.name.startswith(('ORG','DEF','MCH')))]
    fl=[n for n in names if '.01' in n and 'master' not in n]
    for n in fl:
        b=r.pose.bones[n];b.rotation_mode='XYZ';e=b.rotation_euler.copy();b.rotation_euler.x+=.6;bpy.context.view_layer.update();m=np.linalg.norm(g()-a,axis=1);b.rotation_euler=e
        if not(.004<m.max()<.2 and (m>.002).sum()<1500):bad.append((n,m.max().round(3),int((m>.002).sum())))
    bpy.context.view_layer.update();ks=o.data.shape_keys.key_blocks;dead=[]
    B=np.zeros(len(o.data.vertices)*3);ks[0].data.foreach_get('co',B)
    for k in ks[1:]:
        c=np.zeros_like(B);k.data.foreach_get('co',c)
        if np.abs(c-B).max()<.0003:dead.append(k.name)
    print('CTL',w,'finger bases',len(fl),'bad',bad,'face shapes',len(ks)-1,'dead',dead,'bones',len(r.pose.bones))
