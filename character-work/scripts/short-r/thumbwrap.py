"""closes a thumb over a rope or rail (reusable): solve joint turns so the tip lies on the near side of the bar, over the index finger"""
from act import *;from scipy.optimize import least_squares
def close(act,L,r,sd,f,axis_pt,target,lim=(.75,.55,.75)):
    R=act.R;I=R.i;J=[I[f'{sd}HandThumb{k}'] for k in(1,2,3)];D,P=R.fk(L[f:f+1],r[f:f+1]);D,P=D[0],P[0];par=R.par[J[0]];Dp,Pp=D[par],P[par];h=R.h
    len3=np.linalg.norm(h[J[2]]-h[J[1]])*.85;dr=(h[J[2]]-h[J[1]])/np.linalg.norm(h[J[2]]-h[J[1]])
    def pos(q):
        A=Dp;p=Pp+Dp@(h[J[0]]-h[par]);o=[p]
        for k in range(3):
            A=A@Ro.from_rotvec(q[3*k:3*k+3]).as_matrix();p=p+A@((h[J[k+1]]-h[J[k]]) if k<2 else dr*len3);o.append(p)
        return np.array(o)
    def cost(q):
        X=pos(q);S=np.concatenate([X[1:3],(X[1:-1]+X[2:])/2]);d=S[:,:2]-axis_pt[:2];g=np.maximum(0,.021-np.hypot(d[:,0],d[:,1]))      # the thumb does not go through the bar
        return np.r_[(X[-1]-target)*60,g*80,[max(0,np.linalg.norm(q[3*k:3*k+3])-lim[k])*3 for k in range(3)],q*.07]
    s=min((least_squares(cost,np.random.default_rng(i).normal(size=9)*.25) for i in range(8)),key=lambda s:s.cost);print('thumb',sd,'tip off mm',(np.linalg.norm(pos(s.x)[-1]-target)*1e3).round(1),[float(np.linalg.norm(s.x[3*k:3*k+3]).round(2)) for k in range(3)])
    L=L.copy()
    for k in range(3):L[:,J[k]]=Ro.from_rotvec(s.x[3*k:3*k+3]).as_matrix()
    return L
