"""Puts set, actors, cloth, faces, cup, light and cameras together. python3 film.py -> film.blend; live(sc) must be called after opening it."""
import sys,os,json,math;sys.path.insert(0,'/root/d7')
from drive import *;import faces
from mathutils import Vector
SCR=json.load(open('/root/d7/score.json'));NF=SCR['NF']
S2=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
# ---------- cameras: (name, first, last, eye0, eye1, target0, target1, vertical fov, f-stop, focus)
SHOTS=[
('wide',0,104,(2.12,1.10,1.55),(1.98,1.00,1.50),(-.16,-.90,.93),(-.36,-.76,.93),37,0,None),
('arrive',104,160,(-.12,1.12,1.46),(-.16,1.04,1.44),(-.60,-.72,1.20),(-.60,-.72,1.15),36,8,(-.62,-1.0,1.3)),
('cup',160,212,(.36,-.10,1.13),(.31,-.13,1.10),(-.43,-.50,.86),(-.43,-.48,.85),23,8,(-.38,-.47,.80)),
('will_sees',212,256,(-.20,-.63,1.30),(-.23,-.61,1.30),(-.93,-.08,1.215),(-.92,-.08,1.215),26,9,(-.86,-.10,1.22)),
('ina_what',256,292,(-.30,.02,1.40),(-.32,-.01,1.41),(-.70,-1.02,1.475),(-.70,-1.02,1.485),20,9,(-.72,-1.0,1.5)),
('will_nothing',292,338,(-.18,-.61,1.30),(-.22,-.59,1.30),(-.92,-.08,1.215),(-.92,-.08,1.215),26,9,(-.86,-.10,1.22)),
('two',338,410,(1.18,-.52,1.36),(1.04,-.50,1.34),(-.72,-.50,1.17),(-.72,-.48,1.17),38,9,(-.8,-.3,1.1)),
('drink',410,462,(-.16,-.40,1.29),(-.19,-.38,1.30),(-.90,-.08,1.215),(-.89,-.08,1.205),28,10,(-.84,-.12,1.2)),
('ina_good',462,500,(-.30,.02,1.38),(-.33,-.02,1.40),(-.70,-1.0,1.47),(-.70,-1.0,1.475),19,9,(-.72,-.98,1.5)),
('will_just',500,556,(-.18,-.59,1.30),(-.22,-.57,1.30),(-.91,-.08,1.215),(-.91,-.08,1.215),25,9,(-.86,-.10,1.22)),
('ina_smile',556,606,(-.33,.00,1.42),(-.38,-.10,1.44),(-.69,-1.0,1.49),(-.69,-1.0,1.495),18,8,(-.70,-.98,1.5)),
('salt',606,NF,(1.27,-.72,1.23),(1.12,-.68,1.20),(-.73,-.46,1.10),(-.73,-.46,1.125),38,5,(-.88,-.1,1.15)),
]
def shot_at(f):return next(i for i,s in enumerate(SHOTS) if s[1]<=f<s[2]) if f<NF else len(SHOTS)-1
TRK={}
def track():   # where each face really is, softly followed by the camera
    for w in('w2','i3'):
        R=rig(w);d=np.load(f'/root/d7/{w}_perf.npz');D,P=R.fk(d['L'],d['r']);h=R.i['Head'];ey=np.load(f'/root/d7/{dict(w2="w2h",i3="i3f").get(w,w)}_rig.npz')['eyes'].mean(0)*R.k-R.h[h];TRK[w+'eye']=P[:,h]+np.einsum('fij,j->fi',D[:,h],ey+[0,-.012,0]);c=P[:,h]+np.einsum('fij,j->fi',D[:,h],np.array([0,-.02,.055]))
        TRK[w]=np.concatenate([gf(c[a:b],7,axis=0,mode='nearest')*.75+c[a:b].mean(0)*.25 for _,a,b,*_r in SHOTS])
FACE=dict(will_sees='w2',will_nothing='w2',drink='w2',will_just='w2',ina_what='i3',ina_good='i3',ina_smile='i3',salt='w2',arrive='i3')
OFF=dict(will_sees=(0,.05,.0),will_nothing=(0,.05,.0),drink=(0,.05,-.02),will_just=(0,.05,.0),ina_what=(-.06,0,-.05),ina_good=(-.06,0,-.05),ina_smile=(-.05,0,-.04))
def setcam(cam,f):
    n,a,b,e0,e1,t0,t1,fov,fs,fc=SHOTS[shot_at(f)];u=S2((f-a)/max(1,b-a));e=np.array(e0)*(1-u)+np.array(e1)*u;t=np.array(t0)*(1-u)+np.array(t1)*u;i_=min(int(f),NF-1);t=TRK[FACE[n]][i_]+np.array(OFF[n]) if n in OFF else t;e=e+[.002*math.sin(f*.043),.002*math.sin(f*.031+1),.0015*math.sin(f*.037+2)]
    cam.location=e;cam.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.angle_y=math.radians(fov);d=cam.data.dof;d.use_dof=fs>0
    if fs:
        d.aperture_fstop=fs;ey=TRK[FACE[n]+'eye'][i_] if n in FACE else fc;ax=Vector(t)-Vector(e);fd=(Vector(ey)-Vector(e)).dot(ax.normalized())
        if n=='salt':v=S2((f-622)/26)*(1-S2((f-664)/22));fd=fd*(1-v)+(Vector((.15,-.38,.80))-Vector(e)).dot(ax.normalized())*v
        d.focus_distance=fd
def box(n,a,b,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(x+y)/2 for x,y in zip(a,b)],scale=[y-x for x,y in zip(a,b)]);o=bpy.context.object;o.name=n;o.data.materials.append(bpy.data.materials[m]);x=o.modifiers.new('b','BEVEL');x.width=.006;x.segments=2;o['set']=1;return o
def dresser():   # the wall behind Ina: a plain cottage dresser, where the cups live
    x0,x1,y=-1.55,.05,-3.19
    box('dr_base',(x0,y,0),(x1,y+.46,.86),'oakX');box('dr_top',(x0-.03,y,.86),(x1+.03,y+.50,.90),'oakX')
    for i in range(3):a=x0+.04+i*.52;box('dr_door',(a,y+.455,.08),(a+.48,y+.475,.62),'oakZ');box('dr_draw',(a,y+.455,.66),(a+.48,y+.475,.82),'oakX');bpy.ops.mesh.primitive_uv_sphere_add(radius=.016,location=(a+.24,y+.485,.74),segments=16,ring_count=8);bpy.context.object.data.materials.append(bpy.data.materials['iron'])
    for x in(x0,x1-.04):box('dr_side',(x,y,.90),(x+.04,y+.24,2.05),'oakZ')
    box('dr_back',(x0,y,.90),(x1,y+.02,2.05),'oakZ')
    for z in(1.26,1.62,2.02):box('dr_shelf',(x0,y,z),(x1,y+.23,z+.025),'oakX')
    rng=np.random.default_rng(4)
    for z in(.90,1.285,1.645):
        x=x0+.16
        while x<x1-.14:
            k=rng.random()
            if k<.55:
                bpy.ops.mesh.primitive_cylinder_add(radius=.105+.015*rng.random(),depth=.012,location=(x,y+.07,z+.115),rotation=(math.radians(78),0,rng.normal()*.04),vertices=48);o=bpy.context.object;o.data.materials.append(bpy.data.materials['glaze_cream' if rng.random()<.6 else 'pewter']);m=o.modifiers.new('b','BEVEL');m.width=.005;m.segments=2;x+=.25
            else:
                o=bpy.data.objects['mug_a' if k<.8 else 'jar'].copy();o.animation_data_clear();bpy.context.scene.collection.objects.link(o);zz=min(v.co.z for v in o.data.vertices)*o.scale.z;o.location=(x-.03,y+.12,z+.002-zz);x+=.17
    for o in bpy.data.objects:
        if o.name.startswith('dr_'):bpy.context.view_layer.objects.active=o
def lidtint(body,sk,w):
    """closed eyelids: warm skin instead of the greyish texture of the part that is hidden while the eye is open"""
    kb=sk.key_blocks;n=len(body.data.vertices);B=np.zeros(n*3);kb[0].data.foreach_get('co',B);d=np.zeros(n)
    for k in('eyeBlinkLeft','eyeBlinkRight'):
        Q=np.zeros(n*3);kb[k].data.foreach_get('co',Q);d=np.maximum(d,np.linalg.norm((Q-B).reshape(-1,3),axis=1))
    a=body.data.attributes.new('lid','FLOAT','POINT');v=np.clip(d/d.max()*1.9-.12,0,1);a.data.foreach_set('value',v.astype(np.float32));print('LID',w,d.max(),(v>.5).sum())
    for m in body.data.materials:
        if not m or not m.use_nodes:continue
        nt=m.node_tree
        for e in [x for x in nt.nodes if x.type=='ATTRIBUTE' and x.attribute_name=='eyezone']:
            for p in [x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']:
                bc=p.inputs['Base Color']
                if not bc.links:continue
                src=bc.links[0].from_socket;x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='lid'
                g=nt.nodes.new('ShaderNodeMath');g.operation='MULTIPLY';g.inputs[1].default_value=.85;nt.links.new(at.outputs['Fac'],g.inputs[0]);nt.links.new(g.outputs[0],x.inputs[0])
                nt.links.new(src,x.inputs[6]);x.inputs[7].default_value=(.56,.25,.155,1) if w=='w2' else (.66,.36,.27,1);nt.links.new(x.outputs[2],bc);q=nt.nodes.new('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=-.9*p.inputs['Subsurface Weight'].default_value;q.inputs[2].default_value=p.inputs['Subsurface Weight'].default_value;nt.links.new(at.outputs['Fac'],q.inputs[0]);nt.links.new(q.outputs[0],p.inputs['Subsurface Weight']);print('LIDTINT',w,m.name)
def assemble():
    bpy.ops.wm.open_mainfile(filepath='/root/bl/set.blend');sc=bpy.context.scene;ob=bpy.data.objects;dresser()
    for w in('w2','i3'):
        have=set(ob)
        with bpy.data.libraries.load(f'/root/d7/{dict(w2="w2h",i3="i3f").get(w,w)}_actor.blend') as (a,b):b.objects=[x for x in a.objects if x not in('petticoat','collider','shawl') and not x.startswith('fringe') and not x.startswith(('cam','key','fill','rim','catch','Light','light'))]
        new=[o for o in ob if o not in have]
        for o in new:sc.collection.objects.link(o)
        A=[o for o in new if o.type=='ARMATURE'][0];R,D,P,dn,T=apply(A,w);A.hide_render=True;k=R.k
        for o in new:
            if o is A:continue
            if o.name.split('.')[0]!='skirt' and o.type=='MESH':o.scale=(k,)*3
            if o.type=='MESH' and not o.name.startswith(w):o.name=w+'_'+o.name
            elif o.type=='CURVES':o.name=w+'_'+o.name
            o['who']=w
        import hands2;hands2.apply(ob[w+'_body'],f'/root/d7/{dict(w2="w2h",i3="i3f")[w]}_rig.npz',w)
        for nm_ in('will_hair',):   # same strands with a third of the points: the renderer rounds them, so the waves stay and every frame loads faster
            o=ob.get(w+'_'+nm_)
            if o:
                m_=len(o.data.curves);q=np.zeros(len(o.data.points)*3,np.float32);o.data.position_data.foreach_get('vector',q);q=q.reshape(m_,-1,3);r_=np.zeros(q.shape[0]*q.shape[1],np.float32);o.data.attributes['radius'].data.foreach_get('value',r_);ix=np.round(np.linspace(0,q.shape[1]-1,17)).astype(int);q=q[:,ix];r_=r_.reshape(m_,-1)[:,ix]
                c_=bpy.data.hair_curves.new('will_hair_film');c_.add_curves([17]*m_);c_.position_data.foreach_set('vector',q.ravel());a_=c_.attributes.get('radius') or c_.attributes.new('radius','FLOAT','POINT');a_.data.foreach_set('value',r_.ravel());c_.materials.append(o.data.materials[0]);o.data=c_
        if w+'_shawl' in ob and w+'_collar' in ob:   # the lace collar always lies on top of the shawl, however she turns
            from mathutils.bvhtree import BVHTree
            sh=ob[w+'_shawl'];co=ob[w+'_collar'];t_=BVHTree.FromPolygons([v.co[:] for v in sh.data.vertices],[p.vertices[:] for p in sh.data.polygons]);g_=co.vertex_groups.new(name='on_shawl');n_=0;pos=0
            hit=[(v,t_.find_nearest(v.co,.08)) for v in co.data.vertices];hit=[(v,h) for v,h in hit if h[0]]
            dts=[(v.co-h[0]).dot(h[1]) for v,h in hit];up_=sum(h[1].z for _,h in hit)
            sg=1 if up_>0 else -1
            for (v,h),d_ in zip(hit,dts):
                q_=v.co-h[0]
                if q_.length<.07 and d_*sg>-.010 and (abs(d_)>.5*q_.length or q_.length<.012):g_.add([v.index],min(1,(.07-q_.length)/.03),'REPLACE');n_+=1
            print('COLLAR on shawl',n_,len(co.data.vertices),'normals',sg)
            m_=co.modifiers.new('on_shawl','SHRINKWRAP');m_.target=sh;m_.wrap_method='NEAREST_SURFACEPOINT';m_.wrap_mode='OUTSIDE' if sg>0 else 'INSIDE';m_.offset=.008*k;m_.vertex_group='on_shawl';co.modifiers.move(len(co.modifiers)-1,1);m_=co.modifiers.new('on_shawl_smooth','SMOOTH');m_.factor=.5;m_.iterations=5;m_.vertex_group='on_shawl';co.modifiers.move(len(co.modifiers)-1,2)
            # the part of the shawl that the collar covers is not drawn at all
            ct=BVHTree.FromPolygons([v.co[:] for v in co.data.vertices],[p.vertices[:] for p in co.data.polygons]);from collections import Counter
            ec=Counter(tuple(sorted(e)) for p in co.data.polygons for e in p.edge_keys);rim=np.array([co.data.vertices[i].co[:] for e,n in ec.items() if n==1 for i in e]);kd=__import__('scipy.spatial',fromlist=['cKDTree']).cKDTree(rim)
            g2=sh.vertex_groups.new(name='under_collar');nn=0
            for v in sh.data.vertices:
                h=ct.find_nearest(v.co,.03)
                if h[0] and kd.query(h[0][:])[0]>.027:g2.add([v.index],1,'REPLACE');nn+=1
            print('shawl hidden under collar',nn);m_=sh.modifiers.new('under_collar','MASK');m_.vertex_group='under_collar';m_.invert_vertex_group=True;i_=[q.type for q in sh.modifiers].index('SOLIDIFY');sh.modifiers.move(len(sh.modifiers)-1,i_)
        body=ob[w+'_body'];hd=ob[w+'_orig_head'];C,yw,pt,br=faces.curves(w)
        for sk in(hd.data.shape_keys,body.data.shape_keys):
            for n,c in C.items():
                if n in sk.key_blocks:sk.key_blocks[n].slider_max=2;fcu(sk,f'key_blocks["{n}"].value',0,c)
                elif sk is hd.data.shape_keys:print('no shape',n)
        for q_ in'LR':   # the painted iris slides under the lids: about 12 mm of eyeball radius
            fcu(hd,f'["gaze{q_}"]',0,np.clip(.0122*np.sin(yw),-.0042,.0042));fcu(hd,f'["gaze{q_}"]',2,np.clip(.0122*np.sin(pt),-.0030,.0022))
        np.savez(f'/root/d7/{w}_face.npz',names=np.array(list(C)),vals=np.array([C[n] for n in C]),**br)
    # the cup
    ob['loaf'].location.x+=.075;ob['loaf'].location.y-=.050     # clear of Ina's sleeve when she sets the cup down
    pr=np.load('/root/d7/props.npz');e=bpy.data.objects.new('cup',None);sc.collection.objects.link(e);bpy.context.view_layer.update();b0=Matrix.Translation((-.24,-.42,.7405));ph=math.atan2(.0365,-.0326)
    for n in('mug_b','handle.001'):o=ob[n];mw=o.matrix_world.copy();o.parent=e;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Rotation(-ph,4,'Z')@b0.inverted()@mw
    bpy.ops.mesh.primitive_cylinder_add(radius=.0345,depth=.002,location=(0,0,.066),vertices=48);t=bpy.context.object;t.name='tea';t.parent=e;tm=bpy.data.materials.new('tea');tm.use_nodes=True;q=tm.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.10,.032,.008,1);q.inputs['Roughness'].default_value=.06;t.data.materials.append(tm)
    e.rotation_mode='QUATERNION';qs=Ro.from_matrix(pr['MM']).as_quat()[:,[3,0,1,2]];s=np.sign((qs[1:]*qs[:-1]).sum(1));qs[1:]*=np.cumprod(s)[:,None]
    for i in range(3):fcu(e,'location',i,pr['mug'][:,i])
    # soft flesh: whatever of a hand would still sink into the cup's handle is pressed flat against it (reusable for any prop)
    for who_,sd_ in(('i3','R'),):
        B_=ob[who_+'_body'];gi={g.index for g in B_.vertex_groups if g.name.endswith('.'+sd_) and('f_' in g.name or 'thumb' in g.name or 'palm' in g.name)}
        v_=B_.vertex_groups.new(name='soft_'+sd_);v_.add([v.index for v in B_.data.vertices if any(g.group in gi and g.weight>.3 for g in v.groups)],1.,'REPLACE')
        m_=B_.modifiers.new('soft','SHRINKWRAP');m_.target=ob['handle.001'];m_.wrap_method='NEAREST_SURFACEPOINT';m_.wrap_mode='OUTSIDE';m_.offset=.0002;m_.vertex_group=v_.name
        k_=next(i for i,m in enumerate(B_.modifiers) if m.type=='ARMATURE');B_.modifiers.move(len(B_.modifiers)-1,k_+1)
    for i in range(4):fcu(e,'rotation_quaternion',i,qs[:,i])
    ob['chair_will'].location.x+=float(pr['chair']);ob['hinge'].rotation_euler.z=0
    p=ob['pen'];p.rotation_mode='QUATERNION';z=Vector((-.45,-.89,.028)).normalized();x=Vector((.35,.94,0));x=(x-z*x.dot(z)).normalized();y=z.cross(x);p.rotation_quaternion=Matrix((x,y,z)).transposed().to_quaternion();p.location=(-.215,-.03,.7945)
    # light
    def area(n,p,t,e,sx,sy,c):
        d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.size,d.size_y=sx,sy;d.energy=e;d.color=c;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
    def point(n,p,e,r,c):d=bpy.data.lights.new(n,'POINT');d.energy=e;d.shadow_soft_size=r;d.color=c;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=p;return o
    F=area('L_fire',(-1.86,0,.42),(0,-.1,.95),46,.8,.55,(1,.58,.30));Cn=point('L_candle',(.02,.15,.935),8.5,.02,(1,.62,.31))
    area('L_window',(-1.25,2.9,1.75),(-.9,0,.6),32,1.,1.,(.30,.50,1.));area('L_bounce',(.5,-1.9,2.3),(-.3,-.2,.8),14,2.4,1.6,(1,.76,.55))
    area('L_dresser',(-.6,-1.7,2.35),(-.7,-3.1,1.3),9,1.6,.5,(1,.68,.42))
    KW=area('L_kwill',(.05,-.95,1.75),(-.9,-.08,1.2),0,.55,.55,(1,.90,.78));RW=area('L_rwill',(-1.65,.95,1.75),(-.95,-.05,1.25),7,.5,.8,(.50,.68,1.));KI=area('L_kina',(.18,.02,1.95),(-.7,-1.,1.45),0,.6,.6,(1,.90,.78));RI=area('L_rina',(-1.6,-1.9,2.05),(-.7,-1.,1.4),12,.5,.8,(.52,.70,1.))
    on=lambda S:np.array([S.get(SHOTS[shot_at(f)][0],0) for f in range(NF)],float)
    fcu(KW.data,'energy',0,on(dict(wide=10,arrive=4,cup=3,will_sees=5.5,will_nothing=5.5,two=5,drink=5.5,will_just=5.5,salt=4)),interp='CONSTANT');fcu(KI.data,'energy',0,on(dict(wide=6.5,arrive=4.5,cup=5,ina_what=5.5,two=4,ina_good=5.5,ina_smile=5.5)),interp='CONSTANT')
    fl=lambda f,a,s:1+a*(np.sin(f*.61*s+1)*.55+.35*np.sin(f*1.37*s)+.25*np.sin(f*2.31*s+2));f=np.arange(NF);fcu(F.data,'energy',0,46*fl(f,.09,1));fcu(Cn.data,'energy',0,8.5*fl(f,.035,.7))
    for o in ob:
        if o.name.startswith('fire') and 'h' in o:
            h,q=o['h'],o['p']
            for i,v in enumerate((h*.30*fl(f+q*9,.15,.8),h*.30*fl(f+q*5,.15,.9),h*fl(f+q*7,.28,1.))):fcu(o,'scale',i,v)
            for i,v in enumerate((.10*np.sin(f*.5+q),.10*np.sin(f*.37+q*2),q+f*.05)):fcu(o,'rotation_euler',i,v)
    fcu(ob['firewind'],'location',2,f*.034);fcu(ob['cflame'],'scale',2,fl(f,.07,.7));fcu(ob['rain'],'location',2,-(f*.31%3.),interp='CONSTANT')
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.05,.06,.09,1);b.inputs[1].default_value=.30
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.03;sc.frame_start,sc.frame_end=0,NF-1;sc.render.fps=24
def settings(sc,w,h,spp,blur=True):
    r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=w,h;r.resolution_percentage=100;c=sc.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=3;c.diffuse_bounces=2;c.glossy_bounces=2;c.transparent_max_bounces=6;c.transmission_bounces=2;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False;c.use_light_tree=True
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.72;r.use_persistent_data=True;r.use_motion_blur=blur;r.motion_blur_shutter=.42;r.image_settings.file_format='PNG'
class Live:
    """hair, brows, lashes and the simulated skirt follow the actor on every frame"""
    def __init__(s,sc,brows=True):
        track()
        s.sc=sc;ob=bpy.data.objects;s.A={}
        for w in('w2','i3'):
            R,D,P,dn,T=bones(w);k=R.k;z=np.load(f'/root/d7/{dict(w2="w2h",i3="i3f").get(w,w)}_rig.npz');I0=np.linalg.inv(z['dp']);fz=np.load(f'/root/d7/{w}_face.npz');B=DK=None;ih=dn.index('DEF-spine.006');ic=dn.index('DEF-spine.003')
            H=dict(k=k,T=T,I0=I0,dn=dn,ih=ih,ic=ic,B=B,DK=DK,fz={x:fz[x] for x in fz.files},obs=[],who=w)
            K=__import__('scipy.spatial',fromlist=['cKDTree']).cKDTree
            for o in ob:
                if o.type!='CURVES' or not o.name.startswith(w+'_'):continue
                q=np.zeros(len(o.data.points)*3,np.float32);o.data.position_data.foreach_get('vector',q);q=q.reshape(-1,3);nm=o.name[3:].split('.')[0];m=len(o.data.curves);S=q.reshape(m,-1,3);e=dict(o=o,S=S,nm=nm)
                if nm in('brows','lash','stubble','fuzz','beard'):
                    d,j=tr.query(S[:,0],4);
                    if nm=='lash':   # lashes ride on the edge of the lid that closes
                        ns=[str(x) for x in fz['names']];bd=np.linalg.norm(DK[ns.index('eyeBlinkLeft')]+DK[ns.index('eyeBlinkRight')],axis=1);li=np.nonzero(bd>.55*bd.max())[0];up=K(B[li]).query(S[:,0],3);e['up']=S[:,-1,2]>S[:,0,2]-.0005;d=np.pad(up[0],((0,0),(0,1)),constant_values=9.);j=np.pad(np.searchsorted(fi,li[up[1]]),((0,0),(0,1)));e['bl']=[ns.index('eyeBlinkLeft'),ns.index('eyeBlinkRight')]
                    h=1/(d+1e-4)**2;e['j']=fi[j];e['w']=(h/h.sum(1)[:,None]).astype(np.float32)
                    if nm=='brows':e['jj']=fi[tr.query(S[:,0],40)[1]];ax=np.abs(S[:,0,0]);e['t']=(ax-ax.min())/(ax.max()-ax.min());e['sx']=np.sign(S[:,0,0])
                elif nm in('hair1','hair2','hair3','hair4'):e['hw']=ss((q[:,2]-1.42)/.17).astype(np.float32)
                elif nm=='fringe':
                    sh=ob[w+'_shawl'];V=np.array([v.co for v in sh.data.vertices]);d,j=K(V).query(S[:,0],3);gn=[g.name for g in sh.vertex_groups];Wt=np.zeros((len(V),len(dn)),np.float32)
                    for v in sh.data.vertices:
                        for g in v.groups:
                            if gn[g.group] in dn:Wt[v.index,dn.index(gn[g.group])]=g.weight
                    e['fw']=Wt[j].mean(1);e['fw']/=e['fw'].sum(1)[:,None]
                else:
                    t=np.linspace(0,1,S.shape[1],dtype=np.float32);e['t2']=(t**2)[None,:,None]*(.55 if 'hair' in nm and 'under' not in nm else 0)
                H['obs'].append(e)
            vh=np.gradient(gf(P[:,R.i['Head']]+np.einsum('fij,j->fi',D[:,R.i['Head']],np.array([0,.03,.17])),1.5,axis=0),axis=0)*24;H['lag']=np.stack([np.interp(np.arange(len(vh))-2,np.arange(len(vh)),vh[:,j]) for j in range(3)],1)*-.012;s.A[w]=H
        s.sk=ob.get('i3_skirt') or ob.get('skirt');s.cl=np.load(os.environ.get('SKIRT','/root/d7/skirt.npy'),mmap_mode='r') if os.path.exists('/root/d7/skirt.npy') else None
        for m_ in[m for m in s.sk.modifiers if m.type=='ARMATURE']:
            if s.cl is not None:s.sk.modifiers.remove(m_)   # the simulated cloth is already in the room
        s.sk.modifiers['thick'].thickness=.0025 if 'thick' in s.sk.modifiers else 0
    def __call__(s,sc=None,dg=None):
        sc=sc or s.sc;f=min(max(sc.frame_current_final,0),NF-1);i=int(f);j=min(i+1,NF-1);u=f-i;L=lambda a:a[i]*(1-u)+a[j]*u
        from mathutils.bvhtree import BVHTree
        for w,H in s.A.items():
            M=L(H['T'])@H['I0'];k=H['k'];Mh=M[H['ih']];Mc=M[H['ic']];v=np.array([L(x) for x in H['fz']['vals']]);hr=Mh[:3,:3].astype(np.float32);ht=Mh[:3,3].astype(np.float32);lag=(np.linalg.inv(Mh[:3,:3])@L(H['lag'])).astype(np.float32)
            for e in H['obs']:
                S=e['S'];nm=e['nm']
                if 'j' in e:
                    Q=S+(X_[e['j']]*e['w'][...,None]).sum(1)[:,None]
                    if nm=='lash':
                        a=np.where(S[:,0,0]>0,v[e['bl'][0]],v[e['bl'][1]])*.95;D_=S-S[:,:1];ca,sa=np.cos(a)[:,None],np.sin(a)[:,None];Q=Q[:,:1]+np.stack([D_[...,0],D_[...,1]*ca-D_[...,2]*0*sa,D_[...,2]*ca-np.linalg.norm(D_[...,1:],axis=2)*sa],2)
                    if nm=='brows':
                        a_,b_,dx=(L(H['fz'][q]) for q in('inn','out','dx'));t=e['t'];sh=np.stack([e['sx']*dx*(1-t),0*t,a_*(1-t)**1.2+b_*t**1.3],1);Q=S+(X_[e['jj']].mean(1)*[1,1,.35]+sh)[:,None];tr=BVHTree.FromPolygons([tuple(x) for x in H['B']+X_],H['FS'])
                        for n in range(len(Q)):
                            p=Q[n,0];h=tr.ray_cast(Vector((p[0],p[1]-.05,p[2])),Vector((0,1,0)))
                            if h[0]:Q[n,:,1]+=h[0].y-p[1]
                    Y=Q.reshape(-1,3)@hr.T+ht
                elif 'hw' in e:q=S.reshape(-1,3);h=e['hw'][:,None];Y=(q@hr.T+ht)*h+(q@Mc[:3,:3].T.astype(np.float32)+Mc[:3,3].astype(np.float32))*(1-h)
                elif 'fw' in e:MM=np.tensordot(e['fw'],M,1);Y=np.einsum('cij,ckj->cki',MM[:,:3,:3],S)+MM[:,None,:3,3]
                else:Y=(S+e['t2']*lag).reshape(-1,3)@hr.T+ht
                c=e['o'].data;c.position_data.foreach_set('vector',(np.asarray(Y)*k).astype(np.float32).ravel());c.update_tag()
        if s.cl is not None:
            import clothes as C
            K=s.A['i3']['k'];q=lambda x:C.hemfix(np.asarray(s.cl[x],float)/K,400,67)*K;s.sk.data.vertices.foreach_set('co',(q(i)*(1-u)+(q(j)*u if u else 0)).ravel());s.sk.data.update()
        setcam(sc.camera,f)
def softfire(k=.22):
    # hair right beside the hearth burns out to blond: it gets its own, gentler copy of the firelight
    ob=bpy.data.objects
    if 'L_firehair' in ob:return
    f=ob['L_fire'];h=[o for o in ob if o.name in('w2_will_hair','w2_will_undercoat','w2_will_hairline')]
    a=bpy.data.collections.new('fire_not_hair');b=bpy.data.collections.new('fire_hair')
    for o in h:a.objects.link(o);b.objects.link(o)
    for c in a.collection_objects:c.light_linking.link_state='EXCLUDE'
    g=f.copy();g.data=f.data.copy();g.name='L_firehair';bpy.context.scene.collection.objects.link(g)
    f.light_linking.receiver_collection=a;g.light_linking.receiver_collection=b
    ad=g.data.animation_data
    if ad and ad.action:
        ad.action=ad.action.copy()
        for l in ad.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path=='energy':
                            for kp in fc.keyframe_points:kp.co.y*=k;kp.handle_left.y*=k;kp.handle_right.y*=k
    else:g.data.energy*=k
def live(sc):
    softfire()
    for o in bpy.data.objects:
        if o.name.endswith('_fuzz'):o.hide_render=True   # pale fuzz showed as white specks on the brows
    sys.path.insert(0,'/root/v7')
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='CORRECTIVE_SMOOTH':m.show_render=m.show_viewport=True
    h=Live(sc);bpy.app.handlers.frame_change_pre.clear();bpy.app.handlers.frame_change_pre.append(h);return h
if __name__=='__main__':assemble();bpy.ops.wm.save_as_mainfile(filepath=__import__('os').environ.get('FILM','/root/d7/film.blend'));print('FILM')
