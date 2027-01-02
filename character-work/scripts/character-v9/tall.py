"""Will, taller and leaner: legs and trunk lengthened, head, hands and shoes keep their size. One smooth map from old to new points; the film rig uses the same map on its joints."""
import numpy as np
Z=np.array([0,.09,.14,.50,.93,1.05,1.30,1.47,3.]);ADD=np.array([0,0,.007,.052,.104,.112,.120,.124,.124])*1.24
from scipy.interpolate import PchipInterpolator as PI
_f=PI(Z,ADD);TOP=float(ADD[-1])
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def warp(P):
    P=np.array(P,float);z=P[:,2];body=_f(np.clip(z,0,3));arm=np.interp(z,[.78,1.02,1.20,1.47],[.092,.094,.112,TOP]);w=sm((np.abs(P[:,0])-.205)/.05)*sm((z-.76)/.05);P[:,2]=z+body*(1-w)+arm*w;return P
def neck(P,up=.040,slim=.105):   # Ina: a longer, slimmer neck and softly sloping shoulders; the head above the jaw only moves up
    P=np.array(P,float);x,y,z=P.T.copy();r=np.hypot(x,y-.085);u=sm((z-1.530)/.095)*(r<.35);b=sm((z-1.490)/.055)*(1-sm((z-1.585)/.045))*(1-sm((r-.085)/.05));P[:,0]=x*(1-slim*b);P[:,1]=.085+(y-.085)*(1-.75*slim*b)
    P[:,2]=z+up*u-.016*sm((np.abs(x)-.055)/.13)*sm((z-1.28)/.14)*(1-u);return P
def waist(P,a,zc,hw):   # a slightly narrower waist that the clothes follow; hands and feet only move with it
    P=np.array(P,float);x=P[:,0];b=np.exp(-((P[:,2]-zc)/hw)**2);P[:,0]=x-np.sign(x)*a*np.minimum(np.abs(x),.17)*b;return P
import os;NARROW=float(os.environ.get('NARROW','1'))   # the owner, Dec 30: Will's face a little narrower, nothing else changed; NARROW=0 gives the earlier width
def slimface(P,z0=1.50):   # the outer face and skull move in by 6.5 percent, eyes, nose and lips by about 2
    P=np.array(P,float);x=np.abs(P[:,0]);P[:,0]*=1-NARROW*sm((P[:,2]-z0)/.13)*(x<.2)*(.02+.045*sm((x-.030)/.045));return P
CY=.066
SH,EL,WR=np.array([.175,.098,1.305]),np.array([.245,.133,1.098]),np.array([.321,.095,.884])   # her left arm, as built
def figure(P,kind='top'):
    """Ina's figure under the dress (the owner, Dec 30): defined waist, flat stomach, rounded hips and bust, soft shoulders and slim sleeves. Works on the finished clothes, so bodice, buttons, waistband, skirt and petticoat take one shape together. Hands are left alone."""
    P=np.array(P,float);x,y,z=P.T.copy();lo=kind=='skirt';G=lambda c,w:np.exp(-((z-c)/w)**2)
    if kind=='head':   # only the hidden shoulder edge of the head piece is tucked in under the dress; the face is untouched
        v=(1-sm((z-1.50)/.06))*sm((abs(x)-.085)/.03);P[:,0]-=np.sign(x)*(abs(x)-.085)*.8*v;P[:,2]-=.02*v;return P
    if not lo:   # sleeves lie closer to the arm; shoulders slope softly
        sg=np.where(x<0,-1.,1.);Q=np.c_[abs(x),y,z]
        def near(a,b):
            t=np.clip(((Q-a)@(b-a))/((b-a)@(b-a)),0,1);c=a+t[:,None]*(b-a);return c,np.linalg.norm(Q-c,axis=1),t
        c1,d1,t1=near(SH,EL);c2,d2,t2=near(EL,WR);one=d1<d2;c=np.where(one[:,None],c1,c2)
        k=np.where(one,.23*(1-.45*t1),.127*(1-sm(t2/.75)));w=sm((abs(x)-.150)/.05)*(1-sm((np.where(one,d1,d2)-.10)/.05));Q=Q-(Q-c)*(k*w)[:,None]
        Q[:,2]-=.018*sm((Q[:,0]-.10)/.09)*np.exp(-((z-1.44)/.07)**2);Q[:,0]-=.016*sm((abs(x)-.12)/.06)*sm((z-1.20)/.12)
        if kind=='body':   # the body under the cloth stays well inside it
            v=sm((abs(x)-.085)/.04)*sm((z-1.12)/.08);Q-=(Q-c)*(.16*w)[:,None];Q[:,2]-=.012*v*np.exp(-((z-1.43)/.09)**2);Q[:,0]-=.012*v;Q[:,1]+=.010*v*np.where(y<.09,1,-1)*np.clip(abs(y-.09)/.05,0,1)
        P=np.c_[Q[:,0]*sg,Q[:,1:]];x,y,z=P.T.copy()
    g=np.ones_like(x) if lo else 1-sm((np.abs(x)-.155)/.04)
    r=np.maximum(np.hypot(x,y-CY),1e-6);sy=(y-CY)/r;cx=x/r
    w=G(1.165,.070)*g;P[:,0]=x*(1-.13*w);P[:,1]=CY+(y-CY)*(1-.09*w)
    h=np.where(z>.965,G(.965,.115),G(.965,.36))*g*sm((r-.05)/.06)                              # a round curve from waist to hip, then the skirt falls
    P[:,0]+=.027*h*np.sign(x)*np.abs(cx)**1.4;P[:,1]+=.029*h*np.clip(sy,0,1)**1.4
    f=np.clip(-sy,0,1);P[:,1]+=.012*G(1.055,.07)*f*g
    if not lo:
        b=np.exp(-((np.abs(x)-.068)/.056)**2)*np.where(z>1.325,G(1.325,.080),G(1.325,.055))*sm((-(y-CY)-.02)/.05);P[:,1]-=.044*b;P[:,0]+=np.sign(x)*.005*b
        P[:,1]+=.008*np.exp(-((z-1.225)/.045)**2)*f*g
    return P
def full(who):return (lambda P:warp(neck(waist(slimface(P),.055,1.13,.17),.024,.05))) if who[0]=='w' else (lambda P:neck(waist(slimface(P,1.47),.05,1.12,.13)))
def apply(who):
    import bpy
    W_=full(who)
    b=bpy.data.objects[who+'_body'];sv=[(m,m.show_viewport) for m in b.modifiers]   # the hands and mouth parts are taken as posed
    for m in b.modifiers:m.show_viewport=m.type=='ARMATURE'
    if b.data.shape_keys:
        for k in b.data.shape_keys.key_blocks[1:]:k.value=0
    bpy.context.view_layer.update();ev=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;pose=np.zeros(len(ev.vertices)*3,np.float32);ev.vertices.foreach_get('co',pose);pose=pose.reshape(-1,3).copy();assert len(pose)==len(b.data.vertices)
    for m,v in sv:m.show_viewport=v
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVES') or o.name.startswith('WGT'):continue
        M=np.array(o.matrix_world);R,t=M[:3,:3],M[:3,3];at=o.data.attributes.get('position') if o.type=='CURVES' else None
        n=len(at.data) if at else len(o.data.vertices)
        if not n:continue
        q=np.zeros(n*3,np.float32);(at.data.foreach_get('vector',q) if at else o.data.vertices.foreach_get('co',q));q=q.reshape(-1,3)@R.T+t;old=q
        if o is b:q=pose@R.T+t
        small=np.ptp(q,axis=0).max()<.045
        def mv(X):
            if small:c=X.mean(0)[None];return X+(W_(c)-c)
            return W_(X)
        inv=np.linalg.inv(R).T;ks=o.data.shape_keys if o.type=='MESH' else None;nw=mv(q)
        if ks:
            d=nw-old
            for k in ks.key_blocks:s=np.zeros(n*3,np.float32);k.data.foreach_get('co',s);s=s.reshape(-1,3)@R.T+t+d;k.data.foreach_set('co',((s-t)@inv).astype(np.float32).ravel())
        v=((nw-t)@inv).astype(np.float32).ravel();(at.data.foreach_set('vector',v) if at else o.data.vertices.foreach_set('co',v));o.data.update() if o.type=='MESH' else None
        for m in o.modifiers:
            if m.type=='ARMATURE':m.show_viewport=m.show_render=False
