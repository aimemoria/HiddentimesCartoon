"""Real strands over the approved sculpted hair: they follow the hair direction painted in the source's own texture"""
from human import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
def strands(ho,who,n=19000,seed=4,L=(.05,.12),K=11,lift=.0011):
    w=AF[who];S=np.load(f'/root/af/{w}_src.npz',allow_pickle=True);PX=S['px'];h,wd=PX.shape[:2];lum=PX.mean(2);lum=gaussian_filter(lum,1.);gy,gx=np.gradient(lum)
    A,B_,C=[gaussian_filter(q,5) for q in(gx*gx,gx*gy,gy*gy)];ang=.5*np.arctan2(2*B_,A-C)+np.pi/2;coh=np.sqrt((A-C)**2+4*B_**2)/(A+C+1e-9)
    me=ho.data;m=len(me.polygons);T=np.zeros(m*3,int);me.polygons.foreach_get('vertices',T);T=T.reshape(-1,3);P=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);U=np.zeros(m*6);me.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,3,2);hm=np.zeros(len(P));me.attributes['hm'].data.foreach_get('value',hm)
    e1,e2=P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]];u1,u2=U[:,1]-U[:,0],U[:,2]-U[:,0];det=u1[:,0]*u2[:,1]-u1[:,1]*u2[:,0];det=np.where(np.abs(det)<1e-12,1e-12,det);Tu=(e1*u2[:,1:2]-e2*u1[:,1:2])/det[:,None];Tv=(e2*u1[:,0:1]-e1*u2[:,0:1])/det[:,None]
    c=U.mean(1);ix=(np.clip((c[:,1]%1)*h,0,h-1).astype(int),np.clip((c[:,0]%1)*wd,0,wd-1).astype(int));a=ang[ix];D=Tu*np.cos(a)[:,None]/wd+Tv*np.sin(a)[:,None]/h;D/=np.linalg.norm(D,axis=1)[:,None]+1e-12;no=np.cross(e1,e2);ar=np.linalg.norm(no,axis=1)/2;no/=ar[:,None]*2+1e-15
    X=P[T].mean(1);tr=cKDTree(X);wt=coh[ix]*ar;M=(D[:,:,None]*D[:,None,:])*wt[:,None,None]
    rng=np.random.default_rng(seed);ok=hm[T].min(1)>.72;print('X strands area ok',(ar*ok).sum()/ar.sum(),'back',(ar*ok)[X[:,1]>np.percentile(X[:,1],80)].sum()/ar[X[:,1]>np.percentile(X[:,1],80)].sum());pr=ar*ok;g=rng.choice(m,n,p=pr/pr.sum());_,nb=tr.query(X[g],60)
    def field(p):
        d,j=tr.query(p,40);q=(M[j]*np.exp(-(d/np.maximum(.006,d[:,12:13]*.8))**2)[...,None,None]).sum(1);_,v=np.linalg.eigh(q);nn=(no[j[:,:12]]).sum(1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;return v[:,:,2],nn,X[j[:,0]],hm[T[j[:,0]]].min(1),d[:,0]
    r=rng.dirichlet((1,1,1),n);p=(P[T[g]]*r[...,None]).sum(1);d,nn,_,_,_=field(p);ln=rng.uniform(*L,n)/(K-1);R_=[p+nn*lift*.2];q=p.copy();alive=np.ones(n,bool)
    # hair runs away from the face and downwards
    s=np.sign((d*np.array([0,1.,-.35])).sum(1));d*=np.where(s==0,1,s)[:,None];prev=d
    for i in range(1,K):
        q2=q+prev*ln[:,None];d,nn,x0,hh,ds=field(q2);q2=q2-nn*((q2-x0)*nn).sum(1)[:,None];stop=(hh<.7)|(ds>.030);alive&=~stop;d*=np.sign((d*prev).sum(1))[:,None];d=d-nn*(d*nn).sum(1)[:,None];d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;prev=np.where(alive[:,None],.6*prev+.4*d,prev);prev/=np.linalg.norm(prev,axis=1)[:,None]+1e-9;q=np.where(alive[:,None],q2,q+prev*ln[:,None]*.05)
        t=i/(K-1);R_.append(q+nn*(lift*np.sin(np.pi*min(1,.15+.85*t))*rng.uniform(.3,1.6,n)[:,None]))
    G=np.stack(R_,1);G+=np.cumsum(rng.normal(size=G.shape)*.00022,1);return G
