"""Coat and shirt cuffs lie close round the wrist. python3 cuffit.py w2h (in place; <tag>_actor_v1.blend keeps the earlier one)"""
import bpy,sys,os,shutil,numpy as np
from mathutils.bvhtree import BVHTree
t_=sys.argv[1];f=f'/root/s3/{t_}_actor.blend';b_=f.replace('.blend','_v1.blend')
if not os.path.exists(b_):shutil.copy(f,b_)
bpy.ops.wm.open_mainfile(filepath=b_);z=np.load(f'/root/s3/{t_}_rig.npz',allow_pickle=True);dn=list(z['dn']);O=bpy.data.objects
co=lambda o:(lambda q:(o.data.vertices.foreach_get('co',q),q.reshape(-1,3))[1])(np.zeros(len(o.data.vertices)*3))
bo=next(o for o in O if o.name.endswith('_body'));T=BVHTree.FromPolygons(co(bo).tolist(),[p.vertices[:] for p in bo.data.polygons]);sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
for o in list(O):
    if o.type!='MESH' or not(o.name.startswith('cuff') or o.name=='jacket'):continue
    q=co(o);n=0
    for s in 'LR':
        a,b=z['dp'][dn.index('DEF-forearm.'+s)][:3,3],z['dp'][dn.index('DEF-hand.'+s)][:3,3];d=(b-a)/np.linalg.norm(b-a);t=(q-b)@d;r=np.linalg.norm(q-b-np.outer(t,d),axis=1);w=sm((t+.13)/.09)*(r<.09)
        for i in np.nonzero(w>.01)[0]:
            p,_,_,D=T.find_nearest(q[i]);p=np.array(p);g=.0035 if D<.0035 else D;k=min(D,.0035+(D-.0035)*(1-.62*w[i])) if D>.0035 else D;q[i]=p+(q[i]-p)*k/max(D,1e-6);n+=1
    o.data.vertices.foreach_set('co',q.ravel());o.data.update();print('cuff fit',o.name,n)
bpy.ops.wm.save_as_mainfile(filepath=f)
