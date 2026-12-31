import bpy,numpy as np
o={}
for w in('w2','i3'):
    bpy.ops.wm.open_mainfile(filepath=f'{w}_actor.blend');kb=bpy.data.objects['orig_head'].data.shape_keys.key_blocks;n=len(kb[0].data);g=lambda k:(lambda a:(kb[k].data.foreach_get('co',a),a.reshape(-1,3))[1])(np.zeros(n*3));B=g(0);d=np.linalg.norm(g('jawOpen')-B,axis=1);z=np.load(w+'_rig.npz');H=z['M'][list(z['n']).index('Head')][:3,3]
    m=(np.abs(B[:,0])<.004)&(B[:,2]>H[2]-.06)&(B[:,2]<H[2]+.09);fr_=B[m,1].min();m&=B[:,1]<fr_+.045;i=np.nonzero(m)[0];i=i[np.argsort(-B[i,2])];mx=d.max()
    for k in i:print(w,(B[k]-H).round(4),(d[k]/mx).round(2))
    up=[k for k in i if d[k]<.35*mx];lo=[k for k in i if d[k]>=.45*mx];u=up[-1]
    lo=[k for k in lo if B[k,2]<B[u,2]+.004];f=min(lo[:3]+[u],key=lambda k:B[k,1]);p=np.array([0,B[f,1],(B[u,2]+B[lo[0],2])/2])-H;print('MOUTH',w,p.round(4));o[w]=p
np.savez('mouth.npz',**o)
