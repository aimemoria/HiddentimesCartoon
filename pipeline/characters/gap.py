import bpy,sys,numpy as np
from scipy.spatial import cKDTree
for w in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{w}_dressed.blend');dg=bpy.context.evaluated_depsgraph_get()
    g=lambda n:np.array([v.co[:] for v in bpy.data.objects[n].evaluated_get(dg).to_mesh().vertices]);b=g(w+'_body');s=g('skirt');h=b[(b[:,2]<1.0)&(b[:,2]>.6)&(np.abs(b[:,0])>.2)]
    d,j=cKDTree(s).query(h);c=np.array([0,.06,0]);r=np.linalg.norm((h-c)[:,:2],axis=1)-np.linalg.norm((s[j]-c)[:,:2],axis=1);print(w,'hand clearance m',(r.min().round(3) if len(r) else 'no hand found',np.abs(h[:,0]).max().round(2) if len(h) else 0),'hem half width',np.abs(s[:,0]).max().round(2))
