"""poses a bound actor for stills. python3 pose.py w2|i3 K spp view,view  [TAG env picks another build]"""
import sys,os;sys.path[:0]=['/root/s3','/root/of','/root/v7','/root/v6'];import bpy,numpy as np
from mathutils import Matrix
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import least_squares as lsq
who,K,spp,views=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(',');TAG=os.environ.get('TAG','');os.chdir('/root/s3')
bpy.ops.wm.open_mainfile(filepath=f'/root/s3/{who}{TAG}_actor.blend');Z=np.load(who+TAG+'_rig.npz');N=list(Z['n']);par=Z['par'];dn=list(Z['dn']);dm=Z['dm'];RB={b:Z['dp'][i] for i,b in enumerate(dn)};ix={n:i for i,n in enumerate(N)}
J=np.array([RB[dn[[k for k in range(len(dn)) if dm[k]==j][0]]][:3,3] for j in range(len(N))])
sd=dict(L='Left',R='Right')
for s,q in sd.items():
    for a,b in(('upper_arm','Arm'),('forearm','ForeArm'),('thigh','UpLeg'),('shin','Leg'),('hand','Hand'),('foot','Foot'),('shoulder','Shoulder')):J[ix[q+b]]=RB[f'DEF-{a}.{s}'][:3,3]
rv=lambda x,y,z:Ro.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
d={n:np.eye(3) for n in N};mv=np.zeros(3)
def fk(d):
    G=[None]*len(N);X=np.zeros((len(N),3))
    for j,n in enumerate(N):
        if par[j]<0:G[j]=d[n];X[j]=J[j]+mv
        else:p=par[j];G[j]=G[p]@d[n];X[j]=X[p]+G[p]@(J[j]-J[p])
    return G,X
def leg(q,tgt,foot):
    r0=np.cross(J[ix[q+'Leg']]-J[ix[q+'UpLeg']],[0,1.,0]);ax=np.array([1.,0,0])
    def app(v):d[q+'UpLeg']=Ro.from_rotvec(v[:3]).as_matrix();d[q+'Leg']=Ro.from_rotvec(ax*v[3]).as_matrix()
    def f(v):app(v);G,X=fk(d);return np.r_[(X[ix[q+'Foot']]-tgt)*50,v[2]*.4,(min(v[3],0))*3,v[1]*.2]
    o=lsq(f,[-.05,0,0,.1]);app(o.x);G,X=fk(d);d[q+'Foot']=G[ix[q+'Leg']].T@foot;print(q,'foot off',np.linalg.norm(X[ix[q+'Foot']]-tgt).round(4),'knee',np.degrees(o.x[3]).round(1))
tw={}
def hand(q,tgt,fing,palm,pole):   # wrist to a place, fingers along fing, palm facing palm, elbow towards pole
    s=1 if q=='Left' else -1;H,M1=J[ix[q+'Hand']],J[ix[q+'HandMiddle1']];f0=M1-H;f0/=np.linalg.norm(f0);w=J[ix[q+'HandIndex1']]-J[ix[q+'HandPinky1']];n0=np.cross(f0,w)*s;n0/=np.linalg.norm(n0)   # out of the palm
    F0=np.stack([f0,n0,np.cross(f0,n0)],1);f1=np.array(fing,float);f1/=np.linalg.norm(f1);p1=np.array(palm,float);p1-=f1*(p1@f1);p1/=np.linalg.norm(p1);W=np.stack([f1,p1,np.cross(f1,p1)],1)@F0.T
    u=J[ix[q+'ForeArm']]-J[ix[q+'Arm']];v=J[ix[q+'Hand']]-J[ix[q+'ForeArm']];ax=np.cross(u,[0,-1.,0]);ax/=np.linalg.norm(ax)
    def app(x):d[q+'Arm']=Ro.from_rotvec(x[:3]).as_matrix();d[q+'ForeArm']=Ro.from_rotvec(ax*x[3]).as_matrix()
    def g(x):app(x);G,X=fk(d);e=X[ix[q+'ForeArm']]-X[ix[q+'Arm']];e/=np.linalg.norm(e);return np.r_[(X[ix[q+'Hand']]-tgt)*50,(e-np.array(pole)/np.linalg.norm(pole))*.6]
    o=lsq(g,[0,0,0,.6]);app(o.x);G,X=fk(d);GF=G[ix[q+'ForeArm']];d[q+'Hand']=GF.T@W;a=v/np.linalg.norm(v);r=Ro.from_matrix(GF.T@W).as_rotvec();tw[q]=(a*(r@a));print(q,'wrist off',np.linalg.norm(X[ix[q+'Hand']]-tgt).round(4),'elbow',np.degrees(o.x[3]).round(0),'twist',np.degrees(r@a).round(0),'bend',np.degrees(np.linalg.norm(r-a*(r@a))).round(0))
J0=J.copy();L=lambda n:J0[ix[n]]
if who=='w2':
    mv[:]=[.026,.004,-.006];d['Hips']=rv(0,-2.6,-5);d['Spine']=rv(-1.5,2.2,1);d['Spine1']=rv(-1.5,1.6,2);d['Spine2']=rv(-1.,.8,2);d['Neck']=rv(1.5,-1,2);d['Head']=rv(1.5,1.5,3)
    for q,s in(('Left',1),('Right',-1)):d[q+'Shoulder']=rv(0,2.5*s,-4*s)
    d['LeftArm']=rv(3,-5.5,0);d['RightArm']=rv(3,5.5,0);d['LeftForeArm']=rv(-7,-1,0);d['RightForeArm']=rv(-11,1,0);d['LeftHand']=rv(3,1,0);d['RightHand']=rv(4,-1,0)
    for q,a_ in(('Left',38),('Right',-38)):
        v=J[ix[q+'Hand']]-J[ix[q+'ForeArm']];v/=np.linalg.norm(v);tw[q]=v*np.radians(-a_)*np.sign(v[2])*-1.;tw[q]=np.array([0,0,1.])*np.radians(a_)@v*v;d[q+'Hand']=Ro.from_rotvec(tw[q]).as_matrix()@d[q+'Hand']
    leg('Left',L('LeftFoot')+[-.045,.012,0],rv(0,0,6));leg('Right',L('RightFoot')+[.030,-.055,.0],rv(0,0,-14))
else:
    mv[:]=[-.018,.0,-.004];d['Hips']=rv(0,1.6,4);d['Spine']=rv(-1.5,-1.6,-1);d['Spine1']=rv(-1.5,-1,-2);d['Spine2']=rv(-1,-.4,-2);d['Neck']=rv(2,1.,-2);d['Head']=rv(1.5,-2.5,-4)
    for q,s in(('Left',1),('Right',-1)):d[q+'Shoulder']=rv(0,3*s,-4*s)
    leg('Left',L('LeftFoot')+[-.030,-.02,0],rv(0,0,6));leg('Right',L('RightFoot')+[.030,.01,0],rv(0,0,-4))
    q=np.array([v.co for v in bpy.data.objects['skirt'].data.vertices]);m=(abs(q[:,0])<.12)&(abs(q[:,2]-1.04)<.02);yf=q[m][:,1].min();print('skirt front y',yf.round(3))
    # folded hands: thumbs on top, right hand resting over the back of the left, wrists almost straight, elbows by the sides
    # low, soft clasp: forearms nearly level, the right hand lies over the left, thumbs on top
    PL=eval(os.environ.get('PL','((.098,-.024,1.050),(-.90,-.06,-.42),(.05,.96,-.10))'));PR=eval(os.environ.get('PR','((-.086,-.068,1.058),(.88,.00,-.46),(-.02,.97,-.26))'))
    hand('Left',np.array(PL[0])+[0,yf,0],PL[1],PL[2],(.40,.35,-1))
    hand('Right',np.array(PR[0])+[0,yf,0],PR[1],PR[2],(-.40,.35,-1))
# --- fingers: open the baked bend to a small, uneven curve (OPENF = share of the baked bend that stays at each joint)
OPENF=dict(Index=(.35,.22,.30),Middle=(.42,.28,.32),Ring=(.42,.30,.34),Pinky=(.40,.30,.34),Thumb=(.7,.6,.5));THC=np.radians(float(os.environ.get('THC',12 if who=='w2' else -22)));THO=float(os.environ.get('THO',0 if who=='w2' else -39))
XT=dict(Index=6,Ring=5,Pinky=9) if who=='i3' else {}      # fingers lie against each other: a little past parallel, because they taper
XC=eval(os.environ.get('XC',"dict(Left=(14,14,8),Right=(9,13,8))")) if who=='i3' else {};R0={b:Z['dr'][i] for i,b in enumerate(dn)}
def first(j):return dn[[k for k in range(len(dn)) if dm[k]==j][0]]
def ortho(M):u,_,v=np.linalg.svd(M);return u@v
def relR(b):return ortho(RB[b][:3,:3])@ortho(R0[b][:3,:3]).T
CLOSE=dict(Index=.62,Ring=.55,Pinky=.62) if who=='w2' else dict(Index=1.0,Ring=1.0,Pinky=1.05)      # how much of the gap to the middle finger is closed
def openf(q,s,fn,k,cur,pr):return Ro.from_rotvec(Ro.from_matrix(pr.T@cur).as_rotvec()*OPENF[fn][k]).as_matrix()
def seg0(q,s,fn):
    b=first(ix[f'{q}Hand{fn}1']);pr=relR(f'DEF-hand.{s}');M=pr@openf(q,s,fn,0,relR(b),pr);return M@ortho(R0[b][:3,:3])[:,1]
for s,q in sd.items():
    mid=seg0(q,s,'Middle');acr=RB[first(ix[q+'HandIndex1'])][:3,3]-RB[first(ix[q+'HandPinky1'])][:3,3];nrm=np.cross(mid,acr);nrm/=np.linalg.norm(nrm)
    for fn,fa in OPENF.items():
        pr=relR(f'DEF-hand.{s}');new=pr.copy();Wp=np.eye(3);an=[]
        if fn in CLOSE or fn=='Thumb':
            if fn=='Thumb':new=Ro.from_rotvec(mid*np.radians(THO)*(1 if q=='Left' else -1)).as_matrix()@new
            u=seg0(q,s,fn);u=u-nrm*(u@nrm);u/=np.linalg.norm(u);ang=np.arctan2(np.cross(u,mid)@nrm,u@mid);new=Ro.from_rotvec(nrm*(ang*CLOSE[fn]+np.sign(ang)*np.radians(XT.get(fn,0)) if fn in CLOSE else np.sign(ang)*THC)).as_matrix()@new;print('GAP',q,fn,np.degrees(ang).round())
        for k in range(3):
            n=f'{q}Hand{fn}{k+1}';cur=relR(first(ix[n]));v=Ro.from_matrix(pr.T@cur).as_rotvec();an.append((round(np.degrees(np.linalg.norm(v))),round(np.degrees(np.linalg.norm(v))*fa[k])));v=v*fa[k]+(v/(np.linalg.norm(v)+1e-9)*np.radians(XC[q][k]*dict(Index=.8,Middle=1.,Ring=1.1,Pinky=1.15)[fn]) if q in XC and fn!='Thumb' else 0);new=new@Ro.from_rotvec(v).as_matrix();W=new@cur.T;d[n]=Wp.T@W;Wp=W;pr=cur
        print('FIN',q,fn,an)
G,X=fk(d);A=bpy.data.objects[who+'_actor']
for b in A.pose.bones:
    j=dm[dn.index(b.name)];g=G[j];n=N[j]
    for q in tw:
        if n==q+'ForeArm':s=.75 if b.name.endswith('.001') else .30;g=g@Ro.from_rotvec(tw[q]*s).as_matrix()
    T=np.eye(4);T[:3,:3]=g;T[:3,3]=X[j]-g@J[j]
    if n.endswith('ForeArm') and b.name.endswith('.001'):pass
    b.rotation_mode='QUATERNION';b.matrix=Matrix(T@RB[b.name])
bpy.context.view_layer.update()
O=bpy.data.objects
BM={b.name:np.array(b.matrix)@np.linalg.inv(RB[b.name]) for b in A.pose.bones}
from scipy.spatial import cKDTree
for o in O:
    if o.type!='CURVES':continue
    q_=np.zeros(len(o.data.points)*3,np.float32);o.data.position_data.foreach_get('vector',q_);q_=q_.reshape(-1,3)
    if o.name=='fringe':
        sh=O['shawl'];V=np.array([v.co for v in sh.data.vertices]);S=q_.reshape(len(o.data.curves),-1,3);j=cKDTree(V).query(S[:,0],3)[1];gn=[g.name for g in sh.vertex_groups];Wt=np.zeros((len(V),len(gn)))
        for v in sh.data.vertices:
            for g in v.groups:Wt[v.index,g.group]=g.weight
        w_=Wt[j].mean(1);w_/=w_.sum(1)[:,None];MM=np.tensordot(w_,np.array([BM[g] for g in gn]),1);q_=(np.einsum('cij,ckj->cki',MM[:,:3,:3],S)+MM[:,None,:3,3]).reshape(-1,3)
    else:H_=BM['DEF-spine.006'];q_=q_@H_[:3,:3].T+H_[:3,3]
    o.data.position_data.foreach_set('vector',q_.astype(np.float32).ravel())
if 'noshawl' in views:
    for n_ in('shawl','fringe','brooch','cameo'):
        for x in O:
            if x.name.split('.')[0].lower().startswith(n_):x.hide_render=True;print('off',x.name)
for x in O:
    if x.name.startswith('WGT') or x.name in('collider','laybody','petticoat'):x.hide_render=True
if 'ang' in views:
    for q in('Left','Right'):
        for fn in('Index','Middle','Ring','Pinky','Thumb'):
            P_=[X[ix[q+'Hand']]]+[X[ix[f'{q}Hand{fn}{k}']] for k in(1,2,3)];u=np.diff(P_,axis=0);u/=np.linalg.norm(u,axis=1)[:,None];b=first(ix[f'{q}Hand{fn}3']);t=np.array(A.pose.bones[b].matrix)[:3,1];t/=np.linalg.norm(t);u=np.vstack([u,t]);print('BEND',q,fn,np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1))).round(),'dir',u[2].round(2))
    h=bpy.data.objects[who+'_body'];print('MODS',[(m.name,m.type) for m in h.modifiers],[round(k.value,2) for k in (h.data.shape_keys.key_blocks if h.data.shape_keys else [])][:9])
from studio import *
for x in[x for x in O if x.type in('LIGHT','CAMERA')]:O.remove(x)
c=studio(.95,spp);light('low',(-1.6,-2.6,.5),(0,0,.25),26,1.2,(1,.88,.74));light('low2',(1.8,-2.2,.9),(0,0,.6),14,1.2,(.8,.88,1))
if 'save' in views:bpy.ops.wm.save_as_mainfile(filepath=f'/root/s3/{who}{TAG}_pose.blend')
KF={'w2':1.073,'i3':1.130}[who];hz=X[ix['Head']][2]+.06;hx=X[ix['Head']][0];b_=(.02,.05,.97)
V=dict(full0=((0,-7,1.0),b_,106,(620,1240)),full1=((4.2,-5.6,1.05),b_,106,(620,1240)),full2=((1.9,6.8,1.1),b_,106,(620,1240)),torso=((-.75,-2.8,hz-.25),(0,0,hz-.42),95,(1000,1200)),face=((hx-.42,-1.55,hz+.03),(hx,.06,hz+.02),165,(900,1000)),front=((hx,-1.6,hz+.03),(hx,.06,hz+.02),165,(900,1000)),side=((hx-1.6,.05,hz+.05),(hx,.07,hz+.02),150,(900,1000)),back=((hx+.35,1.65,hz+.06),(hx,.07,hz+.01),150,(900,1000)),bust=((hx-.9,-2.6,hz+.05),(hx,.03,hz-.10),130,(1000,1200)))
for s_,q in sd.items():
    c_=(X[ix[q+'Hand']]+X[ix[q+'HandMiddle2']])/2;sx=1 if q=='Left' else -1
    V['hand'+s_]=(tuple(c_+np.array([.9*sx,-1.5,.12])),tuple(c_+[0,0,.02]),190,(760,860));V['handf'+s_]=(tuple(c_+np.array([-.25*sx,-1.7,.10])),tuple(c_+[0,0,.02]),190,(760,860))
for s_,q in sd.items():
    c_=X[ix[q+'HandMiddle1']];sx=1 if q=='Left' else -1;V['hs'+s_]=(tuple(c_+np.array([1.7*sx,-.3,.10])),tuple(c_),190,(760,860));V['ha'+s_]=(tuple(c_+np.array([0,-1.7,.10])),tuple(c_),190,(760,860))
if 'clasp' in views:       # the same folded hands for the film: finger bends, hand directions and the place of one wrist from the other
    f1_=lambda n:first(ix[n]);WD=lambda b:ortho(np.array(A.pose.bones[b].matrix)[:3,:3])@ortho(R0[b][:3,:3]).T
    o_={};nm=[]
    for q,s_ in(('Left','L'),('Right','R')):
        H_=WD(f'DEF-hand.{s_}');o_['H'+q]=H_
        for fn in OPENF:
            pr=H_
            for k in(1,2,3):cc_=WD(f1_(f'{q}Hand{fn}{k}'));nm.append((f'{q}Hand{fn}{k}',pr.T@cc_));pr=cc_
    np.savez('/root/s3/clasp_i3.npz',names=[a for a,_ in nm],rot=np.array([b for _,b in nm]),off=X[ix['RightHand']]-X[ix['LeftHand']],**o_);print('clasp saved',len(nm))
if who=='i3':        # do the hands touch, or cut into each other or the dress
    dg_=bpy.context.evaluated_depsgraph_get();bo=O[who+'_body'];ev=bo.evaluated_get(dg_).to_mesh();ve=np.array([v.co for v in ev.vertices]);gn_=[g.name for g in bo.vertex_groups]
    if len(ve)==len(bo.data.vertices):
        gs=np.array([gn_[max(v.groups,key=lambda g:g.weight).group] if v.groups else '' for v in bo.data.vertices]);ha_=np.array([any(k in g for k in('hand','palm','f_','thumb')) for g in gs])
        from mathutils.bvhtree import BVHTree as BT;from mathutils import Vector as Ve
        po=[tuple(p.vertices) for p in ev.polygons];tr_=BT.FromPolygons([tuple(v) for v in ve],[p for p in po if all(gs[i].endswith('.L') and ha_[i] for i in p)]);de=[]
        for i in np.where(ha_&np.char.endswith(gs.astype(str),'.R'))[0]:
            c_o,n_o,_,dd=tr_.find_nearest(Ve(ve[i]),.05)
            if c_o is not None:de.append((float((Ve(ve[i])-c_o).dot(n_o))*1e3,gs[i]))
        de.sort();print('TOUCH mm, right hand against left',[(round(a),b) for a,b in de[:1]],'close verts',sum(abs(a)<3 for a,_ in de),'inside',sum(a<-2 for a,_ in de),{b:round(min(a for a,c in de if c==b)) for b in sorted(set(c for _,c in de))})
for n in views:
    if n in('save','ang','noshawl','clasp'):continue
    p,t,l,r=V[n];g=KF if n.startswith('full') else 1.;p=tuple(q*g for q in p);t=tuple(q*g for q in t);shot(c,p,t,l,(int(r[0]*K),int(r[1]*K)),f'/tmp/p_{who}{TAG}_{n}.png');print(n,'ok',flush=True)
