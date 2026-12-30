"""Period lace-up shoes built the way a shoemaker layers them: shaped upper, toe cap, side panels, back strip, stitching, welted sole, stacked heel, eyelets, laces. Reusable for any character: give the heel point, the direction of the foot and a size."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SIZE={'w':dict(L=.322,B=.0495,top=.160,col=(.072,.028,.0125),dark=(.014,.006,.004),heel=.0140),'i':dict(L=.288,B=.0400,top=.196,col=(.046,.019,.011),dark=(.010,.0045,.0035),heel=.0290)}
T_=[0,.03,.08,.16,.28,.42,.55,.68,.76,.85,.92,.97,1.]
W_=[0,.36,.56,.66,.63,.60,.74,.95,1.,.95,.80,.56,0.]
C_=[-.024,-.024,-.024,-.024,-.024,-.021,-.016,-.012,-.013,-.018,-.022,-.024,-.024]
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
W_M=[0,.36,.55,.64,.60,.57,.72,.93,.97,.84,.62,.42,0.]   # men: waisted, tapering to a soft almond point
W_F=[0,.34,.50,.56,.50,.46,.66,.92,.97,.85,.66,.46,0.]   # women: narrow heel and arch, finer point
KD='w'
def wid(t):
    W_=W_M if KD=='w' else W_F
    from scipy.interpolate import PchipInterpolator as P
    e=np.sqrt(np.clip(np.minimum(t/.03,(1-t)/.03),0,1));return P(T_[1:-1],W_[1:-1])(np.clip(t,.03,.97))*e
cen=lambda t:np.interp(t,T_,C_)
def zbot(t,h):return h*(1-sm((t-.30)/.28))+.0075*sm((t-.84)/.16)**1.3
ZT=dict(w=[.075,.085,.108,.099,.086,.071,.058,.0490,.0425,.0370,.0305,.0215],i=[.080,.090,.110,.098,.082,.0655,.0525,.0435,.0375,.0325,.0270,.0195])
def ztop(t):return np.interp(t,[0,.1,.3,.42,.50,.58,.66,.74,.82,.90,.96,1.],ZT[KD])
class Foot:
    def __init__(s,W,m,side,kind):
        q=SIZE[kind];s.q=q;s.side=side;f=W[m&(W[:,2]<.06)][:,:2]*[side,1];c=(f.max(0)+f.min(0))/2;f0=f-f.mean(0);u,_,v=np.linalg.svd(f0,full_matrices=False);a=v[0]*np.sign(-v[0][1]);b=np.array([-a[1],a[0]]);b*=np.sign(b[0]);t=f0@a;s.a,s.b=a,b;mid=f.mean(0)+a*(t.min()+t.max())/2;s.H=mid-a*q['L']*.5
    def w(s,l,w,z):   # shoe space (length, side, height) to the world
        l,w,z=np.broadcast_arrays(np.asarray(l,float),w,z);p=s.H+l[...,None]*s.a+w[...,None]*s.b;return np.stack([p[...,0]*s.side,p[...,1],z],-1)
    def dirw(s,l,w,z):v=s.a*l+s.b*w;return Vector((v[0]*s.side,v[1],z)).normalized()
def grid(name,P,closed=False,caps=False):
    k,n=P.shape[:2];fc=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n if closed else n-1)];V=[tuple(p) for p in P.reshape(-1,3)]
    if caps:fc+=[tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))]
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],fc);b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def smooth(o):o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def pts(o):a=np.zeros(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def upper(F):
    q=F.q;L,B,h=q['L'],q['B'],q['heel'];t=np.r_[0,1-np.cos(np.linspace(0,np.pi/2,16)[1:])]*.16;t=np.r_[t,np.linspace(.18,.84,44),.84+.16*np.sin(np.linspace(0,np.pi/2,20)[1:])];t[0]=.0008;t[-1]=.9992;th=np.linspace(0,np.pi,56);R=[]
    for x in t:
        z0=zbot(x,h)+.0062;zt=max(ztop(x),z0+.004);w=wid(np.array(x))*B;e1=.72 if x>.6 else .80
        cs,sn=np.cos(th),np.sin(th);X=cen(x)+w*np.sign(cs)*np.abs(cs)**e1*(1+.05*np.sin(th*2)**2);pk=.86+.14*(1 if x<.5 else 1);Z=z0+(zt-z0)*np.abs(sn)**(.78 if x>.72 else 1.05)*pk/pk
        bx=np.linspace(X[-1],X[0],14)[1:-1];R.append(F.w(L*x,np.r_[X,bx],np.r_[Z,np.full(12,z0)]))
    a=grid('u1',np.array(R),True,True);R=[];zz=np.linspace(max(.022,h+.006),q['top'],32);ph=np.linspace(0,2*np.pi,56,endpoint=False)
    for z in zz:
        k=sm((.125-z)/.07);r1=(.050 if B>.045 else .0385+.0035*np.clip((z-.13)/.06,0,1))+.030*k;r2=(.0385 if B>.045 else .0315)+.003*np.clip((z-.13)/.04,0,1);c=(.056 if B>.045 else .0475)+.024*k;R.append(F.w(c+r1*np.cos(ph),-.023+r2*np.sin(ph),z+.010*np.cos(ph)*0))
    b=grid('u2',np.array(R),True,True)
    for o in bpy.context.selected_objects:o.select_set(False)
    for o in(a,b):o.select_set(True)
    bpy.context.view_layer.objects.active=a;bpy.ops.object.join();o=a;m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.0024;m.adaptivity=0;s=o.modifiers.new('s','SMOOTH');s.iterations=26;s.factor=.5;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
    # creases where the ball of the foot bends, softest at the sole
    P=pts(o);p=P[:,:2]*[F.side,1]-F.H;l,w=(p@F.a)/L,p@F.b;up=sm((P[:,2]-.022)/.03);n=np.zeros(len(P)*3);o.data.vertices.foreach_get('normal',n);n=n.reshape(-1,3);cr=0
    for l0,am,sd in((.565,.0011,0),(.600,.0015,1.3),(.638,.0012,2.1),(.672,.0006,3.)):cr=cr+am*np.exp(-((l-l0-.012*np.sin(w*70+sd)-.25*(w+.014)**2/.05)/.0085)**2)
    P-=n*(cr*up)[:,None];o.data.vertices.foreach_set('co',P.ravel());o.data.update();o.name='boots';return smooth(o)
def piece(F,o,name,planes,push,th):   # a panel cut from the upper by clean straight cuts and laid over it; each plane: point (l,w,z), normal; the side the normal points to is cut off
    b=bmesh.new();b.from_mesh(o.data)
    for p,n in planes:bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=Vector(F.w(*p)),plane_no=F.dirw(*n),clear_outer=True,dist=1e-6)
    b.normal_update()
    for v in b.verts:v.co+=v.normal*push
    me=bpy.data.meshes.new(name);b.to_mesh(me);b.free();x=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(x);m=x.modifiers.new('t','SOLIDIFY');m.thickness=th;m.offset=1;e=x.modifiers.new('b','BEVEL');e.width=.0005;e.segments=2;e.limit_method='ANGLE';e.angle_limit=math.radians(50);return smooth(x)
def seam(F,o,p,n,keep,lift):   # points where a straight cut crosses a panel, in order
    b=bmesh.new();b.from_mesh(o.data);r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=Vector(F.w(*p)),plane_no=F.dirw(*n),dist=1e-6);b.normal_update();vs=[v for v in r['geom_cut'] if isinstance(v,bmesh.types.BMVert)];S=set(vs);A={v:[e.other_vert(v) for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and v in e.verts] for v in vs};out=[];seen=set()
    for st in sorted(vs,key=lambda v:len(A[v])):
        if st in seen:continue
        c=[st];seen.add(st)
        while True:
            k=[v for v in A[c[-1]] if v not in seen]
            if not k:break
            c.append(k[0]);seen.add(k[0])
        run=[]
        for v in c:
            x=np.array(v.co+v.normal*lift);g=x[:2]*[F.side,1]-F.H
            if x[2]<F.q['top']-.008 and keep(g@F.a/F.q['L'],g@F.b,x[2]):run.append(x)
            else:
                if len(run)>4:out.append(np.array(run))
                run=[]
        if len(run)>4:out.append(np.array(run))
    b.free();return out
def tubes(name,Ls,r,m,k=6):   # many small tubes in one object
    V=[];Fc=[]
    for Q in Ls:
        Q=np.asarray(Q);t=np.gradient(Q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-12;u=np.cross(t,[.13,.21,.97]);u/=np.linalg.norm(u,axis=1)[:,None]+1e-12;v=np.cross(t,u);b=sum(len(x) for x in V);a=np.linspace(0,2*np.pi,k,endpoint=False);rr=r*np.ones(len(Q));R=(Q[:,None]+rr[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*v[:,None])).reshape(-1,3);V.append(R);n=len(Q)
        Fc+=[(b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(b+j for j in range(k))[::-1],tuple(b+(n-1)*k+j for j in range(k))]
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in np.concatenate(V)],[],Fc);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(m);return smooth(o)
def dashes(Q,step=.0034,ln=.0024):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];g=lambda x:np.stack([np.interp(x,s,Q[:,k]) for k in range(3)],-1);return [g(np.linspace(a,a+ln,3)) for a in np.arange(.001,s[-1]-ln,step)]
def leather(name,c,dark,rough=.43):   # hand-burnished calf: fine grain, darker in the hollows and towards the toe and heel
    from human import mat
    m,n,l,b=mat(name,c,rough);co=n.new('ShaderNodeTexCoord');o=co.outputs['Object']
    def T(k,**a):
        x=n.new(k);l.new(o,x.inputs['Vector'])
        for i,v in a.items():x.inputs[i].default_value=v
        return x
    big=T('ShaderNodeTexNoise',Scale=22,Detail=5);gr=T('ShaderNodeTexVoronoi',Scale=720);fi=T('ShaderNodeTexNoise',Scale=260,Detail=4);at=n.new('ShaderNodeAttribute');at.attribute_name='burn'
    mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*c,1);mx.inputs[7].default_value=(*dark,1);ad=n.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';l.new(big.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.55;l.new(at.outputs['Fac'],ad.inputs[2]);sb=n.new('ShaderNodeMath');sb.operation='SUBTRACT';sb.use_clamp=True;l.new(ad.outputs[0],sb.inputs[0]);sb.inputs[1].default_value=.20;l.new(sb.outputs[0],mx.inputs[0]);l.new(mx.outputs[2],b.inputs['Base Color'])
    r=n.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.7;r.inputs[3].default_value=rough-.07;r.inputs[4].default_value=rough+.16;l.new(big.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Roughness'])
    h=n.new('ShaderNodeMath');h.operation='MULTIPLY_ADD';l.new(gr.outputs['Distance'],h.inputs[0]);h.inputs[1].default_value=.55;l.new(fi.outputs[0],h.inputs[2]);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.30;bp.inputs['Distance'].default_value=.0007;l.new(h.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Coat Weight'].default_value=.06;b.inputs['Coat Roughness'].default_value=.28;return m
def burn(F,o):
    P=pts(o);p=P[:,:2]*[F.side,1]-F.H;l=(p@F.a)/F.q['L'];v=.42*sm((l-.80)/.18)+.34*sm((.13-l)/.12)+.40*sm((.034-P[:,2])/.018);a=o.data.attributes.new('burn','FLOAT','POINT');a.data.foreach_set('value',v.astype(np.float32))
def sole(F):
    q=F.q;L,B,h=q['L'],q['B'],q['heel'];t=np.r_[.03*np.sin(np.linspace(0,np.pi/2,14))**2,np.linspace(.04,.96,70),1-.03*np.sin(np.linspace(np.pi/2,0,14))**2];out=[]
    def ring(off,z,lo=0.,hi=1.):
        u=np.clip(t,lo,hi);w=wid(t)*B+off;l=L*(.5+(t-.5)*(1+2*off/L));c=cen(t);return F.w(np.r_[l,l[::-1]],np.r_[c+w,(c-w)[::-1]],np.r_[z(t),z(t)[::-1]])
    e_=0. if q['B']>.045 else .0024;zb=lambda x:zbot(x,h);s1=grid('soles',np.array([ring(-.0015,lambda x:zb(x)),ring(.0018,lambda x:zb(x)+.0004),ring(.0026,lambda x:zb(x)+.0016),ring(.0026,lambda x:zb(x)+.0040),ring(.0030-e_*.4,lambda x:zb(x)+.0043),ring(.0046-e_,lambda x:zb(x)+.0046),ring(.0048-e_,lambda x:zb(x)+.0066),ring(.0040-e_,lambda x:zb(x)+.0071),ring(-.004,lambda x:zb(x)+.0072)]),True,True)
    k=t<.285;tt=t[k];lay=[]   # heel: stacked leather lifts, straight breast in front
    def hr(off,z):w=wid(tt)*B+off;l=L*(.5+(tt-.5)*(1+2*off/L));c=cen(tt);br=np.linspace(1,-1,9)[1:-1];wl,cl,ll=w[-1],c[-1],l[-1];bl=ll-.004*(1-br**2);return F.w(np.r_[l,bl,l[::-1]],np.r_[c+w,cl+br*wl,(c-w)[::-1]],z)
    zs=np.linspace(0,h,5)
    for i,(a,b_) in enumerate(zip(zs[:-1],zs[1:])):
        tp=-(.0016 if q['B']>.045 else .0062)*(1-(a+b_)/2/h)**(1. if q['B']>.045 else .7);e=.0004;lay+=[hr(.0018+tp-.0005,a+.0001),hr(.0018+tp,a+e),hr(.0018+tp,b_-e),hr(.0018+tp-.0005,b_-.0001)]
    s2=grid('heel',np.array(lay),True,True);wl=ring(.0036-e_,lambda x:zb(x)+.0074);return smooth(s1),smooth(s2),wl
SET={}
def boots_of(W,G,sk,kind='w'):
    global KD;KD=kind;ob=[];so=[]
    for s in(1,-1):
        F=Foot(W,sk&(W[:,0]*s>0)&(G['hand']<.01),s,kind);u=upper(F);burn(F,u);s1,s2,wl=sole(F);ob.append(u);so+=[s1];SET[s]=dict(F=F,welt=wl,heel=s2);SET[s]['me']=u.data.copy()
    def jn(L,name):
        for o in bpy.context.selected_objects:o.select_set(False)
        for o in L:o.select_set(True)
        bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();L[0].name=name;return L[0]
    return jn(ob,'boots'),jn(so,'soles')
def details(ex,kind='w'):
    from human import mat
    global KD;KD=kind;q=SIZE[kind];lm=leather('shoe_panel',q['col'],q['dark']);th=mat('shoe_thread',(.17,.085,.035),.7)[0];cord=mat('shoe_lace',(.022,.013,.009),.75)[0];br=mat('shoe_eyelet',(.40,.26,.12),.34)[0];br.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.;hm=mat('shoe_heel',(.028,.014,.009),.42)[0]
    for s in(1,-1):
        F=SET[s]['F'];u=bpy.data.objects.new('tmp_u',SET[s]['me']);L=q['L'];c0=-.021;st=[]
        cap=piece(F,u,'shoe_cap',[((.775*L,0,.03),(-1,0,-.10))],.0003,.0012)
        fr=((.545*L,0,.075),(1,0,-.55));Q=[]
        for k in(1,-1):   # the two side panels that the laces pull together
            Q.append(piece(F,u,'shoe_side',[fr,((.3*L,c0+k*.0095,.1),(0,-k,0)),((0,0,q['top']-.004),(0,0,1))],.0003,.0014))
        bk=piece(F,u,'shoe_back',[((.05*L,0,.05),(1,0,.12)),((0,0,q['top']-.004),(0,0,1)),((0,-.024+.0085,.05),(0,1,.10)),((0,-.024-.0085,.05),(0,-1,.10))],.0016,.0010)
        if kind=='i':bpy.data.objects.remove(cap)   # a plain vamp suits her better
        for o in(*(() if kind=='i' else (cap,)),*Q,bk):burn(F,o);o.data.materials.clear();o.data.materials.append(lm);ex.append(o)
        for d in(.0022,.0048) if kind=='w' else ():st+=seam(F,u,(.775*L+d,0,.03),(-1,0,-.10),lambda l,w,z:z>.022,.0018)
        for d in(.0024,.0052):st+=seam(F,u,(.545*L-d,0,.075),(1,0,-.55),lambda l,w,z:z>.022 and abs(w-c0)>.0118 and l>.3,.0020)
        for k in(1,-1):st+=seam(F,u,(.3*L,c0+k*.0122,.1),(0,-k,0),lambda l,w,z:z>.075 and l>.24 and l<.53,.0020);st+=seam(F,u,(0,-.024+k*.0068,.05),(0,k,.10),lambda l,w,z:l<.045 and z>.03,.0030)
        D=[x for a in st for x in dashes(a)];wl=SET[s]['welt'];D+=(dashes(np.r_[wl,wl[:1]],.0046,.0030) if kind=='w' else []);ex.append(tubes('shoe_stitch',D,.00042,th,5))
        he=SET[s]['heel'];he.name='shoe_heel';he.data.materials.append(hm);ex.append(he)
        t=BVHTree.FromPolygons([v.co.copy() for v in u.data.vertices],[tuple(p.vertices) for p in u.data.polygons]);R_=[]
        def hit(b,w,lift):
            o_=Vector(F.w(.10*L,c0+w,.030));d=F.dirw(math.cos(b),0,math.sin(b));h=t.ray_cast(o_+d*.4,-d);return (np.array(h[0]+h[1]*lift),h[1]) if h[0] else None
        N=6 if kind=='w' else 7
        for b in np.linspace(math.radians(27),math.radians(62 if kind=='w' else 66),N):R_.append([hit(b,k*.0150,.0022) for k in(1,-1)])
        ring=[]
        for r in R_:
            for p,n in r:
                a=n.orthogonal().normalized();c=n.cross(a);ring.append(np.array([p+np.array(a)*.0023*math.cos(x)+np.array(c)*.0023*math.sin(x) for x in np.linspace(0,2*np.pi,15)]))
        ex.append(tubes('shoe_eyelets',ring,.00075,br,7));C=[]
        def cross(a,b,up):   # a lace pulled over the tongue from hole to hole
            P=[]
            for x in np.linspace(0,1,15):
                p=a*(1-x)+b*x;c,n,_,_=t.find_nearest(Vector(p));hgt=.0022+.0010*math.sin(math.pi*x)+up*math.sin(math.pi*x);P.append(np.array(c+n*(hgt if .04<x<.96 else .0008)))
            return np.array(P)
        C.append(cross(R_[0][0][0],R_[0][1][0],0))
        for a,b in zip(R_[:-1],R_[1:]):C+=[cross(a[0][0],b[1][0],0),cross(a[1][0],b[0][0],.0017)]
        top=(R_[-1][0][0]+R_[-1][1][0])/2;nn=(np.array(R_[-1][0][1])+np.array(R_[-1][1][1]))/2;nn/=np.linalg.norm(nn);sd=R_[-1][0][0]-R_[-1][1][0];sd/=np.linalg.norm(sd);dn=np.cross(nn,sd);dn*=-np.sign(dn[2]);C+=[cross(R_[-1][0][0],R_[-1][1][0],.002)];kn=top+nn*.0035
        for k in(1,-1):   # the bow: two soft loops and two ends
            x=np.linspace(0,1,34);lp=kn+np.outer(np.sin(np.pi*x)*.026*k,sd)+np.outer(.013*np.sin(2*np.pi*x)*.55+.017*np.sin(np.pi*x)**2,dn)+np.outer(.0045*np.sin(np.pi*x),nn);en=kn+np.outer(x*.018*k,sd)+np.outer(.034*x**1.25,dn)+np.outer(.0035*np.sin(np.pi*x),nn)
            for Z in(lp,en):
                for i in range(len(Z)):
                    c,n,_,d_=t.find_nearest(Vector(Z[i]))
                    if (Vector(Z[i])-c).dot(n)<.0024:Z[i]=np.array(c+n*.0024)
                C.append(Z)
        ex.append(tubes('shoe_laces',C,.00135 if kind=='w' else .00100,cord,8));bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=(0,0,0));k=bpy.context.object;z=pts(k)*[.0046,.0036,.0040]+kn;k.data.vertices.foreach_set('co',z.ravel());k.data.materials.append(cord);k.name='shoe_knot';smooth(k);ex.append(k);bpy.data.objects.remove(u)
    return lm
