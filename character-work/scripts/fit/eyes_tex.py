"""eyeballs, expression warp and the approved face's colours on our movable face"""
import sys;w=sys.argv[1];src=open('/root/af/fit.py').read().split("# --- close to")[0];exec(src)
Z=np.load(f'/root/af/{w}_fitA.npz');X=Z['X'].copy();LT=Z['LT']
# UNFOLD: skin that crumpled between the jaw and the neck is smoothed out
fi_=[f for f,m in zip(F,MI) if SL[m]=='Face'];blk=np.linalg.norm(morph('L3/eyeBlinkLeft')+morph('L3/eyeBlinkRight'),axis=1)>.0002;earq=Q[:,[i for i,k_ in enumerate(kb) if k_.startswith('DEF-ear')]].sum(1)>.5;ed={}
for a_,f in enumerate(fi_):
    for a,b in zip(f,f[1:]+f[:1]):ed.setdefault((min(a,b),max(a,b)),[]).append(a_)
E_=np.array(list(ed));dgr=np.bincount(E_.ravel(),minlength=N)
def fn(P_):n=np.array([np.cross(P_[f[1]]-P_[f[0]],P_[f[2]]-P_[f[0]]) for f in fi_]);return n/(np.linalg.norm(n,axis=1)[:,None]+1e-15)
nb_=fn(B)
# only the strip under the ears: below the ear centre, behind the cheek, on the sides
ec_=X[earq].mean(0);ez0,ey0=X[earq][:,2].min(),X[earq][:,1].min();fx=np.unique([v for f in fi_ for v in f]);infa=np.zeros(N,bool);infa[fx]=True
jaw_=infa&(X[:,2]<ez0+.012)&(X[:,2]>ez0-.075)&(X[:,1]>ey0-.028)&(np.abs(X[:,0]-LT[1][0])>.030);X0_=X.copy()
print('X ear',ec_.round(3),ez0.round(3),ey0.round(3),'jaw verts',jaw_.sum())
def folds():
    nx=fn(X);bad=np.zeros(N,bool)
    for (a,b),q in ed.items():
        if len(q)==2 and nx[q[0]]@nx[q[1]]<.80 and nb_[q[0]]@nb_[q[1]]>.88 and side_[a] and side_[b]:bad[[a,b]]=True
    return bad
side_=infa&(X[:,2]<ez0+.016)&(X[:,2]>ez0-.095)&(X[:,1]>ey0-.050)&(np.abs(X[:,0]-LT[1][0])>.035)&~blk;own_=side_&~(earq&(X[:,2]>ez0+.006))
for rep in range(6):
    bad=folds();z_=bad.copy();print('X folds under ear',bad.sum(),'z',(X[bad][:,2]-ez0).min().round(3) if bad.any() else '',(X[bad][:,2]-ez0).max().round(3) if bad.any() else '')
    if not bad.any():break
    for _ in range(3+rep//2):z_[E_[z_[E_[:,0]],1]]=True;z_[E_[z_[E_[:,1]],0]]=True
    z_&=own_
    for _ in range(40):S_=np.zeros((N,3));np.add.at(S_,E_[:,0],X[E_[:,1]]);np.add.at(S_,E_[:,1],X[E_[:,0]]);X[z_]=.4*X[z_]+.6*S_[z_]/dgr[z_][:,None]
d_=X-X0_;l_=np.linalg.norm(d_,axis=1);X=X0_+d_*np.minimum(1,.009/(l_+1e-12))[:,None]
print('X moved',(l_>1e-6).sum(),'max mm',(np.linalg.norm(X-X0_,axis=1).max()*1000).round(2))
IR={'L':473,'R':468}   # viewer's right eye = character's left (+x)
sc=vs('Sclera_Cornea');info={}
lidv=np.nonzero((np.linalg.norm(morph('L3/eyeBlinkLeft')+morph('L3/eyeBlinkRight'),axis=1)>.0005)&(hw>.5))[0]
for sx,k_ in((1,'L'),(-1,'R')):
    r=near[B[near,0]*sx>0];b=B[sc];b=b[b[:,0]*sx>0];c0=(b.min(0)+b.max(0))/2;r0=(b[:,2].max()-b[:,2].min())/2
    wr=lambda V_:np.ptp(V_[r,0]);s_=wr(X)/wr(B)*{'Will':1.0,'Ina':1.0}[w];R1=r0*s_
    ii=IR[k_];P2=np.load(f'/root/af/{w}_f_lm.npy')[ii];ix,iz=(P2[0]-.5)*.36,hzT+(.5-P2[1])*.36
    rc=X[r].mean(0);cx=.5*ix+.5*(rc[0]+(c0[0]-B[r].mean(0)[0])*s_);cz=.6*iz+.4*(rc[2]+(c0[2]-B[r].mean(0)[2])*s_)
    # depth: the ball touches the inside of the lids without cutting them
    q=X[r];rad=np.hypot(q[:,0]-cx,q[:,2]-cz);cy=0;cy=np.min(q[:,1]+np.sqrt(np.maximum((R1+.0004)**2-rad**2,0))) if False else np.percentile(q[:,1]+np.sqrt(np.maximum((R1+.0004)**2-rad**2,0)),80)
    c1=np.array([cx,cy+{'Will':.0002,'Ina':.0012}[w],cz]);info[k_]=(c0,c1,s_,R1);m=EYE[B[EYE,0]*sx>0];X[m]=c1+(B[m]-c0)*s_
    print('X eye',k_,'scale',round(s_,3),'radius mm',round(R1*1e3,1),'centre',c1.round(4),'opening mm',(np.ptp(X[r],axis=0)*1e3).round(1))
# inside of the mouth follows the lips
mo=vs('Mouth','Tongue','Gums','Teeth');
# smooth warp from base space to fitted space for every expression
face=np.nonzero((hw>.9)&~np.isin(np.arange(N),EYE)&~np.isin(np.arange(N),mo)&(B[:,2]>1.55)&(B[:,1]<.12))[0];print('X warp points',len(face))
rb2=RBFInterpolator(B[face],X[face],smoothing=1e-7,kernel='thin_plate_spline',degree=1);X[mo]=rb2(B[mo])
te=vs('Teeth','Gums','Tongue');lipB,lipT=np.nanmean(LB[[13,14]],0),np.nanmean(LT[[13,14]],0);X[te]=(B[te]-lipB)@R0.T*k*.97+lipT;up=te[morph('L3/jawOpen')[te,2]>-.010];X[te]+=[0,.0025,0];X[te,0]=lipT[0]+(X[te,0]-lipT[0])*1.10;X[up]+=[0,0,-.0035];print('X teeth front to lip mm',((X[vs('Teeth')][:,1].min()-lipT[1])*1e3).round(1))
MG=.0017
def push(p,who_eye=None):   # lids slide over the eyeball
    for k_,(c0,c1,s_,R1) in info.items():
        d=p-c1;r=np.linalg.norm(d,axis=1);m=np.zeros(len(p),bool);m[lidv]=True;m&=(r<R1+MG)&(np.sign(p[:,0])==np.sign(c1[0]));p[m]=c1+d[m]/r[m][:,None]*(R1+MG)
    return p
X=push(X)
SH={}
for f in sorted(os.listdir(R+'morphs/L3')):
    n_=f[:-4];d=morph('L3/'+n_);mv=np.nonzero(np.linalg.norm(d,axis=1)>1e-5)[0];o=np.zeros((N,3));sel=mv[~np.isin(mv,EYE)]
    if len(sel):o[sel]=rb2(B[sel]+d[sel])-rb2(B[sel]);r_=te[np.isin(te,sel)];o[r_]=d[r_]@R0.T*k*.97
    if 'Look' not in n_ or 'Up' in n_ or 'Down' in n_ or 1:o=push(X+o)-X if 'jaw' not in n_ and 'mouth' not in n_ else o;o[EYE]=0
    SH[n_]=o.astype(np.float32)
# --- undo the source's arm pose: arms hang as in our rig's rest pose
dirB=(JB['upper_arm.L_tail']-JB['upper_arm.L_head'],JB['forearm.L_tail']-JB['upper_arm.L_tail'])
SHj,EL,WR=Z['U_sh'],Z['U_EL'],Z['U_WR'];W=np.zeros((N,3));wsum=np.zeros(N)
R1u=rot(EL-SHj,dirB[0]);R1f=rot(WR-EL,dirB[1]);rest=GW.copy()
for s,sx in(('.L',1),('.R',-1)):
    f_=np.array([sx,1,1.]);nm={'.L':'Left','.R':'Right'}[s];sh=SHj*f_;el=J[nm+'ForeArm'];wr=J[nm+'Hand'];db=[d*f_ for d in dirB]
    Ru=rot(el-sh,db[0]);Rf=rot(wr-el,db[1]);el2=sh+(el-sh)@Ru.T;wr2=el2+(wr-el)@Rf.T;Rh=Z['U_Rf'].T if s=='.L' else np.diag(f_)@Z['U_Rf'].T@np.diag(f_)
    # exact inverse of the pose for the hand, taken from its own mapping
    pts=[('ua',lambda p:sh+(p-sh)@Ru.T),('fa',lambda p:el2+(p-el)@Rf.T)]
    for g,fn in pts:j=G.index(g+s);W+=GW[:,[j]]*fn(X);wsum+=GW[:,j]
    j=G.index('ha'+s);hk={'Will':1.06,'Ina':.96}[w];wb=JB['forearm.L_tail']*f_;W+=GW[:,[j]]*(wr2+(B-wb)*hk);wsum+=GW[:,j]
W+=(1-wsum)[:,None]*X;W[:,2]-=W[:,2].min()
off=W[EYE[0]]-X[EYE[0]]
print('X final height',W[:,2].max().round(3),'hand',W[np.abs(W[:,0]).argmax()].round(3),'floor shift',off.round(4))
# unused parts of the source's texture sheet are filled from their neighbours, so seams never show
from PIL import Image as _I,ImageDraw as _D
from scipy.ndimage import distance_transform_edt as _edt,binary_erosion as _er
_h,_w=PX.shape[:2];_m=_I.new('L',(_w,_h),0);_d=_D.Draw(_m)
for t in TUV%1.00001:_d.polygon([(float(u*_w-.5),float(v*_h-.5)) for u,v in t],fill=255)
_c=_er(np.array(_m)>0,iterations=2);_,_ij=_edt(~_c,return_indices=True);PX=PX[_ij[0],_ij[1]]
# --- colours: every texel of the face map takes the colour of the approved face underneath
def bake(part,size=2048):
    from scipy.ndimage import distance_transform_edt
    fi=[i for i,m in enumerate(MI) if SL[m]==part];ls=np.r_[0,np.cumsum([len(f) for f in F])];uu=UV.reshape(-1,2);pos=np.full((size,size,3),np.nan,np.float32)
    # Catmull-Clark limit, as rendered
    me=bpy.data.meshes.new('t');me.from_pydata([tuple(v) for v in X],[],[F[i] for i in fi]);ul=me.uv_layers.new(name='u');ul.data.foreach_set('uv',np.concatenate([uu[ls[i]:ls[i+1]] for i in fi]).ravel());o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);md=o.modifiers.new('s','SUBSURF');md.levels=2;ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();ev.calc_loop_triangles();co=np.zeros(len(ev.vertices)*3);ev.vertices.foreach_get('co',co);co=co.reshape(-1,3);tv=np.array([t.vertices for t in ev.loop_triangles]);tl=np.array([t.loops for t in ev.loop_triangles]);u2=np.zeros(len(ev.loops)*2);ev.uv_layers[0].data.foreach_get('uv',u2);u2=u2.reshape(-1,2)
    for a,l in zip(tv,tl):
        q=u2[l]*size-.5;x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int);xs,ys=np.meshgrid(np.arange(max(x0,0),min(x1,size-1)+1),np.arange(max(y0,0),min(y1,size-1)+1))
        den=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(den)<1e-9:continue
        a_=((q[1,1]-q[2,1])*(xs-q[2,0])+(q[2,0]-q[1,0])*(ys-q[2,1]))/den;b_=((q[2,1]-q[0,1])*(xs-q[2,0])+(q[0,0]-q[2,0])*(ys-q[2,1]))/den;c_=1-a_-b_;m=(a_>-.02)&(b_>-.02)&(c_>-.02);pos[ys[m],xs[m]]=(a_[m][:,None]*co[a[0]]+b_[m][:,None]*co[a[1]]+c_[m][:,None]*co[a[2]])
    have=np.isfinite(pos[...,0]);p=pos[have].astype(float)
    # the painted eyes of the source must not land on the lids: move those samples just outside the eye outline
    outl={}
    from matplotlib.path import Path
    for k_,idx in(('R',RIM[:16]),('L',[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466])):
        c=np.array([LT[i][[0,2]] for i in idx]);m=c.mean(0);big=m+(c-m)*{'Will':[1.14,1.75],'Ina':[1.18,1.95]}[w];ins=Path(big).contains_points(p[:,[0,2]])&(p[:,1]<LT[idx,1].max()+.03)
        kt=cKDTree(np.concatenate([big+(np.roll(big,-1,0)-big)*u for u in np.linspace(0,1,12)]));_,j=kt.query(p[ins][:,[0,2]]);q=kt.data[j];p[ins,0]=q[:,0];p[ins,2]=q[:,1];print('X lid texels',k_,ins.sum())
    col=np.zeros((len(p),3),np.float32);h,wd=PX.shape[:2]
    for i in range(len(p)):
        q,n_,f,d=tb.find_nearest(Vector(p[i]))
        a,b,c=TV[TT[f]];v0,v1,v2=b-a,c-a,np.array(q)-a;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;dn=d00*d11-d01*d01+1e-18;vv=(d11*d20-d01*d21)/dn;ww=(d00*d21-d01*d20)/dn;uvp=TUV[f][0]*(1-vv-ww)+TUV[f][1]*vv+TUV[f][2]*ww
        fx,fy=(uvp[0]%1)*wd-.5,(uvp[1]%1)*h-.5;x0,y0=int(np.floor(fx)),int(np.floor(fy));tx,ty=fx-x0,fy-y0;x1,y1=min(x0+1,wd-1),min(y0+1,h-1);x0,y0=max(x0,0),max(y0,0)
        col[i]=(PX[y0,x0]*(1-tx)+PX[y0,x1]*tx)*(1-ty)+(PX[y1,x0]*(1-tx)+PX[y1,x1]*tx)*ty
    im=np.zeros((size,size,3),np.float32);im[have]=col;_,ij=distance_transform_edt(~have,return_indices=True);im=im[ij[0],ij[1]];g=bpy.data.images.new(part,size,size);g.pixels.foreach_set(np.concatenate([im,np.ones((size,size,1),np.float32)],2).ravel());g.filepath_raw=f'/root/af/{w}_{part}.png';g.file_format='PNG';g.save()
bake('Face',1536)
ex=dict(ecL=info['L'][1],ecR=info['R'][1],erL=info['L'][3],erR=info['R'][3])
np.savez_compressed(f'/root/af/{w}_fit.npz',W=W.astype(np.float32),X=X.astype(np.float32),shift=W-X,rim=near,hw=hw,**ex,**{'S_'+k_:v for k_,v in SH.items()})
