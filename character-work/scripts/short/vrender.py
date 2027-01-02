"""upright pictures: vrender.py film(s1|d7) outdir W H spp threads part parts ["cut:k cut:k"]; resumable"""
import sys,os,time,math,numpy as np;fl,out,w,h,spp,th,pi,pn=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:9]);sys.path[:0]=['/root/short','/root/'+fl]
from cuts import CUTS
import film as fm;from film import *
bpy.ops.wm.open_mainfile(filepath=os.environ['FILM']);sc=bpy.context.scene;settings(sc,w,h,spp,not os.environ.get('NOBLUR'));sc.render.threads_mode='FIXED';sc.render.threads=th;os.makedirs(out,exist_ok=True);sc.frame_set(dict(d7=190,s1=740,s3=90,r=5).get(fl,0));import extras;fl in('s2','r') or extras.wedding_ring()
if fl in('d7','s2'):extras.salt_label()

def calm():     # the wet dress shines on the skirt, not on the chest (small pointed highlights there read as bumps)
    o=bpy.data.objects.get('i3_bodice')
    if not o:return
    for i,m in enumerate(o.data.materials):
        if m and m.use_nodes:
            c=m.copy();o.data.materials[i]=c
            for p in [x for x in c.node_tree.nodes if x.type=='BSDF_PRINCIPLED']:p.inputs['Coat Weight'].default_value=.03;p.inputs['Coat Roughness'].default_value=.6
if fl in('s1','s3'):calm()
def lips_tone(v=1.5):     # the browner skin had left Will's lips unpainted, so they looked white
    o=bpy.data.objects.get('w2_orig_head')
    if not o:return
    a=o.data.attributes['M_tone'];n=len(a.data);x=np.zeros(n);a.data.foreach_get('value',x);r=np.zeros(3*n);o.data.attributes['raw'].data.foreach_get('vector',r);r=r.reshape(-1,3)
    m=(r[:,2]>1.573)&(r[:,2]<1.606)&(abs(r[:,0])<.04)&(r[:,1]<-.05)&(x>.3);x[m]=1+(1-x[m])/.45*(v-1);a.data.foreach_set('value',x);print('LIPS',m.sum())
lips_tone()
def mouth_lining():     # the base body's own mouth lining poked out between the lips as torn pink flaps; the head has its own inside
    for w in('w2','i3','p4'):
        o=bpy.data.objects.get(w+'_body')
        if not o:continue
        for i,m in enumerate(o.data.materials):
            if m and m.name.split('.')[0].endswith('_Mouth'):
                t=bpy.data.materials.new('no_lining');t.use_nodes=True;n=t.node_tree;n.nodes.clear();a=n.nodes.new('ShaderNodeBsdfTransparent');b=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(a.outputs[0],b.inputs[0]);o.data.materials[i]=t;print('LINING',w,m.name)
mouth_lining()
def mouth_dark():     # inside of the mouth in shadow; single lower teeth that stood up through the pocket are hidden
    for m in bpy.data.materials:
        if 'mouth_inside' in m.name:
            b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(.075,.016,.014,1);b.inputs['Emission Strength'].default_value=.10
    for w in('w2','p4','i3'):
        o=bpy.data.objects.get(w+'_body')
        if not o or not o.data.shape_keys or 'jawOpen' not in o.data.shape_keys.key_blocks:print('NOJAW',w);continue
        me=o.data;K=me.shape_keys.key_blocks;n=len(me.vertices);a=np.zeros(3*n);b=np.zeros(3*n);K[0].data.foreach_get('co',a);K['jawOpen'].data.foreach_get('co',b);d=np.linalg.norm((b-a).reshape(-1,3),axis=1)
        ti=next(i for i,m in enumerate(me.materials) if m and m.name.split('.')[0].endswith('_Teeth'));li=next(i for i,m in enumerate(me.materials) if m and m.name.startswith('no_lining'));c=0
        for p in me.polygons:
            if p.material_index==ti and d[list(p.vertices)].mean()>.3*d.max():p.material_index=li;c+=1
        if w=='i3':     # Ina's lower teeth caught only the cold window light and turned dark blue: hidden too, and the inside of her mouth glows a little warmer, so a half-open mouth is no black line
            for m in {m for o_ in bpy.data.objects if o_.name.startswith('i3') and o_.type=='MESH' for m in o_.data.materials if m and ('mouth_inside' in m.name or m.name.startswith('i3_Tongue'))}:
                b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Emission Color'].default_value=(.34,.095,.07,1);b.inputs['Emission Strength'].default_value=float(os.environ.get('LT','.35'));print('POCKET',m.name,m.users)
        print('LOWER TEETH',w,c)
mouth_dark()
if fl=='s3' and 'L_rwill' in bpy.data.objects:
    l=bpy.data.objects['L_rwill'];l.data.animation_data_clear();l.data.energy=float(os.environ.get('RW','26'))
HL=None
def hair_light(en):     # a soft warm light that touches only his hair, so strands and brown colour show in dark rooms
    global HL
    H=[o for o in bpy.data.objects if o.type=='CURVES' and o.data.name.startswith('will_')]
    if not H:return
    c=bpy.data.collections.new('hair_only');[c.objects.link(o) for o in H];d=bpy.data.lights.new('L_hair','AREA');d.energy=en;d.size=.5;d.color=(1,.70,.46);HL=bpy.data.objects.new('L_hair',d);sc.collection.objects.link(HL);HL.light_linking.receiver_collection=c;print('HAIR',[o.name for o in H])
hair_light(float(os.environ.get('HL') or dict(r=3.,s3=8.).get(fl,5.)))
PL=None
if fl=='s2':     # Pryce's grey hair was unlit from behind and looked black
    c_=bpy.data.collections.new('p4_hair_only');[c_.objects.link(bpy.data.objects[n]) for n in('p4_phair','p4_pbeard')];d_=bpy.data.lights.new('P_hair','AREA');d_.size=.6;d_.color=(1,.86,.72);d_.energy=0;PL=bpy.data.objects.new('P_hair',d_);sc.collection.objects.link(PL);PL.light_linking.receiver_collection=c_
live(sc);cam=sc.camera;_S=fm.SHOTS;fm.SHOTS=_S if fl=='r' else [('all',0,fm.NF)];fm.track();fm.SHOTS=_S      # one smooth camera path, not restarted at the wide film's cuts
pick=[p.split(':') for p in sys.argv[9].split()] if len(sys.argv)>9 else None;todo=[(c,k) for c in CUTS if c[1]==fl for k in range(c[3])]
if pick:todo=[(next(c for c in CUTS if c[0]==n),int(k)) for n,k in pick if next(c for c in CUTS if c[0]==n)[1]==fl]
def cam_at(c,k):
    n,_,a,N,who,e0,e1,o,fov,fs,lr=c;u=S2(k/max(1,N-1));e=np.array(e0)*(1-u)+np.array(e1)*u;f=a+k
    if who:tr=fm.TRK[who];g=max(0,int(k*.0));t=(tr[max(a-1,0):a+N].mean(0)*.35+tr[f]*.65)+np.array(o);foc=fm.TRK[who+'eye'][f]
    else:t=np.array(o[0])*(1-u)+np.array(o[1])*u;foc=t
    e=e+[.002*math.sin(f*.043),.002*math.sin(f*.031+1),.0015*math.sin(f*.037+2)]
    cam.location=e;cam.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.angle_y=math.radians(fov);d=cam.data.dof;d.use_dof=fs>0;d.aperture_fstop=fs or 8;ax=Vector(t)-Vector(e);d.focus_distance=(Vector(foc)-Vector(e)).dot(ax.normalized())
cur=[None,0]
def after(sc_,dg=None):
    if PL and cur[0]:
        on=cur[0][0]=='s_open';PL.data.energy=float(os.environ.get('PHL',6)) if on else 0
        if on:h=Vector(fm.TRK['p4'][min(len(fm.TRK['p4'])-1,max(0,sc_.frame_current))]);PL.location=Vector(cur[0][5])+Vector((0,-.35,.55));PL.rotation_euler=(h-PL.location).to_track_quat('-Z','Y').to_euler()
    if HL and cur[0]:
        h=Vector(fm.TRK['w2'][min(len(fm.TRK['w2'])-1,sc_.frame_current)]);v=Vector(cur[0][5])-h;v.z=0;v.normalize();HL.location=h+v*.45+Vector((v.y,-v.x,0))*.55+Vector((0,0,.75));HL.rotation_euler=(h+Vector((0,0,.06))-HL.location).to_track_quat('-Z','Y').to_euler()
    if cur[0]:
        c=cur[0];cam_at(c,min(c[3]-1,max(0,sc_.frame_current-c[2])))
        if c[10] is not None:      # lights of one shot only: a number holds a frame, a pair keeps the flicker inside (first,last)
            g=c[10] if not isinstance(c[10],tuple) else min(c[10][1],max(c[10][0],sc_.frame_current))
            for o,L in LF.values():
                for h,q in L:
                    if q.data_path=='energy' or isinstance(c[10],tuple):
                        x=getattr(h,q.data_path)
                        if hasattr(x,'__len__'):x[q.array_index]=q.evaluate(g)
                        else:setattr(h,q.data_path,q.evaluate(g))
LF={}
if fl=='s1':     # a marker pole stood across the lit window in the last picture
    c_=next(c for c in CUTS if c[0]=='cottage');e_=np.array(c_[5]);t_=np.array((.6,2.6,1.4))
    for o in bpy.data.objects:
        if o.name.startswith('ext_pole'):
            q=np.array(o.matrix_world.translation);d_=np.linalg.norm((q-e_)[:2]);print('POLE',o.name,q.round(2),round(d_,1));o.hide_render=bool(q[1]>3.2)
def curves(h):
    if not(h.animation_data and h.animation_data.action):return []
    A=h.animation_data.action;q=getattr(A,'fcurves',None)
    return [(h,f) for f in (q if q is not None else [f for l in A.layers for s in l.strips for b in s.channelbags for f in b.fcurves])]
for o in bpy.data.objects:
    if o.type=='LIGHT':LF[o.name]=(o,curves(o.data)+curves(o))
if cam.animation_data:cam.animation_data_clear()
if cam.data.animation_data:cam.data.animation_data_clear()
bpy.app.handlers.frame_change_post.append(after)
if fl=='r':import world;world.fog(sc)
todo=[x for x in todo if x[1]%2==0]+[x for x in todo if x[1]%2]      # every second picture first, so there is something to watch early
if os.environ.get("REV"):todo=todo[::-1]
for c,k in todo[pi::pn]:
    p=f'{out}/{c[0]}_{k:03d}.png'
    if os.path.exists(p):continue
    t=time.time();cur[0]=c;sc.render.motion_blur_position='START' if k==0 else 'CENTER';sc.frame_set(c[2]+k);after(sc);sc.render.filepath=p+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(sc.render.filepath,p);open(out+'/times.txt','a').write(f'{c[0]} {k} {time.time()-t:.2f}\n')
