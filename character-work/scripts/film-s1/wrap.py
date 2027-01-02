"""Hand around a cup: each finger is closed joint by joint until its pads rest ON the round wall, never in it."""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Ro
def solve(R,L,r,sd,f,mug,up,rad,pad=.0095,hand=None):
    I=R.i;d,a,n=hand.T;x=np.cross(d,n);up=up/np.linalg.norm(up);rots,J=[],[];rep=[]
    for nm in('Index','Middle','Ring','Pinky'):
        j=[I[f'{sd}Hand{nm}{k}'] for k in(1,2,3)];tv=R.tail[j[2]]-R.h[j[2]]
        def pts(q):
            l=L[f:f+1].copy()
            for jj,v in zip(j,q):l[0,jj]=Ro.from_rotvec(x*v).as_matrix()
            D,P=R.fk(l,r[f:f+1]);A=[P[0,k] for k in j]+[P[0,j[2]]+D[0,j[2]]@tv];return np.array([A[i]*(1-t)+A[i+1]*t for i in range(3) for t in(.35,.7,1.)])-mug
        def dist(q):p=pts(q);p=p-np.outer(p@up,up);return np.linalg.norm(p,axis=1)-(rad+pad)
        def cost(q):
            e=dist(q);return 3e4*(np.minimum(e,0)**2).sum()+2e3*(np.maximum(e,0)[2:]**2).sum()+.02*((q[0]-.35)**2+(q[1]-.7)**2+(q[2]-.4)**2)+20*(np.minimum(q,0)**2).sum()+5*(np.maximum(q-np.array([1.2,1.5,1.0]),0)**2).sum()
        m=min((minimize(cost,q0,method='Nelder-Mead',options=dict(maxiter=600)) for q0 in([.3,.6,.4],[.6,.9,.3])),key=lambda m:m.fun)
        for jj,v in zip(j,m.x):J.append(jj);rots.append(Ro.from_rotvec(x*v).as_matrix())
        e=dist(m.x)*1e3;rep.append((nm,np.degrees(m.x).round().tolist(),'gap mm',round(e.min(),1),round(e[-1],1)))
    for q in rep:print('  wrap',*q)
    return rots,J
