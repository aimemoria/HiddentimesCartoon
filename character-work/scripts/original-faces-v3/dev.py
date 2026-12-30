import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
from human import F,MI,SL
for w in('Will','Ina'):
    S=np.load(f'/root/af/{w}_src.npz',allow_pickle=True);z=np.load(f'/root/af/{w}_fit.npz');X=z['X'].astype(float);V,T=S['V'].astype(float),S['T'];print(w,{k:S[k].shape for k in S.files})
    LT=np.load(f'/root/af/{w}_fitA.npz')['LT'];fs=[f for f,m in zip(F,MI) if SL[m]=='Face'];t=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(int(a) for a in q) for q in T]);i=np.unique([v for f in fs for v in f]);i=i[X[i,2]>LT[152][2]-.01];d=np.array([t.find_nearest(Vector(p))[3] for p in X[i]])*1000
    print(' ours to original mm: median',np.median(d).round(2),'95%',np.percentile(d,95).round(2),'max',d.max().round(2));f=i[(X[i,1]<LT[1][1]+.10)]
    r=t;print(' face verts ours',len(i),'original',((V[:,2]>LT[152][2])&(V[:,1]<LT[1][1]+.07)&(V[:,2]<LT[10][2])).sum())
    for n,zz in(('eye',LT[159][2]),('mouth',LT[13][2]),('jaw',LT[13][2]*.5+LT[152][2]*.5)):
        a=V[(np.abs(V[:,2]-zz)<.0015)&(V[:,1]<LT[1][1]+.06)];b=X[i][(np.abs(X[i][:,2]-zz)<.004)&(X[i][:,1]<LT[1][1]+.06)];print(' width',n,'orig',(np.ptp(a[:,0])*1e3).round(1),'ours',(np.ptp(b[:,0])*1e3).round(1))
