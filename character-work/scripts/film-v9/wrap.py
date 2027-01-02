"""Hand around a cup: each finger is closed joint by joint until its pads rest ON the round wall, never in it."""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Ro
def solve(R,L,r,sd,f,mug,up,rad,pad=.0095,hand=None):
    I=R.i;d,a,n=hand.T;x=np.cross(d,n);up=up/np.linalg.norm(up);rots,J=[],[];rep=[];tip={};GAP=.0180   # neighbouring fingers lie side by side, about a finger apart
    _,P0=R.fk(L[f:f+1],r[f:f+1]);side=np.sign((P0[0,I[f'{sd}HandIndex1']]-P0[0,I[f'{sd}HandPinky1']])@up)
    for nm,sl in(('Middle',0),('Index',1),('Ring',-1),('Pinky',-2)):
        j=[I[f'{sd}Hand{nm}{k}'] for k in(1,2,3)];tv=R.tail[j[2]]-R.h[j[2]]
        def pts(q):
            l=L[f:f+1].copy()
            for jj,v in zip(j,q[:3]):l[0,jj]=Ro.from_rotvec(x*v).as_matrix()
            l[0,j[0]]=Ro.from_rotvec(n*q[3]).as_matrix()@l[0,j[0]]
            D,P=R.fk(l,r[f:f+1]);A=[P[0,k] for k in j]+[P[0,j[2]]+D[0,j[2]]@tv];return np.array([A[i]*(1-t)+A[i+1]*t for i in range(3) for t in(.35,.7,1.)])-mug
        def dist(q):p=pts(q);p=p-np.outer(p@up,up);return np.linalg.norm(p,axis=1)-(rad+pad)
        def cost(q):
            e=dist(q);p=pts(q);hh=p[[5,8]]@up
            if nm!='Middle':w_=side*sl*GAP*np.array([1.,.94]);tg=((hh-tip['Middle']-w_)**2).sum()
            else:tg=0
            lo=np.minimum(p@up-.004,0)
            return 6e3*tg+2e4*(lo**2).sum()+.25*q[3]**2+3e4*(np.minimum(e,0)**2).sum()+2e3*(np.maximum(e,0)[2:]**2).sum()+.02*((q[0]-.35)**2+(q[1]-.7)**2+(q[2]-.4)**2)+20*(np.minimum(q[:3],0)**2).sum()+5*(np.maximum(q[:3]-np.array([1.2,1.5,1.0]),0)**2).sum()
        m=min((minimize(cost,q0,method='Nelder-Mead',options=dict(maxiter=900)) for q0 in([.3,.6,.4,0],[.6,.9,.3,0])),key=lambda m:m.fun)
        tip[nm]=pts(m.x)[[5,8]]@up
        for i_,(jj,v) in enumerate(zip(j,m.x[:3])):J.append(jj);rots.append((Ro.from_rotvec(n*m.x[3]).as_matrix() if i_==0 else np.eye(3))@Ro.from_rotvec(x*v).as_matrix())
        e=dist(m.x)*1e3;rep.append((nm,'heights mm',(tip[nm]*1e3).round(1).tolist(),np.degrees(m.x).round().tolist(),'gap mm',round(e.min(),1),round(e[-1],1)))
    for q in rep:print('  wrap',*q)
    return rots,J
