"""Contact passes that run last: soles never under the floor, short steps with a real arc, hands never inside a table"""
from act import *
from scipy.ndimage import maximum_filter1d,median_filter
def solepts(R,q):
    fo,to=R.i[q+'Foot'],R.i[q+'ToeBase'];h=R.h;tip=R.tail[to];y=np.array([0,.06,0]);w=np.array([.028,0,0])
    F_=[np.array([h[fo][0]+s*.02,h[fo][1]+.058,0]) for s in(-1,1)]+[np.array([h[to][0]+s*.036,h[to][1]+.004,0]) for s in(-1,1)]
    d=(tip-h[to])*[1,1,0];T_=[np.array([h[to][0],h[to][1],0])+d*k+s*np.array([.025,0,0]) for k in(.5,1.) for s in(-1,1)];return np.array(F_),np.array(T_)
def low(R,L,r,q):
    D,P=R.fk(L,r);fo,to=R.i[q+'Foot'],R.i[q+'ToeBase'];A_,B_=solepts(R,q);z=lambda j,X:(P[:,j,2][:,None]+np.einsum('fj,kj->fk',D[:,j,2],X-R.h[j]))-.005;return z(fo,A_),z(to,B_),D,P
def ground(R,L,r):
    F=len(L)
    for q in('Left','Right'):
        for _ in range(2):
            a,b,D,P=low(R,L,r,q);to=R.i[q+'ToeBase'];ball=a[:,2:].min(1);need=np.maximum(0,(np.maximum(ball,0)-b.min(1)));ln=np.linalg.norm((R.tail[to]-R.h[to])[:2]);ang=gf(maximum_filter1d(np.arcsin(np.clip(need/ln,0,.95)),3),.8)
            L=L.copy();L[:,to]=Ro.from_rotvec(np.array([-1.,0,0])*ang[:,None]).as_matrix()@L[:,to]
            a,b,D,P=low(R,L,r,q);d=np.maximum(0,-np.minimum(a.min(1),b.min(1)));d=np.maximum(gf(maximum_filter1d(d,5),1.2),0)
            if d.max()<.001:break
            fo=R.i[q+'Foot'];L,_e=ik(R,L,r,q+'UpLeg',q+'Leg',q+'Foot',P[:,fo]+np.stack([0*d,0*d,d],1),D[:,fo])
    return L
def shuffle(R,L,r,q,keys,until,arc=.045):   # short steps while sitting down: from plant to plant in a low arc. keys=[(first,last,(x,y) of ball,yaw)]
    F=len(L);D,P=R.fk(L,r);fo,to=R.i[q+'Foot'],R.i[q+'ToeBase'];b0=R.h[to]-R.h[fo];f=np.arange(F);T=np.zeros((F,3));Y=np.zeros(F);pit=np.zeros(F);z=R.h[fo][2]
    for i,(a,b,c,y) in enumerate(keys):
        m=(f>=a)&(f<=b);T[m,:2]=c;Y[m]=y
        if i:
            a0,c0,y0=keys[i-1][1],np.array(keys[i-1][2]),keys[i-1][3];m=(f>a0)&(f<a);u=ss((f[m]-a0)/(a-a0));T[m,:2]=c0*(1-u)[:,None]+np.array(c)*u[:,None];Y[m]=y0*(1-u)+y*u;v=(f[m]-a0)/(a-a0);T[m,2]=arc*np.sin(np.pi*v)**1.4;pit[m]=.30*np.sin(np.pi*v)*(1-v)-.10*np.sin(np.pi*v)*v
    rest=np.arctan2((b0[0]),-b0[1]);RY=rz(Y);RP=Ro.from_rotvec(np.array([1.,0,0])*pit[:,None]).as_matrix();Rf=np.einsum('fij,fjk->fik',RY,RP)
    an=T-np.einsum('fij,j->fi',Rf,b0*[1,1,0]+[0,0,-z]*np.array([0,0,1.]));w=1-ss((f-until)/10.) if until<F else np.ones(F)
    L,_=ik(R,L,r,q+'UpLeg',q+'Leg',q+'Foot',an,Rf,w=w);L=L.copy();L[:,to]=slerp(L[:,to],np.repeat(np.eye(3)[None],F,0),w);return L
def surf(p,pad=.05):   # height of table and open book under a point, softly rising at their edges
    def box(x0,x1,y0,y1,z,s):
        d=np.maximum(np.maximum(x0-p[...,0],p[...,0]-x1),np.maximum(y0-p[...,1],p[...,1]-y1));return np.where(d<0,z,z-np.clip(d/s,0,1)**2*z*1.0)
    return np.maximum(box(-.449,.449,-.90,.86,.741,pad),box(-.405,.40,-.19,.20,.7935,.012)*((p[...,0]<.14)))
def clear(R,L,r,q,on,pole,rad=.0095):   # lifts the hand until every joint and fingertip rests on, not in, the wood
    D,P=R.fk(L,r);I=R.i;J=[I[f'{q}Hand{n}{k}'] for n in('Thumb','Index','Middle','Ring','Pinky') for k in(1,2,3)]+[I[q+'Hand']]
    pts=[P[:,j] for j in J];pts+=[P[:,I[f'{q}Hand{n}3']]+np.einsum('fij,j->fi',D[:,I[f'{q}Hand{n}3']],(R.h[I[f'{q}Hand{n}3']]-R.h[I[f'{q}Hand{n}2']])*.9) for n in('Thumb','Index','Middle','Ring','Pinky')]
    X=np.stack(pts,1);rr=np.array([rad]*15+[.024]+[rad*.85]*5);d=np.maximum(0,(surf(X)+rr-X[...,2])).max(1)*on;d=gf(maximum_filter1d(d,5),2.);print('  hand lift',q,'max mm',(d.max()*1000).round(),'at',d.argmax());h=I[q+'Hand'];return ik(R,L,r,q+'Arm',q+'ForeArm',q+'Hand',P[:,h]+np.stack([0*d,0*d,d],1),D[:,h],pole=pole,w=np.ones(len(L)))[0]
