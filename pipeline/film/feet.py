from film import *
bpy.ops.wm.open_mainfile(filepath=__import__('os').environ.get('FILM','/root/d7/film.blend'));sc=bpy.context.scene;ob=bpy.data.objects
P=[o for o in ob if o.type=='MESH' and o.get('who') and any(k in o.name for k in('soles','shoe_heel','boots','shoe_side'))]
for f in map(int,sys.argv[1:]):
    sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();R={}
    for o in P:
        e=o.evaluated_get(dg).to_mesh();c=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('co',c);M=np.array(o.matrix_world);c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        if 'soles' in o.name or 'heel' in o.name:R.setdefault(o['who'],[]).append((o.name[3:],(c[:,2].min()*1000).round(1),[round(float(c[c[:,2].argmin(),k]),2) for k in(0,1)]))
    print('FEET',f,R)
