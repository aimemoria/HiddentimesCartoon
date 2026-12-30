"""Movement added to the untouched Grab3D head. The surface, texture, normals and hair stay as they came; the mesh is only
divided more finely in the same planes, cut along the lash lines and the lip line, and given shape keys. python3 build.py Will|Ina"""
import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,numpy as np,cv2,os
from scipy.interpolate import RBFInterpolator,LinearNDInterpolator,NearestNDInterpolator
from scipy.spatial import cKDTree
from matplotlib.path import Path
from human import F,MI,SL,vs
w=sys.argv[1];SRC='/home/claude/aimemoria/hiddentimescartoon/plan-a-assets/characters/source/'
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=SRC+w+'_approved_source.glb');o=bpy.data.objects['char1'];[x.animation_data_clear() for x in bpy.data.objects];o.parent.data.pose_position='REST';bpy.context.view_layer.update()
M=np.array(o.matrix_world);me=o.data;n=len(me.vertices);V=np.zeros(n*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3];T=np.zeros(len(me.polygons)*3,int);me.polygons.foreach_get('vertices',T);T=T.reshape(-1,3)
u=np.zeros(len(T)*6);me.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2);UV=np.zeros((n,2));UV[T.ravel()]=u;print('uv per vertex, max mismatch',np.abs(UV[T.ravel()]-u).max())
nn=np.zeros(len(T)*9);me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3)@np.linalg.inv(M[:3,:3]);nn/=np.linalg.norm(nn,axis=1)[:,None];NO=np.zeros((n,3));NO[T.ravel()]=nn;print('normal mismatch',np.abs(NO[T.ravel()]-nn).max().round(4))
LT=np.load(f'/root/af/{w}_fitA.npz')['LT'];Z=np.load(f'/root/af/{w}_fit.npz');X=Z['X'].astype(float)
# head and neck only; what lies lower is under the clothes and is not used
zc=LT[152][2]-.115;keep=(V[T][:,:,2]>zc).all(1)&(np.abs(V[T][:,:,0])<.16).all(1);T=T[keep];ui,inv=np.unique(T,return_inverse=True);V,UV,NO=V[ui],UV[ui],NO[ui];T=inv.reshape(-1,3);V0=V.copy();T0=T.copy();print('head verts',len(V),'faces',len(T))
A=np.c_[V,UV,NO]
def split(sel):   # each chosen triangle into four, in its own plane; neighbours share every new point, so no joint can open
    global A,T
    q=np.round(A[:,:3]*1e7).astype(np.int64);_,W_=np.unique(q,axis=0,return_inverse=True);W_=W_.ravel();ek=lambda a,b:(lambda x,y:np.minimum(x,y).astype(np.int64)*10**7+np.maximum(x,y))(W_[a],W_[b])
    t=T[sel];S_=np.unique(np.concatenate([ek(t[:,i],t[:,(i+1)%3]) for i in range(3)]));e=np.sort(np.concatenate([T[:,[i,(i+1)%3]] for i in range(3)]),1);has=np.isin(np.concatenate([ek(T[:,i],T[:,(i+1)%3]) for i in range(3)]),S_);eu,ei=np.unique(e[has],axis=0,return_inverse=True);mid=np.full(3*len(T),-1);mid[has]=ei.ravel()+len(A);mid=mid.reshape(3,-1).T;A=np.r_[A,(A[eu[:,0]]+A[eu[:,1]])/2];cnt=(mid>=0).sum(1);out=[T[cnt==0]]
    m=cnt==3;t,g=T[m],mid[m];a,b,c=g.T;out+=[np.c_[t[:,0],a,c],np.c_[a,t[:,1],b],np.c_[c,b,t[:,2]],np.c_[a,b,c]]
    for k in range(3):
        m=(cnt==1)&(mid[:,k]>=0);t,a=T[m],mid[m,k];p,q_,r_=t[:,k],t[:,(k+1)%3],t[:,(k+2)%3];out+=[np.c_[p,a,r_],np.c_[a,q_,r_]]
        m=(cnt==2)&(mid[:,k]<0);t=T[m];p,q_,r_=t[:,k],t[:,(k+1)%3],t[:,(k+2)%3];b,c=mid[m,(k+1)%3],mid[m,(k+2)%3];out+=[np.c_[p,q_,b],np.c_[p,b,c],np.c_[c,b,r_]]
    T=np.concatenate(out)
yF=LT[1][1];cen=lambda:A[T][:,:,:3].mean(1)
front=lambda c,up,dn,xw,yd:(c[:,2]<up)&(c[:,2]>dn)&(np.abs(c[:,0]-LT[1][0])<xw)&(c[:,1]<yF+yd)
split(front(cen(),LT[10][2]+.004,LT[152][2]-.05,.085,.115));split(front(cen(),LT[10][2]-.004,LT[152][2]-.022,.060,.070))
EC=[(LT[33]+LT[133])/2,(LT[263]+LT[362])/2];MC=(LT[13]+LT[14])/2
split(front(cen(),EC[0][2]+.018,EC[0][2]-.016,.056,.05)|(front(cen(),MC[2]+.007,MC[2]-.007,.036,.04)))
# traced lash lines, in pixels of the orthographic picture (700 px = 44 mm)
TR=dict(Will=dict(R=([(105,215),(125,203),(150,192),(180,183),(210,172),(250,160),(300,157),(350,157),(400,162),(440,172),(470,184),(495,200),(510,222),(525,245),(540,262)],[(105,215),(125,238),(150,258),(180,275),(220,291),(270,300),(320,302),(370,297),(420,288),(460,278),(500,268),(540,262)],(303,195,97)),
 L=([(150,250),(165,232),(185,212),(210,195),(250,177),(290,165),(340,160),(400,165),(450,172),(500,183),(550,197),(580,212),(598,232)],[(150,250),(200,258),(260,275),(310,292),(370,302),(430,298),(480,288),(530,270),(570,250),(598,232)],(370,190,100))),
 Ina=dict(R=([(85,205),(110,192),(150,172),(200,150),(240,137),(290,128),(340,129),(390,138),(430,152),(470,174),(500,198),(520,225),(540,250),(560,280)],[(85,205),(110,235),(150,265),(200,288),(250,302),(310,310),(370,311),(430,309),(490,304),(530,292),(560,280)],(332,190,108)),
 L=([(135,285),(155,255),(175,225),(200,203),(240,177),(280,153),(330,138),(390,136),(440,142),(480,150),(520,165),(560,182),(590,200)],[(135,285),(170,290),(210,302),(260,312),(320,318),(380,318),(440,312),(490,302),(530,285),(565,250),(590,200)],(360,200,105))))[w]
from scipy.interpolate import PchipInterpolator as Pc
EY={}
for s,c in(('R',EC[0]),('L',EC[1])):
    q=lambda P:np.array([[c[0]+(x-350)/700*.044,c[2]-(y-250)/700*.044] for x,y in P]);U_,L_=q(TR[s][0]),q(TR[s][1]);fu,fl=Pc(U_[:,0],U_[:,1]),Pc(L_[:,0],L_[:,1]);x0,x1=U_[0,0],U_[-1,0];ix=TR[s][2];EY[s]=dict(fu=fu,fl=fl,x0=x0,x1=x1,c=c,ic=(c[0]+(ix[0]-350)/700*.044,c[2]-(ix[1]-250)/700*.044),ir=ix[2]/700*.044)
def clip(f,reg):   # cut triangles along f=0; new points lie on the same plane and the same texture position
    global A,T
    S=f>=0;t=T[reg];s=S[t];mixd=s.any(1)&~s.all(1);tt=t[mixd];rest=np.r_[T[~reg],t[~mixd]];cache={};new=[];out=[];na=len(A)
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache:r=f[k[0]]/(f[k[0]]-f[k[1]]);cache[k]=na+len(new);new.append(A[k[0]]*(1-r)+A[k[1]]*r)
        return cache[k]
    for q in tt:
        s=S[q];i=[k for k in range(3) if s[k]!=(s.sum()>1)][0];a,b,c=q[i],q[(i+1)%3],q[(i+2)%3];ab,ac=cut(a,b),cut(a,c);out+=[(a,ab,ac),(ab,b,c),(ab,c,ac)]
    if new:A=np.r_[A,np.array(new)];T=np.r_[rest,np.array(out)]
    return len(new)
def feye(E,P):
    x=np.clip(P[:,0],E['x0'],E['x1']);a=E['fu'](x)-P[:,2];b=P[:,2]-E['fl'](x);f=np.minimum(a,b);out=np.maximum(E['x0']-P[:,0],P[:,0]-E['x1']);return np.where(out>0,-np.maximum(out,1e-6)-np.abs(f)*.2,np.where(np.abs(f)<2e-6,2e-6,f))
part=lambda:np.zeros(len(T),int)
for s,E in EY.items():c=cen();clip(feye(E,A),(np.abs(c[:,0]-E['c'][0])<.024)&(np.abs(c[:,2]-E['c'][2])<.015)&(c[:,1]<E['c'][1]+.03))
# lip line: the darkest path between the corners
im=cv2.imread(f'/tmp/o_{w}_m_c.png').astype(float).mean(2);im=cv2.GaussianBlur(im,(0,0),2);cx={'Will':(60,630,240),'Ina':(74,598,240)}[w];xs=np.arange(cx[0],cx[1]);yy=np.arange(cx[2]-26,cx[2]+27);C=im[yy][:,xs];D=C.copy()
for i in range(1,len(xs)):
    p=np.stack([np.roll(D[:,i-1],k)+abs(k)*4 for k in(-1,0,1)]);p[0,-1]=p[2,0]=1e9;D[:,i]+=p.min(0)
j=[int(D[:,-1].argmin())]
for i in range(len(xs)-2,-1,-1):
    a=j[-1];k=[b for b in(a-1,a,a+1) if 0<=b<len(yy)];j.append(k[int(np.argmin([D[b,i]+abs(b-a)*4 for b in k]))])
ly=cv2.GaussianBlur(yy[np.array(j[::-1])].astype(float).reshape(1,-1),(0,0),6).ravel();mx=MC[0]+(xs-350)/700*.07;mz=MC[2]-(ly-250)/700*.07;x0m,x1m=mx[0],mx[-1];lip=lambda x:np.interp(x,mx,mz);print('lip line mm wide',((x1m-x0m)*1e3).round(1),'z range',(np.ptp(mz)*1e3).round(2))
c=cen();fm=A[:,2]-lip(A[:,0]);fm=np.where(np.abs(fm)<2e-6,2e-6,fm);clip(fm,(c[:,0]>x0m-.004)&(c[:,0]<x1m+.004)&(np.abs(c[:,2]-MC[2])<.008)&(c[:,1]<MC[1]+.03))
# separate copies of the points along each cut
c=cen();own=np.zeros(len(T),int)
for k,(s,E) in enumerate(EY.items()):own[(feye(E,c)>0)&(c[:,1]<E['c'][1]+.03)]=k+1
inm=(c[:,0]>x0m)&(c[:,0]<x1m)&(np.abs(c[:,2]-MC[2])<.02)&(c[:,1]<MC[1]+.03);low=inm&(c[:,2]<lip(c[:,0]));own[low&(own==0)]=3   # lower lip side
key=T.ravel()*4+np.repeat(own,3)
# outside the mouth opening the two sides stay joined
_,wp=np.unique(np.round(A[:,:3]*1e7).astype(np.int64),axis=0,return_inverse=True);wp=wp.ravel();io=np.repeat(own,3)==3;b1=np.zeros(wp.max()+1,bool);b2=b1.copy();b1[wp[T.ravel()[io]]]=True;b2[wp[T.ravel()[~io]]]=True
eps=((A[:,0]>x0m+.0004)&(A[:,0]<x1m-.0004)&b1[wp]&b2[wp])|~b2[wp]   # every point on the cut gets an upper and a lower copy
joined=~eps[T.ravel()]&(np.repeat(own,3)==3);key[joined]=T.ravel()[joined]*4
kk,inv=np.unique(key,return_inverse=True);A=A[kk//4];side=kk%4;T=inv.reshape(-1,3);P=A[:,:3];n=len(A);print('final verts',n,'faces',len(T),'eye verts',(side==1).sum(),(side==2).sum())
from mathutils.bvhtree import BVHTree;from mathutils import Vector
t0=BVHTree.FromPolygons([tuple(v) for v in V0],[tuple(int(a) for a in q) for q in T0]);r=np.random.default_rng(0).choice(n,6000);print('REST CHECK largest distance from the original surface, mm:',(max(t0.find_nearest(Vector(P[i]))[3] for i in r)*1e3).__round__(5))
from mathutils.bvhtree import BVHTree as _B
# ---- expression movement, carried over from our tested face as displacements only
fv=np.unique([v for f,m in zip(F,MI) if SL[m]=='Face' for v in f]);fv=fv[(X[fv,2]>LT[152][2]-.05)&(X[fv,1]<yF+.13)];J=Z['S_jawOpen'][fv].astype(float);box=(X[fv,0]>x0m+.001)&(X[fv,0]<x1m-.001)&(np.abs(X[fv,2]-MC[2])<.014)&(X[fv,1]<MC[1]+.02)
cm=box&(np.abs(X[fv,0]-MC[0])<.006);thr=(J[cm,2].min()+J[cm,2].max())/2
span=np.interp(X[fv,0],[x0m,x0m+.008,x1m-.008,x1m],[.25,1,1,.25]);lowf=J[:,2]<thr*np.clip(span,.4,1);ab=X[fv,2]-lip(X[fv,0]);U_=~box|(~lowf&(ab>-.0015));Lw=~box|(lowf&(ab<.0015));print('lips: upper',(U_&box).sum(),'lower',(Lw&box).sum(),'jaw threshold mm',round(thr*1e3,1))
names=[k[2:] for k in Z.files if k.startswith('S_')];eyek=[k for k in names if k.startswith('eye')];oth=[k for k in names if k not in eyek];G=np.concatenate([Z['S_'+k][fv].astype(float) for k in oth],1)
fr=(P[:,2]>LT[152][2]-.045)&(P[:,1]<yF+.125)&(side!=1)&(side!=2);idx=np.nonzero(fr)[0]
sd_=np.array([t0.find_nearest(Vector(p))[3] for p in X[fv]]);good=sd_<.0025
anc=np.nonzero((V0[:,2]>LT[10][2]+.006)|(V0[:,1]>yF+.115)|(V0[:,2]<LT[152][2]-.062))[0];anc=anc[np.linalg.norm(V0[anc]-np.array(LT[1]),axis=1)<.24];rg=np.random.default_rng(1);anc=rg.choice(anc,min(500,len(anc)),replace=False)
def field(m):   # one smooth field over the whole face, held still at the hair, ears and neck
    _,q=np.unique(X[fv][m&good].round(4),axis=0,return_index=True);q=np.nonzero(m&good)[0][q];return RBFInterpolator(np.r_[X[fv][q],V0[anc]],np.r_[G[q],np.zeros((len(anc),G.shape[1]))],smoothing=2e-6,kernel='thin_plate_spline',degree=1)(P[idx])
DU,DL=field(U_),field(Lw);ins=np.minimum(P[idx,0]-x0m,x1m-P[idx,0]);sidev=np.where((side[idx]==3)|(P[idx,2]<lip(P[idx,0])-2e-5),0.,1.);far=sm((np.abs(P[idx,2]-MC[2])-.012)/.02);wU=.5+(sidev-.5)*sm(ins/.0045)*(1);wU=wU[:,None]
jk=3*oth.index('jawOpen');xm=(x0m+x1m)/2;hf=(x1m-x0m)/2;t_=(P[idx,0]-xm)/hf;ct=cKDTree(P[idx]);cp=lambda x,z:DL[ct.query([x,LT[14][1],z])[1]][jk:jk+3]
c0_=cp(xm,lip(xm)-.002);ce=(DU[ct.query([x0m-.001,LT[61][1],lip(x0m)])[1]][jk:jk+3]+DU[ct.query([x1m+.001,LT[291][1],lip(x1m)])[1]][jk:jk+3])/2;print('jaw: centre mm',(c0_*1e3).round(1),'corner',(ce*1e3).round(1))
tz=ce[2]+(c0_[2]-ce[2])*(1-np.clip(np.abs(t_),0,1)**2.8);gw=np.exp(-((P[idx,2]-lip(P[idx,0]))/.0075)**2)*(np.abs(t_)<1)*(P[idx,1]<MC[1]+.03);DL[:,jk+2]=DL[:,jk+2]*(1-gw)+tz*gw
DD=DU*wU+DL*(1-wU)
# movement fades out toward the hair, ears, neck: there the original is rigid
fade=(1-sm((P[idx,1]-(yF+.070))/.045))*sm((LT[10][2]+.004-P[idx,2])/.022)*sm((P[idx,2]-(LT[152][2]-.048))/.034)*(1-sm((np.abs(P[idx,0]-LT[1][0])-.062)/.022))
px=cv2.cvtColor(cv2.imread(f'/root/af/{w}_basecolor.png'),cv2.COLOR_BGR2RGB)
def rim(P_):   # 0 at a lash line, 1 from 7 mm away
    d=np.full(len(P_),9.)
    for E in EY.values():x=np.linspace(E['x0'],E['x1'],80);d=np.minimum(d,cKDTree(np.r_[np.c_[x,E['fu'](x)],np.c_[x,E['fl'](x)]]).query(P_[:,[0,2]])[0])
    return .25+.75*sm(d/.007)
rm=rim(P[idx]);SH={}
for i,k in enumerate(oth):d=np.zeros((n,3));d[idx]=DD[:,3*i:3*i+3]*fade[:,None]*(rm[:,None] if not k.startswith(('jaw','mouth')) else 1);SH[k]=d
# brows move as whole brows: every point of a brow takes the movement of its middle, and the lid below stretches
for s,E in EY.items():
    i=np.nonzero((np.abs(P[:,0]-E['c'][0])<.046)&(P[:,2]>E['c'][2]-.004)&(P[:,2]<E['c'][2]+.050)&(P[:,1]<yF+.055)&(side!=1)&(side!=2)&(P[:,0]*1.*(1 if s=='L' else -1)>(LT[1][0])*(1 if s=='L' else -1)-.012))[0];p=P[i];x=np.clip(p[:,0],E['x0'],E['x1']);h=p[:,2]-E['fu'](x);sg=1 if s=='L' else -1;ou=(p[:,0]-E['c'][0])*sg;md=(p[:,0]-LT[1][0])*sg;nr=sm((.034-ou)/.010);pf=sm(h/.0062)*(1-sm((h-.017)/.016));zc=E['fu'](x)+.0105;tr=cKDTree(P[idx]);sx=cKDTree(P[idx][:,[0,2]][P[idx,1]<yF+.05]);jj=np.nonzero(P[idx,1]<yF+.05)[0][sx.query(np.c_[p[:,0],zc],8)[1]];big=sm((h+.001)/.003)*(1-sm((h-.026)/.012))*nr
    for k_ in[k for k in SH if k.startswith('brow') and not k.endswith('Right' if s=='L' else 'Left')]:
        q=3*oth.index(k_);mv=DD[jj][:,:,q:q+3].mean(1)
        both=k_=='browInnerUp';wm=np.ones(len(p)) if both else sm((md+.006)/.012);b_=big*(wm if not both else (md>=0))
        if k_.startswith('browDown'):mv=mv*np.array([.8,.35,.70])
        if both:mv=mv*np.array([.5,.6,.72])
        if k_.startswith('browOuter'):mv=mv*np.array([.7,.6,.72])
        SH[k_][i]=SH[k_][i]*(1-b_[:,None])+mv*(pf*b_)[:,None]
# ---- eyelids: the skin above the lash line slides down over the eye
def lids(s,a_up,a_lo,Hu,Hl):
    E=EY[s];e=side=={'R':1,'L':2}[s];q=P[e];yh=LinearNDInterpolator(q[:,[0,2]],q[:,1]);yn=NearestNDInterpolator(q[:,[0,2]],q[:,1])
    m=(np.abs(P[:,0]-E['c'][0])<.030)&(np.abs(P[:,2]-E['c'][2])<.026)&(P[:,1]<E['c'][1]+.03)&(side!=1)&(side!=2);i=np.nonzero(m)[0];p=P[i];x=np.clip(p[:,0],E['x0'],E['x1']);zu,zl=E['fu'](x),E['fl'](x);D_=zu-zl;ox=np.maximum(np.maximum(E['x0']-p[:,0],p[:,0]-E['x1']),0);fx=1-sm(ox/.004);up=p[:,2]>(zu+zl)/2;h=np.where(up,p[:,2]-zu,zl-p[:,2]);h=np.maximum(h,0)
    wu=np.clip(1-h/Hu,0,1)**2*up;wl=np.clip(1-h/Hl,0,1)**2*(~up);dz=(-a_up*D_*wu+a_lo*D_*wl)*fx;d=np.zeros((n,3));z2=p[:,2]+dz;Y=yh(np.c_[x,np.clip(z2,zl,zu)]);b=~np.isfinite(Y);Y[b]=yn(np.c_[x,np.clip(z2,zl,zu)])[b]
    cover=((up&(z2<zu))|(~up&(z2>zl)))&(ox<=0);need=np.minimum(0,Y-.0009-p[:,1]);dy=np.where(cover,need,0.)
    d[i,2]=dz;d[i,1]=dy
    if a_up>.3:d[e,1]+=.0007   # the eye itself sits back a little behind a closing lid
    return d
for s,nm in(('L','Left'),('R','Right')):
    SH['eyeBlink'+nm]=lids(s,.89,.16,.0085,.007);SH['eyeSquint'+nm]=lids(s,.12,.22,.0085,.010);SH['eyeWide'+nm]=lids(s,-.13,-.03,.0085,.007);SH['eyeLookDown'+nm]=lids(s,.30,-.02,.0085,.007);SH['eyeLookUp'+nm]=lids(s,-.08,.02,.0085,.007)
    for k in('eyeLookIn','eyeLookOut'):SH[k+nm]=np.zeros((n,3))
print('keys',len(SH),'missing',[k for k in names if k not in SH])
# ---- gaze: the painted eye is separated into iris and white, so the iris can slide; at rest the original paint is shown
os.makedirs('out',exist_ok=True);EXT=[];off=n
for k,(s,E) in enumerate(EY.items()):
    I=cv2.imread(f'/tmp/o_{w}_e{s}_c.png');h,wd=I.shape[:2];yy_,xx_=np.mgrid[0:h,0:wd];wx=E['c'][0]+(xx_+.5-350)/700*.044;wz=E['c'][2]-(yy_+.5-250)/700*.044;f=feye(E,np.c_[wx.ravel(),0*wx.ravel(),wz.ravel()]).reshape(h,wd);op=f>.00035
    r=np.hypot(wx-E['ic'][0],wz-E['ic'][1])/E['ir'];white=(op&(r>1.10)).astype(np.uint8);hole=(1-white);bg=cv2.inpaint(cv2.resize(I,(350,250)),cv2.resize(hole,(350,250),interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA);bg=cv2.resize(bg,(wd,h),interpolation=cv2.INTER_CUBIC);bg=cv2.GaussianBlur(bg,(0,0),5);bg=np.where((op&(r>1.12))[...,None],I,bg)
    ri=np.clip((r*60).astype(int),0,79);ok=op&(r<1.3);prof=np.array([I[ok&(ri==q)&(wz<E['ic'][1]+.2*E['ir'])].mean(0) if (ok&(ri==q)&(wz<E['ic'][1]+.2*E['ir'])).any() else (0,0,0) for q in range(80)]);iris=np.where(op[...,None],I,prof[ri]).astype(np.uint8);sft=cv2.GaussianBlur(op.astype(np.float32),(0,0),4)[...,None];iris=(iris*np.where(op[...,None],1,1)).astype(np.uint8);mask=(1-sm((r-1.0)/.12))*255
    cv2.imwrite(f'out/{w}_{s}_bg.png',bg.astype(np.uint8));cv2.imwrite(f'out/{w}_{s}_iris.png',np.dstack([iris,mask.astype(np.uint8)]))
    # hidden rim of the eye under the lids
    m=120;xx=np.r_[np.linspace(E['x0'],E['x1'],m),np.linspace(E['x1'],E['x0'],m)[1:-1]];zz=np.r_[E['fu'](xx[:m]),E['fl'](xx[m:])];e=side==k+1;q=P[e];yn=cKDTree(q[:,[0,2]]);R=[]
    cc=np.array([(E['x0']+E['x1'])/2,(zz.max()+zz.min())/2]);dr=np.c_[xx,zz]-cc;dr/=np.linalg.norm(dr,axis=1)[:,None];yb=q[yn.query(np.c_[xx,zz])[1],1]
    for a in(-.0004,.0008,.002,.0035):R.append(np.c_[xx+dr[:,0]*a,yb+.0003+max(a,0)*.55,zz+dr[:,1]*a])
    R=np.array(R)
    for q in R.reshape(-1,3):   # stays behind the skin everywhere
        z_=t0.ray_cast(Vector((q[0],q[1]-.03,q[2])),Vector((0,1,0)),.08)
        if z_[0]:q[1]=max(q[1],z_[0].y+(.0008 if feye(E,q[None])[0]<0 else .00025))
    mm=R.shape[1];EXT.append((k,R.reshape(-1,3),[(i*mm+j,i*mm+(j+1)%mm,(i+1)*mm+(j+1)%mm,(i+1)*mm+j) for i in range(3) for j in range(mm)]))
np.savez_compressed(f'out/{w}_head.npz',P=P,UV=A[:,3:5],NO=A[:,5:8],T=T,side=side,LT=LT,eyes=np.array([[*E['c'],*E['ic'],E['ir']] for E in EY.values()]),ext0=EXT[0][1],ext1=EXT[1][1],extf=np.array(EXT[0][2]),lipx=mx,lipz=mz,**{'S_'+k:v.astype(np.float32) for k,v in SH.items()});print('saved',w)
