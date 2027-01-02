"""Hand on a cup's handle: moves the hand a little and closes each finger until two fingers go through the loop and lie on the bar, never in it, in the cup or in the table."""
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Ro
HX,HZ,HRm,HRr=.049,.050,.026,.0062                    # loop: centre from the cup axis, height, big and small radius
def solve(R,L,r,sd,f,mug,M,hand,cr=.041,top=.094,fr=(.0078,.0080,.0076,.0066),inside=(0,1)):
    I=R.i;d,a,n=hand.T;x=np.cross(d,n);N=('Index','Middle','Ring','Pinky');J=[[I[f'{sd}Hand{q}{k}'] for k in(1,2,3)] for q in N];wr=I[sd+'Hand'];T=[R.tail[j[2]]-R.h[j[2]] for j in J];T0=[]
    q0=[]
    for j in J:q0+=[float(np.clip(Ro.from_matrix(L[f,k]).as_rotvec()@x,0,1.6)) for k in j]
    q0=np.array(q0);t=np.linspace(0,1,9)[:,None]
    side=[Ro.from_rotvec(n*(np.radians((-11.5,0.,6.5,16.)[k])*(-1 if sd=='Right' else 1)*.5)) for k in range(4)]
    def pts(q):
        l=L[f:f+1].copy()
        for k in range(4):
            for m in range(3):l[0,J[k][m]]=((side[k] if m==0 else Ro.identity())*Ro.from_rotvec(x*q[3+3*k+m])).as_matrix()
        D,P=R.fk(l,r[f:f+1]);o=[]
        for k in range(4):
            c=np.array([P[0,m] for m in J[k]]+[P[0,J[k][2]]+D[0,J[k][2]]@T[k]]);o.append(np.concatenate([c[i]*(1-t)+c[i+1]*t for i in range(3)]))
        p=(np.array(o)-mug)@M;c0=p[:,0].mean(0);return (p-c0)@Ro.from_rotvec(q[15:18]).as_matrix().T+c0+q[:3],l
    def torus(p):return np.hypot(np.hypot(p[...,0]-HX,p[...,2]-HZ)-HRm,p[...,1])-HRr
    def cup(p):
        dr=np.hypot(p[...,0],p[...,1])-cr;dz=p[...,2]-top;return np.where(dz>0,np.hypot(np.maximum(dr,0),dz),dr)
    def parts(q):
        p,_=pts(q);rr=np.array(fr)[:,None];return p,torus(p)-rr,cup(p)-rr,p[...,2]-rr
    def cost(q):
        p,g,c,z=parts(q);e=6e4*((np.minimum(g,0)**2).sum()+(np.minimum(c,0)**2).sum()+(np.minimum(z-.001,0)**2).sum())
        for k in inside:
            y=p[k,:,1];s=np.nonzero(np.diff(np.sign(y)))[0]
            if len(s):
                i=s[0];w=y[i]/(y[i]-y[i+1]);pc=p[k,i]*(1-w)+p[k,i+1]*w;e+=2e4*max(0,np.hypot(pc[0]-HX-.004,pc[2]-HZ)-(HRm-HRr-fr[k]))**2+4e3*max(0,abs(pc[0]-.0575)-.004)**2
            else:e+=5+100*abs(y[-1])
            e+=1.2e4*max(0,g[k].min())**2
        for k in range(4):
            if k not in inside:
                e+=2e3*max(0,(g[k].min()))**2
                y=p[k,:,1];s=np.nonzero(np.diff(np.sign(y)))[0]
                for i in s:
                    if np.hypot(p[k,i,0]-HX,p[k,i,2]-HZ)<HRm:e+=4
        for k in range(3):e+=6e4*max(0,fr[k]+fr[k+1]-.0015-np.linalg.norm(p[k][:,None]-p[k+1][None],axis=2).min())**2
        c_=q[3:15].reshape(4,3);e+=.03*((c_-[[.75,1.0,.5],[.75,1.0,.5],[.9,1.1,.6],[.95,1.1,.6]])**2).sum()+20*(np.minimum(c_,0)**2).sum()+8*(np.maximum(c_-[1.45,1.7,1.0],0)**2).sum()+.05*(np.diff(c_,axis=0)**2).sum()
        return e+40*(q[:3]**2).sum()+.35*(q[15:18]**2).sum()
    best=None
    for dx in(-.006,-.018,-.028):
        for dz in(-.014,0,.012):
            q=np.r_[dx,0,dz,np.maximum(q0,.5),0,0,0]
            for _ in range(2):m=minimize(cost,q,method='Powell',options=dict(maxiter=14,xtol=1e-3,ftol=1e-5));q=m.x
            if best is None or m.fun<best.fun:best=m
    best=minimize(cost,best.x,method='Powell',options=dict(maxiter=60,xtol=1e-4,ftol=1e-7));p,g,c,z=parts(best.x);_,l=pts(best.x)
    print('HANDLE cost',round(best.fun,3),'hand moved mm',(best.x[:3]*1e3).round(1).tolist(),'to handle',(g.min(1)*1e3).round(1).tolist(),'to cup',(c.min(1)*1e3).round(1).tolist(),'to table',(z.min(1)*1e3).round(1).tolist(),'bends',np.degrees(best.x[3:15]).round().tolist(),'hand turned',np.degrees(best.x[15:]).round().tolist())
    k=[m for j in J for m in j];return np.r_[best.x[:3],best.x[15:18]],[l[0,m] for m in k],k
if __name__=='__main__':
    import sys;sys.path[:0]=['/root/s3'];from drive import *;from act import handframe
    z=np.load('/root/s3/props.npz');R=rig('i3');d=np.load('/root/s3/i3_perf.npz');Dd,Pp=R.fk(d['L'][100:101],d['r'][100:101]);kn=((Pp[0,[R.i[f'RightHand{q}1'] for q in('Index','Middle','Ring','Pinky')]]-z['mug'][100])@z['MM'][100]).mean(0);wr=(Pp[0,R.i['RightHand']]-z['mug'][100])@z['MM'][100];o,rot,k=solve(R,d['L'],d['r'],'Right',100,z['mug'][100],z['MM'][100],handframe(R,'Right'),inside=eval(sys.argv[1]));np.savez('/root/s3/handle_%d.npz'%len(eval(sys.argv[1])),o=o,kn=kn,wr=wr,rot=np.array(rot),k=k)
