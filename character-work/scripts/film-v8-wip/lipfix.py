import bpy,numpy as np
o={}
for w,nm in(('w2','Will'),('i3','Ina')):
    bpy.ops.wm.open_mainfile(filepath=f'{w}_actor.blend');kb=bpy.data.objects['orig_head'].data.shape_keys.key_blocks[0];n=len(kb.data);B=np.zeros(n*3);kb.data.foreach_get('co',B);B=B.reshape(-1,3);D=np.load(f'/root/of/out/{nm}_head2.npz');P=D['P'];from scipy.spatial import cKDTree
    i=cKDTree(P).query(D['LT'][[13,14,0,17]][:,:3],8)[1];Q=B[i].mean(1);z=np.load(w+'_rig.npz');H=z['M'][list(z['n']).index('Head')][:3,3];a=(Q[0]+Q[1])/2;a[1]=(Q[2][1]+Q[3][1])/2;o[w]=a-H;print('LIPS',w,(Q-H).round(4).tolist(),o[w].round(4),'eyes',(z['eyes'].mean(0)-H).round(3),'eye LT',(B[cKDTree(P).query(D['LT'][[468,473]][:,:3],8)[1]].mean((0,1))-H).round(3))
np.savez('mouth.npz',**o)
