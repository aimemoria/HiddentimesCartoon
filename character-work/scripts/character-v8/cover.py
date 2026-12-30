# numbers only: confirms that no skin is left outside the head, neck and hands before any body picture is looked at
import bpy,sys,numpy as np
for w in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{w}_dressed.blend');o=bpy.data.objects[w+'_body'];me=o.data
    dg=bpy.context.evaluated_depsgraph_get();q=o.evaluated_get(dg).to_mesh();c=np.array([p.center[:] for p in q.polygons]);m=np.array([p.material_index for p in q.polygons])
    print(w,'visible renderables',[x.name for x in bpy.data.objects if x.type in('MESH','CURVE') and not x.hide_render])
    for k,n in((3,'Face'),(4,'Torso'),(5,'Arms'),(6,'Legs')):
        s=c[m==k];print(n,len(s),(s.min(0).round(2),s.max(0).round(2)) if len(s) else '')
    a=c[(m==5)];mid=a[(np.abs(a[:,0])<.2)];print('arm-skin near the trunk',len(mid),(mid.min(0).round(2),mid.max(0).round(2)) if len(mid) else '')
