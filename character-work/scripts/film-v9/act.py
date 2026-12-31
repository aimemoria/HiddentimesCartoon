"""Acting toolkit: every performance is built from the same reusable pieces (breath, weight, gaze, hands, contact)."""
from base import *
from scipy.interpolate import PchipInterpolator as Pch
class Act:
    def __init__(s,R,NF,seed=0):s.R=R;s.NF=NF;s.fr=np.arange(NF);s.tt=s.fr/24.;s.seed=seed;s.I=R.i
    def noise(s,a,p,k):
        q=np.random.default_rng(k+s.seed).normal(size=s.NF+8*int(p)+40);q=gf(q,p)[4*int(p)+20:][:s.NF];return a*q/q.std()
    def n3(s,a,p,k):return np.stack([s.noise(a if np.isscalar(a) else a[j],p+2*j,k+j) for j in range(3)],1)
    def spl(s,ks,sm=1.6):
        k=np.array([q[0] for q in ks],float);v=np.array([q[1] for q in ks],float);y=Pch(k,v,axis=0)(np.clip(s.fr,k[0],k[-1]));return gf(y,sm,axis=0,mode='nearest')
    def steps(s,ks,d=3):
        y=np.repeat(np.array([ks[0][1]],float),s.NF,0)
        for f1,v in ks[1:]:u=ss((s.fr-f1)/float(d))[:,None];y=y*(1-u)+np.array(v,float)*u
        return y
    def fk(s,L,r):return s.R.fk(L,r)
    def ax(s,L,b,k=(1.,0,0)):return np.einsum('fij,j->fi',s.R.fk(L,np.zeros((len(L),3)))[0][:,s.I[b]],np.array(k,float))
    def pitch(s,L,b,a):return add(s.R,L,b,s.ax(L,b)*np.asarray(a)[:,None])         # + bends forward
    def breathe(s,L,rate,amp):
        ph=np.cumsum(rate)/24*2*np.pi;br=(np.sin(ph)+.25*np.sin(2*ph-.6))*amp;L=s.pitch(L,'Spine1',-.012*br+s.noise(.009,17,5));L=add(s.R,L,'Spine1',s.ax(L,'Spine1',(0,-1.,0))*s.noise(.010,19,6)[:,None]+np.array([0,0,1.])*s.noise(.013,22,7)[:,None])
        for q,k in(('Left',1),('Right',-1)):L=add(s.R,L,q+'Shoulder',s.ax(L,'Spine2',(0,-1.,0))*(-k*(.016*br+s.noise(.009,18,8+k)))[:,None])
        return L,br,ph
    def upright(s,L,r,w,share=.75,free=.035):   # nobody leans sideways without a reason: only a small sway is left in the back
        D,P=s.R.fk(L,r);c=s.I['Spine2'];x=gf(np.arcsin(np.clip((D[:,c]@np.array([1.,0,0]))[:,2],-1,1)),2.);k=np.sign(x)*np.maximum(np.abs(x)-free,0)*share*w;fz=D[:,c]@np.array([0,-1.,0]);fz[:,2]=0;fz/=np.linalg.norm(fz,axis=1)[:,None]
        for b,q in(('Spine',.4),('Spine1',.35),('Spine2',.25)):L=add(s.R,L,b,-fz*(k*q)[:,None])
        return L
    def look(s,L,r,tgt,w,torso=.24,lag=5,maxyaw=1.25,sm=3.,level=.38):   # head follows the eyes, chest follows the head a moment later, head stays level
        R=s.R;D,P=R.fk(L,r);h=s.I['Head'];c=s.I['Spine2'];e=P[:,h]+np.einsum('fij,j->fi',D[:,h],np.array([0,-.09,.10]));f=lambda M:np.einsum('fij,j->fi',M,np.array([0,-1.,0]));Y=lambda v:np.unwrap(np.arctan2(v[:,0],-v[:,1]));pit=lambda v:np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]));wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
        v=f(D[:,h]);cy=Y(f(D[:,c]));an=wrap(Y(tgt-e)-cy);an=an*(1-ss((np.abs(an)-1.9)/1.0));gy=cy+maxyaw*np.tanh(gf(an,2)/maxyaw);dy=gf(wrap(gy-Y(v))*w,sm);pc=gf(pit(f(D[:,c])),2);free=pit(tgt-e)-pc;free=np.where(free>0,.34*np.tanh(free/.34),.62*np.tanh(free/.62));dp=gf((np.clip(pc+free,-1.35,.42)-pit(v))*w,sm)   # the neck can only turn so far from the chest: when the back bends, the head goes with it (the owner, Dec 30)
        late=gf(np.interp(s.fr-lag,s.fr,dy),4)*torso;z=np.array([0,0,1.])
        L=add(R,L,'Spine1',z*late[:,None]*.45);L=add(R,L,'Spine2',z*late[:,None]*.55);sx=np.stack([np.cos(gy),np.sin(gy),0*gy],1);rot=z*(dy-late)[:,None]-sx*-1*0-sx*0
        rot=z*(dy-late)[:,None]+sx*(-dp)[:,None];L=add(R,L,'Neck',rot*.42);L=add(R,L,'Head',rot*.58)
        lv=level+.36*(1-ss((-pc-.22)/.30))        # upright: the head stays nearly level; bending: it goes with the back
        for _ in range(2):
            D,_p=R.fk(L,r);x=D[:,h]@np.array([1.,0,0]);fz=D[:,h]@np.array([0,-1.,0]);er=(gf(np.arcsin(np.clip(x[:,2],-1,1)),2.)-gf(np.gradient(gy),4)*.8)*lv;L=add(R,L,'Neck',-fz*(er*.4)[:,None]);L=add(R,L,'Head',-fz*(er*.6)[:,None])
        return L
    def wob(s,Rm,a):return np.einsum('fij,fjk->fik',Ro.from_rotvec(a).as_matrix(),Rm)
    def tile(s,M):return np.repeat(M,s.NF,0) if len(M)==1 else M
    def arm(s,L,r,sd,tgt,Rm,pole,w):   # hand (wrist) to a place, with orientation
        return ik(s.R,L,r,sd+'Arm',sd+'ForeArm',sd+'Hand',tgt,Rm,pole=pole,w=w)
    def grip(s,sd,Rm,pt,a,b,c):   # wrist position that puts the palm point (a along fingers, b to index, c out of palm) on pt
        return pt-np.einsum('fij,j->fi',Rm,handframe(s.R,sd)@np.array([a,b,c]))
    def drag(s,L,r,sd,w,k=.20,seed=30):
        D,P=s.R.fk(L,r);h=s.I[sd+'Hand'];v=gf(np.gradient(P[:,h],axis=0)*24,2,axis=0);v=np.stack([np.interp(s.fr-2.,s.fr,v[:,j]) for j in range(3)],1);d=np.einsum('fij,j->fi',D[:,h],handframe(s.R,sd)[:,0]);a=np.cross(d,-v)*k;a*=(np.tanh(np.linalg.norm(a,axis=1)/.45)*.45/(np.linalg.norm(a,axis=1)+1e-9))[:,None];a+=s.n3(.045,13,seed);return add(s.R,L,sd+'Hand',a*w[:,None]),np.linalg.norm(v,axis=1)
    def fingers(s,L,sd,c,thumb,sp=-.05,seed=50,J=(.80,1.25,.75),thumbin=0.):
        d,a,n=handframe(s.R,sd).T;x=np.cross(d,n);L=L.copy();c=np.broadcast_to(c,(s.NF,4));thumbin=np.broadcast_to(np.asarray(thumbin,float),(s.NF,))
        for k,nm in enumerate(('Index','Middle','Ring','Pinky')):
            q=gf(c[:,k],1.2)+s.noise(.022,10+2*k,seed+k)
            for j,m in enumerate(J):
                rv=x*(np.maximum(q,-.05)*m)[:,None]
                if j==0:rv=rv+n*(np.radians((-11.5,0.,6.5,16.)[k])*(-1 if sd=='Right' else 1)*(1-.5*np.clip(q,0,1)))[:,None]   # resting fingers lie together, not fanned
                L[:,s.I[f'{sd}Hand{nm}{j+1}']]=Ro.from_rotvec(rv).as_matrix()
        t=gf(np.broadcast_to(thumb,(s.NF,)).astype(float),1.2)+s.noise(.03,14,seed+6)
        for j,(m1,m2) in enumerate(((.33,.35),(.30,0.),(.36,0.))):L[:,s.I[f'{sd}HandThumb{j+1}']]=Ro.from_rotvec((x*m1+d*(m2 if sd=='Right' else -m2)*-1)*t[:,None]+(n*thumbin[:,None]*(.5 if j==0 else 0)*(1 if sd=='Right' else -1))).as_matrix()
        return L
REL=np.array([.14,.18,.23,.28]);LIMP=np.array([.12,.15,.19,.24]);FLAT=np.array([.03,.02,.03,.06]);WRAP=np.array([.95,1.05,1.12,1.18]);OPEN=np.array([.17,.19,.24,.30])   # the owner, Dec 30: resting fingers almost straight
def orient(d,n):return np.atleast_2d(d).astype(float),np.atleast_2d(n).astype(float)
