"""Tripod grip on a pen (reusable): finds wrist place, wrist rotation and finger bends so thumb, index and middle finger meet round the shaft and the hand rests on the page. python3 penhold.py -> pen_w2.npz"""
import sys;sys.path[:0]=['/root/s1'];from act import *
from scipy.optimize import minimize
R=rig('w2');I=R.i;hf=handframe(R,'Right');d,a,n=hf.T;x=np.cross(d,n);H=R.h[I['RightHand']];NM=('Index','Middle','Ring','Pinky')
J={k:[I[f'RightHand{k}{j}'] for j in(1,2,3)] for k in('Thumb',)+NM};RF,RP=.0080,.0032
def chain(Q,w,k,rots):
    p=w+Q@(R.h[J[k][0]]-H);A=Q;o=[p]
    for j in range(3):
        A=A@rots[j];nx=(R.h[J[k][j+1]]-R.h[J[k][j]]) if j<2 else (R.h[J[k][2]]-R.h[J[k][1]])*.85;p=p+A@nx;o.append(p)
    return np.array(o),A
rv=lambda v:Ro.from_rotvec(v).as_matrix()
def rots(q):
    o={}
    for i,k in enumerate(NM):
        c=q[6+i*3:9+i*3] if i<2 else None
        if i<2:sp=q[18+i];f=c
        else:g=q[20+i-2];f=(g*.8,g*1.25,g*.75);sp=[None,None,.16,.37][i]*(-1)*.6
        o[k]=[rv(x*f[0]+n*sp),rv(x*f[1]),rv(x*f[2])]
    o['Thumb']=[rv(q[12:15]),rv((x*.55+d*0+a*.0)*q[15]+n*0),rv(x*q[16])];return o
pen=np.array([-.52,-.32,.80]);pen/=np.linalg.norm(pen);Q0=handrot(R,'Right',np.array([.80,.30,-.42]),np.array([-.30,.62,-.72]))[0]
def seg(p,s):return p-s*pen
def setup(q):Q=rv(q[3:6])@Q0;w=np.array([-.115,-.085,.055])+q[:3];return Q,w
def cost(q,full=False):
    Q,w=setup(q);r=rots(q);C={k:chain(Q,w,k,r[k]) for k in r};e=0;T={k:v[0][3] for k,v in C.items()}
    di=lambda p:(p@pen,p-pen*(p@pen));rr=RF+RP;ang={}
    for k,s0 in(('Index',.036),('Thumb',.041),('Middle',.030)):
        s,v=di(T[k]);m=np.linalg.norm(v);ang[k]=v/m;e+=((m-rr)/.001)**2*.6+((s-s0)/.004)**2*.4
    for u,v,g in(('Index','Thumb',2.2),('Index','Middle',1.75)):e+=((np.arccos(np.clip(ang[u]@ang[v],-1,1))-g)/.25)**2*.5
    s,v=di(C['Index'][0][0]);e+=((np.linalg.norm(v)-.017)/.004)**2*.4                     # the shaft lies against the root of the index finger
    for k in('Index','Thumb','Middle'):                                                    # shaft passes no bone
        for i in range(3):
            for t in(.25,.6):s,v=di(C[k][0][i]*(1-t)+C[k][0][i+1]*t);e+=(max(0,rr*.95-np.linalg.norm(v))/.001)**2*.4
    P=np.concatenate([C[k][0] for k in C]);e+=((np.maximum(0,RF-P[:,2])/.001)**2).sum()*.4
    heel=w+Q@(a*-.026+n*.012);e+=((heel[2]-.016)/.004)**2*.5;pk=C['Pinky'][0][3];e+=((pk[2]-.010)/.004)**2*.4
    ks=list(C)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)):
            A=C[ks[i]][0];B=C[ks[j]][0]
            for t in(0,.33,.66):
                for u in(0,.33,.66):
                    X=(A[1:3]*(1-t)+A[2:4]*t);Y=(B[1:3]*(1-u)+B[2:4]*u);D=np.linalg.norm(X[:,None]-Y[None],axis=2);e+=((np.maximum(0,.0150-D)/.002)**2).sum()*.3
    f=np.r_[q[6:12],q[16]];e+=30*(np.maximum(0,.05-f)**2).sum()+30*(np.maximum(0,f-1.35)**2).sum()+30*(np.maximum(0,-f[[2,5]])**2).sum()+.6*((q[8]-.35)**2+(q[11]-.45)**2)+6*max(0,q[8]-.7)**2+6*max(0,q[11]-.8)**2
    e+=.8*(q[3:6]**2).sum()+.5*(q[12:15]**2).sum()+3*max(0,abs(q[15])-.9)**2+1.5*(q[18:20]**2).sum()+2*((q[20]-.85)**2+(q[21]-.95)**2)
    return (e,C,T,ang,Q,w) if full else e
q0=np.zeros(22);q0[6:12]=[.55,.75,.35,.65,.9,.45];q0[15:17]=[.3,.3];q0[20:22]=[.85,.95];best=None
import multiprocessing as mp
def run(s):
    g=np.random.default_rng(s);z=q0.copy()
    if s:z[12:15]+=g.normal(size=3)*.35;z[3:6]+=g.normal(size=3)*.15;z[6:12]+=g.normal(size=6)*.15
    for _ in range(2):
        m=minimize(cost,z,method='L-BFGS-B',options=dict(maxiter=250));z=m.x
    return m.fun,m.x
if __name__=='__main__':
    with mp.Pool(2) as p:B=sorted(p.map(run,range(8)),key=lambda t:t[0])
    print('costs',[round(b[0],2) for b in B]);q=B[0][1];e,C,T,ang,Q,w=cost(q,True);print('q',q.round(2).tolist());print('tips s,r mm',{k:(round(T[k]@pen*1000),round(np.linalg.norm(T[k]-pen*(T[k]@pen))*1000,1),round(T[k][2]*1000)) for k in T},'wrist',w.round(3))
    r=rots(q);np.savez('/root/s1/pen_w2.npz',Q=Q,w=w,pen=pen,J=[j for k in J for j in J[k]],rot=np.array([r[k][i] for k in J for i in range(3)]))
