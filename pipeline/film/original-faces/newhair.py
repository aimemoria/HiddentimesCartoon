"""Will's loose, swept-back waves (the owner's picture, Dec 30). Real strands in locks over the original head; the sculpted hair is only pressed down to a dark scalp under them. The face is not touched.
use: newhair.apply(head_object)  after ohead.attach; put h['new_hair']; delete object 'will_hair' and reload to get the original back"""
import numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
A=np.array([.084,.107,.100])                       # half sizes of the skull under the hair
def apply(h,seed=11,nl=430,per=190):
    me=h.data;n=len(me.vertices);M=np.array(h.matrix_world);R,t=M[:3,:3],M[:3,3];Ri=np.linalg.inv(R).T;rng=np.random.default_rng(seed)
    q=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',q);P=q.reshape(-1,3)@R.T+t;tn=np.zeros(n,np.float32);me.attributes['M_tone'].data.foreach_get('value',tn);D=np.load('/root/of/out/Will_head2.npz');m=len(D['P'])
    X=np.linalg.lstsq(np.c_[D['P'],np.ones(m)],P[:m],rcond=None)[0];LT=np.c_[D['LT'][:,:3],np.ones(len(D['LT']))]@X;eye=(LT[468]+LT[473])/2;C=eye+[0,.092,.024]
    H=np.zeros(n);H[:m]=1-tn[:m];H*=np.clip((P[:,2]-(C[2]-.115))/.01,0,1)*((P[:,2]>eye[2]+.045)|(P[:,1]>eye[1]+.035))
    u=(P-C)/A;rho=np.linalg.norm(u,axis=1);w=sm(H/.6);nr=np.where(rho>1,1+(rho-1)*(1-.93*w),rho);N=C+u/rho[:,None]*nr[:,None]*A;d=(N-P)*(w>0)[:,None]
    P2=P+d
    for kb in me.shape_keys.key_blocks:
        s=np.zeros(n*3,np.float32);kb.data.foreach_get('co',s);s=(s.reshape(-1,3)@R.T+t+d-t)@Ri;kb.data.foreach_set('co',s.astype(np.float32).ravel())
    me.vertices.foreach_set('co',((P2-t)@Ri).astype(np.float32).ravel());me.update()
    T=D['T'];ok=(H[T].min(1)>.55);tr=P2[T[ok]];ar=np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1);tree=BVHTree.FromPolygons([tuple(v) for v in P2[:m]],[tuple(int(a) for a in f) for f in T])
    def roots(k):
        i=rng.choice(len(tr),k,p=ar/ar.sum());r=rng.random((k,2));f=r.sum(1)>1;r[f]=1-r[f];return tr[i,0]+(tr[i,1]-tr[i,0])*r[:,:1]+(tr[i,2]-tr[i,0])*r[:,1:]
    from scipy.spatial import cKDTree
    c=roots(nl*8);keep=[0];kd=np.full(len(c),9.)
    for _ in range(nl-1):kd=np.minimum(kd,np.linalg.norm(c-c[keep[-1]],axis=1));keep.append(int(kd.argmax()))
    p=c[keep];K=48;s_=np.linspace(0,1,K);r=rng.normal(size=(nl,6))
    l=p-C;x,y,z=l.T;side=np.where(x+.010*rng.normal(size=nl)>.034-.25*np.clip(y+.02,0,1),1.,-1.)          # parted on his left
    top=sm((z-.035)/.045);front=sm((-.035-y)/.05);back=sm((y-.045)/.045);nape=sm((-.045-z)/.03);burn=(y<-.012)&(z<.010)
    L=(.092+.072*top+.026*front*top-.018*nape*(1-top)+.008*back)*(1+.13*r[:,0]);L=np.where(burn,.020,L);L=np.clip(L,.018,.200)
    hh=(.007+.018*top+.017*front*top+.004*back*(1-nape))*(1+.30*r[:,1]);hh=np.clip(np.where(burn,.002,hh),.0015,.052)
    G=np.zeros((nl,K,3));S=p.copy();ds=(L/(K-1))[:,None];hp=0
    for i in range(K):
        s=s_[i];e=S-C;un=nz(e/A);nn=nz(un/A);zt=sm((e[:,2]-.030)/.045);bk=sm((e[:,1]-.040)/.05);fr=sm((-.02-e[:,1])/.05)
        v=np.stack([side*(1.10*fr+.55)*zt+side*.10*(1-zt)*(1-bk)+.16*r[:,2],(.42+.55*(1-fr))*zt+(1-zt)*(.80*(1-bk)+.05)+.12*r[:,3],-(1-zt)*(.52+.65*bk)+0*s],1)
        v=nz(v-nn*(v*nn).sum(1)[:,None]);S=C+nz((S+v*ds-C)/A)*A if i else S;un=nz((S-C)/A);nn=nz(un/A);prof=np.sin(np.pi*min(1,s*1.35)**.62*.5)*(1-.42*sm((s-.45)/.55))
        G[:,i]=S+nn*(hh*prof)[:,None]
    G[:,0]=p
    # waves: neighbours move together, tips curl more
    T_=nz(np.gradient(G,axis=1));un=nz(nz((G-C)/A)/A);B=nz(np.cross(T_,un));wl=.088*(1+.18*r[:,4]);ph=22*x-15*y+20*z+.75*r[:,5];ph2=ph[:,None]+6.283*(s_[None]*L[:,None])/wl[:,None];am=(.0088*(1+.28*rng.normal(size=nl)))[:,None]*sm(s_*L[:,None]/.045)*(1+.7*s_**2)
    am[burn]*=.1;G=G+B*(am*np.sin(ph2))[...,None]+un*(am*.62*np.cos(ph2)+am*.45)[...,None]
    fl=nape[:,None]*sm((s_-.45)/.55)[None];G+=(un*(.010*fl)[...,None])                                   # ends lift away at the nape
    # a few strands fall on the forehead, to his right
    def spl(pts):from scipy.interpolate import CubicSpline as CS;pts=np.array(pts);a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];return CS(a/a[-1],pts)(s_)
    fh=LT[10];F=[]
    for x0,x1,z1,o in((-.002,-.050,-.020,.030),(-.012,-.058,-.026,.028),(-.022,-.066,-.030,.024),(.004,-.030,-.034,.034),(-.004,-.036,-.040,.032)):
        F.append(spl([fh+[x0,.016,.026],fh+[x0-.002,-.45*o+.002,.034],fh+[.65*x0+.35*x1,-.62*o,.014],fh+[.25*x0+.75*x1,-.42*o,z1*.35],fh+[x1,-.16*o+.004*(x1<-.045),z1*.85],fh+[x1-.007,-.10*o+.008*(x1<-.045),z1-.004]]))
    G=np.r_[G,np.array(F)];nf=len(F);LL=np.r_[L,np.full(nf,.10)]
    def out(Q,dist):
        Z=Q.reshape(-1,3).copy();dd=np.broadcast_to(dist,Q.shape[:-1]).ravel()
        for i,a in enumerate(Z):
            co,no,_,_=tree.find_nearest(Vector(a),.06)
            if co is None:continue
            g=(Vector(a)-co).dot(no)
            if g<dd[i]:Z[i]=np.array(co+no*dd[i])
        return Z.reshape(Q.shape)
    Lr=np.where(np.r_[burn,np.zeros(nf,bool)],.0035,np.r_[.0105*(1+.28*rng.normal(size=nl)).clip(.55,1.7),np.array([.0056,.0058,.0050,.0026,.0022])])
    G[:,1:]=out(G[:,1:],(np.minimum(1,s_[1:]*5)[None]*(Lr[:,None]*.75+.0008)))
    for _ in range(3):G[:,1:-1]=.5*G[:,1:-1]+.25*(G[:,:-2]+G[:,2:])
    # strands
    cnt=np.r_[np.full(nl,per),[110,120,90,45,35]];lk=np.repeat(np.arange(nl+nf),cnt);N_=len(lk);T_=nz(np.gradient(G,axis=1));a=nz(np.cross(T_,[.13,.2,.97]));b=np.cross(T_,a);th=rng.uniform(0,6.283,N_);rr=np.sqrt(rng.random(N_))
    cut=np.clip(1-.45*rng.random(N_)**1.5,0,1);tt=cut[:,None]*s_[None]*(K-1);i0=np.minimum(tt.astype(int),K-2);f=(tt-i0)[...,None];ix=lk[:,None];I=lambda Q:Q[ix,i0]*(1-f)+Q[ix,i0+1]*f
    s=tt/(K-1);tp=(1.25-.45*sm(s/.35))*(1-.62*s**1.6);an=th[:,None]+1.5*s*rng.normal(size=N_)[:,None]
    fz=rng.normal(size=(N_,2))*.0021;j=rng.uniform(0,6.283,(N_,2));fr_=rng.uniform(1.2,3.2,(N_,2));ex=[(fz[:,[q]]*np.sin(6.283*fr_[:,[q]]*s+j[:,[q]])*s**.7) for q in(0,1)]
    Q=I(G)+I(a)*((np.cos(an)*rr[:,None]*Lr[lk][:,None]*tp+ex[0]))[...,None]+I(b)*((np.sin(an)*rr[:,None]*Lr[lk][:,None]*tp+ex[1]))[...,None]
    fly=rng.random(N_)<.035;k=fly.sum();o=nz((Q[fly]-C));Q[fly]+=o*(.010*rng.random((k,1))*s[fly]**1.3)[...,None]+rng.normal(size=(k,1,3))*.007*(s[fly]**1.5)[...,None]
    rs=roots(N_);kd=cKDTree(rs);_,ii=kd.query(Q[:,0]);sh=(rs[ii]-Q[:,0]);Q+=sh[:,None]*((1-sm(s_/.22))[None,:,None])*(np.linalg.norm(sh,axis=1)<.012)[:,None,None]
    U=roots(26000);e=U-C;un=nz(nz(e/A)/A);zt=sm((e[:,2]-.030)/.045);bk=sm((e[:,1]-.040)/.05);sd=np.where(e[:,0]>.03-.25*np.clip(e[:,1]+.02,0,1),1.,-1.);v=np.stack([sd*.9*zt+sd*.05,.7*zt+(1-zt)*(.55*(1-bk)+.05),-(1-zt)*(.75+.4*bk)],1)+rng.normal(size=(len(U),3))*.22;v=nz(v-un*(v*un).sum(1)[:,None])
    kk=np.linspace(0,1,8);ln=(.020+.016*rng.random(len(U)))*np.where((e[:,1]<-.012)&(e[:,2]<.01),.45,1.);W=U[:,None]+v[:,None]*(ln[:,None]*kk)[...,None]+un[:,None]*((.0025+.0035*rng.random(len(U)))[:,None]*np.sin(kk*2.2))[...,None];e2=W-C;q2=np.linalg.norm(e2/A,axis=2);W=C+e2*np.maximum(1,1.012/q2)[...,None]*1.
    from hair import curves
    mt=bpy.data.materials.new('will_hair');mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear();ou=nt.nodes.new('ShaderNodeOutputMaterial');pb=nt.nodes.new('ShaderNodeBsdfPrincipled');hi=nt.nodes.new('ShaderNodeHairInfo');r1=nt.nodes.new('ShaderNodeMix');r2=nt.nodes.new('ShaderNodeMix')
    for z_ in(r1,r2):z_.data_type='RGBA'
    r1.inputs[6].default_value=(.030,.0145,.0075,1);r1.inputs[7].default_value=(.078,.038,.0185,1);r2.inputs[7].default_value=(.190,.098,.046,1);mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=.45;mp.inputs[4].default_value=.70
    L_=nt.links;L_.new(hi.outputs['Random'],r1.inputs[0]);L_.new(hi.outputs['Intercept'],mp.inputs[0]);L_.new(mp.outputs[0],r2.inputs[0]);L_.new(r1.outputs[2],r2.inputs[6]);L_.new(r2.outputs[2],pb.inputs['Base Color']);pb.inputs['Roughness'].default_value=.42;pb.inputs['Specular IOR Level'].default_value=.42;pb.inputs['Anisotropic'].default_value=.6;L_.new(pb.outputs[0],ou.inputs[0])
    curves('will_undercoat',W,.000060,.000020,mt);o=curves('will_hair',Q,.000062,.000022,mt);h['new_hair']=1.;print('hair strands',N_,'locks',nl);return o
