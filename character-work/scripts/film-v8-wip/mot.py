# Motion toolkit: recorded CMU motion -> our rig, joining, path bending, contact locking. z up, metres, 24 fps
import numpy as np,sys
sys.path.insert(0,'/root/d7')
from bvh import load
from scipy.spatial.transform import Rotation as Ro,Slerp
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
MAP={'Hips':'Hips','Spine':'LowerBack','Spine1':'Spine','Spine2':'Spine1','Neck':'Neck1','Head':'Head','LeftShoulder':'LeftShoulder','LeftArm':'LeftArm','LeftForeArm':'LeftForeArm','LeftHand':'LeftHand','RightShoulder':'RightShoulder','RightArm':'RightArm','RightForeArm':'RightForeArm','RightHand':'RightHand','LeftUpLeg':'LeftUpLeg','LeftLeg':'LeftLeg','LeftFoot':'LeftFoot','LeftToeBase':'LeftToeBase','RightUpLeg':'RightUpLeg','RightLeg':'RightLeg','RightFoot':'RightFoot','RightToeBase':'RightToeBase'}
CH={'LeftArm':'LeftForeArm','LeftForeArm':'LeftHand','RightArm':'RightForeArm','RightForeArm':'RightHand','LeftUpLeg':'LeftLeg','LeftLeg':'LeftFoot','RightUpLeg':'RightLeg','RightLeg':'RightFoot'}
def rmin(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);s=np.linalg.norm(v)
    return np.eye(3) if s<1e-8 else Ro.from_rotvec(v/s*np.arctan2(s,a@b)).as_matrix()
def rz(a):
    c,s=np.cos(a),np.sin(a);z=np.zeros_like(c);o=np.ones_like(c);return np.moveaxis(np.array([[c,-s,z],[s,c,z],[z,z,o]]),(0,1),(-2,-1))
class Rig:
    def __init__(s,f):
        d=np.load(f,allow_pickle=True);s.n=[str(x) for x in d['n']];s.par=d['par'];s.M=d['M'];s.h=d['M'][:,:3,3];s.i={k:j for j,k in enumerate(s.n)};s.tail=d['tail'];s.V=d['V']
    def fk(s,L,root):
        F,B=L.shape[:2];D=np.zeros_like(L);P=np.zeros((F,B,3))
        for b in range(B):
            p=s.par[b]
            if p<0:D[:,b]=L[:,b];P[:,b]=root
            else:D[:,b]=D[:,p]@L[:,b];P[:,b]=P[:,p]+np.einsum('fij,j->fi',D[:,p],s.h[b]-s.h[p])
        return D,P
    def loc(s,D):
        L=D.copy()
        for b in range(D.shape[1]):
            if s.par[b]>=0:L[:,b]=np.swapaxes(D[:,s.par[b]],1,2)@D[:,b]
        return L
    def clip(s,name,a=0,b=None,mirror=False):
        m=load(f'/root/bl/bvh/{name}.bvh',5);n=m['n'];R=C@m['R']@C.T;P=m['P']@C.T
        F=len(P);D=np.tile(np.eye(3),(F,len(s.n),1,1))
        for t,q in MAP.items():
            j=n.index(q);A=np.eye(3)
            k=t if t in CH else {'LeftHand':'LeftForeArm','RightHand':'RightForeArm'}.get(t)
            if k:A=rmin(s.h[s.i[CH[k]]]-s.h[s.i[k]],P[0,n.index(MAP[CH[k]])]-P[0,n.index(MAP[k])])
            D[:,s.i[t]]=R[:,j]@R[0,j].T@A
        for j,k in enumerate(s.n):
            if k not in MAP and s.par[j]>=0:D[:,j]=D[:,s.par[j]]
        q=lambda x:P[0,n.index(x)]
        legs=np.linalg.norm(q('LeftUpLeg')-q('LeftLeg'))+np.linalg.norm(q('LeftLeg')-q('LeftFoot'));I=s.i;legt=np.linalg.norm(s.h[I['LeftUpLeg']]-s.h[I['LeftLeg']])+np.linalg.norm(s.h[I['LeftLeg']]-s.h[I['LeftFoot']])
        sc=legt/legs;root=P[:,0]*sc
        sl=slice(a+1,None if b is None else b+1);L=s.loc(D)[sl];root=root[sl].copy()
        # floor: lowest ankle of the clip sits at rest ankle height
        _,Pp=s.fk(L,root);lo=np.percentile(np.minimum(Pp[:,I['LeftFoot'],2],Pp[:,I['RightFoot'],2]),8);root[:,2]+=s.h[I['LeftFoot'],2]+.004-lo
        return L,root
def yaw(L):  # heading of the hips, 0 = facing -y, positive = left
    f=L[:,0]@np.array([0,-1.,0]);return np.unwrap(np.arctan2(f[:,0],-f[:,1]))
def turn(L,root,a,piv):
    a=np.broadcast_to(a,(len(L),)).astype(float);Z=rz(a);L=L.copy();L[:,0]=Z@L[:,0];return L,np.einsum('fij,fj->fi',Z,root-piv)+piv
def place(L,root,xy,yw,f=0):
    a=yw-yaw(L)[f];L,root=turn(L,root,a,root[f]*[1,1,0]);root=root.copy();root[:,:2]+=np.array(xy)-root[f,:2];return L,root
def slerp(A,B,w):  # A,B (...,3,3), w broadcast over leading
    r=Ro.from_matrix((np.swapaxes(A,-1,-2)@B).reshape(-1,3,3)).as_rotvec();w=np.broadcast_to(w,A.shape[:-2]).reshape(-1,1)
    return A@Ro.from_rotvec(r*w).as_matrix().reshape(A.shape)
def ss(x):x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def join(A,B,n):  # crossfade last n frames of A with first n of B (already placed)
    La,ra=A;Lb,rb=B;w=ss((np.arange(n)+1)/(n+1));L=slerp(La[-n:],Lb[:n],w[:,None]);r=ra[-n:]*(1-w[:,None])+rb[:n]*w[:,None]
    return np.concatenate([La[:-n],L,Lb[n:]]),np.concatenate([ra[:-n],r,rb[n:]])
def cost(rig,A,B):
    # pose+velocity distance between all frames, heading removed
    def feat(L,r):
        Z=rz(-yaw(L));L=L.copy();L[:,0]=Z@L[:,0];rr=r.copy();rr[:,:2]=0;_,P=rig.fk(L,rr);J=[rig.i[k] for k in('LeftFoot','RightFoot','LeftToeBase','RightToeBase','LeftLeg','RightLeg','LeftHand','RightHand','Head','Spine2')];P=P[:,J];v=np.gradient(P,axis=0)*24
        vr=np.einsum('fij,fj->fi',Z,np.gradient(r,axis=0)*24)
        return np.concatenate([P.reshape(len(P),-1)*1.5,v.reshape(len(P),-1)*.25,vr*.8],1)
    a,b=feat(*A),feat(*B);return np.sqrt(((a[:,None]-b[None])**2).sum(-1))
def path(L,root,psi):  # bend the walked path by extra heading psi(f); keeps recorded steps
    d=np.diff(root,axis=0,prepend=root[:1]);Z=rz(psi);r=np.cumsum(np.einsum('fij,fj->fi',Z,d),0);r[:,:2]+=root[0,:2];r[:,2]=root[:,2];L=L.copy();L[:,0]=Z@L[:,0];return L,r
def ik(rig,L,root,up,lo,en,tgt,Ren=None,pole=None,w=None):
    # analytic two-bone limb: put joint `en` at tgt (F,3); keep the recorded bend plane (or pole dir); optional end orientation (delta-from-rest world)
    I=rig.i;D,P=rig.fk(L,root);u,l,e=I[up],I[lo],I[en];F=len(L);w=np.ones(F) if w is None else w
    a=np.linalg.norm(rig.h[l]-rig.h[u]);b=np.linalg.norm(rig.h[e]-rig.h[l])
    t=P[:,e]*(1-w[:,None])+tgt*w[:,None];s=P[:,u];d=t-s;n=np.linalg.norm(d,axis=1);T_=a+b;q_=n/T_;n2=np.maximum(np.where(q_>.965,.965+.03*np.tanh((q_-.965)/.03),q_)*T_,abs(a-b)+.01);dh=d/n[:,None]
    k0=P[:,l]-s;kp=k0-(k0*dh).sum(1)[:,None]*dh
    if up.endswith('UpLeg'):   # a knee always bends the way the foot points, also when the recording has the leg dead straight
        ff=np.einsum('fij,j->fi',Ren if Ren is not None else D[:,e],np.array([0,-1.,0]));kp=kp+.035*ff
    if pole is not None:
        pp=np.broadcast_to(pole,(F,3));pp=pp-(pp*dh).sum(1)[:,None]*dh;kp=kp/(a*.35)*(1-w[:,None])+pp*w[:,None]
    from scipy.ndimage import gaussian_filter1d
    kp=gaussian_filter1d(kp,2.6,axis=0);kp=kp-(kp*dh).sum(1)[:,None]*dh;kp/=np.linalg.norm(kp,axis=1)[:,None]+1e-9
    ca=np.clip((a*a+n2*n2-b*b)/(2*a*n2),-1,1);kn=s+dh*(a*ca)[:,None]+kp*(a*np.sqrt(1-ca*ca))[:,None];en2=s+dh*n2[:,None]
    D2=D.copy()
    for f in range(F):
        D2[f,u]=rmin(P[f,l]-s[f],kn[f]-s[f])@D[f,u];v=D2[f,u]@(D[f,u].T@(P[f,e]-P[f,l]));  D2[f,l]=rmin(D[f,l]@(rig.h[e]-rig.h[l]),en2[f]-kn[f])@D[f,l]
        D2[f,e]=D[f,e]
    if Ren is not None:D2[:,e]=slerp(D[:,e],Ren,w)
    # children of the end keep their local pose
    out=L.copy();p=rig.par
    out[:,u]=np.swapaxes(D[:,p[u]],1,2)@D2[:,u];out[:,l]=np.swapaxes(D2[:,u],1,2)@D2[:,l];out[:,e]=np.swapaxes(D2[:,l],1,2)@D2[:,e]
    return out,n-n2
def contacts(rig,L,root,vt=.32,ht=.035,mn=4):
    _,P=rig.fk(L,root);out={}
    for s in('Left','Right'):
        q=P[:,rig.i[s+'ToeBase']];v=np.linalg.norm(np.gradient(q,axis=0),axis=1)*24;c=(v<vt)&(q[:,2]<rig.h[rig.i[s+'ToeBase'],2]+ht)
        iv=[];f=0
        while f<len(c):
            if c[f]:
                g=f
                while g+1<len(c) and (c[g+1] or (g+2<len(c) and c[g+2])):g+=1
                if g-f+1>=mn:iv.append([f,g])
                f=g+1
            else:f+=1
        out[s]=iv
    return out
def lockfeet(rig,L,root,cons,bl=5,extra=0.0,swing={}):
    # ball of the foot stays put for the whole contact; heading frozen; heel may lift; nothing under the floor
    I=rig.i;D,P=rig.fk(L,root);F=len(L);info={}
    for s in('Left','Right'):
        fo,to=I[s+'Foot'],I[s+'ToeBase'];ball0=rig.h[to]-rig.h[fo];Rf=D[:,fo].copy();ball=P[:,fo]+np.einsum('fij,j->fi',Rf,ball0)
        yaws=np.unwrap(np.arctan2(*(np.einsum('fij,j->fi',Rf,np.array([0,-1.,0]))[:,:2]*[1,-1]).T));dy=np.zeros(F);dp=np.zeros((F,2));W=np.zeros(F)
        keys=[]
        for q in cons[s]:
            a,b=q[:2];m=slice(a+(b-a)//4,b-(b-a)//4+1);c=np.median(ball[m,:2],0);yc=np.median(yaws[m])
            if len(q)>2:c=np.array(q[2],float);yc=q[3]+2*np.pi*np.round((yc-q[3])/(2*np.pi))
            keys.append((a,b,c,yc));dp[a:b+1]=c-ball[a:b+1,:2];dy[a:b+1]=yc-yaws[a:b+1]
        # between contacts: ease the correction from one to the next
        seg=[(-1,-1)]+[(a,b) for a,b,_,_ in keys]+[(F,F)]
        for (a0,b0),(a1,b1) in zip(seg[:-1],seg[1:]):
            g=np.arange(max(b0+1,0),min(a1,F))
            if not len(g):continue
            p0=dp[b0] if b0>=0 else dp[min(a1,F-1)];p1=dp[a1] if a1<F else p0;y0=dy[b0] if b0>=0 else dy[min(a1,F-1)];y1=dy[a1] if a1<F else y0
            if b0<0 and a1>=F:continue
            w=ss((g-g[0]+1)/(len(g)+1));dp[g]=p0*(1-w[:,None])+p1*w[:,None];dy[g]=y0*(1-w)+y1*w
        Rf=rz(dy)@Rf;tb=ball.copy();tb[:,:2]+=dp
        # keep sole above floor: heel, ball, toe tip
        heel=np.array([0,.055,-rig.h[fo][2]]);toe=rig.tail[to]-rig.h[fo];toe=np.array([toe[0],toe[1],-rig.h[fo][2]]);bs=np.array([ball0[0],ball0[1],-rig.h[fo][2]])
        zs=[];
        for a,b,c,yc in keys:   # in contact: remove sideways roll of the sole
            pass
        an=tb-np.einsum('fij,j->fi',Rf,ball0)
        low=np.min([an[:,2]+np.einsum('fij,j->fi',Rf,q)[:,2] for q in(heel,bs,toe*.85)],0)
        inC=np.zeros(F)
        for a,b,_,_ in keys:inC[a:b+1]=1
        k=np.ones(5)/5;sm=np.convolve(np.pad(inC,2,mode='edge'),k,'valid')
        lift=np.where(low<0,-low,-low*sm);lift=np.convolve(np.pad(lift,1,mode='edge'),[.25,.5,.25],'valid');lift=np.maximum(lift,-low)
        an[:,2]+=lift+extra
        for a,b,h in swing.get(s,[]):g=np.arange(a,b+1);an[g,2]+=h*np.sin(np.clip(np.pi*(g-a)/(b-a),0,np.pi)).clip(0)**1.5;Rf[g]=Ro.from_rotvec(np.cross(np.einsum('fij,j->fi',Rf[g],np.array([0,-1.,0])),[0,0,1.])*(-.18*np.sin(2*np.pi*(g-a)/(b-a)))[:,None]).as_matrix()@Rf[g]
        L,ov=ik(rig,L,root,s+'UpLeg',s+'Leg',s+'Foot',an,Rf);info[s]=(an,Rf,keys);info['over']=np.maximum(info.get('over',0),ov)
    return L,info

def add(rig,L,bone,rv):  # turn one joint by a world rotation vector per frame; everything above follows
    D,_=rig.fk(L,np.zeros((len(L),3)));b=rig.i[bone];p=rig.par[b];Q=Ro.from_rotvec(rv).as_matrix();L=L.copy();L[:,b]=(np.swapaxes(D[:,p],1,2)@Q@D[:,b]) if p>=0 else Q@D[:,b];return L
def env(f,ks):  # smooth curve through (frame,value) keys
    k=np.array([q[0] for q in ks],float);v=np.array([q[1] for q in ks],float);f=np.asarray(f,float);i=np.clip(np.searchsorted(k,f,side='right')-1,0,len(k)-2);w=ss((f-k[i])/(k[i+1]-k[i]));w=w if v.ndim==1 else w[:,None];return v[i]*(1-w)+v[i+1]*w
def handframe(rig,s):
    I=rig.i;h=rig.h;H=s+'Hand';d=h[I[H+'Middle1']]-h[I[H]];a=h[I[H+'Index1']]-h[I[H+'Pinky1']];d/=np.linalg.norm(d);a-=a@d*d;a/=np.linalg.norm(a);n=np.cross(d,a)*(1 if s=='Left' else -1);return np.stack([d,a,n],1)
def handrot(rig,s,d,n):  # world delta that points the fingers along d with the palm facing n (F,3 each)
    d=np.atleast_2d(d).astype(float);n=np.broadcast_to(np.atleast_2d(n).astype(float),d.shape);d=d/np.linalg.norm(d,axis=1)[:,None];n=n-(n*d).sum(1)[:,None]*d;n=n/np.linalg.norm(n,axis=1)[:,None];a=np.cross(n,d)*(1 if s=='Left' else -1);return np.stack([d,a,n],2)@handframe(rig,s).T
def fingers(rig,L,s,c,thumb=None,spread=None):  # c (F,4 fingers) curl 0..1 or scalar curve
    d,a,n=handframe(rig,s).T;ax=np.cross(d,n);F=len(L);L=L.copy();c=np.broadcast_to(np.asarray(c,float).reshape(F,-1),(F,4))
    for k,nm in enumerate(('Index','Middle','Ring','Pinky')):
        for j,m in enumerate((1.05,1.35,.9)):L[:,rig.i[f'{s}Hand{nm}{j+1}']]=Ro.from_rotvec(ax*(c[:,k]*m)[:,None]).as_matrix()
    if thumb is not None:
        th=np.broadcast_to(np.asarray(thumb,float),(F,))
        for j,(m1,m2) in enumerate(((.55,.35),(.5,.0),(.6,0.))):
            L[:,rig.i[f'{s}HandThumb{j+1}']]=Ro.from_rotvec((ax*m1*.6+d*(m2 if s=='Right' else -m2)*-1)*th[:,None]).as_matrix()
    return L
def lookat(rig,L,root,tgt,w,neck=.35,maxyaw=1.15):
    D,P=rig.fk(L,root);h=rig.i['Head'];c=rig.i['Spine2'];e=P[:,h]+np.einsum('fij,j->fi',D[:,h],np.array([0,-.09,.10]))
    f=lambda M:np.einsum('fij,j->fi',M,np.array([0,-1.,0]));t=tgt-e;Y=lambda v:np.arctan2(v[:,0],-v[:,1]);wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi;pit=lambda v:np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))
    cy=Y(f(D[:,c]));gy=cy+np.clip(wrap(Y(t)-cy),-maxyaw,maxyaw);dy=wrap(gy-Y(f(D[:,h])))*w;v=f(D[:,h]);dp=(np.clip(pit(t),-.7,.45)-pit(v))*w
    side=np.stack([np.cos(gy),np.sin(gy),0*gy],1)
    r=np.array([0,0,1.])*dy[:,None]+side*-dp[:,None]
    # neck takes a share first, head the rest
    L=add(rig,L,'Neck',r*neck);L=add(rig,L,'Head',r*(1-neck));return L

def lockfeet2(rig,L,root,cons,**k):   # same, but bends the knees a little wherever a planted leg would otherwise be too short
    from scipy.ndimage import maximum_filter1d,gaussian_filter1d
    L1,i=lockfeet(rig,L,root,cons,**k);r=root.copy()
    for _ in range(6):
        o=np.maximum(i['over'],0)
        if o.max()<.0005:break
        r[:,2]-=gaussian_filter1d(maximum_filter1d(np.minimum(o*1.6,.05),13),4);L1,i=lockfeet(rig,L,r,cons,**k)
    return L1,i,r

def flattoes(rig,L,root):   # when the heel lifts the toes stay on the ground, as in a real shoe
    D,P=rig.fk(L,root);L=L.copy()
    for s in('Left','Right'):
        fo,to=rig.i[s+'Foot'],rig.i[s+'ToeBase'];f=np.einsum('fij,j->fi',D[:,fo],np.array([0,-1.,0]));pit=np.arctan2(-f[:,2],np.hypot(f[:,0],f[:,1]));z=P[:,to,2];w=1-ss((z-rig.h[to,2]-.03)/.10);a=np.clip(pit,0,.9)*w
        L[:,to]=Ro.from_rotvec(np.array([-1.,0,0])*a[:,None]).as_matrix()@L[:,to]
    return L
