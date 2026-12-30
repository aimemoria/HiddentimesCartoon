"""Fits our movable base (fingers, eyes, mouth, 51 face shapes) onto an approved scanned/generated character.
python3 fit.py Will|Ina -> <who>_fit.npz : W (rest vertices), PHI (smooth face warp used for every expression), eyes"""
import sys;sys.path.insert(0,'/root/v5');sys.path.insert(0,'/root/af')
from human import *
from rig import table
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.sparse import coo_matrix,diags,eye as speye
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
w=sys.argv[1];S=np.load(f'/root/af/{w}_src.npz',allow_pickle=True);TV,TT,TUV,PX,J=S['V'].astype(float),S['T'],S['TUV'],S['px'],S['J'].item();B=np.load(f'/root/af/{w}_base.npz')['V'].astype(float);hzT,hzB=float(S['hz']),float(np.load(f'/root/af/{w}_base.npz')['hz'])
tb=BVHTree.FromPolygons([tuple(v) for v in TV],[tuple(int(i) for i in t) for t in TT]);FN=np.cross(TV[TT[:,1]]-TV[TT[:,0]],TV[TT[:,2]]-TV[TT[:,0]]);FN/=np.linalg.norm(FN,axis=1)[:,None]+1e-12
def color(uv):
    h,wd=PX.shape[:2];return PX[np.clip((uv[:,1]%1)*h,0,h-1).astype(int),np.clip((uv[:,0]%1)*wd,0,wd-1).astype(int)]
FC=color(TUV.mean(1));CT=TV[TT].mean(1)   # colour of every source face
WT=table('weights/rigify.npz');kb=list(WT);Q=np.zeros((N,len(kb)));
for j,k in enumerate(kb):Q[WT[k][0],j]=WT[k][1]
Q/=np.maximum(Q.sum(1),1e-9)[:,None]
def grp(k):
    k=k[4:] if k.startswith('DEF-') else k
    for t,g in(('upper_arm','ua'),('forearm','fa'),('hand','ha'),('palm','ha'),('f_','ha'),('thumb','ha'),('thigh','th'),('shin','sh'),('foot','fo'),('toe','fo')):
        if k.startswith(t):return g+('.L' if '.L' in k else '.R')
    if k.startswith(('shoulder','breast','pelvis')) or k in('spine','spine.001','spine.002','spine.003'):return 'body'
    if k in('spine.004','spine.005'):return 'neck'
    return 'head'
G=sorted({grp(k) for k in kb});GW=np.stack([Q[:,[i for i,k in enumerate(kb) if grp(k)==g]].sum(1) for g in G],1);none=GW.sum(1)<1e-6;GW[none,G.index('head')]=1
JB={k[6:]:(B[i]*q[:,None]).sum(0)/q.sum() for k,(i,q) in table('joints/rigify.npz').items()};
for k in list(JB):
    if '.L' in k:JB[k.replace('.L','.R')]=JB[k]*[-1,1,1]
# --- head: 478 facial landmarks on both, lifted to 3D
def lift(P,hz,tree,skip=()):
    out=np.full((478,3),np.nan)
    for i,(x,y) in enumerate(P):
        X=(x-.5)*.36;Z=hz+(.5-y)*.36;r=tree.ray_cast(Vector((X,-1,Z)),Vector((0,1,0)));
        if r[0] is not None:out[i]=r[0]
    return out
skinF=[f for f,m in zip(F,MI) if SL[m]=='Face'];bt=BVHTree.FromPolygons([tuple(v) for v in B],skinF)
LT=lift(np.load(f'/root/af/{w}_f_lm.npy'),hzT,tb);LB=lift(np.load(f'/root/af/{w}_b_lm.npy'),hzB,bt)
RIM=[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
fv=vs('Face');E0=B[EYE];
rimv=[]   # vertices on the edge of the eye opening
cnt={}
for f in skinF:
    for a,b in zip(f,f[1:]+f[:1]):cnt[(min(a,b),max(a,b))]=cnt.get((min(a,b),max(a,b)),0)+1
bd=np.array(sorted({v for e,c in cnt.items() if c==1 for v in e}));ec=np.array([np.abs(E0[:,0]).mean(),0,E0[:,2].mean()]);near=bd[np.linalg.norm(np.c_[np.abs(B[bd,0])-ec[0],B[bd,2]-ec[2]],axis=1)<.03];print('X boundary',len(bd),'near eye',len(near),B[near].min(0).round(3),B[near].max(0).round(3))
iris=set(range(468,478));inner=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]   # both mouths are closed: the inner lip line maps to the inner lip line
for i in RIM:
    P=np.load(f'/root/af/{w}_b_lm.npy')[i];q=np.array([(P[0]-.5)*.36,hzB+(.5-P[1])*.36]);LB[i]=[q[0],B[near[np.argmin(np.hypot(B[near,0]-q[0],B[near,2]-q[1]))],1],q[1]]
OVAL={10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,150,149,136,172,58,132,93,234,127,162,21,54,103,67,109,177,215,401,435,137,366,227,447}
ok=[i for i in range(478) if i not in iris and i not in OVAL and np.isfinite(LT[i]).all() and np.isfinite(LB[i]).all()]
# landmarks that slid onto the source's hair are ignored
hairT=(FC.max(1)<.42)&(CT[:,2]>LT[ok,2].min());ht=cKDTree(CT[hairT])
brow=np.nanmax(LT[[105,334,66,296],2]);ok=[i for i in ok if not(ht.query(LT[i])[0]<.004 and (LT[i][2]>brow+.004 or abs(LT[i][0]-LT[1][0])>.055))];A_,B_=LB[ok],LT[ok];print('X landmarks',len(ok))
# similarity, then thin plate
def sim(a,b):
    ma,mb=a.mean(0),b.mean(0);U,s,Vt=np.linalg.svd((b-mb).T@(a-ma));d=np.sign(np.linalg.det(U@Vt));D=np.diag([1,1,d]);R_=U@D@Vt;k=(s*[1,1,d]).sum()/((a-ma)**2).sum();return k,R_,mb-k*R_@ma
k,R0,t0=sim(A_,B_);print('X head scale',round(k,3),'rot',np.degrees(np.arccos((np.trace(R0)-1)/2)).round(1),'residual mm',(np.linalg.norm(A_@R0.T*k+t0-B_,axis=1).mean()*1e3).round(2))
H=lambda p:p@R0.T*k+t0
# --- body: bone by bone, same directions as the source, with its lengths and thickness
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
GIR=dict(Will=dict(ua=1.45,fa=1.35,th=1.55,sh=1.35),Ina=dict(ua=1.15,fa=1.15,th=1.15,sh=1.1))[w]
P=np.zeros((N,3));TR={}
kB=1.80/1.835 if w=='Will' else 1.68/1.835
hs=J['LeftHand'];hipb=JB['thigh.L_head'][2];
def bodymap(p):   # torso: heights matched at the hips, the shoulders and the neck; width and depth scaled
    zb=[JB['shin.L_tail'][2] if 'shin.L_tail' in JB else .1,.86,1.041,JB['upper_arm.L_head'][2],JB['spine.004_tail'][2]];top=H(np.array([JB['spine.004_tail']]))[0]
    zt=[.1,J['LeftUpLeg'][2]-.02 if w=='Will' else .80,J['Hips'][2],J['LeftArm'][2]+(.0),top[2]];z=np.interp(p[:,2],zb,zt);sx=np.interp(p[:,2],[.86,1.04,1.18,1.40,1.50,1.56],[1.15,1.15,1.40,1.42,1.30,1.2] if w=='Will' else [.95,.95,1.0,1.2,1.2,1.05]);sy=np.interp(p[:,2],[.9,1.2,1.45,1.55],[1.35,1.55,1.25,1.1] if w=='Will' else [.95,1.0,.95,.95]);yc=np.interp(p[:,2],[.9,1.2,1.5,1.58],[.057,.055,.10,.081]);yt=np.interp(z,[.9,1.2,J['LeftArm'][2],top[2]],[J['Hips'][1],J['Spine01'][1],J['Spine'][1]+.01,top[1]])
    return np.c_[p[:,0]*sx,yt+(p[:,1]-yc)*sy,z]
TR['body']=bodymap;TR['head']=H
TR['neck']=lambda p:(lambda u:H(p)*u[:,None]+bodymap(p)*(1-u[:,None]))(sm((p[:,2]-1.50)/.09))
for s,sx,nm in(('.L',1,'Left'),('.R',-1,'Right')):
    sh=JB['upper_arm.L_head']*[sx,1,1];el=JB['upper_arm.L_tail']*[sx,1,1];wr=JB['forearm.L_tail']*[sx,1,1];hp=JB['thigh.L_head']*[sx,1,1];kn=JB['thigh.L_tail']*[sx,1,1];an=JB['shin.L_tail']*[sx,1,1];SH=bodymap(sh[None])[0];SH[0]=J[nm+'Arm'][0]*.90;EL,WR,KN,AN=J[nm+'ForeArm'],J[nm+'Hand'],J[nm+'Leg'],J[nm+'Foot'];HP=bodymap(hp[None])[0]
    def seg(a,b,A,B,g):
        R_=rot(b-a,B-A);u=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(B-A)/np.linalg.norm(b-a)
        def f(p):d=p-a;t=d@u;return A+((d-t[:,None]*u)*g+(t*L)[:,None]*u)@R_.T
        return f,R_
    TR['ua'+s],Ru=seg(sh,el,SH,EL,GIR['ua']);TR['fa'+s],Rf=seg(el,wr,EL,WR,GIR['fa']);TR['th'+s],_=seg(hp,kn,HP,KN,GIR['th']);TR['sh'+s],_=seg(kn,an,KN,AN,GIR['sh'])
    hk={'Will':1.06,'Ina':.96}[w];TR['ha'+s]=(lambda wr,WR,Rf:lambda p:WR+(p-wr)@Rf.T*hk)(wr,WR,Rf);TR['fo'+s]=(lambda an,AN:lambda p:np.c_[AN[0]+(p[:,0]-an[0])*1.1,AN[1]+(p[:,1]-an[1])*1.08,p[:,2]*AN[2]/an[2]])(an,AN)
    if s=='.L':UNP=dict(sh=SH,Ru=Ru,Rf=Rf,EL=EL,WR=WR)
for j,g in enumerate(G):P+=GW[:,[j]]*TR[g](B)
hw=GW[:,G.index('head')]
# face warp: thin plate through the landmarks, fading into the body map at the neck
rb=RBFInterpolator(H(A_),B_-H(A_),smoothing=2e-6,kernel='thin_plate_spline',degree=1);far=np.linalg.norm(H(B)-B_.mean(0),axis=1);fade=sm((.20-far)/.09)
P=P+(rb(H(B))*fade[:,None])*hw[:,None]
# ears: placed as a whole on the source's ears, measured in its side view, never by nearest points
ew=Q[:,[i for i,k_ in enumerate(kb) if k_.startswith('DEF-ear')]].sum(1);EB=dict(Will=(.024,.067,1.599,1.669),Ina=(.018,.058,1.500,1.553))[w];cxm=LT[1][0];earv=np.zeros(N,bool)
for sx in(1,-1):
    m=(ew>.5)&(B[:,0]*sx>.055);earv|=m;p=P[m];lo,hi=p.min(0),p.max(0);print('X ear',sx,m.sum(),lo.round(3),hi.round(3))
    q=p.copy();sy=(EB[1]-EB[0])/(hi[1]-lo[1]);sz=(EB[3]-EB[2])/(hi[2]-lo[2]);T_=lambda a:np.c_[a[:,0],EB[0]+(a[:,1]-lo[1])*sy,EB[2]+(a[:,2]-lo[2])*sz]
    hh=np.abs(TV[:,2]-(EB[2]+EB[3])/2)<.03;sd=TV[hh&(TV[:,1]>EB[0])&(TV[:,1]<EB[1])];out=(sd[:,0]*sx).max();q[:,0]+=(out-(p[:,0]*sx).max())*sx
    f_=np.exp(-(cKDTree(p).query(P)[0]/.018)**2)*hw*(P[:,0]*sx>0);d0=np.zeros_like(P);dd=T_(q)-p;_,j=cKDTree(p).query(P,8);d0=dd[j].mean(1);P+=d0*f_[:,None];P[m]=T_(q)
np.savez(f'/tmp/{w}_dbg.npz',P=P)
# --- close to the source's surface, smooth steps
e=np.array(sorted({(min(a,b),max(a,b)) for f in F for a,b in zip(f,f[1:]+f[:1])}));A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(N,N)).tocsr();dg=np.asarray(A.sum(1)).ravel();Lp=(diags(1/np.maximum(dg,1))@A-diags((dg>0)*1.)).tocsr();LL=Lp.T@Lp
def normals(X):
    n=np.zeros((N,3))
    for f in F:
        a=np.cross(X[f[1]]-X[f[0]],X[f[2]]-X[f[0]])+(np.cross(X[f[2]]-X[f[0]],X[f[3]]-X[f[0]]) if len(f)==4 else 0)
        for v in f:n[v]+=a
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
use=np.zeros(N,bool);use[vs('Face','Torso','Arms','Legs')]=True;use[vs('Mouth','Tongue','Gums','Teeth','Sclera_Cornea','Iris','Pupil')]=False
hand=GW[:,[G.index('ha.L'),G.index('ha.R'),G.index('fo.L'),G.index('fo.R')]].sum(1)>.3;use&=~hand
blink=np.linalg.norm(morph('L3/eyeBlinkLeft')+morph('L3/eyeBlinkRight'),axis=1);lidz=blink>blink.max()*.12
earz=cKDTree(P[earv]).query(P)[0]<.010;earz&=hw>.5;X=P.copy();eyeT=np.array([np.nanmean(LT[[33,133]],0),np.nanmean(LT[[263,362]],0)])
kd=np.minimum(np.linalg.norm(X-eyeT[0],axis=1),np.linalg.norm(X-eyeT[1],axis=1))
for it,(al,rad) in enumerate(((300,.05),(100,.04),(40,.03),(15,.02),(6,.015),(3,.012),(1.5,.010),(1.5,.010))):
    n=normals(X);c=np.zeros(N);t=X.copy();sid=np.zeros(N,int)
    for i in np.nonzero(use)[0]:
        q,nn,fi,d=tb.find_nearest(Vector(X[i]),rad)
        if q is None:continue
        if n[i]@FN[fi]<(.75 if earz[i] else .35) or (earz[i] and (it<5 or d>.004)):continue
        face=hw[i]>.5
        if face and hairT[fi]:continue
        c[i]=1;t[i]=q
    c[lidz]*=.05;c[kd<.017]*=.0   # the source's eyeballs are part of its skin; lids follow the landmarks
    if it<6:c[hw<.5]*=.6
    keep=np.zeros(N);keep[hand|~use]=1.;keep[lidz&(kd<.03)]=2.;keep[earz]=np.maximum(keep[earz],.5 if it<5 else .25)
    M=(al*LL+diags(c+keep+1e-3)).tocsc();lu=splu(M);D=np.stack([lu.solve((c)*(t-X)[:,k_]) for k_ in range(3)],1);X=X+D
    print('X it',it,'used',int((c>0).sum()),'mean dist mm',(np.linalg.norm(t-X,axis=1)[c>.5].mean()*1e3).round(2),'face',(np.linalg.norm(t-X,axis=1)[(c>.5)&(hw>.5)].mean()*1e3).round(2))
np.savez(f'/root/af/{w}_fitA.npz',X=X,P=P,LT=LT,LB=LB,ok=np.array(ok),hairT=hairT,hw=hw,k=k,R0=R0,t0=t0,**{'U_'+a:b for a,b in UNP.items()})
