"""supprops: one scene of the unpublished Short (story notes removed from the public copy)"""
import bpy,math,numpy as np
from mathutils import Vector,Matrix
from scipy.ndimage import gaussian_filter as G
TOP=.7412;RING=(.205,-.035);WATCH=(.315,.085)
def mat(n,c,r,met=0.):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met;return m
def mesh(n,V,F,m,smooth=True):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,v)) for v in V],[],F);me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def lathe(n,prof,m,seg=96):   # profile (r,z)
    V=[];F=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg;V+=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof]
    for i in range(seg):
        for j in range(k-1):a=i*k+j;b=((i+1)%seg)*k+j;F.append((a,b,b+1,a+1))
    return mesh(n,V,F,m)
def text(n,s,size,m,ext=.00012):
    c=bpy.data.curves.new(n,'FONT');c.body=s;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=ext;c.resolution_u=6;c.materials.append(m);o=bpy.data.objects.new(n,c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);q=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(q);return q
def build(sc,fcu,NF):
    ob=bpy.data.objects
    for n in('plate_b','mug_a','handle'):
        if n in ob:ob[n].hide_render=True
    rng=np.random.default_rng(5)
    linen=mat('linen_fold',(.50,.46,.38),.9);t=linen.node_tree;w=t.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=420;w2=t.nodes.new('ShaderNodeTexWave');w2.bands_direction='Y';w2.inputs['Scale'].default_value=420;c=t.nodes.new('ShaderNodeTexCoord');ad=t.nodes.new('ShaderNodeMath');b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.0006
    for x in(w,w2):t.links.new(c.outputs['Object'],x.inputs['Vector'])
    t.links.new(w.outputs['Fac'],ad.inputs[0]);t.links.new(w2.outputs['Fac'],ad.inputs[1]);t.links.new(ad.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    n=150;u=np.linspace(-.5,.5,n);X,Y=np.meshgrid(u,u,indexing='ij');h=G(rng.normal(size=(n,n)),(4,11));h=h/h.std()*.0011+G(rng.normal(size=(n,n)),9)*0;cr=.0022*np.exp(-(X/.012)**2)+.0022*np.exp(-(Y/.012)**2);ed=np.maximum(np.abs(X),np.abs(Y));h=(h+cr)*(1-np.clip((ed-.40)/.1,0,1)*.4)
    flat=np.ones_like(h)
    a=.35;Xw=X*.25*(1+.03*np.sin(Y*9));Yw=Y*.25*(1+.03*np.sin(X*7+1));cx,cy=.258,.022;px=cx+Xw*math.cos(a)-Yw*math.sin(a);py=cy+Xw*math.sin(a)+Yw*math.cos(a)
    for q,rad in((RING,.016),(WATCH,.032)):d=np.hypot(px-q[0],py-q[1]);flat*=np.clip((d-rad)/.012,0,1)
    z=TOP+.0012+np.maximum(h*flat,0)
    V=np.stack([px,py,z],2).reshape(-1,3);F=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)];o=mesh('sup_cloth',V,F,linen);m=o.modifiers.new('t','SOLIDIFY');m.thickness=.0011;m.offset=1
    gold=mat('ring_gold',(.86,.55,.20),.20,1.);dark=mat('engrave',(.10,.05,.015),.6)
    s=.0092;ring=lathe('sup_ring',[(s+.0011*math.cos(q)*.75,.0029*math.sin(q)) for q in np.linspace(0,2*math.pi,15)],gold);zt=TOP+.0052
    rt=text('sup_ringtext','Ina',.0052,dark,.00006);co=np.array([v.co for v in rt.data.vertices]);R_=s-.0011;an=co[:,0]/R_;r_=R_-co[:,2]-.00002
    # written on the inner wall that faces the camera at the -x side; read from inside
    rt.data.vertices.foreach_set('co',np.stack([(r_-.00025)*np.sin(an),(r_-.00025)*np.cos(an),co[:,1]],1).ravel());tilt=Matrix.Translation((RING[0],RING[1],zt))@Matrix.Rotation(math.radians(-94),4,'Z')
    for q in(ring,rt):q.matrix_world=tilt
    # the watch: case, dial, open lid with his name
    brass=mat('watch_gold',(.74,.52,.24),.42,1.);e=bpy.data.objects.new('sup_watch',None);sc.collection.objects.link(e);e.location=(WATCH[0],WATCH[1],TOP+.0035);e.rotation_euler.z=math.radians(-98);R=.024
    P=[lathe('sup_case',[(0,0),(R*.8,.0002),(R,.003),(R*1.03,.0055),(R*.97,.0085),(R*.90,.009),(R*.90,.0078)],brass),lathe('sup_dial',[(0,.0078),(R*.9,.0078)],mat('dial',(.82,.79,.70),.35))]
    for i in range(12):q=text('sup_num',['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][i],.0042,dark,.00003);a=math.radians(-30*i);q.location=(R*.70*math.sin(-a),R*.70*math.cos(a),.0080);q.rotation_euler.z=a;P.append(q)
    for ang,l,wd in((140,.011,.0011),(-60,.015,.0008)):a=math.radians(ang);d=np.array([math.sin(a),math.cos(a)]);s_=np.array([d[1],-d[0]])*wd/2;V=[(*(-d*.002+s_),.0083),(*(-d*.002-s_),.0083),(*(d*l),.0083)];P.append(mesh('sup_hand',V,[(0,1,2)],dark))
    inkd=mat('engrave2',(.02,.01,.004),.9);lid=bpy.data.objects.new('sup_lid',None);sc.collection.objects.link(lid);lid.parent=e;lid.location=(-R*1.02,0,.0045);lid.rotation_euler.y=math.radians(-172)
    lm=mat('lid_gold',(.88,.66,.34),.62,1.);L=[lathe('sup_lidplate',[(0,.0012),(R*.9,.0010),(R*.99,-.0006),(R,-.002),(R*.96,-.0026),(R*.90,-.0004),(0,.0002)],lm)]
    for k,(tx,sz,yy) in enumerate((('WILL',.0080,.0035),('from Ina, 1846',.0043,-.0060))):q=text('sup_name',tx,sz,inkd,.00012);q.location=(R*1.02,yy,-.0008);q.rotation_euler=(0,math.pi,0);L.append(q)
    L[0].location=(R*1.02,0,0)
    for q in L:q.parent=lid
    bpy.ops.mesh.primitive_torus_add(major_radius=.0055,minor_radius=.0009,location=(0,R*1.03+.0075,.0045));q=bpy.context.object;q.data.materials.append(brass);P.append(q);bpy.ops.mesh.primitive_cylinder_add(radius=.0026,depth=.006,location=(0,R*1.03+.001,.0045),rotation=(math.pi/2,0,0));q=bpy.context.object;q.data.materials.append(brass);P.append(q)
    for q in P:q.parent=e
    for q in P+L:fcu(q,'hide_render',0,(np.arange(NF)<400).astype(float),interp='CONSTANT')     # under Pryce's hand until he lifts it
    # water: puddles that grow, drops that fall
    drp=mat('sea_drop',(.30,.36,.40),.05);wet=mat('sea_water',(.020,.026,.030),.03);wet.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.9
    for k,(cx,cy,r0,drops) in enumerate((( -.64,-.72,.26,((-.60,-.60,.16),(-.72,-.57,.15),(-.52,-.66,.17))),(-.80,.14,.22,((-.80,.20,.40),(-.72,.16,.41),(-.88,.22,.40))))):
        th=np.linspace(0,2*np.pi,90,endpoint=False);r=1+.16*np.sin(th*3+k)+.10*np.sin(th*5+2*k+1)+.05*np.sin(th*9);V=[(0,0,.0012)]+[(.93*a*math.cos(t),.93*a*math.sin(t)*.8,.0012) for a,t in zip(r,th)]+[(a*math.cos(t),a*math.sin(t)*.8,0) for a,t in zip(r,th)]
        F=[(0,i+1,(i+1)%90+1) for i in range(90)]+[(i+1,i+91,(i+1)%90+91,(i+1)%90+1) for i in range(90)];o=mesh('sup_pool',V,F,wet);o.location=(cx,cy,.0035);f=np.arange(NF);g=np.clip((f-600)/130,0,1);g=.25+.75*g*g*(3-2*g);g=g*(f>560)+.001
        for i in(0,1):fcu(o,'scale',i,r0*g)
        fcu(o,'scale',2,np.ones(NF))
        for j,(x,y,z) in enumerate(drops):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.0042,segments=16,ring_count=10);d=bpy.context.object;d.name='sup_drop';d.data.materials.append(drp);d.location=(x,y,z);per=13+3*j;ph=(f+5*j+3*k)%per;tt=ph/24.;zz=z-4.9*tt*tt;fcu(d,'location',2,np.where(zz>.006,zz,-1.));fcu(d,'scale',2,1+ph*.08)
