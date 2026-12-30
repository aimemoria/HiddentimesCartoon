# a long wool shawl worn low: draped over the finished dress, which acts as a solid body
import sys;sys.path.insert(0,'/root/v7')
import bpy,numpy as np,time
from mathutils import Vector
import clothes as C
from clothes import pts,grid,pin,tree_of,sm
from hair import pushout
from scipy.interpolate import PchipInterpolator as Pc
def arms(bod):
    P=pts(bod);AX={}
    for s in(1,-1):
        a,u=C.sleeve_end(bod,s);q=P[(P[:,0]*s>.190)];top=q[q[:,2]>np.quantile(q[:,2],.985)].mean(0);d=a-top;L=np.linalg.norm(d);d/=L;t=(q-top)@d/L;R=[];rr=[]
        for e in np.linspace(.12,.97,14):
            k=q[np.abs(t-e)<.035];c=(k.max(0)+k.min(0))/2;R.append(c);rr.append(np.linalg.norm(k-c-np.outer((k-c)@d,d),axis=1).mean())
        AX[s]=(np.array(R),np.array(rr))
    return AX
def drape(bod,skirt,extra=(),K=60,n=260,frames=26):
    t0=time.time();AX=arms(bod);tr=tree_of(bod,skirt,*extra)
    def arm(s,u):a=AX[s][0];t=np.linspace(0,1,len(a));return np.array([np.interp(u,t,a[:,k]) for k in range(3)])
    def side(s):
        r=lambda u:np.interp(u,np.linspace(0,1,14),AX[s][1])+.016
        o=np.array([s*.80,0,.60]);f=np.array([0,-1.,0]);b=np.array([0,1.,0])
        a0,a1,a2,a3=arm(s,.22),arm(s,.30),arm(s,.42),arm(s,.56)
        return [a0+b*r(.22)*1.05+[-s*.02,0,0],a1+(o*.7+b*.7)*r(.30),a1+o*r(.30)*1.05,a2+(o*.75+f*.66)*r(.42),a3+(o*.10+f*1.)*r(.56)+[0,0,-.01],a3+[-s*.075,-r(.56)-.012,-.045],a3+[-s*.115,-r(.56)-.010,-.085]]
    B=[np.array([x,.24,z]) for x,z in((.10,1.235),(0,1.215),(-.10,1.235))]
    R_=np.array(side(1)[::-1]+B+side(-1));s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R_,axis=0),axis=1))]
    X=np.stack([Pc(s_,R_[:,k])(np.linspace(0,s_[-1],n)) for k in range(3)],1)
    # the back lies against the bodice, not in the air
    for i,p in enumerate(X):
        if abs(p[0])<.17 and p[1]>.1:
            h=tr.ray_cast(Vector((p[0],p[1]+.3,p[2])),Vector((0,-1,0)),.6)
            if h[0]:X[i]=np.array(h[0])+[0,.014,0]
    for _ in range(6):X[1:-1]=.5*X[1:-1]+.25*(X[:-2]+X[2:])
    X=pushout(tr,X[:,None],np.full((n,1),.011))[:,0]
    q=np.linspace(-1,1,n);aq=np.abs(q);ln=.36+.10*np.cos(q*np.pi)*(aq<.5)+.34*sm((aq-.62)/.30)
    c=np.array([0,.07]);O=X[:,:2]-c;O/=np.linalg.norm(O,axis=1)[:,None];O=np.c_[O,0*q];m=sm((aq-.72)/.15)[:,None];O=O*(1-m)+m*np.array([0,-1.,0]);O/=np.linalg.norm(O,axis=1)[:,None]
    Rw=[X.copy()];d=O*.7+[0,0,-.6]
    for i in range(1,K):
        d=d*.72+np.array([0,0,-.34])+O*.03;d/=np.linalg.norm(d,axis=1)[:,None]
        gp=.012+.011*(1+np.sin(i*2*np.pi/11+2.4*np.sin(q*4.2)+q*4))*np.exp(-(i/26.)**2)+.006*(1+np.sin(q*70+.05*i))*sm(np.array((i-12)/25.))
        Y=pushout(tr,(X+d*(ln/(K-1))[:,None])[:,None],gp[:,None])[:,0]
        for _ in range(2):Y[1:-1]=.6*Y[1:-1]+.2*(Y[:-2]+Y[2:])
        d=Y-X;X=Y;Rw.append(X.copy())
    g=grid('shawl',np.array(Rw),False);r_=np.repeat(np.arange(K),n);pin(g,np.maximum(sm((5-r_)/4.),.02));P0=pts(g)
    if frames:
        col=[]
        for o in(bod,skirt)+tuple(extra):
            me=o.data.copy();x=bpy.data.objects.new('shcol',me);bpy.context.scene.collection.objects.link(x);x.modifiers.new('c','COLLISION');x.collision.thickness_outer=.006;x.collision.cloth_friction=30;x.collision.use_culling=False;x.hide_render=True;col.append(x)
        md=C.cloth(g,.35,.9,12,-.03,2.5,7,.007,True);md.settings.pin_stiffness=5;md.point_cache.frame_start=1;md.point_cache.frame_end=frames;sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=frames;ps=md.name
        for f in range(1,frames+1):sc.frame_set(f)
        me=bpy.data.meshes.new_from_object(g.evaluated_get(bpy.context.evaluated_depsgraph_get()));g.modifiers.clear();g.data=me
        for x in col:bpy.data.objects.remove(x)
    C.over(g,tr,.0055);C.relax_soft(g,1);C.over(g,tr,.0050);g['K'],g['n']=K,n;X=pts(g)
    dp=[(lambda c,nn:(Vector(p)-c).dot(nn))(*tr.find_nearest(Vector(p))[:2]) for p in X[::3]];print('SHAWL',round(time.time()-t0,1),'s min gap mm',round(min(dp)*1000,1),'moved',np.linalg.norm(X-P0,axis=1).max().round(3));return g,P0
