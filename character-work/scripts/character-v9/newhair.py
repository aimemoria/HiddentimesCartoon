"""Will's waves, version 2 (the owner, Dec 30, 10:02 AM): close to the skull, controlled waves on top, tapered at ears and neck, soft hairline. Version 1 is newhair_v1.py.
 Real strands in locks over the original head; the sculpted hair is only pressed down to a dark scalp under them. The face is not touched.
use: newhair.apply(head_object)  after ohead.attach; put h['new_hair']; delete object 'will_hair' and reload to get the original back"""
import numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
A=np.array([.0805,.1025,.0965])                       # half sizes of the skull under the hair
def apply(h,seed=11,nl=1150,per=105):
    me=h.data;n=len(me.vertices);M=np.array(h.matrix_world);R,t=M[:3,:3],M[:3,3];Ri=np.linalg.inv(R).T;rng=np.random.default_rng(seed)
    q=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',q);P=q.reshape(-1,3)@R.T+t;tn=np.zeros(n,np.float32);me.attributes['M_tone'].data.foreach_get('value',tn);D=np.load('/root/of/out/Will_head2.npz');m=len(D['P'])
    X=np.linalg.lstsq(np.c_[D['P'],np.ones(m)],P[:m],rcond=None)[0];LT=np.c_[D['LT'][:,:3],np.ones(len(D['LT']))]@X;eye=(LT[468]+LT[473])/2;C=eye+[0,.092,.024]
    H=np.zeros(n);H[:m]=1-tn[:m];H*=np.clip((P[:,2]-(C[2]-.115))/.01,0,1)*((P[:,2]>eye[2]+.045)|(P[:,1]>eye[1]+.035))
    # the sculpted hair becomes a scalp that runs on smoothly from the skin round it: no step at the forehead, temples or neck
    import scipy.sparse as sp,scipy.sparse.linalg as spl_
    from scipy.sparse.csgraph import dijkstra
    T0=D['T'];key=np.round(P[:m]/1e-5).astype(np.int64);_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();nu=len(fi);Pu=P[:m][fi];Hu=np.zeros(nu);np.maximum.at(Hu,inv,H[:m]);Tu=inv[T0]
    E_=np.concatenate([Tu[:,[0,1]],Tu[:,[1,2]],Tu[:,[2,0]]]);E_=np.unique(np.sort(E_[E_[:,0]!=E_[:,1]],1),axis=0);el=np.linalg.norm(Pu[E_[:,0]]-Pu[E_[:,1]],axis=1)+1e-6
    free=Hu>.08;W1=sp.coo_matrix((el,(E_[:,0],E_[:,1])),shape=(nu,nu)).tocsr();W1=W1+W1.T
    dskin=dijkstra(W1,indices=np.where(~free)[0],min_only=True);dskin=np.where(np.isfinite(dskin),dskin,.1)
    dhair=dijkstra(W1,indices=np.where(free)[0],min_only=True,limit=.02);eyez=eye[2]
    bh_=Pu[:,1]>C[1]+.012;free|=((dhair<.0035)&(Pu[:,2]>eyez+.03))|((dhair<.012)&bh_&(Pu[:,2]<eyez-.005))                                          # take the foot of the step along too, not near the ears
    A1=sp.coo_matrix((np.ones(len(E_)),(E_[:,0],E_[:,1])),shape=(nu,nu)).tocsr();A1=A1+A1.T;dg=np.asarray(A1.sum(1)).ravel();Lp=sp.eye(nu)-sp.diags(1/np.maximum(dg,1))@A1
    e_=nz((Pu-C)/A);tg=C+e_*A;pull=.030*sm((dskin-.022)/.030)*free;fr_i=np.where(free)[0];fx=np.where(~free)[0]
    BL=(Lp.T@Lp).tocsr();M_=BL[fr_i][:,fr_i]+sp.diags(pull[fr_i]+1e-9);rh=-BL[fr_i][:,fx]@Pu[fx]+(pull[fr_i]+1e-9)[:,None]*tg[fr_i];sv=spl_.splu(M_.tocsc());Nu=Pu.copy();Nu[fr_i]=np.stack([sv.solve(rh[:,k]) for k in range(3)],1)
    d=np.zeros((n,3));d[:m]=(Nu-Pu)[inv];w=np.zeros(n);w[:m]=free[inv];print('scalp',m,nu,free.sum(),'max move',np.linalg.norm(d,axis=1).max().round(3))
    # the neck edge of the sculpted hair hangs over the skin like the rim of a cap: draw it in until it meets the neck
    q0=P[:m]+d[:m];sk_=(H[:m]<.05)&(q0[:,1]>C[1]+.0);bk_=(w[:m]>0)&(q0[:,1]>C[1]+.0)&(q0[:,2]<C[2]-.030);from scipy.spatial import cKDTree as KT_
    ax_=np.array([C[0],C[1]-.015]);rad=lambda q:np.hypot(*(q[:,:2]-ax_).T);an_=lambda q:np.arctan2(q[:,0]-ax_[0],q[:,1]-ax_[1]);low_=q0[bk_];zb=low_[:,2].min();
    sb=q0[sk_&(q0[:,2]<C[2]-.055)];kt=KT_(np.c_[an_(sb)*.07,sb[:,2]]);_d,_i=kt.query(np.c_[an_(low_)*.07,low_[:,2]-.004]);gap=rad(low_)-rad(sb)[_i];lowz=sm((C[2]-.030-low_[:,2])/.040)*np.clip(1-_d/.05,0,1);sh=np.clip(gap+.0006,0,.02)*lowz
    print('nape',len(low_),len(sb),'overhang mm',np.percentile(gap[lowz>.7],[10,50,90]).round(4)*1e3 if (lowz>.7).any() else None);dv=low_[:,:2]-ax_;dv/=np.linalg.norm(dv,axis=1)[:,None];d[np.where(bk_)[0],:2]-=dv*sh[:,None]
    P2=P+d
    for kb in me.shape_keys.key_blocks:
        s=np.zeros(n*3,np.float32);kb.data.foreach_get('co',s);s=(s.reshape(-1,3)@R.T+t+d-t)@Ri;kb.data.foreach_set('co',s.astype(np.float32).ravel())
    me.vertices.foreach_set('co',((P2-t)@Ri).astype(np.float32).ravel());me.update()
    T=D['T'];ok=(H[T].min(1)>.55);tr=P2[T[ok]];ar=np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1);tree=BVHTree.FromPolygons([tuple(v) for v in P2[:m]],[tuple(int(a) for a in f) for f in T])
    def surf(Z,lim=.75):                       # the scalp in the direction of each point
        sh=Z.shape;e=(Z-C).reshape(-1,3);u_=nz(e);el_=1/np.linalg.norm(u_/A,axis=1);R_=el_.copy();c0=Vector(C)
        for i,a in enumerate(u_):
            v_=Vector(a);h_=tree.ray_cast(c0+v_*(el_[i]*lim),v_,.08)[0]
            if h_ is not None:R_[i]=(h_-c0).length
        return (C+u_*R_[:,None]).reshape(sh)
    def roots(k):
        i=rng.choice(len(tr),k,p=ar/ar.sum());r=rng.random((k,2));f=r.sum(1)>1;r[f]=1-r[f];return tr[i,0]+(tr[i,1]-tr[i,0])*r[:,:1]+(tr[i,2]-tr[i,0])*r[:,1:]
    from scipy.spatial import cKDTree
    c=roots(nl*8);keep=[0];kd=np.full(len(c),9.)
    for _ in range(nl-1):kd=np.minimum(kd,np.linalg.norm(c-c[keep[-1]],axis=1));keep.append(int(kd.argmax()))
    p=c[keep];K=48;s_=np.linspace(0,1,K);r=rng.normal(size=(nl,6))
    l=p-C;x,y,z=l.T;side=np.where(x+.010*rng.normal(size=nl)>.034-.25*np.clip(y+.02,0,1),1.,-1.)          # parted on his left
    top=sm((z-.035)/.045);front=sm((-.035-y)/.05);back=sm((y-.045)/.045);nape=sm((-.045-z)/.03);burn=(y<-.012)&(z<.010)
    low=sm((.012-z)/.055)*(1-top);ear=np.exp(-((y-.012)/.030)**2)*sm((.030-z)/.035)                      # low = towards the neck, ear = around the ears
    L=(.056+.050*top+.018*front*top+.010*back*(1-low)-.032*low-.022*ear)*(1+.16*r[:,0]);L=np.where(burn,.012,L);L=np.clip(L,.010,.135)
    hh=(.0042+.0120*top+.0085*front*top+.0030*back*(1-low)-.0022*low)*(1+.16*r[:,1]);hh=hh*(1-.55*sm((abs(x)-.040)/.028))*.92;hh=np.clip(np.where(burn,.0014,hh),.0012,.030)
    G=np.zeros((nl,K,3));S=p.copy();ds=(L/(K-1))[:,None];hp=0
    for i in range(K):
        s=s_[i];e=S-C;un=nz(e/A);nn=nz(un/A);zt=sm((e[:,2]-.030)/.045);bk=sm((e[:,1]-.040)/.05);fr=sm((-.02-e[:,1])/.05)
        v=np.stack([side*(.46*fr+.28)*zt+side*.08*(1-zt)*(1-bk)-.18*np.sign(e[:,0])*bk*(1-zt)+.07*r[:,2],(.80+.20*(1-fr))*zt+(1-zt)*(.78*(1-bk)+.05)+.10*r[:,3],-(1-zt)*(.52+.65*bk)+0*s],1)
        v=nz(v-nn*(v*nn).sum(1)[:,None]);S=surf(S+v*ds) if i else S;un=nz((S-C)/A);nn=nz(un/A);prof=np.sin(np.pi*min(1,s*1.35)**.62*.5)*(1-.80*sm((s-.40)/.60))
        G[:,i]=S+nn*(hh*prof)[:,None]
    G[:,0]=p
    # waves: neighbours move together, tips curl more
    T_=nz(np.gradient(G,axis=1));un=nz(nz((G-C)/A)/A);B=nz(np.cross(T_,un));wl=.088*(1+.18*r[:,4]);ph=22*x-15*y+20*z+.75*r[:,5];ph2=ph[:,None]+6.283*(s_[None]*L[:,None])/wl[:,None];am=(.0088*(.26+.78*top+.10*back*(1-low)-.18*low).clip(.05)*(1+.15*rng.normal(size=nl)))[:,None]*sm(s_*L[:,None]/.035)*(1+.45*s_**2)
    am[burn]*=.1;G=G+B*(am*np.sin(ph2))[...,None]+un*((am*.42*np.cos(ph2)+am*.24)*(1-.75*sm((s_-.5)/.5))[None])[...,None]
    fl=nape[:,None]*sm((s_-.45)/.55)[None];G+=(un*(.0*fl)[...,None])                                   # ends lift away at the nape
    # a few strands fall on the forehead, to his right
    def spl(pts):from scipy.interpolate import CubicSpline as CS;pts=np.array(pts);a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];return CS(a/a[-1],pts)(s_)
    fh=LT[10];F=[]
    for x0,x1,z1,o in((-.006,-.052,-.012,.022),(-.014,-.060,-.018,.020),(-.002,-.040,-.022,.024)):
        F.append(spl([fh+[x0,.014,.010],fh+[x0-.002,-.35*o+.004,.017],fh+[.65*x0+.35*x1,-.50*o,.006],fh+[.25*x0+.75*x1,-.42*o,z1*.35],fh+[x1,-.16*o+.004*(x1<-.045),z1*.85],fh+[x1-.007,-.10*o+.008*(x1<-.045),z1-.004]]))
    G=np.r_[G,np.array(F)];nf=len(F);LL=np.r_[L,np.full(nf,.10)]
    def out(Q,dist):
        Z=Q.reshape(-1,3).copy();dd=np.broadcast_to(dist,Q.shape[:-1]).ravel()
        for i,a in enumerate(Z):
            co,no,_,_=tree.find_nearest(Vector(a),.06)
            if co is None:continue
            g=(Vector(a)-co).dot(no)
            if g<dd[i]:Z[i]=np.array(co+no*dd[i])
        return Z.reshape(Q.shape)
    Lr=np.where(np.r_[burn,np.zeros(nf,bool)],.0035,np.r_[(.0040+.0034*top+.0010*back*(1-low)-.0012*low)*(1+.30*rng.normal(size=nl)).clip(.5,1.7),np.array([.0030,.0022,.0014])])
    G[:,1:]=out(G[:,1:],(np.minimum(1,s_[1:]*5)[None]*(Lr[:,None]*.75+.0008)))
    for _ in range(3):G[:,1:-1]=.5*G[:,1:-1]+.25*(G[:,:-2]+G[:,2:])
    # strands
    cnt=np.r_[np.full(nl,per),[42,26,14]];lk=np.repeat(np.arange(nl+nf),cnt);N_=len(lk);T_=nz(np.gradient(G,axis=1));a=nz(np.cross(T_,[.13,.2,.97]));b=np.cross(T_,a);th=rng.uniform(0,6.283,N_);rr=np.sqrt(rng.random(N_))
    cut=np.clip(1-.45*rng.random(N_)**1.5,0,1);tt=cut[:,None]*s_[None]*(K-1);i0=np.minimum(tt.astype(int),K-2);f=(tt-i0)[...,None];ix=lk[:,None];I=lambda Q:Q[ix,i0]*(1-f)+Q[ix,i0+1]*f
    s=tt/(K-1);tp=(1.25-.45*sm(s/.35))*(1-.62*s**1.6);an=th[:,None]+1.5*s*rng.normal(size=N_)[:,None]
    fz=rng.normal(size=(N_,2))*.0021;j=rng.uniform(0,6.283,(N_,2));fr_=rng.uniform(1.2,3.2,(N_,2));ex=[(fz[:,[q]]*np.sin(6.283*fr_[:,[q]]*s+j[:,[q]])*s**.7) for q in(0,1)]
    Q=I(G)+I(a)*((np.cos(an)*rr[:,None]*Lr[lk][:,None]*tp+ex[0]))[...,None]+I(b)*((np.sin(an)*rr[:,None]*Lr[lk][:,None]*tp+ex[1]))[...,None]
    fly=rng.random(N_)<.014;k=fly.sum();o=nz((Q[fly]-C));Q[fly]+=o*(.0050*rng.random((k,1))*s[fly]**1.3)[...,None]+rng.normal(size=(k,1,3))*.0040*(s[fly]**1.5)[...,None]
    rs=roots(N_);kd=cKDTree(rs);_,ii=kd.query(Q[:,0]);sh=(rs[ii]-Q[:,0]);Q+=sh[:,None]*((1-sm(s_/.22))[None,:,None])*(np.linalg.norm(sh,axis=1)<.012)[:,None,None]
    U=roots(42000);e=U-C;un=nz(nz(e/A)/A);zt=sm((e[:,2]-.030)/.045);bk=sm((e[:,1]-.040)/.05);sd=np.where(e[:,0]>.03-.25*np.clip(e[:,1]+.02,0,1),1.,-1.);v=np.stack([sd*.9*zt+sd*.05,.7*zt+(1-zt)*(.55*(1-bk)+.05),-(1-zt)*(.75+.4*bk)],1)+rng.normal(size=(len(U),3))*.22;v=nz(v-un*(v*un).sum(1)[:,None])
    kk=np.linspace(0,1,8);ln=(.020+.016*rng.random(len(U)))*np.where((e[:,1]<-.012)&(e[:,2]<.01),.45,1.);W=U[:,None]+v[:,None]*(ln[:,None]*kk)[...,None]+un[:,None]*((.0025+.0035*rng.random(len(U)))[:,None]*np.sin(kk*2.2))[...,None];B_=surf(W);dr=np.linalg.norm(W-C,axis=2)-np.linalg.norm(B_-C,axis=2);W=C+(B_-C)*(1+(np.clip(dr,.0006,.0055)/np.linalg.norm(B_-C,axis=2)))[...,None]
    # soft hairline: short fine hairs, thinning out over the last 7 mm in front of the hair
    bd=np.where((H[:m]>.25)&(H[:m]<.8))[0];q_=P2[bd];k=52000;i=np.r_[rng.integers(0,len(q_),14000),rng.choice(np.where((q_[:,1]>C[1]+.015))[0],38000)];f_=rng.random(k)**1.5*np.where(q_[i][:,1]>C[1]+.015,.0125,.0070);b_=q_[i]+rng.normal(size=(k,3))*.0030
    e=b_-C;un=nz(nz(e/A)/A);zt=sm((e[:,2]-.020)/.04);vv=np.stack([.35*np.sign(e[:,0])*zt,.55+.30*zt,.75*zt-(1-zt)*.55],1)+rng.normal(size=(k,3))*.22;vv=nz(vv-un*(vv*un).sum(1)[:,None])
    b_=b_-nz(np.stack([0*zt,.35+0*zt,.8*zt-.1],1))*(f_*np.where(b_[:,1]>C[1]+.015,0,1))[:,None];nb=b_[:,1]>C[1]+.015;b_[nb,2]-=(2.4*f_[nb]-.002)*sm((C[2]-.02-b_[nb,2])/.03);ln=(.008+.013*rng.random(k))*np.where(zt>.3,1.,np.where(nb,.50,.42));BH=b_[:,None]+vv[:,None]*(ln[:,None]*kk)[...,None]
    sh_=BH.shape;Z=BH.reshape(-1,3);lift=np.tile(.0002+.0016*kk,k)
    for a_ in range(len(Z)):
        co,no,_,_=tree.find_nearest(Vector(Z[a_]),.06)
        if co is not None:Z[a_]=np.array(co+no*lift[a_])
    BH=Z.reshape(sh_)
    from hair import curves
    mt=bpy.data.materials.new('will_hair');mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear();ou=nt.nodes.new('ShaderNodeOutputMaterial');pb=nt.nodes.new('ShaderNodeBsdfPrincipled');hi=nt.nodes.new('ShaderNodeHairInfo');r1=nt.nodes.new('ShaderNodeMix');r2=nt.nodes.new('ShaderNodeMix')
    for z_ in(r1,r2):z_.data_type='RGBA'
    r1.inputs[6].default_value=(.030,.0145,.0075,1);r1.inputs[7].default_value=(.098,.049,.024,1);r2.inputs[7].default_value=(.190,.098,.046,1);mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=.45;mp.inputs[4].default_value=.70
    L_=nt.links;L_.new(hi.outputs['Random'],r1.inputs[0]);L_.new(hi.outputs['Intercept'],mp.inputs[0]);L_.new(mp.outputs[0],r2.inputs[0]);L_.new(r1.outputs[2],r2.inputs[6]);L_.new(r2.outputs[2],pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.36;pb.inputs['Specular IOR Level'].default_value=.50;pb.inputs['Anisotropic'].default_value=.6;L_.new(pb.outputs[0],ou.inputs[0])
    curves('will_undercoat',W,.000060,.000020,mt);curves('will_hairline',BH,.000040,.000014,mt);o=curves('will_hair',Q,.000062,.000022,mt);h['new_hair']=1.;print('hair strands',N_,'locks',nl);return o
