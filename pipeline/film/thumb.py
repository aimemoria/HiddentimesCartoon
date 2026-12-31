"""Thumb that rests on what the hand holds: finds one relaxed thumb pose whose tip lands on a point given in the held object's frame, and blends it in"""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Ro
def solve(R,L,r,sd,f,M,c,tgt,hand,rad=.0085,keep=()):
    I=R.i;J=[I[f'{sd}HandThumb{k}'] for k in(1,2,3)];l1=L[f:f+1].copy();r1=r[f:f+1];d,a,n=hand.T;x=np.cross(d,n);tv=(R.h[J[2]]-R.h[J[1]])*.9
    def pose(q):
        l=l1.copy();l[0,J[0]]=Ro.from_rotvec(q[:3]).as_matrix();ax=q[5:8]/(np.linalg.norm(q[5:8])+1e-9);l[0,J[1]]=Ro.from_rotvec(ax*q[3]).as_matrix();l[0,J[2]]=Ro.from_rotvec(ax*q[4]).as_matrix();return l
    others=[I[f'{sd}Hand{n_}{k}'] for n_ in('Index','Middle') for k in(1,2,3)]
    def pts(l):D,P=R.fk(l,r1);return np.array([P[0,J[0]],P[0,J[1]],P[0,J[2]],P[0,J[2]]+D[0,J[2]]@tv]),P[0,others]
    def cost(q):
        p,o=pts(pose(q));tl=(p-c)@M;ol=(o-c)@M;e=((tl[3]-tgt)**2).sum()*4e4
        e+=.10*(q[:3]**2).sum()+.25*((q[3]-.45)**2+(q[4]-.35)**2)+5*(max(0,-q[3])**2+max(0,-q[4])**2+max(0,q[3]-.9)**2+max(0,q[4]-.9)**2)
        e+=.05*(np.linalg.norm(q[5:8])-1)**2
        for a_,b_ in((1,2),(2,3)):
            for t in(.3,.6,1.):
                s=tl[a_]*(1-t)+tl[b_]*t;dd=np.linalg.norm(ol-s,axis=1).min();e+=2e4*max(0,.0155-dd)**2
                rr=np.hypot(s[0]+HRc,s[1]);e+=2e4*(max(0,.040+rad-rr)**2 if s[2]<.031+rad else 0)     # stay out of the cup
        return e
    HRc=.082;best=None
    for s0 in(-1,1):
        for ax0 in(x,a,n):
            q0=np.r_[0,0,0,.4,.3,ax0*s0];m=minimize(cost,q0,method='Powell',options=dict(maxiter=6000,xtol=1e-4,ftol=1e-7))
            if best is None or m.fun<best.fun:best=m
    global LAST;LAST=best.fun
    p,_=pts(pose(best.x));print('thumb',sd,'cost',round(best.fun,3),'q',best.x.round(2).tolist(),'tip mm',((p[3]-c)@M*1e3).round(1).tolist(),'joints',((p-c)@M*1e3).round().tolist());l=pose(best.x);return [l[0,j] for j in J],J
def blend(L,rots,J,w):
    L=L.copy();k=np.nonzero(w>1e-4)[0]
    for R_,j in zip(rots,J):
        A=Ro.from_matrix(L[k,j]);B=Ro.from_matrix(R_);L[k,j]=(A*Ro.from_rotvec((A.inv()*B).as_rotvec()*w[k][:,None])).as_matrix()
    return L
