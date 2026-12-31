import os
# clothes built from the character's own body surface, then draped with Blender's cloth physics. The skin under them is removed.
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from human import *;from rig import table;from wardrobe import OUT
WT=table('weights/rigify.npz')
def wsum(*pre):
    a=np.zeros(N)
    for k,(i,w) in WT.items():
        if any(k[4:].startswith(p) for p in pre):np.add.at(a,i,w)
    return a
def regions():
    t=np.maximum(sum(wsum(k) for k in('',)),1e-6)
    return dict(hand=wsum('hand','palm','f_','thumb')/t,arm=wsum('upper_arm','forearm')/t,foot=wsum('foot','toe')/t,leg=wsum('thigh','shin')/t,
      trunk=(wsum('spine','shoulder','breast','pelvis')-wsum('spine.004','spine.005','spine.006'))/t,neck=np.clip(1-(wsum('hand','palm','f_','thumb','upper_arm','forearm','foot','toe','thigh','shin','spine','shoulder','breast','pelvis')-wsum('spine.004','spine.005','spine.006'))/t,0,1))
SKIN=('Face','Torso','Arms','Legs')
def skinmask():
    s=np.zeros(N,bool);s[vs(*SKIN)]=True;s[EYE]=False;return s
def shell(W,keep,d,smooth=12,name='g',sub=1,tight=.75):
    fs=[f for f,m in zip(F,MI) if SL[m] in SKIN and all(keep[v] for v in f)];u=np.unique([v for f in fs for v in f]);ix=-np.ones(N,int);ix[u]=range(len(u));P=W[u].copy()
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in P],[],[tuple(ix[list(f)]) for f in fs]);me.update();nn=np.zeros(len(u)*3);me.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3)
    E=np.zeros(len(me.edges)*2,int);me.edges.foreach_get('vertices',E);E=E.reshape(-1,2);cnt=np.zeros(len(u));np.add.at(cnt,E.ravel(),1)
    def avg(X):S=np.zeros_like(X);np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(S,E[:,1],X[E[:,0]]);return S/cnt[:,None]
    for _ in range(6):nn=.4*nn+.6*avg(nn);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    dd=np.broadcast_to(d,(N,))[u];Q=P+nn*dd[:,None];bc=np.bincount(np.array([sorted((a,b)) for f in fs for a,b in zip(f,f[1:]+f[:1])])@[N,1]) if 0 else None
    ec={}
    for f in fs:
        for a,b in zip(f,f[1:]+f[:1]):k=(min(a,b),max(a,b));ec[k]=ec.get(k,0)+1
    bd=np.zeros(len(u),bool)
    for (a,b),c in ec.items():
        if c==1:bd[[ix[a],ix[b]]]=True
    for i in range(smooth):
        A=avg(Q);Q=np.where(bd[:,None],Q,.45*Q+.55*A)
        g=((Q-P)*nn).sum(1);Q+=nn*np.maximum(dd*tight-g,0)[:,None]
    me.vertices.foreach_set('co',Q.ravel());o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    refine(o,sub);hem(o);return o
def hem(o,n=40):   # straight, tailored edges
    c={};me=o.data
    for p in me.polygons:
        v=p.vertices
        for a,b in zip(v,list(v[1:])+[v[0]]):k=(min(a,b),max(a,b));c[k]=c.get(k,0)+1
    e=np.array([k for k,x in c.items() if x==1]);P=pts(o);E=np.array(list(c));cn=np.maximum(np.bincount(E.ravel(),minlength=len(P)),1);bn=np.maximum(np.bincount(e.ravel(),minlength=len(P)),1);bd=np.bincount(e.ravel(),minlength=len(P))>0
    near=bd.copy()
    for _ in range(5):near[E[near[E[:,0]],1]]=True;near[E[near[E[:,1]],0]]=True
    for i in range(n):
        S=np.zeros_like(P);np.add.at(S,e[:,0],P[e[:,1]]);np.add.at(S,e[:,1],P[e[:,0]]);P=np.where(bd[:,None],.5*P+.5*S/bn[:,None],P);S=np.zeros_like(P);np.add.at(S,E[:,0],P[E[:,1]]);np.add.at(S,E[:,1],P[E[:,0]]);P=np.where((near&~bd)[:,None],.5*P+.5*S/cn[:,None],P)
    me.vertices.foreach_set('co',P.ravel());me.update()
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;return o
def refine(o,n):
    if n:s=o.modifiers.new('s','SUBSURF');s.levels=n;apply(o)
def cut(o,co,no,test):   # clean straight tailoring cut; the side the normal points to is removed
    b=bmesh.new();b.from_mesh(o.data);fs=[f for f in b.faces if test(f.calc_center_median())];g=list({v for f in fs for v in f.verts})+list({e for f in fs for e in f.edges})+fs;bmesh.ops.bisect_plane(b,geom=g,plane_co=co,plane_no=no,dist=1e-5,clear_outer=True);b.to_mesh(o.data);b.free();o.data.update()
def pts(o):a=np.zeros(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def weights(o,W,rig,mask):   # same painted weights as the skin beneath, so cloth follows the body
    i0=np.nonzero(mask)[0];d,j=cKDTree(W[i0]).query(pts(o),6);h=1/(d+.004)**2;h/=h.sum(1)[:,None];names={b.name for b in rig.data.bones}
    for k,(i,w) in WT.items():
        f=np.zeros(N);np.add.at(f,i,w);f=(f[i0[j]]*h).sum(1);q=k if k in names else 'DEF-spine.006';g=o.vertex_groups.get(q) or o.vertex_groups.new(name=q)
        for a in np.nonzero(f>.002)[0]:g.add([int(a)],float(f[a]),'ADD')
    m=o.modifiers.new('rig','ARMATURE');m.object=rig;m.use_deform_preserve_volume=True;o.parent=rig
def pin(o,w):
    g=o.vertex_groups.new(name='pin')
    for i,x in enumerate(w):
        if x>.001:g.add([i],float(min(x,1)),'REPLACE')
def cloth(o,mass=.25,bend=.4,tension=15,shrink=0,air=2.,q=6,dist=.004,self_=False):
    m=o.modifiers.new('cloth','CLOTH');s=m.settings;s.quality=q;s.mass=mass;s.tension_stiffness=s.compression_stiffness=tension;s.shear_stiffness=tension*.4;s.bending_stiffness=bend;s.tension_damping=s.compression_damping=8;s.air_damping=air;s.shrink_min=shrink;s.vertex_group_mass='pin';s.pin_stiffness=1.
    c=m.collision_settings;c.collision_quality=3;c.distance_min=dist;c.use_self_collision=self_;c.self_distance_min=.003;return m
def collider(W,rig,mask,name,hide=True):
    fs=[f for f,m in zip(F,MI) if SL[m] in SKIN];me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in W],[],fs);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);weights(o,W,rig,mask);o.modifiers.new('col','COLLISION');o.collision.thickness_outer=.003;o.collision.cloth_friction=12;o.hide_render=True;return o
def strip_skin(o,covered):   # skin hidden by clothes is deleted from the character: it can never show or poke through
    b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();fs=[f for f in b.faces if all(covered[v.index] for v in f.verts)];bmesh.ops.delete(b,geom=fs,context='FACES');b.to_mesh(o.data);b.free();o.data.update()
def fabric(n,c1,c2,scale=900,rough=.85,bump=.35,sheen=.25,kind='twill',wear=.25,pat=None,c3=None,bands=None):
    m,N_,L_,b=mat(n,c1,rough);co=N_.new('ShaderNodeAttribute');co.attribute_name='cl';sp=N_.new('ShaderNodeSeparateXYZ');L_.new(co.outputs['Vector'],sp.inputs[0])
    ns=N_.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=9;ns.inputs['Detail'].default_value=6;L_.new(co.outputs['Vector'],ns.inputs['Vector']);fn=N_.new('ShaderNodeTexNoise');fn.inputs['Scale'].default_value=760;fn.inputs['Detail'].default_value=2;L_.new(co.outputs['Vector'],fn.inputs['Vector'])
    ang=math_(N_,L_,'ARCTAN2',sp.outputs[0],sp.outputs[1]);a=math_(N_,L_,'MULTIPLY',ang,.15*scale*3.2);z=math_(N_,L_,'MULTIPLY',sp.outputs[2],scale*3.2)
    w1=math_(N_,L_,'SINE',math_(N_,L_,'ADD',a,z) if kind=='twill' else a);w2=math_(N_,L_,'SINE',z);wv=w1 if kind=='twill' else math_(N_,L_,'MULTIPLY',w1,w2);wv=math_(N_,L_,'ADD',math_(N_,L_,'MULTIPLY',wv,.5),.5)
    f=math_(N_,L_,'ADD',math_(N_,L_,'MULTIPLY',wv,.16),math_(N_,L_,'MULTIPLY',fn.outputs[0],.80),True);c=mix(N_,L_,c1,c2,f);c=pattern(N_,L_,c,co,sp,ang,pat,c3,bands);c=mix(N_,L_,c,mix(N_,L_,c,(.62,.58,.55),1.,'MULTIPLY'),math_(N_,L_,'MULTIPLY',ns.outputs[0],wear*2,True));L_.new(c,b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Sheen Roughness'].default_value=.45;b.inputs['Sheen Tint'].default_value=(*[min(1,x*3+.1) for x in c2],1);b.inputs['Specular IOR Level'].default_value=.25
    bp=N_.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.0006;L_.new(math_(N_,L_,'ADD',math_(N_,L_,'MULTIPLY',wv,.35),fn.outputs[0]),bp.inputs['Height']);L_.new(bp.outputs[0],b.inputs['Normal']);return m
def pattern(N_,L_,c,co,sp,ang,pat,c3,bands):
    M=lambda op,a,b=None,cl=False:math_(N_,L_,op,a,b,cl)
    if pat=='plaid':      # shawl check: broad and fine lines in both directions
        for src,k in((M('MULTIPLY',ang,.30),1.),(sp.outputs[2],1.)):
            for fr,w,cl_,al in((9.,.30,c3[0],.55),(9.,.06,c3[1],.8),(18.,.05,c3[2],.55)):
                x=M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('MULTIPLY',src,fr)),.5));c=mix(N_,L_,c,cl_,M('MULTIPLY',M('LESS_THAN',x,w),al))
    elif pat=='sprig':    # small printed flowers, typical of 1850 cottons
        v=N_.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=46;v.inputs['Randomness'].default_value=.35;L_.new(co.outputs['Vector'],v.inputs['Vector']);r=N_.new('ShaderNodeMapRange');r.inputs[1].default_value=.23;r.inputs[2].default_value=.17;L_.new(v.outputs['Distance'],r.inputs[0]);c=mix(N_,L_,c,c3[0],M('MULTIPLY',r.outputs[0],.75));r=N_.new('ShaderNodeMapRange');r.inputs[1].default_value=.10;r.inputs[2].default_value=.07;L_.new(v.outputs['Distance'],r.inputs[0]);c=mix(N_,L_,c,c3[1],r.outputs[0])
    elif pat=='tweed':    # coloured flecks and a soft herringbone
        z=M('PINGPONG',M('MULTIPLY',ang,2.2),.5);h=M('SINE',M('MULTIPLY',M('ADD',sp.outputs[2],M('MULTIPLY',z,.022)),1500.));c=mix(N_,L_,c,c3[0],M('MULTIPLY',M('ADD',M('MULTIPLY',h,.5),.5),.45))
        for k,cl_ in enumerate(c3[1:]):n=N_.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=780+160*k;L_.new(co.outputs['Vector'],n.inputs['Vector']);c=mix(N_,L_,c,cl_,M('MULTIPLY',M('GREATER_THAN',n.outputs[0],.655),.38))
    elif pat=='stripe':
        x=M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('MULTIPLY',ang,14.)),.5));c=mix(N_,L_,c,c3[0],M('MULTIPLY',M('LESS_THAN',x,.07),.7))
    for z0,z1,cl_ in bands or []:c=mix(N_,L_,c,cl_,M('MULTIPLY',M('GREATER_THAN',sp.outputs[2],z0),M('LESS_THAN',sp.outputs[2],z1)))
    return c
def knit(n,c1,c2):   # a fisherman's gansey: ribs, cables and purl diamonds
    m,N_,L_,b=mat(n,c1,.9);co=N_.new('ShaderNodeAttribute');co.attribute_name='cl';sp=N_.new('ShaderNodeSeparateXYZ');L_.new(co.outputs['Vector'],sp.inputs[0]);M=lambda op,a,b_=None,cl=False:math_(N_,L_,op,a,b_,cl)
    x,z=sp.outputs[0],sp.outputs[2];st=M('MULTIPLY',M('ABSOLUTE',M('SINE',M('MULTIPLY',x,640.))),M('ADD',M('MULTIPLY',M('SINE',M('ADD',M('MULTIPLY',z,900.),M('MULTIPLY',M('ABSOLUTE',M('SINE',M('MULTIPLY',x,320.))),2.))),.3),.7))
    cb=M('PINGPONG',M('MULTIPLY',x,1.),.024);ca=M('MULTIPLY',M('LESS_THAN',cb,.009),M('ABSOLUTE',M('SINE',M('ADD',M('MULTIPLY',z,150.),M('MULTIPLY',cb,220.)))));up=M('GREATER_THAN',z,1.24);rib=M('MULTIPLY',M('LESS_THAN',z,1.035),M('ABSOLUTE',M('SINE',M('MULTIPLY',x,420.))))
    h=M('ADD',M('MULTIPLY',st,.35),M('ADD',M('MULTIPLY',ca,M('MULTIPLY',up,1.4)),M('MULTIPLY',rib,1.0)));fn=N_.new('ShaderNodeTexNoise');fn.inputs['Scale'].default_value=500;L_.new(co.outputs['Vector'],fn.inputs['Vector']);L_.new(mix(N_,L_,c1,c2,M('ADD',M('MULTIPLY',h,.35),M('MULTIPLY',fn.outputs[0],.45),True)),b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value=.4;b.inputs['Sheen Roughness'].default_value=.5;b.inputs['Specular IOR Level'].default_value=.2;bp=N_.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.9;bp.inputs['Distance'].default_value=.0022;L_.new(M('ADD',h,M('MULTIPLY',fn.outputs[0],.3)),bp.inputs['Height']);L_.new(bp.outputs[0],b.inputs['Normal']);return m
def leather(n,c,r0=.32,r1=.70):
    m,n_,l_,b=mat(n,c,.42);ns=n_.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=28;ns.inputs['Detail'].default_value=8;rr=n_.new('ShaderNodeMapRange');rr.inputs[3].default_value=r0;rr.inputs[4].default_value=r1;l_.new(ns.outputs[0],rr.inputs[0]);l_.new(rr.outputs[0],b.inputs['Roughness']);bp=n_.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.0015;bp.inputs['Strength'].default_value=.5;l_.new(ns.outputs[0],bp.inputs['Height']);l_.new(bp.outputs[0],b.inputs['Normal']);return m
def lay(tr,X,Z,lift,flip=1):   # a flat piece of cloth laid on the front of a garment
    Y=np.zeros_like(X)
    for i in np.ndindex(X.shape):h=tr.ray_cast(Vector((X[i],-.6,Z[i])),Vector((0,1,0)));Y[i]=h[0].y if h[0] else np.nan
    if np.isnan(Y).any():   # where the piece hangs past the cloth, continue it from what is there
        ok=~np.isnan(Y);k=np.arange(len(Y));m=np.array([Y[i][ok[i]].mean() if ok[i].any() else np.nan for i in k]);g=~np.isnan(m)
        if not g.any():raise ValueError('garment piece misses the cloth completely')
        j=k[g];m=np.interp(k,j,m[g]) if len(j)<2 else np.where(k<j[0],m[j[0]]+(m[j[0]]-m[j[1]])*(j[0]-k),np.interp(k,j,m[g]));Y=np.where(ok,Y,m[:,None])
    return np.stack([X,Y-lift,Z],2)
def lapel(tr,s,A,B,w,m,lift=.004,notch=True,name='lapel'):   # A top point (x,z), B bottom point; w width
    t=np.linspace(0,1,44)[:,None];v=np.linspace(0,1,12)[None];x=A[0]+(B[0]-A[0])*t;z=A[1]+(B[1]-A[1])*t;wd=w*np.sin(np.clip(1.12-t,0,1)*1.571)**.8*(1-(.42*np.exp(-((t-.30)/.045)**2) if notch else 0));P=lay(tr,s*(x+wd*v),z+.10*wd*v,0);P[:,:,1]-=lift+.0045*np.sin(np.pi*v)+.001;g=grid(name,P,False);finish(g,m,.0028 if lift<.007 else .0055,1);return g
def tailored(tr,s,m,dark,ex,up=0.):   # one side of a coat front: a broad lapel, an open notch, the end of the collar, rows of stitching beside the edge
    B=np.array
    lap=[(.066,1.452+up),(.100,1.462+up),(.158,1.478+up),(.163,1.462+up),(.150,1.395),(.122,1.300),(.090,1.220),(.066,1.165)];rl=[(.066,1.452+up),(.064,1.40),(.062,1.32),(.061,1.24),(.062,1.20),(.066,1.165)]
    def curve(Q,n):
        Q=B(Q,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as PI;u=np.linspace(0,d[-1],n);return np.stack([PI(d,Q[:,k])(u) for k in(0,1)],1)
    top=curve(lap[:3],14);out=curve(lap[2:],60);inn=curve(rl,60)
    v=np.linspace(0,1,14)[None,:,None];G=inn[:,None]*(1-v)+out[:,None]*v;w=np.exp(-(np.linspace(0,1,60)/.10)**2)[:,None,None];T_=np.stack([np.interp(np.linspace(0,1,14),np.linspace(0,1,14),top[:,k]) for k in(0,1)],1)[None];G=G*(1-w)+(T_+(inn[:,None]-inn[:1,None]))*w
    X,Z=s*G[...,0],G[...,1];P=lay(tr,X,Z,0);roll=np.sin(np.pi*np.linspace(0,1,14))[None]*.0050;P[...,1]-=.0095+roll;P=soft_y(P);g=grid('lapel',P,False);finish(g,m,.0042,1);ex.append(g)
    ed=np.r_[P[0,2:-1],P[:,-2][1:]];q=np.r_[P[0,2:-1]*.75+P[2,2:-1]*.25,P[1:-1,-2]];ex.append(stitch(q+[0,-.0036,0],dark,ex))
def soft_y(P,k=10):
    for _ in range(k):P[1:-1,1:-1,1]=.4*P[1:-1,1:-1,1]+.15*(P[2:,1:-1,1]+P[:-2,1:-1,1]+P[1:-1,2:,1]+P[1:-1,:-2,1])
    return P
def stitch(q,m,ex,step=.0062,r=.00055):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];L_=[]
    for a in np.arange(.002,d[-1]-.004,step):L_.append(np.array([[np.interp(x,d,q[:,k]) for k in range(3)] for x in np.linspace(a,a+step*.62,4)]))
    return shoes.tubes('stitching',L_,r,m,5)
def patch(tr,x,z,w,h,m,lift=.0035,tilt=0.,name='welt'):
    u=np.linspace(-1,1,16)[None];v=np.linspace(1,-1,8)[:,None];X=x+u*w/2+0*v;Z=z+v*h/2+tilt*u*w/2;g=grid(name,lay(tr,X,Z,lift),False);finish(g,m,.0030,1);return g
def button(p,n,r,m,ex):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=.0042,location=p+n*.0052,rotation=n.to_track_quat('Z','Y').to_euler());k=bpy.context.object;k.data.materials.append(m);x=k.modifiers.new('b','BEVEL');x.width=.0012;x.segments=3;ex.append(k)
def loops(o):   # open edges of a garment, each as an ordered ring
    c={}
    for p in o.data.polygons:
        v=list(p.vertices)
        for a,b in zip(v,v[1:]+v[:1]):k=(min(a,b),max(a,b));c[k]=c.get(k,0)+1
    A={}
    for (a,b),x in c.items():
        if x==1:A.setdefault(a,[]).append(b);A.setdefault(b,[]).append(a)
    seen=set();L=[]
    for s_ in A:
        if s_ in seen:continue
        r=[s_];seen.add(s_)
        while True:
            q=[x for x in A[r[-1]] if x not in seen]
            if not q:break
            r.append(q[0]);seen.add(q[0])
        L.append(r)
    return L
def cuffs(o,m,ln=.034,out=.0045,flare=.004,scallop=0):
    P=pts(o);ex=[]
    for r in loops(o):
        R_=P[r];c=R_.mean(0)
        if abs(c[0])<.18 or c[2]>1.1 or len(r)<12:continue
        near=P[np.linalg.norm(P-c,axis=1)<.09];ax=near.mean(0)-c;ax/=np.linalg.norm(ax);R_=resample_ring(R_,96)
        for _ in range(4):R_=.5*R_+.25*np.roll(R_,1,0)+.25*np.roll(R_,-1,0)
        u=R_-c;u-=ax*(u@ax)[:,None];u/=np.linalg.norm(u,axis=1)[:,None];t=BVHTree.FromPolygons([tuple(v) for v in P],[tuple(p.vertices) for p in o.data.polygons]);rows=[]
        for w,ot in((-.006,.0),(-.007,out),(.25*ln,out+.001),(.6*ln,out+.001+flare*.5),(ln,out+.001+flare)):
            X=R_+ax*(w+(scallop*np.abs(np.sin(np.linspace(0,np.pi*13,96,endpoint=False))) if w==ln else 0))[...,None] if w==ln and scallop else R_+ax*w
            Q=[]
            for x,d in zip(X,u):
                h=t.ray_cast(Vector(x-d*.02+d*.09),Vector(-d),.09);b_=np.array(h[0]) if h[0] and w>0 else x;Q.append(b_+d*ot)
            Q=np.array(Q)
            for _ in range(3):Q=.5*Q+.25*np.roll(Q,1,0)+.25*np.roll(Q,-1,0)
            rows.append(Q)
        g=grid('cuff',np.array(rows));finish(g,m,.0022,1);ex.append(g)
    return ex
def resample_ring(R_,n):Q=np.r_[R_,R_[:1]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];t=np.linspace(0,s[-1],n,endpoint=False);return np.stack([np.interp(t,s,Q[:,k]) for k in range(3)],1)
def finish(o,m,th=.003,sub=1):
    a=o.data.attributes.get('cl') or o.data.attributes.new('cl','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',pts(o).ravel());o.data.materials.clear();o.data.materials.append(m);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    if th<.002:return
    s=o.modifiers.new('thick','SOLIDIFY');s.thickness=th;s.offset=1;s.use_even_offset=False;s=o.modifiers.new('sub','SUBSURF');s.levels=0;s.render_levels=sub
def tube(name,P,r,m,closed=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;s=c.splines.new('POLY');s.points.add(len(P)-1);s.points.foreach_set('co',np.c_[P,np.ones(len(P))].ravel());s.use_cyclic_u=closed;o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def tree_of(*obs):
    V=[];Fs=[];n=0
    for o in obs:
        P=pts(o);V+=[tuple(p) for p in P];Fs+=[tuple(i+n for i in p.vertices) for p in o.data.polygons];n+=len(P)
    return BVHTree.FromPolygons(V,Fs)
def grid(name,P,closed=True):   # P: (rows, columns, 3)
    k,n=P.shape[:2];J=range(n if closed else n-1);me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in P.reshape(-1,3)],[],[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(k-1) for j in J]);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def hull(P,name):
    b=bmesh.new();[b.verts.new(tuple(p)) for p in P];r=bmesh.ops.convex_hull(b,input=b.verts);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');me=bpy.data.meshes.new(name);b.to_mesh(me);b.free();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def grow(P,d):c=P.mean(0);u=P-c;return P+u/(np.linalg.norm(u,axis=1)[:,None]+1e-6)*d
def join(obs,vox,smooth,name):
    bpy.ops.object.select_all(action='DESELECT')
    for x in obs:x.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1:bpy.ops.object.join()
    o=obs[0];o.name=name;m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox;m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=smooth;return apply(o)
def boots_of(W,G,sk):   # leather boots shaped around the whole foot, never toe by toe
    ob=[];so=[]
    for s in(1,-1):
        f=W[sk&(W[:,0]*s>0)&(W[:,2]<.40)&(G['hand']<.01)];a=f[f[:,2]<.085];ob+=[hull(grow(a,.012),'h1'),hull(grow(f[(f[:,2]>.05)&(f[:,2]<.17)&(f[:,1]>np.percentile(f[:,1],35))],.012),'h2'),hull(grow(f[(f[:,2]>.13)&(f[:,2]<.27)],.013),'h3')]
        q=grow(a*[1,1,0],.017);so+=[hull(np.r_[q+[0,0,-.004],q+[0,0,.014]],'s')]
    return join(ob,.006,14,'boots'),join(so,.0035,2,'soles')
def ringpts(tr,n,z0,dip,cy,r=.25,back=.0,cap=.078):   # where a level ring around the neck touches the surface
    th=np.linspace(0,2*np.pi,n,endpoint=False);out=[]
    for a in th:
        d=Vector((np.cos(a),np.sin(a),0));z=z0+dip*np.sin(a);c=Vector((0,cy,z));q=tr.ray_cast(c+d*r,-d);p=np.array(q[0] if q[0] else c+d*.06);v=p-np.array(c);k=np.linalg.norm(v[:2]);out.append(tuple(np.array(c)+v*min(1,cap/max(k,1e-6))))
    P=np.array(out)
    for _ in range(12):P=.5*P+.25*np.roll(P,1,0)+.25*np.roll(P,-1,0)
    return th,P
def foldcollar(tr,P,D,th,gap,rise,widths,lift,point=0.):   # stands up around the neck, folds over and lies on the shoulders
    a=np.angle(np.exp(1j*(th+np.pi/2)));i=np.argsort(a);i=i[np.abs(a[i])>gap];i=np.r_[i[a[i]>0],i[a[i]<0]];P,D,a=P[i],D[i],a[i];k=len(i);up=np.array([0,0,1.]);f=np.exp(-((np.abs(a)-gap)/.30)**2)[:,None]
    rows=[P+D*.004-up*.012,P+D*.005+up*rise*.6,P+D*.008+up*rise,P+D*.013+up*rise*.98]
    for w,l in zip(widths,lift):
        X=P+D*(.013+w*(1+point*f));z=[]
        for x in X:
            q=tr.ray_cast(Vector((x[0],x[1],1.72)),Vector((0,0,-1)));z.append(q[0].z if q[0] else x[2]-w)
        z=np.maximum(np.array(z),P[:,2]-.012-1.25*w);m=np.r_[z[:1].repeat(12),z,z[-1:].repeat(12)]
        for _ in range(60):m[1:-1]=.5*m[1:-1]+.25*(m[:-2]+m[2:])
        X[:,2]=np.minimum(np.maximum(m[12:-12],z)+l,rows[-1][:,2]-.004);rows.append(X)
    G=np.array(rows)
    for _ in range(6):G[4:,1:-1]=.5*G[4:,1:-1]+.25*(G[4:,:-2]+G[4:,2:])
    return grid('collar',G,False)
def drape(tr,P0,D,widths,lift):   # rows laid outward and down on the garment below
    R_=[P0]
    for w,l in zip(widths,lift):
        X=P0+D*w;row=[]
        for x in X:
            q=tr.ray_cast(Vector((x[0],x[1],1.75)),Vector((0,0,-1)));z=q[0].z if q[0] else x[2]-w;row.append((x[0],x[1],z+l))
        row=np.array(row)
        for _ in range(3):row[:,2]=.5*row[:,2]+.25*np.roll(row[:,2],1)+.25*np.roll(row[:,2],-1)
        R_.append(row)
    return np.array(R_)
NK={'w5':.055,'i5':.030}   # how much higher the neck begins on each approved body
import shoes
def dome(p,n,r,m,ex):   # a cast metal button: raised rim, domed centre
    t=np.linspace(0,2*np.pi,28,endpoint=False);n=Vector(n).normalized();a=np.array(n.orthogonal().normalized());b=np.cross(np.array(n),a);R_=[]
    for q,h in((1.,-.002),(1.,.0016),(.95,.0026),(.86,.0024),(.80,.0016),(.62,.0027),(.34,.0036),(.02,.0039)):R_.append(np.array(p)+np.array(n)*(.0085+h*r/.011)+r*q*(np.cos(t)[:,None]*a+np.sin(t)[:,None]*b))
    k=grid('dome',np.array(R_)[::-1]);k.data.polygons.foreach_set('use_smooth',[True]*len(k.data.polygons));k.data.materials.append(m);ex.append(k)
def sleeve_end(o,s):   # the cuff end of a sleeve and the direction up the arm
    P=pts(o);P=P[P[:,0]*s>0];x=P[:,0]*s;a=P[x>np.quantile(x,.985)].mean(0);k=(np.linalg.norm(P-a,axis=1)>.09)&(np.linalg.norm(P-a,axis=1)<.13)&(x>.17);b=P[k].mean(0);u=(b-a)/np.linalg.norm(b-a);return a,u
def man(o,W,rig,who):
    nk_=NK.get(who,0)>0
    fit=OUT[who];kind=fit['kind']
    G=regions();sk=skinmask();z=W[:,2];out=[]
    nk=G['neck'];body=sk&(G['hand']<.5)&(nk<.5)&(G['foot']<.5);arms=G['arm']+G['hand']
    shirt=shell(W,sk&(G['hand']<.55)&(nk<(.70 if nk_ else .55))&(((G['leg']<.35)&(z>.98)) if kind!='gansey' else ((z>.86)&(G['hand']<.55))),.006+.017*sm(arms*1.2)*(G['hand']<.12)+(.007 if kind=='gansey' else 0)+(.012*sm((1.12-z)/.12)*(arms<.3) if kind=='gansey' else 0),34,'shirt',2,.45)
    vest=shell(W,sk&(arms<.42)&(nk<(.30 if nk_ else .10))&(z>.90)&(G['hand']<.01),.017+.012*sm((1.16-z)/.12),40,'vest',2,.6)
    trous=shell(W,sk&(z<1.15)&(z>.03)&(G['hand']<.01)&(arms<.05),.006+.012*sm((1.0-z)/.25)+.010*sm((.45-z)/.3),40,'trousers',2)
    boots,soles=shoes.boots_of(W,G,sk,'w');cut(trous,(0,0,.066),(0,0,-1),lambda c:c.z<.2);cut(trous,(0,0,1.12),(0,0,1),lambda c:c.z>1.0)
    if kind=='gansey':cut(shirt,(0,0,.955),(0,0,-1),lambda c:abs(c.x)<.24 and c.z<1.06)
    for s in(1,-1):cut(vest,(0,-.0,.985),(s*.32,0,-1),lambda c,s=s:c.x*s>=-.0005 and c.y<.055 and c.z<1.2)
    cut(vest,(0,0,1.005),(0,0,-1),lambda c:c.y>=.05 and c.z<1.2)
    V0=1.27;top=1.56
    for s in(1,-1):cut(vest,(0,0,V0),(-s*(top-V0),0,.085),lambda c,s=s:c.y<.05 and c.x*s>=-.0005 and c.z>V0-.02)
    if nk_:hem(vest,15)
    for g,m_ in((shirt,sk),(vest,sk&(G['hand']<.01)),(trous,sk&(G['hand']<.01)),(boots,sk&(z<.4)),(soles,sk&(z<.4))):weights(g,W,rig,m_)
    P=pts(shirt);under=(np.abs(P[:,0])<.135)&(P[:,2]<1.46);hd=G['hand'];d,j=cKDTree(W[sk]).query(P);h=hd[sk][j];n=nk[sk][j];pin(shirt,np.maximum.reduce([under*(1. if kind!='gansey' else .55),sm(n*3),sm((h-.02)*4),np.full(len(P),.012)]));cloth(shirt,*((.16,.10,10,-.10) if kind!='gansey' else (.30,.9,14,-.06)))
    P=pts(vest);pin(vest,np.maximum.reduce([sm((P[:,2]-1.44)/.05),(np.abs(P[:,0])<.20)*(P[:,1]<.09)*(.92 if fit.get('v')==7 else .1),np.full(len(P),.10)]));cloth(vest,.35,3.,25,-.015)
    P=pts(trous);pin(trous,np.maximum.reduce([sm((P[:,2]-.97)/.05),np.full(len(P),.012)]));cloth(trous,.35,2.2,20,-.022)
    f=fit['fab'];out=dict(shirt=(shirt,f['shirt']() if kind!='gansey' else f['gansey'](),.0022 if kind!='gansey' else .0045),vest=(vest,f['vest'](),.0045) if kind!='gansey' else None,trousers=(trous,f['trousers'](),.0035),boots=(boots,shoes.leather('shoe',shoes.SIZE['w']['col'],shoes.SIZE['w']['dark']),.0),soles=(soles,mat('sole',(.028,.015,.010),.5)[0],.0))
    if kind=='gansey':bpy.data.objects.remove(vest);del out['vest']
    if kind in('jacket','frock'):
        jk=shell(W,sk&(G['hand']<.50)&(nk<(np.where(W[:,1]>.10,.88,.60) if nk_ else .35))&(z>.80)&((arms>.4)|(z>.86)),.028-(.006 if fit.get('v')==7 else -.002)*sm(arms*1.2)*(G['hand']<.12)+.014*sm((1.12-z)/.2)*(arms<.3),70,'jacket',2,.55)
        cut(jk,(0,0,.885),(0,0,-1),lambda c:abs(c.x)<.25 and c.z<1.0 and not(abs(c.x)>.20 and c.z>.93))
        if kind=='frock':cut(jk,(0,0,.985),(0,0,-1),lambda c:abs(c.x)<.27 and c.z<1.10 and not(abs(c.x)>.215 and c.z>.99))
        for s in(1,-1):cut(jk,(s*.060,0,1.18),(-s,0,-.02),lambda c,s=s:c.y<.05 and c.x*s>=-.0005 and c.z<=1.60)
        hem(jk);weights(jk,W,rig,sk);P=pts(jk);d,j=cKDTree(W[sk]).query(P);h=G['hand'][sk][j];pin(jk,np.maximum.reduce([sm((P[:,2]-1.42)/.05)*(np.abs(P[:,0])<.17),(np.abs(P[:,0])<.16)*.45,sm((h-.10)*4)*.6,(P[:,1]<.10)*(np.abs(P[:,0])<.17)*(.88 if fit.get('v')==7 else 0),np.full(len(P),.03)]));cloth(jk,.45,3.5,22,-.03);out['jacket']=(jk,f['jacket'](),.006)
        if kind=='frock':   # the coat's skirts: open in front, full at the back, cut to just above the knee
            t_=tree_of(jk,trous);n_=220;k_=78;zt,zb=(1.022 if fit.get('v')==7 else 1.010),(.500 if fit.get('v')==7 else .470);R_=[];q=pts(jk);q=q[(np.abs(q[:,2]-1.0)<.03)&(np.abs(q[:,0])<.23)];c=(q.max(0)+q.min(0))/2;r0=None
            for u in np.linspace(0,1,k_):
                g_=(.36 if fit.get('v')==7 else .44)+.20*u;th=np.linspace(-np.pi/2+g_,1.5*np.pi-g_,n_)
                if r0 is None:r0=np.stack([(q[:,0].max()-q[:,0].min())/2*np.cos(th),(q[:,1].max()-q[:,1].min())/2*np.sin(th)],1)+.004*np.stack([np.cos(th),np.sin(th)],1);rr=np.linalg.norm(r0,axis=1)
                bk=np.exp(-((th-np.pi/2)/.75)**2);fo=np.sin(th*9+1.2*np.sin(3*th));rad=rr*(1+.02*u)+(.036+.050*bk+(.052 if fit.get('v')==7 else 0))*u**.85+(.004+.013*bk+(.006 if fit.get('v')==7 else 0))*sm(np.array((u-.12)/.6))*fo+.024*sm(np.array(u/.35));R_.append(np.stack([c[0]+np.cos(th)*rad,c[1]+np.sin(th)*rad,np.full(n_,zt*(1-u)+zb*u)],1))
            tl=grid('tails',np.array(R_),False);weights(tl,W,rig,sk&(G['hand']<.01)&(arms<.05)&(z>.45)&(z<1.12));r_=np.repeat(np.arange(k_),n_);pin(tl,np.maximum(sm((6-r_)/4.),.30 if fit.get('v')==7 else .06));cloth(tl,.50,6.,22,0,2.);out['tails']=(tl,f['jacket'](),.005)
    boots.modifiers.new('c','COLLISION');boots.collision.thickness_outer=.004
    strip_skin(o,sk&(((G['hand']<.42)&(nk<.06)&(z<1.50))|((G['hand']<.42)&(np.abs(W[:,0])>.12)&(z<1.6)&(nk<.06)))|(sk&(z<.4)))
    return out
HEM=.128   # ankle length, so the boots show (the owner, Dec 29)
def laces(boots,ex):   # crossed laces and brass eyelets up the front of each boot
    P=pts(boots);t=tree_of(boots);cord=mat('lace_cord',(.030,.022,.016),.85)[0];br=mat('eyelet',(.42,.29,.13),.35)[0];br.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.
    for s in(1,-1):
        q=P[(P[:,0]*s>0)&(P[:,2]>.10)&(P[:,2]<.25)];cx=(q[:,0].max()+q[:,0].min())/2;R_=[]
        for z in np.linspace(.100,.246,8):
            r=[]
            for x in(-.0125,.0125):
                h=t.ray_cast(Vector((cx+x,-.6,z)),Vector((0,1,0)));r.append(np.array(h[0]+h[1]*.0016)) if h[0] else r.append(None)
                if h[0]:ring=[np.array(h[0]+h[1]*.0012+(h[1].orthogonal().normalized()*np.cos(a)+h[1].cross(h[1].orthogonal().normalized())*np.sin(a))*.0028) for a in np.linspace(0,2*np.pi,14,endpoint=False)];ex.append(tube('eyelet',np.array(ring),.0009,br,True))
            if all(k is not None for k in r):R_.append(r)
        for a,b in zip(R_[:-1],R_[1:]):
            for i in(0,1):
                L=[]
                for u in np.linspace(0,1,9):
                    p=a[i]*(1-u)+b[1-i]*u;c,n,_,_d=t.find_nearest(Vector(p));L.append(np.array(c+n*(.0018+.0012*(i==1)*np.sin(np.pi*u))))
                ex.append(tube('lace',np.array(L),.0015,cord))
        if R_:
            top=(R_[-1][0]+R_[-1][1])/2
            for i in(1,-1):
                u=np.linspace(0,2*np.pi,24);c,n,_,_d=t.find_nearest(Vector(top));L=np.array([np.array(c+n*.004)+np.array([i*(.017*(1-np.cos(a))/2+.002),0,-.012*np.sin(a)*.8-.006*(1-np.cos(a))]) for a in u]);L=np.array([np.array((lambda h:h[0]+h[1]*.003)(t.find_nearest(Vector(p)))) for p in L]);ex.append(tube('bow',L,.0014,cord,True))
def draped(who,bod,wz,cy):   # cloth that fell by itself (drape.py); its top follows the finished waist
    X=np.load(f'/root/v7/out/skirt_{who}.npz')['X'];k,n=X.shape[:2];t=tree_of(bod);X=X.copy()
    q=X[:,:,:];th=np.arctan2(X[0,:,1]-cy,X[0,:,0]);rb=[]
    for a in th:h=t.ray_cast(Vector((0,cy,wz-.004)),Vector((np.cos(a),np.sin(a),0)),.24);rb.append(np.linalg.norm(np.array(h[0])[:2]-[0,cy]) if h[0] else .13)
    rb=np.array(rb)
    for _ in range(12):rb=.5*rb+.25*np.roll(rb,1)+.25*np.roll(rb,-1)
    r0=np.hypot(X[0,:,0],X[0,:,1]-cy);w=np.exp(-(np.linspace(0,1,k)/.10)**2)[:,None];dr=(rb+.0025-r0)*w;X[:,:,0]+=np.cos(th)*dr;X[:,:,1]+=np.sin(th)*dr
    for _ in range(2):X[1:-1]=.5*X[1:-1]+.25*(X[2:]+X[:-2]);X=.6*X+.2*(np.roll(X,1,1)+np.roll(X,-1,1))
    X[:,:,2]=X[:,:,2]+(wz+.012-X[0,:,2].mean())*np.exp(-(np.linspace(0,1,k)/.2)**2)[:,None]
    u=np.linspace(0,1,k)[:,None];zt=X[0,:,2].mean();X[:,:,2]=zt-(zt-X[:,:,2])*(zt-.062)/(zt-X[-1,:,2].mean());c0=np.array([0,cy]);v=X[:,:,:2]-c0;r=np.hypot(v[...,0],v[...,1]);m=r.copy()   # fuller folds and a wider sweep toward the hem
    for _ in range(500):m=.5*m+.25*np.roll(m,1,1)+.25*np.roll(m,-1,1)
    g_=sm(np.array((u-.10)/.6));q=(m*(1+.26*u**2.2)+(r-m)*(1+.75*g_))/r;X[:,:,:2]=c0+v*q[...,None]
    g=grid('skirt',X);g['shaped']=1;return g
def deepskirt(bod,wz,cy,fit,n=720,k=120):   # few deep, rounded folds that grow from the gathers at the waist to a wide hem
    t=tree_of(bod);th=np.linspace(0,2*np.pi,n,endpoint=False);D=np.stack([np.cos(th),np.sin(th),0*th],1);c=np.array([0,cy,0]);rb=[]
    for d in D:h=t.ray_cast(Vector(tuple(c+[0,0,wz-.004])),Vector(tuple(d)),.24);rb.append(np.linalg.norm((np.array(h[0])-c)[:2]) if h[0] else .13)
    rb=np.array(rb)
    for _ in range(30):rb=.5*rb+.25*np.roll(rb,1)+.25*np.roll(rb,-1)
    rng=np.random.default_rng(5);m=15;e=np.cumsum(rng.uniform(.65,1.35,m));e=np.r_[0,e/e[-1]]*2*np.pi;j=np.clip(np.searchsorted(e,th,'right')-1,0,m-1);x=(th-e[j])/(e[j+1]-e[j]);amp=rng.uniform(.55,1.25,m)[j];st=rng.uniform(.0,.30,m)[j];ridge=np.sin(np.pi*x)**.62
    def ring(a,k_):
        for _ in range(k_):a=.5*a+.25*np.roll(a,1)+.25*np.roll(a,-1)
        return a
    amp=ring(amp,40);st=ring(st,40);R=[]
    for u in np.linspace(0,1,k):
        zz=(wz+.012)*(1-u)+HEM*u;f=.31*(.20*sm(np.array(u/.20))+.80*u**1.05);bk=.045*sm(np.array(u/.13))*np.clip(np.sin(th),0,1)**.8;gw=sm((np.array(u)-st*.5)/(.75))
        sway=.10*np.sin(u*2.6+3*th)*u;rid=np.interp((th+sway*.35)%(2*np.pi),th,ridge,period=2*np.pi);small=np.abs(np.sin(th*31+1.3*np.sin(th*5)))**.7
        rad=rb+.0015+f*np.where(np.sin(th)<0,.94,1.)+bk+(rid-.62)*amp*(.010*sm(np.array(u/.05))+.078*gw)+.0065*(small-.6)*np.exp(-(u/.11)**2)*sm(np.array(u/.012))+.004*np.sin(th*9+u*5)*u
        z=np.full(n,zz)+(.010*np.sin(th*2+.6)+.006*np.sin(th*5))*u**3;R.append(np.c_[c[0]+D[:,0]*rad*1.04,c[1]+D[:,1]*rad,z])
    g=grid('skirt',np.array(R));g['shaped']=1;return g
def woman(o,W,rig,who):
    fit=OUT[who];f=fit['fab']
    G=regions();sk=skinmask();z=W[:,2];nk=G['neck'];arms=G['arm']+G['hand'];wz=fit.get('waist',1.135)
    bod=shell(W,sk&(G['hand']<.55)&(nk<.45)&(z>wz-.09)&(G['leg']<.6)|(sk&(arms>.5)&(G['hand']<.55)),.013+(.008+fit.get('sleeve',.012)*sm((1.32-z)/.16)*sm((z-.93)/.05))*sm(arms*1.2)*(G['hand']<.12),160,'bodice',2,.12);cut(bod,(0,0,wz-.02),(0,0,-1),lambda c:abs(c.x)<.21 and c.z<wz+.1)
    P=pts(bod);cz=P[:,2];fr=(np.abs(P[:,0])<.16)&(P[:,1]<.10);zz=np.linspace(wz-.03,1.50,40);env=np.array([P[fr&(np.abs(P[:,0])<.12)&(np.abs(cz-a)<.018),1].min(initial=.1) for a in zz])   # a structured period bodice: one smooth curved front
    ev=env.copy()
    for _ in range(60):ev=np.r_[ev[0],.5*ev[1:-1]+.25*(ev[:-2]+ev[2:]),ev[-1]]
    ty=np.interp(cz,zz,ev)-.003+(1-np.sqrt(np.clip(1-(P[:,0]/.172)**2,.02,1)))*.115;wt=sm((.150-np.abs(P[:,0]))/.045)*sm((1.485-cz)/.06)*(P[:,1]<.10);P[:,1]=np.where(fr,P[:,1]*(1-wt)+ty*wt,P[:,1]);
    E=np.zeros(len(bod.data.edges)*2,int);bod.data.edges.foreach_get('vertices',E);E=E.reshape(-1,2);c=np.bincount(E.ravel(),minlength=len(P))[:,None];wz_=(sm((.20-np.abs(P[:,0]))/.03)*sm((1.50-cz)/.04)*sm((cz-wz+.01)/.02))[:,None]
    for _ in range(90):S=np.zeros_like(P);np.add.at(S,E[:,0],P[E[:,1]]);np.add.at(S,E[:,1],P[E[:,0]]);P=P+.5*wz_*(S/c-P)
    bod.data.vertices.foreach_set('co',P.ravel());bod.data.update();solid=wt*fr
    wa=np.exp(-((P[:,2]-wz-.02)/.085)**2)*(np.abs(P[:,0])<.21);P[:,0]*=1-.115*wa;P[:,1]=.066+(P[:,1]-.066)*(1-.06*wa);bod.data.vertices.foreach_set('co',P.ravel());bod.data.update()   # corseted waist of 1851
    q=W[sk&(np.abs(z-wz)<.02)&(arms<.05)];a0,b0=np.abs(q[:,0]).max()*fit.get('ease',.885)+.008,(q[:,1].max()-q[:,1].min())/2*.95+.010;cy=(q[:,1].max()+q[:,1].min())/2
    def cone(nm,n,k,r0,flare,amp):
        th=np.linspace(0,2*np.pi,n,endpoint=False);t=np.linspace(0,1,k);P=[]
        for u in t:
            zz=(wz+.012)*(1-u)+HEM*u;f=r0+flare*(fit.get('hip',.27)*sm(np.array(u/fit.get('hipu',.20)))+.73*u**1.12);w1=th*(11 if v7 else 15)+1.5*np.sin(th*2+.7)+.9*np.sin(th*5+2)+.35*np.sin(u*3+th*3);fo=np.sin(w1);fo=.62*fo+.38*np.sign(fo)*np.abs(fo)**.5;gat=np.sin(th*44+2*np.sin(th*7));g=1+amp*((fo*(.10+.90*sm(np.array(u/.75)))*(.72+.42*np.sin(th*3+1)+.2*np.sin(th*7)))+.30*gat*np.exp(-(u/.10)**2)*(u>0));bk=.052*sm(np.array(u/.13))*np.clip(np.sin(th),0,1)**.8;P.append(np.stack([(a0+f+.4*bk)*np.cos(th)*g,cy+(b0+f*1.02+bk)*np.sin(th)*g,np.full(n,zz)],1))
        me=bpy.data.meshes.new(nm);me.from_pydata([tuple(p) for p in np.concatenate(P)],[],[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n)[::-1] for i in range(k-1) for j in range(n)]);x=bpy.data.objects.new(nm,me);bpy.context.scene.collection.objects.link(x);return x
    v7=fit.get('v')==7;boots,soles=shoes.boots_of(W,G,sk,'i')
    for g in(boots,soles):weights(g,W,rig,sk&(z<.4))
    skirt=draped(who,bod,wz,cy) if v7 and os.path.exists(f'/root/v7/out/skirt_{who}.npz') else deepskirt(bod,wz,cy,fit) if v7 else cone('skirt',420,110,.004,.265,.066);pet=cone('petticoat',96,40,-.006,.215,0);pet.hide_render=True;pet.modifiers.new('c','COLLISION');pet.collision.thickness_outer=.004;pet.collision.cloth_friction=8
    weights(bod,W,rig,sk)
    P=pts(bod);d,j=cKDTree(W[sk]).query(P);h=G['hand'][sk][j];n=nk[sk][j];pin(bod,np.maximum.reduce([sm(n*3),sm((h-.02)*4),sm((wz+.03-P[:,2])/.03)*(np.abs(P[:,0])<.2),solid,sm((.175-np.abs(P[:,0]))/.03)*.97,np.full(len(P),.012)]));cloth(bod,.25,.35,14,-.045)
    P=pts(skirt)
    if not v7:pin(skirt,np.maximum(sm((P[:,2]-wz+.012)/.02),.10));cloth(skirt,.4,2.2,15,0,1.5)
    dm=f['bodice']();sm_=f['skirt']() if 'skirt' in f else dm
    strip_skin(o,sk&(((G['hand']<.42)&(nk<.06)&(z<1.49))|((G['hand']<.42)&(np.abs(W[:,0])>.11)&(z<1.6)&(nk<.06)))|(sk&(z<1.1)&(G['hand']<.01)))
    if fit.get('stole') and v7:return dict(bodice=(bod,dm,.003),skirt=(skirt,sm_,.003),shawl=(stole(bod,skirt,W,rig,sk,G,fit),f['shawl'](),.0032),boots=(boots,shoes.leather('ishoe',shoes.SIZE['i']['col'],shoes.SIZE['i']['dark']),.0),soles=(soles,mat('sole',(.024,.012,.009),.5)[0],.0))
    if fit.get('shawl'):
        t_=tree_of(bod);n_=168;a=np.linspace(-np.pi,np.pi,n_);gap=.16;front=np.abs(np.abs(a)-0);th=-np.pi/2+np.sign(a)*(np.pi-np.abs(a))*(1-gap/np.pi)+np.sign(a)*gap   # opens at the front, closes at the back
        th=np.linspace(-np.pi/2+gap,1.5*np.pi-gap,n_);bk=(1-np.cos(np.linspace(0,2*np.pi,n_)))/2;ln=fit.get('shl',.36)+fit.get('sht',.17)*bk**3-.03*np.sin(np.linspace(0,2*np.pi,n_))**2;D=np.stack([np.cos(th),np.sin(th),0*th],1);X=np.array([0,.108,1.545+NK.get(who,0)])+D*[.088,.080,0];X[:,2]-=.050*np.clip(-np.sin(th),0,1)**2;R_=[X.copy()];d_=D*.9+[0,0,-.3];K=52
        from hair import pushout
        for i in range(1,K):
            d_=d_/np.linalg.norm(d_,axis=1)[:,None]*.72+np.array([0,0,-.34])+D*.03*(i<20);d_/=np.linalg.norm(d_,axis=1)[:,None];Q=pushout(t_,(X+d_*(ln/(K-1))[:,None])[:,None],np.full((n_,1),.012))[:,0]
            for _ in range(2):Q[1:-1]=.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
            d_=Q-X;X=Q;R_.append(X.copy())
        sh=grid('shawl',np.array(R_),False);weights(sh,W,rig,sk&(G['hand']<.3));P=pts(sh);r_=np.repeat(np.arange(K),n_);cI=np.tile(np.arange(n_),K);ed=np.minimum(cI,n_-1-cI);pin(sh,np.maximum.reduce([sm((7-r_)/5.),np.exp(-((r_-12)/3.)**2-(ed/4.)**2),np.full(len(P),.035)]));cloth(sh,.30,.5,10,-.03,2.,5,.026);sh['K'],sh['n']=K,n_
        return dict(bodice=(bod,dm,.003),skirt=(skirt,sm_,.003),shawl=(sh,f['shawl'](),.0028),boots=(boots,shoes.leather('ishoe',shoes.SIZE['i']['col'],shoes.SIZE['i']['dark']),.0),soles=(soles,mat('sole',(.024,.012,.009),.5)[0],.0))
    return dict(bodice=(bod,dm,.003),skirt=(skirt,sm_,.003),boots=(boots,shoes.leather('ishoe',shoes.SIZE['i']['col'],shoes.SIZE['i']['dark']),.0),soles=(soles,mat('sole',(.024,.012,.009),.5)[0],.0))
def stole(bod,skirt,W,rig,sk,G,fit):   # a long wool shawl worn low: round the back, over both arms, its ends hanging in front
    from hair import pushout
    P=pts(bod);AX={}
    for s in(1,-1):   # the middle of each sleeve from shoulder to wrist
        q=P[P[:,0]*s>.175];x=q[:,0]*s;e=np.linspace(.20,x.max()-.01,14);AX[s]=np.array([(lambda k:(k.max(0)+k.min(0))/2)(q[np.abs(x-a)<.012]) for a in e])
    def arm(s,u):a=AX[s];t=np.linspace(0,1,len(a));return np.array([np.interp(u,t,a[:,k]) for k in range(3)])
    def side(s):   # top edge, from the back to the hanging end
        a=arm(s,.36);n=np.array([s*.62,0,.78]);return [a+[-s*.035,.085,-.015],a+n*.050+[0,.045,0],a+n*.062,a+n*.045+[0,-.052,0],arm(s,.52)+[-s*.020,-.082,-.010],arm(s,.62)+[-s*.070,-.105,-.045],arm(s,.62)+[-s*.105,-.110,-.075]]
    R_=side(1)[::-1]+[np.array([.105,.215,1.205]),np.array([0,.228,1.190]),np.array([-.105,.215,1.205])]+side(-1);R_=np.array(R_)
    for _ in range(1):R_=R_
    s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R_,axis=0),axis=1))];from_=np.linspace(0,s_[-1],fit['_n']);from scipy.interpolate import PchipInterpolator as Pc
    X=np.stack([Pc(s_,R_[:,k])(from_) for k in range(3)],1);n_=fit['_n'];K=fit['_K'];tr=tree_of(bod,skirt);X=pushout(tr,X[:,None],np.full((n_,1),.012))[:,0];q=np.linspace(-1,1,n_);aq=np.abs(q);ln=.30+.05*np.cos(q*np.pi)*(aq<.5)+.36*sm((aq-.70)/.22);c=np.array([0,.07]);O=X[:,:2]-c;O/=np.linalg.norm(O,axis=1)[:,None];O=np.c_[O,0*q];O[aq>.8]=O[aq>.8]*.25+np.array([0,-.85,0]);O/=np.linalg.norm(O,axis=1)[:,None];Rw=[X.copy()];d_=O*.8+[0,0,-.5]
    for i in range(1,K):
        d_=d_*.70+np.array([0,0,-.36])+O*.05*(i<14);d_/=np.linalg.norm(d_,axis=1)[:,None];gp=.013+.0085*(1+np.sin(i*2*np.pi/8.5+2.2*np.sin(q*4.2)+q*3))*np.exp(-(i/30.)**2);Y=pushout(tr,(X+d_*(ln/(K-1))[:,None])[:,None],gp[:,None])[:,0]
        for _ in range(2):Y[1:-1]=.5*Y[1:-1]+.25*(Y[:-2]+Y[2:])
        d_=Y-X;X=Y;Rw.append(X.copy())
    g=grid('shawl',np.array(Rw),False);weights(g,W,rig,sk&(G['hand']<.3));P=pts(g);r_=np.repeat(np.arange(K),n_);cI=np.tile(np.arange(n_),K);pin(g,np.maximum.reduce([sm((6-r_)/5.),np.full(len(P),.05)]));cloth(g,.30,.5,10,-.02,2.,5,.018);g['K'],g['n']=K,n_;return g
def sprig(o,s,m,ex):   # a leafy sprig embroidered above the cuff
    a,u=sleeve_end(o,s);t=tree_of(o);d=Vector((s*.62,-.70,.35));u=Vector(u);d=(d-u*d.dot(u)).normalized();v=u.cross(d);L_=[]
    def on(x,y):
        c=Vector(a)+u*x+d*.0;ang=y/.036;dr=d*np.cos(ang)+v*np.sin(ang);h=t.ray_cast(c+dr*.12,-dr,.12);return np.array(h[0]+h[1]*.0037) if h[0] else None
    def line(Q):
        q=[on(*p) for p in Q];q=[k for k in q if k is not None]
        if len(q)>2:L_.append(np.array(q))
    st=lambda x:(.056+.074*x,.010*np.sin(x*3.4)-.004);line([st(x) for x in np.linspace(0,1,24)])
    for x0,sg,ln in((.10,1,.024),(.22,-1,.025),(.38,1,.023),(.52,-1,.022),(.68,1,.018),(.80,-1,.015),(1.,0,.017)):
        p=np.array(st(x0));an=.80*sg;dx,dy=np.cos(an),np.sin(an)
        for w in np.linspace(-1,1,6):x=np.linspace(0,1,12);b=w*.0056*np.sin(np.pi*x**.8)*(ln/.024);line([(p[0]+dx*ln*k-dy*q,p[1]+dy*ln*k+dx*q) for k,q in zip(x,b)])
    for y0 in(-.030,.026):
        for k in range(3):c=np.array([.060+.013*k,y0*(1-.12*k)]);line([c+.0026*np.array([np.cos(q),np.sin(q)]) for q in np.linspace(0,7,12)])
    ex.append(shoes.tubes('embroidery',L_,.00062,m,5))
def simulate(end):
    import time;t=time.time();sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=end
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='CLOTH':m.point_cache.frame_end=end
    for f in range(1,end+1):sc.frame_set(f)
    print('cloth',round(time.time()-t,1),'s')
def hemfix(X,n=420,j0=88,blend=9):   # a clean level hem: the last hand's width falls straight, following the folds above it
    A=X.reshape(-1,n,3).copy();k=len(A);d=(A[j0]-A[j0-14])/14
    for _ in range(3):d=.5*d+.25*np.roll(d,1,0)+.25*np.roll(d,-1,0)
    m=k-1-j0;z0=A[j0,:,2];zh=np.full(n,HEM)
    for i in range(1,m+1):
        w=sm(np.array(i/blend));T=A[j0]+d*i*np.array([.8,.8,0]);T[:,2]=z0+(zh-z0)*i/m;A[j0+i]=A[j0+i]*(1-w)+T*w
    return A.reshape(-1,3)
def straightleg(o,W):   # tailored legs: an even taper from thigh to ankle, a pressed crease in front and behind, a soft break on the shoe
    P=pts(o);B=W[skinmask()]
    for s in(1,-1):
        zs=np.linspace(.10,.78,30);C_=[];Rb=[]
        for z in zs:q=B[(B[:,0]*s>.0)&(np.abs(B[:,2]-z)<.02)&(np.abs(B[:,0])<.30)&(np.abs(B[:,1])<.35)];C_.append([(q[:,0].max()+q[:,0].min())/2,(q[:,1].max()+q[:,1].min())/2]);Rb.append([np.ptp(q[:,0])/2,np.ptp(q[:,1])/2])
        C_,Rb=np.array(C_),np.array(Rb);C_=np.stack([np.polyval(np.polyfit(zs,C_[:,k],2),zs) for k in(0,1)],1);m=(P[:,0]*s>0)&(P[:,2]<.80);i=np.nonzero(m)[0];z=P[i,2];c=np.stack([np.interp(z,zs,C_[:,k]) for k in(0,1)],1);v=P[i,:2]-c;a=np.arctan2(v[:,1],v[:,0]);t=np.clip((z-.085)/.60,0,1)
        rx=.063+.027*t;ry=.073+.026*t;rx=np.maximum(rx,np.interp(z,zs,Rb[:,0])+.008);ry=np.maximum(ry,np.interp(z,zs,Rb[:,1])+.008);r_=1/np.sqrt((np.cos(a)/rx)**2+(np.sin(a)/ry)**2)
        for a0 in(-np.pi/2,np.pi/2):r_+=.0055*np.exp(-(np.angle(np.exp(1j*(a-a0)))/.16)**2)*sm((.74-z)/.2)
        r_+=.0042*np.sin((z-.09)*95+1.6*np.sin(a+s))*np.exp(-((z-.13)/.055)**2)*(.6-.4*np.sin(a))+.0035*np.sin((z-.50)*70+2*a)*np.exp(-((z-.50)/.06)**2)*np.clip(np.sin(a),0,1)+.002*np.sin(z*23+3*a+s)
        w=sm((.78-z)/.16);n_=np.stack([np.cos(a),np.sin(a)],1)*r_[:,None];P[i,:2]=c+v*(1-w[:,None])+n_*w[:,None]
        x=P[i,0]*s;P[i,0]=s*np.maximum(x,.004)
    o.data.vertices.foreach_set('co',P.ravel());o.data.update()
def freeze(gar,W=None):
    for k,(o,m,th) in gar.items():
        P=pts(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));mw=o.matrix_world.copy();o.modifiers.clear();o.parent=None;o.data=me;o.matrix_world=mw
        
        if k=='skirt' and len(me.vertices)==420*110 and not o.get('shaped'):me.vertices.foreach_set('co',hemfix(pts(o)).ravel());me.update()
        if k=='trousers' and W is not None:straightleg(o,W)
        if k=='bodice':   # the structured front keeps its tailored shape; only sleeves and shoulders are left to the physics
            X=pts(o);m_=(sm((.165-np.abs(P[:,0]))/.035)*sm((1.47-P[:,2])/.05))[:,None];X=X*(1-m_)+P*m_;me.vertices.foreach_set('co',X.ravel());me.update()
        a=me.attributes.new('cl','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',P.ravel());print(k,len(me.vertices),'moved',np.linalg.norm(pts(o)-P,axis=1).max().round(3));a=P;finish(o,m,th);o.data.attributes['cl'].data.foreach_set('vector',P.ravel())

def tuck(inner,outer,gap):   # layers never poke through each other
    t=tree_of(outer);P=pts(inner);n=0
    for i,p in enumerate(P):
        c,nn,_,d=t.find_nearest(Vector(p),.045)
        if c is None:continue
        s=(Vector(p)-c).dot(nn)
        if s>-gap and d<.03:P[i]=np.array(c-nn*gap);n+=1
    inner.data.vertices.foreach_set('co',P.ravel());inner.data.update();return n
def relax(o,n):
    P=pts(o);E=np.zeros(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',E);E=E.reshape(-1,2);c=np.bincount(E.ravel(),minlength=len(P))[:,None]
    for i in range(n):
        S=np.zeros_like(P);np.add.at(S,E[:,0],P[E[:,1]]);np.add.at(S,E[:,1],P[E[:,0]]);P=P+(.5 if i%2==0 else -.52)*(S/c-P)
    o.data.vertices.foreach_set('co',P.ravel());o.data.update()
def over(o,tr,gap):
    from hair import pushout
    P=pushout(tr,pts(o),np.full(len(o.data.vertices),gap));o.data.vertices.foreach_set('co',P.ravel());o.data.update()

def body_(W):   # the skin surface as an object, only to lay cloth on; never drawn
    if 'laybody' in bpy.data.objects:return bpy.data.objects['laybody']
    me=bpy.data.meshes.new('laybody');me.from_pydata([tuple(v) for v in W],[],[q for q,m in zip(F,MI) if SL[m] in SKIN]);b=bpy.data.objects.new('laybody',me);bpy.context.scene.collection.objects.link(b);b.hide_render=True;b.hide_viewport=True;return b
def accessories(who,W,gar):
    ex=[];fit=OUT[who];f=fit['fab'];kind=fit['kind'];fs=[q for q,m in zip(F,MI) if SL[m] in SKIN];body=BVHTree.FromPolygons([tuple(v) for v in W],fs);FR=Vector((0,1,0))
    if who[0]=='w':
        if 'vest' in gar:tuck(gar['shirt'][0],gar['vest'][0],.005);tuck(gar['trousers'][0],gar['vest'][0],.005)
        else:tuck(gar['trousers'][0],gar['shirt'][0],.006)
        if fit.get('v')==7:smooth_zone(gar['trousers'][0],lambda P:sm((1.06-P[:,2])/.04)*sm((P[:,2]-.80)/.06)*(P[:,1]<.06),30);smooth_zone(gar['vest'][0],lambda P:sm((1.24-P[:,2])/.06)*(P[:,1]<.07)*(P[:,2]>1.012),14)
        if 'jacket' in gar:tuck(gar['vest'][0],gar['jacket'][0],.007);tuck(gar['shirt'][0],gar['jacket'][0],.012);tuck(gar['trousers'][0],gar['jacket'][0],.007)
        if 'tails' in gar:tuck(gar['trousers'][0],gar['tails'][0],.007);tuck(gar['vest'][0],gar['tails'][0],.006)
        if 'tails' in gar:   # the waist seam lies flat: the coat's body closes onto its skirts
            tl=gar['tails'][0];smooth_zone(tl,lambda P:sm((1.02-P[:,2])/.05)*sm((P[:,2]-.50)/.10)*.8,14);jo=gar['jacket'][0];smooth_zone(jo,lambda P:sm((1.10-P[:,2])/.06)*(np.abs(P[:,0])<.25)*sm((.25-np.abs(P[:,0]))/.03),40)
            Q=pts(tl);cq=np.array([0,cy_(Q[Q[:,2]>.98])]);tt_=tree_of(tl);P=pts(jo);w_=sm((1.075-P[:,2])/.055)*(np.abs(P[:,0])<.245)
            for i in np.nonzero(w_>.01)[0]:
                d=P[i,:2]-cq;rr=np.linalg.norm(d);d/=rr;h=tt_.ray_cast(Vector((*(cq+d*.6),min(P[i,2],1.0))),Vector((-d[0],-d[1],0)),.6)
                if h[0]:P[i,:2]=cq+d*(rr*(1-w_[i])+(np.linalg.norm(np.array(h[0])[:2]-cq)+.0012)*w_[i])
            if fit.get('v')==7:   # the front edge runs straight down into the skirts
                for s in(1,-1):
                    m_=(P[:,0]*s>.03)&(P[:,0]*s<.20)&(P[:,1]<.03)&(P[:,2]<1.17);zs=np.linspace(.96,1.16,21);e_=np.array([min((P[m_&(np.abs(P[:,2]-a)<.010),0]*s).min(initial=.2),.12) for a in zs]);e_=np.where(e_>=.12,.064,e_);x_=P[m_,0]*s;ez_=np.interp(P[m_,2],zs,e_);P[m_,0]=s*(x_-(ez_-.063)*np.clip(1-(x_-ez_)/.10,0,1))
            jo.data.vertices.foreach_set('co',P.ravel());jo.data.update();smooth_zone(jo,lambda P:sm((1.08-P[:,2])/.05)*sm((P[:,2]-1.0)/.02)*(np.abs(P[:,0])<.24),10)
        if 'tails' in gar:   # the shirt's sleeves are hidden by the coat except at the cuffs, so only the visible cloth is kept
            smooth_zone(gar['jacket'][0],lambda P:sm((P[:,1]-.09)/.05)*sm((.23-np.abs(P[:,0]))/.05)*sm((P[:,2]-1.05)/.05)*sm((1.56-P[:,2])/.05),60)
            for so_,yb in((gar['shirt'][0],.06),(gar['vest'][0],.075)):b=bmesh.new();b.from_mesh(so_.data);bmesh.ops.delete(b,geom=[q for q in b.faces if (lambda c:(abs(c.x)>.150) or (c.y>yb and c.z>1.0 and c.z<1.57 and abs(c.x)<.26) or (so_.name=='vest' and (c.z<.95 or (c.z>1.40 and abs(c.x)>(.082-.12*max(0,c.z-1.44) if fit.get('v')==7 else .095-.35*max(0,c.z-1.42))) or (fit.get('v')==7 and c.z>1.24 and abs(c.x)>.092))))(q.calc_center_median())],context='FACES');b.to_mesh(so_.data);b.free();so_.data.update()
        both=tree_of(*[gar[k][0] for k in('shirt','vest') if k in gar]);cy=.105;nm=f['kerchief']();n=160;th,P=ringpts(body,n,1.553+NK.get(who,0),.030,cy,cap=.078+.2*NK.get(who,0));D=np.stack([np.cos(th),np.sin(th),0*th],1)
        ph=np.linspace(0,2*np.pi,36,endpoint=False);G_=[]
        fr_=.62+.38*np.exp(-(np.angle(np.exp(1j*(th+np.pi/2)))/.45)**2)
        for a in ph:r=.0135*fr_*(1+.16*np.sin(3*a+2*th)+.12*np.sin(5*a-3*th+1)+.05*np.sin(9*a+5*th));G_.append(P+D*(.006+.009*fr_+r*np.cos(a)*.75)[:,None]+np.stack([0*th,0*th,.004+r*np.sin(a)*1.45],1))
        g=grid('kerchief',np.array(G_+[G_[0]]));finish(g,nm,.0,1);ex.append(g)
        if fit.get('v')==7:   # a high cream collar whose points stand above the cravat, and a closed shirt front
            am=np.angle(np.exp(1j*(th+np.pi/2)));i=np.argsort(am);R_=[]
            for x in np.linspace(0,1,12):
                a=np.linspace(-np.pi+.12+.10*x,np.pi-.12-.10*x,200);aa=np.sign(a)*(np.pi-np.abs(a));o_=np.argsort(np.where(aa>0,aa,aa+2*np.pi));aa=aa[o_];aa=np.unwrap(aa);ap=np.angle(np.exp(1j*aa));Q=np.stack([np.interp(ap,am[i],P[i,k_],period=2*np.pi) for k_ in range(3)],1);d_=np.stack([np.cos(ap-np.pi/2),np.sin(ap-np.pi/2),0*ap],1);tip=np.exp(-((np.abs(ap)-.20)/.22)**2)
                R_.append(Q+d_*(.0045+.004*x+.018*tip*sm(np.array((x-.55)/.45)))[:,None]+np.stack([0*ap,0*ap,-.030+(.066+.010*tip)*x],1))
            sg=grid('stand',np.array(R_),False);finish(sg,gar['shirt'][1],.0022,1);ex.append(sg)
            zc=P[:,2].min();X,Z=np.meshgrid(np.linspace(-.082,.082,30),np.linspace(zc+.010,zc-.115,26));bb=grid('bib',lay(tree_of(body_(W),gar['shirt'][0]),X,Z,.0035),False);finish(bb,gar['shirt'][1],.0020,1);ex.append(bb)
        elif kind!='gansey':cg=foldcollar(both,P,D,th,.27,.040,(.010,.019,.027),(.016,.013,.009),.55);over(cg,tree_of(g),.0035);relax_soft(cg,4);over(cg,tree_of(g),.0030);refine(cg,1);finish(cg,gar['shirt'][1],.0025,1);ex.append(cg)
        else:
            G_=[P+D*(.004+.0055*np.sin(x*3.14))[:,None]*1.+np.stack([0*th,0*th,0*th-.022+.040*x],1) if 0 else P+D*(.006+.004*np.sin(x*3.14))+np.array([0,0,-.024+.036*x]) for x in np.linspace(0,1,8)];g=grid('neckband',np.array(G_));finish(g,gar['shirt'][1],.004,1);ex.append(g)
        p0=P[np.sin(th).argmin()]+[0,-.028,-.002];bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1,location=(0,0,0));k=bpy.context.object;q=pts(k);q=q*[.0215,.0145,.0200]*(1+.10*np.sin(q[:,2:3]*5+q[:,:1]*3)+.05*np.sin(q[:,:1]*14))+p0;k.data.vertices.foreach_set('co',q.ravel());finish(k,nm,.0,1);ex.append(k)
        shirt_=tree_of(gar['shirt'][0])
        for s,ln,tw in(((1,.330,-.001),(-1,.330,-.004)) if fit.get('v')==7 else ((1,.275,.004),(-1,.200,-.018))):
            t=np.linspace(0,1,30);u=np.linspace(-1,1,21);R_=[]
            for a in t:
                x=p0[0]+s*.005+tw*a*1.3;z=p0[2]-.008-ln*a;hw=.007+.027*a**.7;row=[]
                for b in u:X=x+b*hw;Z=z-(b*s>0)*b*s*.012*a;h=shirt_.ray_cast(Vector((X,-.5,Z)),FR);y=(h[0].y if h[0] else p0[1])-.0085*(1-a)-.0035-.0035*(1+np.sin(b*6+s*1.3+a*2))*(1-.6*a)-.002*(s>0);row.append((X,y*sm(np.array(a/.15))+min(y,p0[1]+.004)*(1-sm(np.array(a/.15))),Z))
                R_.append(row)
            g=grid('tail',np.array(R_),False)
            if fit.get('v')==7 and 'vest' in gar:
                q=pts(g);vv=tree_of(gar['vest'][0])
                for i in range(len(q)):
                    q[i,1]-=.0030*np.sin((q[i,0]-p0[0])*430+q[i,2]*16+s)+.004*np.exp(-((q[i,2]-p0[2]+.09)/.05)**2);h=vv.ray_cast(Vector((q[i,0],-.5,q[i,2])),FR)
                    if h[0] and h[0].y<.05:q[i,1]=max(q[i,1],h[0].y+.0035)
                g.data.vertices.foreach_set('co',q.ravel())
            finish(g,nm,.0020,1);ex.append(g)
        if fit.get('v')==7:
            for k in('vest','trousers'):o_=gar[k][0];o_.data.attributes['cl'].data.foreach_set('vector',pts(o_).ravel().astype(np.float32))
        horn=mat('horn',(.075,.042,.022),.30)[0];brass=mat('brass',(.50,.34,.14),.32)[0];brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.
        old=mat('oldbrass',(.36,.22,.085),.36)[0];old.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.;shoes.details(ex,'w')
        if 'vest' in gar:
            vt=tree_of(gar['vest'][0]);vm=gar['vest'][1]
            for s in(1,-1):
                ex.append(lapel(vt,s,(.055,1.455),(.004,1.262),.030,vm,.0025,False) if fit.get('v')==7 else lapel(vt,s,(.078,1.505+.5*NK.get(who,0)),(.004,1.262),.036,vm))
                ex.append(patch(vt,s*.078,1.085,.072,.015,vm,.004,s*.10));ex.append(patch(vt,s*.080,1.265,.055,.012,vm,.004,s*.12)) if s>0 else None
            for z in(1.235,1.185,1.135,1.085,1.04):
                h=vt.ray_cast(Vector((.004,-.5,z)),FR)
                if h[0]:button(h[0],h[1],.0072,horn,ex)
            gold=mat('watchgold',(.72,.46,.15),.24)[0];gold.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.
            u=np.linspace(0,1,200);cx=.006+.088*u;cz=1.137-.040*u-.052*np.sin(np.pi*u)**.9;Y=[]   # watch chain: from a buttonhole to the pocket
            for a_,b_ in zip(cx,cz):h=vt.ray_cast(Vector((a_,-.5,b_)),FR);Y.append(h[0].y if h[0] else np.nan)
            Y=np.array(Y);Y=np.where(np.isnan(Y),np.nanmean(Y),Y)-.0098;C_=np.stack([cx,Y,cz],1);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C_,axis=0),axis=1))];L_=[]
            for i,d_ in enumerate(np.arange(.002,sl[-1]-.003,.0052)):
                p=np.array([np.interp(d_,sl,C_[:,k]) for k in range(3)]);q=np.array([np.interp(d_+.002,sl,C_[:,k]) for k in range(3)]);t1=(q-p)/np.linalg.norm(q-p);s1=np.cross(t1,[0,1,0]);s1/=np.linalg.norm(s1);n1=np.cross(s1,t1);w_=s1*np.cos(.75*(-1)**i)+n1*np.sin(.75*(-1)**i);x=np.linspace(0,2*np.pi,15);L_.append(p+np.outer(np.cos(x)*.0044,t1)+np.outer(np.sin(x)*.0027,w_))
            ex.append(shoes.tubes('watch_chain',L_,.00078,gold,7));tb=C_[0]+[0,-.001,0];ex.append(shoes.tubes('chain_bar',[tb+np.outer(np.linspace(-.009,.009,7),[.35,0,.94])],.0014,gold,8))
        if 'jacket' in gar:
            jt=tree_of(gar['jacket'][0]);jm=gar['jacket'][1]
            for s in(1,-1):
                (tailored(jt,s,jm,mat('coatthread',(.004,.004,.011),.8)[0],ex,.020) if fit.get('v')==7 else ex.append(lapel(jt,s,(.074,1.505+.8*NK.get(who,0)),(.063,1.165),.104,jm,.0100)));kt=tree_of(gar['jacket'][0],gar['tails'][0]) if 'tails' in gar else jt
                ex.append(patch(kt,s*.150,1.000,.100,.040,jm,.007,-s*.10))
                for x_,z in((.098,1.138),(.102,1.065),(.106,.985)):
                    h=kt.ray_cast(Vector((s*x_,-.5,z)),FR)
                    if h[0] and x_<.12:dome(h[0],h[1],.0125,old,ex)
                a_,u_=sleeve_end(gar['jacket'][0],s)
                for d_ in(() if fit.get('v')==7 else (.018,.040)):
                    c_=a_+u_*d_;dr=Vector((s*.30,-.75,.25)).normalized();dr=(dr-Vector(u_)*dr.dot(Vector(u_))).normalized();h=jt.ray_cast(Vector(c_)+dr*.2,-dr)
                    if h[0]:dome(h[0]+h[1]*.004,h[1],.0078,old,ex)
            al=tree_of(*[gar[k][0] for k in('shirt','vest','jacket')]);cg=foldcollar(al,P*[1,1,1]+D*.022-[0,0,.010],D,th,.60,.030,(.012,.030,.048,.062),(.018,.016,.013,.010),.16);refine(cg,1);finish(cg,jm,.0050,1);ex.append(cg)
        src=gar['jacket'] if 'jacket' in gar else gar['shirt'];cf_=cuffs(src[0],src[1],.066 if 'jacket' in gar else .040,.004,.0005 if fit.get('v')==7 else .002);ex+=cf_
        if fit.get('v')==7:
            for g in cf_:
                P_=pts(g);c_=P_.mean(0);s=np.sign(c_[0]);a_,u_=sleeve_end(gar['jacket'][0],s);ct=tree_of(g);dr=Vector((s*.55,-.70,.1)).normalized();dr=(dr-Vector(u_)*dr.dot(Vector(u_))).normalized()
                for d_ in(-.016,.012):
                    h=ct.ray_cast(Vector(c_+u_*d_)+dr*.2,-dr)
                    if h[0]:dome(h[0]-h[1]*.002,h[1] if h[1].dot(dr)>0 else -h[1],.0080,old,ex)
            jo=tree_of(gar['jacket'][0],gar['tails'][0]);q=pts(gar['tails'][0]);q=q[q[:,2]>.99];cq=np.array([0,cy_(q)]);an=np.linspace(.22,np.pi-.22,90);R_=[]   # half belt over the waist seam
            for z in np.linspace(1.046,.988,9):
                row=[]
                for a in an:
                    d=np.array([np.cos(a),np.sin(a)]);b_=0
                    for zz in(1.05,1.03,1.01,.99):h=jo.ray_cast(Vector((*(cq+d*.5),zz)),Vector((-d[0],-d[1],0)),.5);b_=max(b_,np.linalg.norm(np.array(h[0])[:2]-cq) if h[0] and abs(h[0].x)<.24 else 0)
                    row.append(b_)
                row=np.array(row)
                for _ in range(8):row[1:-1]=.5*row[1:-1]+.25*(row[:-2]+row[2:])
                R_.append([(*(cq+np.array([np.cos(a),np.sin(a)])*(b_+.0095)),z) for a,b_ in zip(an,row)])
            g=grid('halfbelt',np.array(R_),False);finish(g,src[1],.0045,1);ex.append(g);bt_=tree_of(g)
            for s in(1,-1):
                h=bt_.ray_cast(Vector((s*.055,.6,1.017)),Vector((0,-1,0)))
                if h[0]:dome(h[0]-Vector((0,.003,0)),(0,1,0),.0115,old,ex)
        if 'tails' in gar:ex+=cuffs(src[0],gar['shirt'][1],-.020,-.0045,-.0005)   # a clean white shirt cuff
        return ex
    v7=fit.get('v')==7;smooth_zone(gar['bodice'][0],lambda P:sm((.155-np.abs(P[:,0]))/.04)*sm((1.45-P[:,2])/.05)*sm((P[:,2]-1.17)/.03)*(P[:,1]<.09),120) if v7 else None;bt=tree_of(gar['bodice'][0]);shoes.details(ex,'i');dm=gar['bodice'][1];lm=f['collar']();n=420;th,P=ringpts(body,140,1.545+NK.get(who,0),.028,.105,cap=.078+.2*NK.get(who,0));i=np.linspace(0,140,n,endpoint=False);P=np.stack([np.interp(i,np.arange(141),np.r_[P[:,k],P[0,k]]) for k in range(3)],1);th=np.interp(i,np.arange(141),np.r_[th,2*np.pi]);D=np.stack([np.cos(th),np.sin(th),0*th],1)
    # fan-front pleats: folds that run from the shoulders to the point of the waist
    refine_keep(gar['bodice'][0]);o=gar['bodice'][0];Q=pts(o);r0=wzv=1.10;ph=np.arctan2(Q[:,0],Q[:,2]-1.045);mk=sm((.105-np.abs(Q[:,0]))/.03)*(np.abs(Q[:,0])>.012)*sm((1.47-Q[:,2])/.05)*sm((Q[:,2]-1.13)/.05)*(Q[:,1]<.05);Q[:,1]-=.0026*mk*(np.abs(np.sin(ph*fit.get('pleats',34)))**.7);o.data.vertices.foreach_set('co',Q.ravel());o.data.update();bt=tree_of(o)
    w=fit.get('collarw',1.);sc_=fit.get('scallop',.004);G0=foldcollar(tree_of(o,gar['shawl'][0]) if 'shawl' in gar and who in NK and not fit.get('stole') else bt,P,D,th,.05,.012,tuple(x*w for x in(.006,.016,.027,.038,.047)),(.013,.012,.011,.010,.009),.0);q=pts(G0);nc=len(q)//9;L=q[-nc:];ang=np.linspace(0,1,nc);q[-nc:]+=(lambda e:e/np.linalg.norm(e,axis=1)[:,None])(q[-nc:]-q[-2*nc:-nc])*(sc_*np.abs(np.sin(np.pi*fit.get('nsc',26)*ang)))[:,None];G0.data.vertices.foreach_set('co',q.ravel());even_collar(G0,tree_of(gar['shawl'][0]),nc) if 'shawl' in gar and who in NK and not fit.get('stole') else None;finish(G0,lm,.0020,1);ex.append(G0)
    q=pts(gar['skirt'][0]);top=q[np.abs(q[:,2]-q[:,2].max())<.012];c=top.mean(0);a=np.arctan2(top[:,1]-c[1],top[:,0]-c[0]);T=top[np.argsort(a)][::3];ta=np.sort(a)[::3]
    for _ in range(8):T=.5*T+.25*np.roll(T,1,0)+.25*np.roll(T,-1,0)
    u=T-c;u[:,2]=0;u/=np.linalg.norm(u,axis=1)[:,None];dip=(.088 if v7 else .030)*np.exp(-(np.abs(np.angle(np.exp(1j*(ta+np.pi/2))))/(.50 if v7 else .42))**(1.35 if v7 else 2));wm=f['band']() if 'band' in f else dm   # waist dips to a point in front
    ub=np.array([(lambda h:np.array(h[0]) if h[0] else t_)(bt.ray_cast(Vector((*(t_[:2]+uu[:2]*.10),t_[2]+.020)),Vector(-uu),.2)) for t_,uu in zip(T,u)])+u*.0012   # the band closes onto the bodice all the way round
    for _ in range(4):ub=.5*ub+.25*np.roll(ub,1,0)+.25*np.roll(ub,-1,0)
    if v7:   # the bodice runs down to a point over the skirt, finished with a fine cord
        sk_=tree_of(gar['skirt'][0]);rows=[ub]
        for k in np.linspace(0,1,14):
            Z=T[:,2]+.012-(.020+dip)*k;row=[]
            for t_,uu,z_ in zip(T,u,Z):h=sk_.ray_cast(Vector((*(t_[:2]+uu[:2]*.25),min(z_,T[:,2].min()-.002))),Vector(-uu),.4);b_=np.linalg.norm((np.array(h[0])-t_)[:2])*np.sign((np.array(h[0])-t_)@uu) if h[0] else 0.;row.append(t_[:2]+uu[:2]*max(.0024+.001*k,b_+.0030))
            row=np.array(row)
            for _ in range(6):row=.5*row+.25*np.roll(row,1,0)+.25*np.roll(row,-1,0)
            rows.append(np.c_[row,Z])
        g=grid('waistband',np.array(rows));finish(g,dm,.0018,1);ex.append(g);cr=mat('cord',(.007,.026,.029),.7)[0];ex.append(shoes.tubes('waist_cord',[np.r_[rows[-1],rows[-1][:1]]+[0,0,.0005]+np.r_[u,u[:1]]*.0022],.0020,cr,8));bt=tree_of(gar['bodice'][0],g)
        ex+=cuffs(gar['bodice'][0],dm,.050,.0050,.0025);ex+=cuffs(gar['bodice'][0],lm,-.012,-.001,.0,.0);em=mat('embroidery',(.40,.25,.095),.55)[0]
        for s in(1,-1):sprig(gar['bodice'][0],s,em,ex)
    else:
        g=grid('waistband',np.array([ub]+[T+u*o_+np.stack([0*dip,-dip*.10,z-dip*(k>0)],1) for k,(o_,z) in enumerate(((.003,.015),(.0045,.009),(.0052,-.010),(.0046,-.016),(-.004,-.015)))]));finish(g,wm,.0,2);ex.append(g)
        ex+=cuffs(gar['bodice'][0],lm,.032,.0085,.003,.004)
    jet=mat('jet',(.012,.010,.012),.22)[0];gold=mat('gold',(.62,.42,.17),.28)[0];gold.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.
    if v7:jet=mat('hornbutton',(.050,.024,.013),.30)[0]
    for z in np.arange(1.462,fit.get('waist',1.135)-(.062 if v7 else -.015),-.0255 if v7 else -.034):
        h=bt.ray_cast(Vector((0,-.5,z)),FR)
        if h[0]:bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.0056 if v7 else .0044,location=h[0]+h[1]*.0045);k=bpy.context.object;k.data.materials.append(jet);bpy.ops.object.shade_smooth();ex.append(k)
    if 'shawl' in gar:   # hand-tied fringe
        from hair import curves,pushout
        o=gar['shawl'][0];K,n_=fit['_K'],fit['_n'];q=pts(o)[:K*n_].reshape(K,n_,3);over(o,tree_of(gar['bodice'][0],gar['skirt'][0]) if v7 else tree_of(gar['bodice'][0]),.007);q=pts(o)[:K*n_].reshape(K,n_,3);e=q[-1];d_=(q[-1]-q[-4]);d_/=np.linalg.norm(d_,axis=1)[:,None]+1e-9;rng=np.random.default_rng(1);S=[]
        for i in range(0,n_-1):
            for kk in(.25,.75):
                b0=e[i]*(1-kk)+e[i+1]*kk
                for _ in range(16):s=np.linspace(0,1,9)[:,None];S.append(b0+rng.normal(size=3)*.0011+d_[i]*.012*s+np.array([0,0,-1])*.040*s*(.9+.2*rng.random())+rng.normal(size=3)*.0032*s**2)
        ex.append(curves('fringe',np.array(S),.00042,.00030,f['shawl']()))
        A=(q[12,2]+q[12,-3])/2;h=bt.ray_cast(Vector((0,-.6,A[2])),FR);pz=Vector((0,min(A[1],h[0].y if h[0] else A[1])-.010,A[2]));brooch(pz,Vector((0,-1,.12)).normalized(),gold,fit,ex)
        # the two shawl edges meet under the pin
    elif fit.get('brooch'):
        z=P[:,2].min()+.004;h=tree_of(G0).ray_cast(Vector((.004,-.6,z-.004)),FR);y=h[0].y if h[0] else P[:,1].min()-.012;brooch(Vector((0,y-.004,z-.004)),Vector((0,-1,.15)).normalized(),gold,fit,ex)
    if fit.get('apron'):
        o=gar['skirt'][0];q=pts(o);cl=np.zeros(len(q)*3);o.data.attributes['cl'].data.foreach_get('vector',cl);cl=cl.reshape(-1,3);nn=np.zeros(len(q)*3);o.data.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3);nn*=np.sign((nn*(q-[0,cy_(q),0])*[1,1,0]).sum(1).mean());a=np.abs(np.angle(np.exp(1j*(np.arctan2(cl[:,1]-.06,cl[:,0])+np.pi/2))));kp=(a<1.02)&(cl[:,2]>.27);fc=[tuple(p.vertices) for p in o.data.polygons if all(kp[v] for v in p.vertices)];ix=-np.ones(len(q),int);u_=np.unique([v for x in fc for v in x]);ix[u_]=range(len(u_));me=bpy.data.meshes.new('apron');me.from_pydata([tuple(v) for v in (q+nn*.0125)[u_]],[],[tuple(ix[list(x)]) for x in fc]);g=bpy.data.objects.new('apron',me);bpy.context.scene.collection.objects.link(g);wrap(g,o);hem(g,25);finish(g,f['apron'](),.0022,1);ex.append(g)
    return ex
def wrap(g,skirt,gap=.007):   # lay an apron over the outer folds of the skirt, seen from outside
    t=tree_of(skirt);q=pts(skirt);c=np.array([0,cy_(q),0]);P=pts(g);a=np.arctan2(P[:,1]-c[1],P[:,0]);D=np.stack([np.cos(a),np.sin(a),0*a],1);r=np.linalg.norm((P-c)[:,:2],axis=1)
    H=[t.ray_cast(Vector(tuple((c+d*1.2)[:2])+(z,)),Vector(-d)) for d,z in zip(D,P[:,2])];hit=np.array([np.linalg.norm((np.array(h[0])-c)[:2]) if h[0] else x for h,x in zip(H,r)]);E=np.zeros(len(g.data.edges)*2,int);g.data.edges.foreach_get('vertices',E);E=E.reshape(-1,2);R_=hit.copy()
    for _ in range(6):   # bridge the valleys between pleats
        m=R_.copy();np.maximum.at(m,E[:,0],R_[E[:,1]]);np.maximum.at(m,E[:,1],R_[E[:,0]]);R_=.5*R_+.5*m
    n=np.maximum(np.bincount(E.ravel(),minlength=len(P)),1)
    for _ in range(10):S=np.zeros(len(P));np.add.at(S,E[:,0],R_[E[:,1]]);np.add.at(S,E[:,1],R_[E[:,0]]);R_=np.maximum(.4*R_+.6*S/n,hit)
    R_+=gap;P[:,0]=c[0]+D[:,0]*R_;P[:,1]=c[1]+D[:,1]*R_;g.data.vertices.foreach_set('co',P.ravel());g.data.update()
def even_collar(o,tr,nc):   # lies on top of the shawl with one clean, even edge
    top=pts(o).reshape(-1,nc,3)[:4].copy()   # the standing part around the neck keeps its shape
    for k in range(3):
        over(o,tr,.0095);q=pts(o).reshape(-1,nc,3);q[:4]=top
        for _ in range(40):q[4:,1:-1]=.5*q[4:,1:-1]+.25*(q[4:,:-2]+q[4:,2:])
        o.data.vertices.foreach_set('co',q.ravel());o.data.update()
def smooth_zone(o,w,n):   # iron out creases in one zone only
    P=pts(o);w=w(P)[:,None];E=np.zeros(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',E);E=E.reshape(-1,2);c=np.maximum(np.bincount(E.ravel(),minlength=len(P)),1)[:,None]
    for i in range(n):S=np.zeros_like(P);np.add.at(S,E[:,0],P[E[:,1]]);np.add.at(S,E[:,1],P[E[:,0]]);P=P+.6*w*(S/c-P)
    o.data.vertices.foreach_set('co',P.ravel());o.data.update()
def relax_soft(o,n):
    P=pts(o);E=np.zeros(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',E);E=E.reshape(-1,2);c=np.bincount(E.ravel(),minlength=len(P))[:,None];inner=(c[:,0]>=4)[:,None]
    for i in range(n):
        S=np.zeros_like(P);np.add.at(S,E[:,0],P[E[:,1]]);np.add.at(S,E[:,1],P[E[:,0]]);P=P+.5*inner*(S/c-P)
    o.data.vertices.foreach_set('co',P.ravel());o.data.update()
def cy_(q):return (q[:,1].max()+q[:,1].min())/2
def refine_keep(o):   # more detail for tailoring without losing the pattern coordinates
    for m in list(o.modifiers):
        if m.type!='SUBSURF':o.modifiers.remove(m)
    o.modifiers[0].levels=1;apply(o);s=o.modifiers.new('thick','SOLIDIFY');s.thickness=.003;s.offset=1
def brooch(p,n,gold,fit,ex):
    q=n.to_track_quat('Z','Y');cm=mat('cameo',fit.get('cameo',(.55,.20,.15)),.25)[0]
    for r,d,m,z in((.0125,.0045,gold,0),(.0098,.0060,cm,.0008)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=p+n*z,rotation=q.to_euler());k=bpy.context.object;k.scale=(1,1.22,1);k.data.materials.append(m);x=k.modifiers.new('b','BEVEL');x.width=.0014;x.segments=4;ex.append(k)
