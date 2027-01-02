"""Hook grip on a horizontal bar or door ring (reusable). Frame: X along the bar, Y toward the door, Z up; bar through the origin. -> ring_w2.npz"""
import sys;sys.path[:0]=['/root/s3'];import penhold as ph;from penhold import *
RB=.008;RM=.0555;dr0=np.array([.02,.88,-.47]);Q0=handrot(R,'Right',dr0/np.linalg.norm(dr0),np.array([0,-.47,-.88]))[0]
def tor(p):return np.hypot(np.hypot(p[...,0],p[...,2]-RM)-RM,p[...,1])                 # distance from the middle of the ring's bar
def barz(x):return RM-np.sqrt(np.maximum(RM**2-np.minimum(abs(x),.05)**2,0))
def rots(q):
    o={}
    for i,k in enumerate(NM):f=q[6+i*3:9+i*3];s=(-.253,0,.157,.367)[i]*-.7;o[k]=[rv(x*f[0]+n*s),rv(x*f[1]),rv(x*f[2])]
    o['Thumb']=[rv(q[18:21]),rv(x*.55*q[21]),rv(x*q[22])];return o
def pose(q):return rv(q[3:6])@Q0,np.array([0,-.115,.080])+q[:3]
def cost(q,full=False):
    Q,w=pose(q);r=rots(q);C={k:chain(Q,w,k,r[k]) for k in r};e=0;rr=RB+RF
    for i,k in enumerate(NM):
        P=C[k][0];wt=1. if i<3 else .3
        S=np.concatenate([P[j][None]*(1-t)+P[j+1][None]*t for j in(0,1,2) for t in(0,.2,.4,.6,.8)]+[P[3][None]]);m=tor(S)
        e+=(np.maximum(0,rr-m)/.001).__pow__(2).sum()*.3+(np.maximum(0,S[:,1]-.040)/.002).__pow__(2).sum()*.3
        if i<3:
            M=(P[1]+P[2])/2;bz=barz(M[0]);e+=((m.min()-rr)/.0012)**2*.5
            e+=(max(0,bz+rr-M[2])/.003)**2*.5+(abs(M[1])/.006)**2*.4                      # middle bone lies over the bar
            e+=(max(0,.016-P[3][1])/.003)**2*.5+(max(0,P[3][2]-barz(P[3][0])-.004)/.005)**2*.4      # tip comes down behind it
            e+=(max(0,abs(P[2][0])-.046)/.002)**2*.4
        f=q[6+i*3:9+i*3];e+=30*(np.maximum(0,-f)**2).sum()+30*(np.maximum(0,f-np.array([1.2,1.6,1.1]))**2).sum()+.5*(f[2]-.6*f[1])**2
        if i:g=q[6+(i-1)*3:9+(i-1)*3];e+=1.5*((f-g-.04)**2).sum()
    e+=(C['Middle'][0][2][0]/.008)**2*.3
    T=C['Thumb'][0];t=T[3];i2=C['Index'][0];g=i2[1];e+=((np.linalg.norm(t-g)-.022)/.004)**2*.3+(np.maximum(0,rr-tor(T[1:]))/.001).__pow__(2).sum()*.3
    for j in range(1,3):
        for u in(0,.5,1.):
            s=T[j]*(1-u)+T[j+1]*u
            for v in(0,.5,1.):
                for b in(0,1,2):o=i2[b]*(1-v)+i2[b+1]*v;e+=(max(0,.0155-np.linalg.norm(s-o))/.002)**2*.3
    e+=5*(q[3:6]**2).sum()+.6*(q[18:21]**2).sum()+2*max(0,abs(q[21])-1.2)**2+2*max(0,-q[22])**2+2*max(0,q[22]-1)**2
    return (e,C,Q,w) if full else e
q0=np.zeros(23);q0[6:18]=[.5,1.0,.6]*4;q0[21:23]=[.4,.3]
def run(s):
    g=np.random.default_rng(s);z=q0.copy()
    if s:z+=g.normal(size=23)*np.r_[[.01]*3,[.2]*3,[.15]*12,[.35]*3,.2,.2]
    for _ in range(2):m=minimize(cost,z,method='L-BFGS-B',options=dict(maxiter=160));z=m.x
    return m.fun,m.x
if __name__=='__main__':
    with mp.Pool(2) as p:B=sorted(p.map(run,range(6)),key=lambda t:t[0])
    print('costs',[round(b[0],2) for b in B]);q=B[0][1];e,C,Q,w=cost(q,True);print('q',q.round(2).tolist());print({k:(C[k][0][1:]*1000).round().astype(int).tolist() for k in C},'wrist',w.round(3));r=rots(q)
    np.savez('/root/s3/ring_w2.npz',Q=Q,w=w,J=[j for k in J for j in J[k]],rot=np.array([r[k][i] for k in J for i in range(3)]))
