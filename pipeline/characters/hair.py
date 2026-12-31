# groomed hair as thousands of real strands (Blender hair curves): roots on the scalp, laid in locks, tapered
import bpy,numpy as np
from mathutils.bvhtree import BVHTree;from mathutils import Vector
from human import F,MI,SL,UV,N,R,sm
from PIL import Image
def facearea(W,names=('Face',)):
    T=[];U=[];o=0
    for f,m in zip(F,MI):
        if SL[m] in names:
            for i in range(1,len(f)-1):T.append((f[0],f[i],f[i+1]));U.append((o,o+i,o+i+1))
        o+=len(f)
    return np.array(T),UV.reshape(-1,2)[np.array(U)]
def scatter(W,mask,n,rng,names=('Face',)):   # n points on the skin with density from a mask function(uv,pos)
    T,U=facearea(W,names);P=W[T];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);i=rng.choice(len(T),n*8,p=ar/ar.sum());r=rng.random((len(i),2));f=r.sum(1)>1;r[f]=1-r[f];b=np.c_[1-r.sum(1),r]
    p=(P[i]*b[:,:,None]).sum(1);u=(U[i]*b[:,:,None]).sum(1);nn=np.cross(P[i,1]-P[i,0],P[i,2]-P[i,0]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;k=rng.random(len(p))<mask(u,p);return p[k][:n],nn[k][:n],u[k][:n]
_m=np.asarray(Image.open(R+'textures/Head_ScalpBeardShadowMask.png').convert('RGB')).astype(float)/255
def masku(u,c):h,w=_m.shape[:2];return _m[np.clip(((1-u[:,1])*h).astype(int),0,h-1),np.clip((u[:,0]*w).astype(int),0,w-1),c]
def hairmat(n,col,col2,rough=.32,spec=.5):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];hi=t.nodes.new('ShaderNodeHairInfo');mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*col,1);mx.inputs[7].default_value=(*col2,1);t.links.new(hi.outputs['Random'],mx.inputs[0]);t.links.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Anisotropic'].default_value=.7;return m
def curves(name,S,r0,r1,m,parent=None):   # S: (n,k,3)
    n,k=S.shape[:2];cu=bpy.data.hair_curves.new(name);cu.add_curves([k]*n);cu.position_data.foreach_set('vector',S.astype(np.float32).ravel());t=np.linspace(0,1,k);rad=np.tile(r0*(1-t**2.2)+r1*t**2.2,n)
    a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',rad.astype(np.float32));o=bpy.data.objects.new(name,cu);bpy.context.scene.collection.objects.link(o);cu.materials.append(m);return o
def bvh(W,names=('Face','Torso','Arms')):return BVHTree.FromPolygons([tuple(v) for v in W],[f for f,m in zip(F,MI) if SL[m] in names])
def pushout(tree,P,d):
    Q=P.reshape(-1,3).copy();dd=np.broadcast_to(d,P.shape[:-1]).ravel()
    for i,p in enumerate(Q):
        c,n,_,l=tree.find_nearest(p)
        if c is None:continue
        s=(Vector(p)-c).dot(n)
        if s<dd[i]:Q[i]=c+n*dd[i]
    return Q.reshape(P.shape)
def groom(W,S,who,n=17000,seed=3):
    rng=np.random.default_rng(seed);ez=W[np.array([0])];from human import EYE
    e=W[EYE];e=e[e[:,0]>0].mean(0);top=W[:,2].max();hc=np.array([0,e[1]+.085,e[2]+.03])
    p,nn,u=scatter(W,lambda u,p:(masku(u,1)>.45)*(p[:,2]>e[2]-.09),n,rng);K=14 if who[0]=='w' else 22;tree=bvh(W)
    part=.022 if who[0]=='w' else 0.;side=np.where(p[:,0]>part,1,-1);ax=np.abs(p[:,0]);up=np.clip((p[:,2]-e[2]-.03)/(top-e[2]-.03),0,1);fr=np.clip((hc[1]-p[:,1])/.10,-1,1)
    # lock centres: strands share the shape of the nearest lock and gather towards its tip
    nl=150 if who[0]=='w' else 170;ci=rng.choice(len(p),nl,replace=False);from scipy.spatial import cKDTree;_,lk=cKDTree(p[ci]*[1,1,1]).query(p);lr=rng.normal(size=(nl,4))
    t=np.linspace(0,1,K)
    def path(p,nn,side,up,fr,ax,r):
        q=len(p);G=np.zeros((q,K,3));G[:,0]=p
        if who[0]=='w':   # short, swept back and over from a side parting, a little unruly
            L=(.030+.062*up**1.0+.012*np.clip(fr,0,1)*up)*(1+.10*r[:,0]);d0=np.stack([side*(.38+.25*up)+.14*r[:,1],.35+.75*up+.10*r[:,2]-.10*(1-up),-.75*(1-up)**1.2+.18*up+.05*r[:,3]],1);lift=(.55+.55*np.clip(fr,0,1)*up)*up;d=d0/np.linalg.norm(d0,axis=1)[:,None]
            d=d-nn*(d*nn).sum(1)[:,None];d/=np.linalg.norm(d,axis=1)[:,None]+1e-9
            for i in range(1,K):
                s=t[i];v=d+nn*(lift*(1-1.35*s))[:,None]*1.0+np.stack([0*s*side,0*side,-(.55*s*(.35+up))],1);v/=np.linalg.norm(v,axis=1)[:,None];G[:,i]=G[:,i-1]+v*(L/(K-1))[:,None]
        else:              # long, wet and heavy: hugs the skull from a centre parting, then hangs straight past the shoulders
            tgt=e[2]-.36-.06*np.abs(r[:,0]);L=(p[:,2]-tgt)*1.08;back=np.clip((p[:,1]-hc[1]+.03)/.08,0,1)
            hv=W[(W[:,2]>e[2]+.0)];A=np.array([np.abs(hv[:,0]).max()*.985,(hv[:,1].max()-hv[:,1].min())/2,top-e[2]]);cy=(hv[:,1].max()+hv[:,1].min())/2;C0=np.array([0,cy,e[2]])
            for i in range(1,K):
                g=G[:,i-1];dl=g-C0;nr=dl/A**2;nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9
                want=np.stack([side*(1.0-.5*back),.16+.70*back+0*side,-.55+0*side],1)+np.stack([.05*r[:,1],.08*r[:,2],0*side],1);v=want-nr*(want*nr).sum(1)[:,None];v/=np.linalg.norm(v,axis=1)[:,None]+1e-9
                dn=sm((e[2]+.035-g[:,2])/.05);hang=np.stack([side*.02+.05*r[:,1],.02+.05*r[:,2],-1+0*side],1);v=v*(1-dn)[:,None]+hang*dn[:,None];v/=np.linalg.norm(v,axis=1)[:,None];G[:,i]=g+v*(L/(K-1))[:,None]
        return G
    C=path(p[ci],nn[ci],side[ci],up[ci],fr[ci],ax[ci],lr);O=path(p,nn,side,up,fr,ax,lr[lk]);same=side==side[ci][lk]
    g=(t**1.3)*(.72 if who[0]=='w' else .80);tgt=C[lk]+(p-p[ci][lk])[:,None]*(.28 if who[0]=='w' else .22);G=O*(1-g[None,:,None])+tgt*g[None,:,None];G[~same]=O[~same]
    G+=np.cumsum(rng.normal(size=G.shape),1)*(.00022 if who[0]=='w' else .00030)*t[None,:,None]
    lay=.0025+.0045*rng.random(len(p));G[:,1:]=pushout(tree,G[:,1:],(lay[:,None]*np.minimum(1,t[1:]*4)[None]))
    G[:,0]=p-nn*.001;L=np.ones(len(p));cut=(1-.18*rng.random(len(p)));return G
def skull_walk(tree,P0,dirs,L,K,lay,target=None,pull=None):   # strands that lie on the head and follow it round
    n=len(P0);G=np.zeros((n,K,3));G[:,0]=P0;d=dirs.copy()
    for i in range(1,K):
        g=G[:,i-1]
        if target is not None:
            v=target-g;dist=np.linalg.norm(v,axis=1)[:,None];v/=dist+1e-9;d=.55*d+.45*v;st=dist[:,0]/(K-i)
            st=np.maximum(st,0)*1.02
        else:st=L/(K-1)
        d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;q=g+d*st[:,None];G[:,i]=pushout(tree,q[:,None],(lay*min(1,i/3))[:,None])[:,0]
        d=G[:,i]-g
    return G
def frames(G):
    T=np.gradient(G,axis=1);T/=np.linalg.norm(T,axis=2)[...,None]+1e-9;a=np.cross(T,np.array([0,1.,.2]));a/=np.linalg.norm(a,axis=2)[...,None]+1e-9;return a,np.cross(T,a)
def wave(G,lk,nl,amp,freq,rng,start=.12,jit=.25):   # natural waves shared by each lock, with a little life in every strand
    n,K=G.shape[:2];t=np.linspace(0,1,K);A,B=frames(G);ph=rng.uniform(0,6.28,nl)[lk]+rng.normal(size=n)*jit;fq=freq*(1+.22*rng.normal(size=nl)[lk]);am=amp*(.65+.7*rng.random(nl)[lk])*(1+.2*rng.normal(size=n));e=np.clip((t-start)/.35,0,1)
    x=6.283*fq[:,None]*t[None]+ph[:,None];return G+A*(am[:,None]*e*np.sin(x))[...,None]+B*(am[:,None]*e*.7*np.cos(x))[...,None]
def resample(G,K):
    t=np.linspace(0,G.shape[1]-1,K);i=np.minimum(t.astype(int),G.shape[1]-2);f=(t-i)[None,:,None];p0=G[:,np.maximum(i-1,0)];p1=G[:,i];p2=G[:,i+1];p3=G[:,np.minimum(i+2,G.shape[1]-1)];return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f**2+(-p0+3*p1-3*p2+p3)*f**3)
def rope(C,r,n,rng,twist=0.,taper=None):   # a bundle of strands along a path
    K=len(C);T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];a=np.cross(T,[.13,.2,.97]);a/=np.linalg.norm(a,axis=1)[:,None]+1e-9;b=np.cross(T,a);th=rng.uniform(0,6.28,n);q=np.sqrt(rng.random(n))*(1+.06*rng.normal(size=n));tp=np.ones(K) if taper is None else taper;an=th[:,None]+twist*np.linspace(0,1,K)[None]
    return C[None]+(a[None]*np.cos(an)[...,None]+b[None]*np.sin(an)[...,None])*(q[:,None]*r*tp[None])[...,None]
def groom(W,S,who,seed=3,body=None):   # returns a list of strand sets
    from designs import CFG
    h=CFG[who]['hair'];rng=np.random.default_rng(seed);from human import EYE
    e=W[EYE];e=e[e[:,0]>0].mean(0);top=W[:,2].max();hv=W[W[:,2]>e[2]];cy=(hv[:,1].max()+hv[:,1].min())/2;back=hv[:,1].max()
    n=26000 if who[0]=='w' else 34000;p,nn,u=scatter(W,lambda u,p:np.clip((masku(u,1)-.25)*2.2,0,1)*(p[:,2]>e[2]-.095),n,rng);tree=bvh(W);from scipy.spatial import cKDTree
    n=len(p);nl=260 if h['kind']=='swept' else 210;ci=rng.choice(n,nl,replace=False);_,lk=cKDTree(p[ci]).query(p);lr=rng.normal(size=(nl,4));t=lambda K:np.linspace(0,1,K);lay=.0020+.0060*rng.random(n)**1.3;out=[]
    if h['kind']=='swept':
        K=20;side=np.tanh((p[:,0]-h['part'])/.022);up=np.clip((p[:,2]-e[2]-.03)/(top-e[2]-.03),0,1);fr=np.clip((cy-.02-p[:,1])/.08,-1,1)
        def path(p,nn,side,up,fr,r):
            q=len(p);G=np.zeros((q,K,3));G[:,0]=p;L=h['L']*(.020+.058*up**.9+.014*np.clip(fr,0,1)*up)*(1+.16*r[:,0]);d=np.stack([side*(.42-.02*up)+.20*r[:,1],.34+.85*up+.16*r[:,2]-.10*(1-up),-.80*(1-up)**1.2+.15*up+.08*r[:,3]],1);d/=np.linalg.norm(d,axis=1)[:,None];d-=nn*(d*nn).sum(1)[:,None];d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;lift=(.34+h.get('lift',.45)*np.clip(fr,0,1)*up)*up+.06
            for i in range(1,K):
                s=i/(K-1);v=d+nn*(lift*(1-1.45*s))[:,None]+np.stack([0*s*side,0*side,-(.70*s*(.35+up))],1);v/=np.linalg.norm(v,axis=1)[:,None];G[:,i]=G[:,i-1]+v*(L/(K-1))[:,None]
            return G
        C=path(p[ci],nn[ci],side[ci],up[ci],fr[ci],lr);O=path(p,nn,side,up,fr,lr[lk]+rng.normal(size=(n,4))*.25);same=np.abs(side-side[ci][lk])<.8;g=t(K)**1.4*.62;T_=C[lk]+(p-p[ci][lk])[:,None]*.40;G=O*(1-g[None,:,None])+T_*g[None,:,None];G[~same]=O[~same]
        G=wave(G,lk,nl,h['curl'],h['freq'],rng,.10);fly=rng.random(n)<.05;G[fly]=wave(G[fly],lk[fly],nl,.006,2.,rng,.05,2.);G[:,1:]=pushout(tree,G[:,1:],(lay[:,None]*np.minimum(1,t(K)[1:]*4)[None]));G[:,0]=p-nn*.001;return [resample(G,40)]
    side=np.where(p[:,0]>(0 if h['kind']=='loose' else .012)+.004*np.sin(p[:,1]*140),1,-1);nape=np.array([0,back-.012,e[2]-.080])
    if h['kind']=='loose':
        K=30;C0=np.array([0,cy,e[2]]);A=np.array([np.abs(hv[:,0]).max(),back-cy,top-e[2]]);bk=np.clip((p[:,1]-cy+.045)/.06,0,1);L=(p[:,2]-(e[2]-.40-.05*lr[lk,0]))*1.06;G=np.zeros((n,K,3));G[:,0]=p;vol=.006+.016*rng.random(n);r=lr[lk]+.3*rng.normal(size=(n,4))
        for i in range(1,K):
            g=G[:,i-1];dl=g-C0;nr=dl/A**2;nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9;want=np.stack([side*(1.05-.55*bk),.22+.75*bk,-.55+0*side],1)+np.stack([.08*r[:,1],.10*r[:,2],0*side],1);v=want-nr*(want*nr).sum(1)[:,None]*.85;v/=np.linalg.norm(v,axis=1)[:,None]+1e-9;dn=sm((e[2]+.02-g[:,2])/.07);hang=np.stack([side*(.10-.16*sm((e[2]-.10-g[:,2])/.12))*(1-bk)+.05*r[:,1],.10*(1-bk)+.03*r[:,2]+.02,-1+0*side],1);v=v*(1-dn)[:,None]+hang*dn[:,None];v/=np.linalg.norm(v,axis=1)[:,None];q=g+v*(L/(K-1))[:,None];s=i/(K-1);G[:,i]=pushout(tree,q[:,None],(vol*min(1,s*5))[:,None])[:,0]
        g=t(K)**1.2*.70;T_=G[ci][lk]+(p-p[ci][lk])[:,None]*.35;same=(side==side[ci][lk]);X=G*(1-g[None,:,None])+T_*g[None,:,None];X[~same]=G[~same];G=resample(X,56);G=wave(G,lk,nl,h['curl'],h['freq'],rng,.22)
        if body is not None:
            lo=G[...,2]<e[2]-.13;q=G[lo];G[lo]=pushout(body,q[:,None],np.full((len(q),1),.006)+.010*rng.random((len(q),1)))[:,0];G[:,1:-1]=.5*G[:,1:-1]+.25*(G[:,:-2]+G[:,2:])
        return [G]
    # swept back softly to the nape, then knotted or braided
    K=26;sf=np.where(p[:,1]>cy-.01,np.tanh(p[:,0]/.03)+.35*rng.normal(size=n),side);tg=nape+np.stack([sf*(.004+.010*rng.random(n)),.004*rng.normal(size=n),.012*rng.normal(size=n)],1);d0=np.stack([sf*.75,.55+0*side,-.35+0*side],1);d0-=nn*(d0*nn).sum(1)[:,None];d0+=nn*.25;G=skull_walk(tree,p,d0,None,K,lay*.45+.006+h.get('vol',0)*np.clip((p[:,2]-e[2]-.02)/.05,0,1)*(.7+.3*rng.random(n)),tg);G=resample(G,44);G=wave(G,lk,nl,h['curl']*.22,h['freq'],rng,.10);g=np.linspace(0,1,44)[None,:,None]**3;G=G*(1-g)+(tg[:,None]+0*G)*g;G[:,0]=p-nn*.001;out=[G]
    if h['kind']=='knot':
        k=90;a=np.linspace(0,2*np.pi*2.35,k);rr=np.linspace(.031,.008,k);c0=nape+[0,.026,-.004];C=c0+np.stack([rr*np.cos(a),.012*np.linspace(0,1,k)-.004,rr*np.sin(a)*.95],1);out.append(rope(C,.0150,5200,rng,5.,np.r_[np.linspace(.5,1,8),np.ones(k-20),np.linspace(1,.35,12)]))
    else:
        k=130;s=np.linspace(0,1,k);P_=np.array([nape+[0,.012,-.004],nape+[.040,.010,-.035],[.088,cy+.040,e[2]-.150],[.098,cy-.055,e[2]-.185],[.090,cy-.105,e[2]-.260],[.086,cy-.108,e[2]-.360],[.082,cy-.100,e[2]-.430]]);from scipy.interpolate import CubicSpline;C=CubicSpline(np.linspace(0,1,len(P_)),P_)(s)
        if body is not None:C[8:]=pushout(body,C[8:,None],np.full((k-8,1),.019))[:,0]
        for _ in range(8):C[1:-1]=.5*C[1:-1]+.25*(C[:-2]+C[2:])
        T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];o_=np.array([0,-1.,.15]);o_=o_-T*(T@o_)[:,None];o_/=np.linalg.norm(o_,axis=1)[:,None];sd=np.cross(T,o_);tp=np.interp(s,[0,.08,.8,.90,.93,1],[.8,1,.80,.62,.75,.25])
        for j in range(3):f=6.283*8.5*s+2.094*j;en=1-sm((s-.90)/.04)*.85;out.append(rope(C+sd*(.0125*np.sin(f)*tp*en)[:,None]+o_*(.0068*np.sin(2*f)*tp*en)[:,None],.0098,1900,rng,1.,tp))
        tie=C[int(.905*k)];C2=np.array([tie+T[int(.905*k)]*x for x in np.linspace(-.004,.004,8)]);out.append(rope(C2,.0098,500,rng,60.));
    m=42 if h['kind']=='knot' else 34;S_=[]   # loose tendrils that soften the face
    for sx in(1,-1):
        c_=np.nonzero((p[:,0]*sx>.045)&(p[:,2]<e[2]+.055)&(p[:,2]>e[2]+.0)&(p[:,1]<np.percentile(p[:,1],22)))[0]
        if len(c_)==0:continue
        b0=p[rng.choice(c_)];ln=.15+.03*rng.random();s=np.linspace(0,1,44)
        for i in range(m*3):
            r=p[c_[np.linalg.norm(p[c_]-b0,axis=1).argsort()[i%min(len(c_),60)]]];ph=rng.normal()*.25;S_.append(r+np.stack([sx*(.010*np.sin(s*2.2)+.0055*s*np.sin(6.283*2.1*s+ph)),-.010*np.sin(s*3.0)+.004*s*np.cos(6.283*2.1*s+ph)+.012*s,-ln*s*(1-.08*rng.random())],1)+rng.normal(size=3)*.0012*s[:,None])
    if S_:S_=np.array(S_);S_[:,1:]=pushout(tree,S_[:,1:],np.full((len(S_),43),.003));out.append(S_)
    return out
def fuzz(W,who,n=16000,seed=8):   # the fine down every real face has: it catches the light and removes the plastic look
    rng=np.random.default_rng(seed);from human import EYE
    e=W[EYE];z=e[:,2].mean();p,nn,u=scatter(W,lambda u,p:(masku(u,1)<.3)*(p[:,2]>z-.17)*(np.min([np.linalg.norm(p-c,axis=1) for c in(e[e[:,0]>0].mean(0),e[e[:,0]<0].mean(0))],0)>.026),n,rng,('Face',));d=nn*.55+np.stack([np.sign(p[:,0])*.35,.25+0*p[:,0],-.75+0*p[:,0]],1)+rng.normal(size=p.shape)*.25;d/=np.linalg.norm(d,axis=1)[:,None];t=np.linspace(0,1,4)[None,:,None];return p[:,None]+d[:,None]*t*(.0009+.0010*rng.random((len(p),1,1)))
def fullbeard(W,S,seed=6):
    rng=np.random.default_rng(seed);p,nn,u=scatter(W,lambda u,p:np.clip(masku(u,2)*1.5-.25,0,1),15000,rng,('Face',));d=nn*.50+np.stack([.15*np.sign(p[:,0]),-.10+0*p[:,0],-.95+0*p[:,0]],1)+rng.normal(size=p.shape)*.16;d/=np.linalg.norm(d,axis=1)[:,None];t=np.linspace(0,1,10);low=np.clip((S.mouth[2]+.02-p[:,2])/.05,0,1);L=(.006+.011*low)*(.7+.6*rng.random(len(p)));_,lk=__import__('scipy.spatial',fromlist=['cKDTree']).cKDTree(p[:400]).query(p);G=p[:,None]-nn[:,None]*.0003+d[:,None]*(t[None]*L[:,None])[...,None]+np.stack([0*t,0*t,-.35*t**2],1)[None]*L[:,None,None];return wave(G,lk,400,.0014,1.5,rng,.1)
def brows(W,who,seed=5):
    rng=np.random.default_rng(seed);from human import EYE
    e=W[EYE];l=e[e[:,0]>0];c=l.mean(0);r=(l[:,2].max()-l[:,2].min())/2;S=[];tree=bvh(W,('Face',))
    from designs import CFG;q_=CFG[who]['brow'];n=q_['n'];th=q_['th']
    for sx in(1,-1):
        a=np.sort(rng.beta(1.25,1.1,n));x=c[0]-r*.90+a*r*(2.35 if who[0]=='w' else 2.22);z=c[2]+r*q_['h']+r*q_['arch']*np.sin(np.clip(a*1.25,0,1.25)*np.pi*.72)-r*(.09*a**3+.10*(1-a)**2);hw=th*np.sin(np.clip((.04 if who[0]=='w' else .03)+a*.93,0,1)*np.pi)**.55*(1-.35*a)
        z=z+np.clip(rng.normal(size=n)*.55,-1.2,1.2)*hw
        for i in range(n):
            q=tree.ray_cast(Vector((sx*x[i],c[1]-.12,z[i])),Vector((0,1,0)))
            if q[0] is None:continue
            o=np.array(q[0]);nn=np.array(q[1]);d=np.array([sx*(.35+.75*a[i]),0,.62-.95*a[i]])+rng.normal(size=3)*.12;d-=nn*d.dot(nn);d/=np.linalg.norm(d);ln=q_['ln']*(.8+.4*rng.random());s=np.linspace(0,1,6)[:,None];S.append(o-nn*.0004+d*ln*s+nn*(.0016*np.sin(s*2.4)))
    return np.array(S)
def lidline(W,sx,up=True,n=40):   # the real visible lid edge: scan from the pupil upwards until the face covers the eye
    from human import EYE
    names=('Face','Sclera_Cornea');fs=[(f,SL[m]) for f,m in zip(F,MI) if SL[m] in names];t=BVHTree.FromPolygons([tuple(v) for v in W],[f for f,_ in fs]);e=W[EYE];b=e[e[:,0]*sx>0];lo,hi=b.min(0),b.max(0);c=(lo+hi)/2;R_=(hi[2]-lo[2])/2;out=[]
    for x in np.linspace(-1.05,1.05,n)*R_+c[0]:
        ok=False
        for dz in np.arange(0,R_*1.1,R_*.012):
            z=c[2]+(dz if up else -dz)-(0 if up else 0);q=t.ray_cast(Vector((x,lo[1]-.08,z)),Vector((0,1,0)))
            if q[0] is None:break
            if fs[q[2]][1]=='Face':
                if ok:out.append(tuple(q[0]))
                break
            ok=True
    return np.array(out),c,R_
def lashes(o_body,W,who,seed=8):   # rooted on the lid edge, longer outwards, curling up
    rng=np.random.default_rng(seed);S=[]
    for sx in(1,-1):
        L,c,R_=lidline(W,sx);L=L[np.argsort(L[:,0]*sx)];qx=L[:,0]*sx
        for k in(1,2):L[:,k]=np.polyval(np.polyfit(qx,L[:,k],4),qx)
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];n=190 if who[0]=='i' else 110
        for a in np.sort(rng.random(n)):
            r=np.array([np.interp(a*s[-1],s,L[:,k]) for k in range(3)]);w=np.sin(np.pi*min(1,a*.72+.10));ln=(.0070 if who[0]=='i' else .0042)*(.35+.65*w)*(.8+.4*rng.random());d=np.array([sx*(a-.40)*1.2,-1,.12]);d/=np.linalg.norm(d);u=np.linspace(0,1,7)[:,None];S.append(r+[0,.0006,.0]+d*ln*u*.8+np.array([0,0,1])*ln*.7*u**2)
    return np.array(S)
def stubble(W,n=6500,seed=4):
    rng=np.random.default_rng(seed);p,nn,u=scatter(W,lambda u,p:masku(u,2)*(rng.random(len(u))<.9),n,rng,('Face',));d=nn*.55+np.array([0,-.1,-.9])+rng.normal(size=p.shape)*.25;d/=np.linalg.norm(d,axis=1)[:,None];t=np.linspace(0,1,3)[None,:,None];return p[:,None]-nn[:,None]*.0002+d[:,None]*t*(.0016+.0012*rng.random((len(p),1,1)))
