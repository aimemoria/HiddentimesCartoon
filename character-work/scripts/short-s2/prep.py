"""Turns a dressed Rigify character into a film actor: one flat skeleton that takes recorded motion, every garment and hair bound to it.
python3 prep.py w2|i3  ->  <who>_actor.blend, <who>_rig.npz (joints for the motion toolkit)"""
import sys,os;sys.path[:0]=['/root/s2','/root/of','/root/v7','/root/v6'];import bpy,numpy as np
from mathutils import Matrix,Vector
from scipy.spatial import cKDTree
who=sys.argv[1];SRC={'w2':'w5','i3':'i5'}[who]   # role name in the film -> character in the wardrobe
bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{SRC}_dressed.blend')
import ohead,tall;HD=ohead.attach(SRC,grow=False);HD.name='orig_head';MF=tall.full(SRC)
for G in(bpy.data.objects,bpy.data.materials,bpy.data.meshes):
    for x in list(G):
        if x.name.startswith(SRC+'_'):x.name=who+x.name[2:]
sc=bpy.context.scene;ob=bpy.data.objects;r=ob[who+'_rig'];body=ob[who+'_body']
S2=lambda s:{'L':'Left','R':'Right'}[s]
MAP={'DEF-spine':'Hips','DEF-spine.001':'Spine','DEF-spine.002':'Spine1','DEF-spine.003':'Spine2','DEF-spine.004':'Neck','DEF-spine.005':'Neck','DEF-spine.006':'Head'}
for s in'LR':
    q=S2(s);MAP.update({f'DEF-pelvis.{s}':'Hips',f'DEF-breast.{s}':'Spine2',f'DEF-shoulder.{s}':q+'Shoulder',f'eye.{s}':'Head',f'DEF-foot.{s}':q+'Foot',f'DEF-toe.{s}':q+'ToeBase',f'DEF-hand.{s}':q+'Hand'})
    for a,b in(('upper_arm','Arm'),('forearm','ForeArm'),('thigh','UpLeg'),('shin','Leg')):MAP[f'DEF-{a}.{s}']=MAP[f'DEF-{a}.{s}.001']=q+b
    for i in range(1,5):MAP[f'DEF-palm.0{i}.{s}']=q+'Hand'
    for a,b in(('f_index','Index'),('f_middle','Middle'),('f_ring','Ring'),('f_pinky','Pinky'),('thumb','Thumb')):
        for i in(1,2,3):MAP[f'DEF-{a}.0{i}.{s}']=f'{q}Hand{b}{i}'
PAR={'Hips':None,'Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck'}
for q in('Left','Right'):
    PAR.update({q+'Shoulder':'Spine2',q+'Arm':q+'Shoulder',q+'ForeArm':q+'Arm',q+'Hand':q+'ForeArm',q+'UpLeg':'Hips',q+'Leg':q+'UpLeg',q+'Foot':q+'Leg',q+'ToeBase':q+'Foot'})
    for f in('Index','Middle','Ring','Pinky','Thumb'):
        for i in(1,2,3):PAR[f'{q}Hand{f}{i}']=f'{q}Hand{f}{i-1}' if i>1 else q+'Hand'
def order(k):return 0 if PAR[k] is None else 1+order(PAR[k])
names=sorted(PAR,key=order);first={};
for d,m in MAP.items():first.setdefault(m,d)
rest={b.name:np.array(b.matrix_local) for b in r.data.bones if b.name in MAP};tail={b.name:np.array(b.tail_local) for b in r.data.bones if b.name in MAP}
hd={m:rest[first[m]][:3,3] for m in names};hd['Hips']=np.array([0,hd['LeftUpLeg'][1]*.5+rest['DEF-spine'][1,3]*.5,(hd['LeftUpLeg'][2]+rest['DEF-spine'][2,3])/2+.02])
M=np.tile(np.eye(4),(len(names),1,1))
for j,m in enumerate(names):M[j,:3,3]=hd[m]
W0=np.zeros(len(ob['collider'].data.vertices)*3);ob['collider'].data.vertices.foreach_get('co',W0);W0=W0.reshape(-1,3)
sc.frame_set(38);dg=bpy.context.evaluated_depsgraph_get();pose={b:np.array(r.matrix_world@r.pose.bones[b].matrix) for b in rest}
# the character as she stands dressed is the shape everything is bound to
col=ob['collider'];q=col.evaluated_get(dg).to_mesh();CP=np.zeros(len(q.vertices)*3);q.vertices.foreach_get('co',CP);CP=CP.reshape(-1,3);gn=[g.name for g in col.vertex_groups];CW=np.zeros((len(CP),len(gn)))
for v in col.data.vertices:
    for g in v.groups:CW[v.index,g.group]=g.weight
CW/=np.maximum(CW.sum(1),1e-6)[:,None];keep=[i for i,g in enumerate(gn) if g in MAP];gn=[gn[i] for i in keep];CW=CW[:,keep]
used=np.zeros(len(CP),bool);used[np.unique([i for p in col.data.polygons for i in p.vertices])]=True;ui=np.nonzero(used)[0];TR=cKDTree(CP[ui])
for m in body.modifiers:
    if m.type=='SUBSURF':m.show_viewport=False;m.show_render=False
kb=body.data.shape_keys.key_blocks
for k in kb:k.value=0
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();q=body.evaluated_get(dg).to_mesh();BP=np.zeros(len(q.vertices)*3);q.vertices.foreach_get('co',BP);n=len(kb[0].data);BP=BP.reshape(-1,3)[:n];B0=np.zeros(n*3);kb[0].data.foreach_get('co',B0);B0=B0.reshape(-1,3);d=BP-B0
hz=B0[:,2]>hd['Head'][2]+.02;print('head moved by dressing pose',np.abs(d[hz]).max().round(5))
for k in kb:a=np.zeros(n*3);k.data.foreach_get('co',a);k.data.foreach_set('co',(a.reshape(-1,3)+d).ravel())
body.data.vertices.foreach_set('co',BP.ravel());
# flat skeleton
ad=bpy.data.armatures.new(who+'_actor');A=bpy.data.objects.new(who+'_actor',ad);sc.collection.objects.link(A);bpy.context.view_layer.objects.active=A;bpy.ops.object.mode_set(mode='EDIT')
for b in rest:
    e=ad.edit_bones.new(b);e.head=(0,0,0);e.tail=(0,.05,0);e.matrix=Matrix(pose[b])
bpy.ops.object.mode_set(mode='OBJECT');REST={b.name:np.array(b.matrix_local) for b in ad.bones}
def groups(o,Wt):
    o.vertex_groups.clear()
    for j,g in enumerate(gn):
        w=Wt[:,j];i=np.nonzero(w>.004)[0]
        if len(i):
            v=o.vertex_groups.new(name=g)
            for a in i:v.add([int(a)],float(w[a]),'REPLACE')
def arm(o,first=True,smooth=0):
    m=o.modifiers.new('actor','ARMATURE');m.object=A;m.use_deform_preserve_volume=True;o.modifiers.move(len(o.modifiers)-1,0)
    if smooth:
        c=o.modifiers.new('soft','CORRECTIVE_SMOOTH');c.iterations=smooth;c.factor=.5;c.use_only_smooth=False;c.rest_source='ORCO';o.modifiers.move(len(o.modifiers)-1,1)
    o.parent=None
def near(P,k=8,s=.006):
    d,i=TR.query(P,k);h=1/(d+s)**2;h/=h.sum(1)[:,None];return (CW[ui[i]]*h[...,None]).sum(1)
def diffuse(o,Wt,it):   # weights flow along the cloth, so folds bend softly
    E=np.zeros(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',E);E=E.reshape(-1,2);c=np.maximum(np.bincount(E.ravel(),minlength=len(Wt)),1)[:,None]
    for _ in range(it):
        S=np.zeros_like(Wt);np.add.at(S,E[:,0],Wt[E[:,1]]);np.add.at(S,E[:,1],Wt[E[:,0]]);Wt=.4*Wt+.6*S/c
    return Wt
for m in list(body.modifiers):
    if m.type=='ARMATURE':body.modifiers.remove(m)
for g in list(body.vertex_groups):
    if g.name not in MAP:body.vertex_groups.remove(g)
arm(body)
for m in body.modifiers:
    if m.type=='SUBSURF':m.show_viewport=False;m.show_render=True;m.levels=0
gi={g:j for j,g in enumerate(gn)};info={}
RIGID=[]
bpy.context.view_layer.update()
trunk=[j for g,j in gi.items() if 'arm' not in g and 'hand' not in g and 'f_' not in g and 'thumb' not in g and 'palm' not in g]
for o in list(ob):
    if o in(body,col,A) or o.type!='MESH' or o.name.startswith('WGT') or o.hide_render:continue
    mw=np.array(o.matrix_world);P=np.zeros(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3)@mw[:3,:3].T+mw[:3,3];small=len(P)<700 and not o.name.startswith(('cuff','waist','welt','lapel','tail'))
    o.data.vertices.foreach_set('co',P.ravel());o.matrix_world=Matrix.Identity(4);o.parent=None
    if o.name=='orig_head':
        Wt=near(P);LTz=P[:136817 if False else None];zc=1.641 if SRC=='w5' else 1.60;u=np.clip((P[:,2]-(zc-.050)-.10*np.clip(P[:,1]-.02,-.03,.12))/.050,0,1);u=u*u*(3-2*u);Z=np.zeros_like(Wt);Z[:,gi['DEF-spine.006']]=1;Wt=Wt*(1-u[:,None])+Z*u[:,None];groups(o,Wt);arm(o);continue
    if o.name=='skirt':o['sim']=1;Wt=np.zeros((len(P),len(gn)));Wt[:,gi['DEF-spine']]=1;groups(o,Wt);arm(o);continue
    if o.name=='hair_shell':Wt=np.zeros((len(P),len(gn)));Wt[:,gi['DEF-spine.006']]=1
    elif small:Wt=np.tile(near(P.mean(0)[None],24,.02),(len(P),1))
    else:
        own=[g.name for g in o.vertex_groups];
        if o.name.split('.')[0] in('jacket','shirt','trousers','bodice') and 'DEF-spine' in own:   # weights the cloth got before it was draped: a sleeve can never stick to the chest
            Wt=np.zeros((len(P),len(gn)));mp={k:gi[g] for k,g in enumerate(own) if g in gi}
            for v in o.data.vertices:
                for g in v.groups:
                    if g.group in mp:Wt[v.index,mp[g.group]]=g.weight
            Wt/=np.maximum(Wt.sum(1),1e-6)[:,None]
        else:Wt=near(P)
        it=dict(tails=45,jacket=16,vest=40,shawl=60,trousers=14,bodice=10,shirt=14).get(o.name.split('.')[0],6);Wt=diffuse(o,Wt,it)
    if o.name.split('.')[0] in('vest','waistband','lapel','Cylinder','Sphere','collar','kerchief','tail','welt') :   # these ride on the trunk, never on an arm
        Z=np.zeros_like(Wt);Z[:,trunk]=Wt[:,trunk]+1e-9;Wt=Z/Z.sum(1)[:,None]
    if o.name.split('.')[0].lower() in('shawl','fringe','shawl_fringe','stole'):   # the shawl hangs from the shoulders; it only yields a little to the upper arms and never wraps an arm
        Z=np.zeros_like(Wt);out_=np.clip((np.abs(P[:,0])-.10)/.14,0,1);out_=out_*out_*(3-2*out_)
        for s_,sg in(('L',1),('R',-1)):
            m_=(P[:,0]*sg>0);Z[m_,gi[f'DEF-shoulder.{s_}']]=.25*out_[m_];Z[m_,gi[f'DEF-upper_arm.{s_}']]=.55*out_[m_]
        Z[:,gi['DEF-spine.003']]=1-Z.sum(1);Wt=Z
    if o.name.startswith('cuff'):
        s_='L' if P[:,0].mean()>0 else 'R';Z=np.zeros_like(Wt)
        for g in(f'DEF-forearm.{s_}',f'DEF-forearm.{s_}.001',f'DEF-hand.{s_}'):Z[:,gi[g]]=Wt[:,gi[g]]+1e-9
        Wt=Z/Z.sum(1)[:,None]
    if o.name=='shirt' and 'jacket' in ob:   # the shirt sleeve is hidden inside the coat sleeve, so it is left out
        up=Wt[:,[j for g,j in gi.items() if 'arm' in g or 'hand' in g]].sum(1)>.22
        import bmesh;b=bmesh.new();b.from_mesh(o.data);b.faces.ensure_lookup_table();dl=[f for f in b.faces if all(up[v.index] for v in f.verts)];bmesh.ops.delete(b,geom=dl,context='FACES_ONLY');b.to_mesh(o.data);b.free()
    groups(o,Wt);arm(o,smooth=dict(tails=10,trousers=14,jacket=12,shirt=10,bodice=8,vest=8,shawl=8).get(o.name,0))
    for m in o.modifiers:
        if m.type in('SUBSURF','SOLIDIFY','BEVEL'):m.show_viewport=False
# laces and eyelets are curves: turn to mesh and bind to the boot
for o in list(ob):
    if o.type!='CURVE' or o.name.startswith('WGT'):continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));x=bpy.data.objects.new(o.name+'_m',me);sc.collection.objects.link(x);P=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',P);groups(x,near(P.reshape(-1,3),12));arm(x);bpy.data.objects.remove(o)
groups(col,CW);[col.modifiers.remove(m) for m in list(col.modifiers)];col.data.vertices.foreach_set('co',CP.ravel());arm(col)
for o in list(ob):
    if o.name.startswith('WGT') or o.name in(who+'_rig',who+'_meta'):bpy.data.objects.remove(o)
# the map is uneven between trunk and arm, which skewed Will's fingers: a hand moves as one stiff piece, by what its wrist moves
isH=lambda n:n.startswith(('DEF-hand','DEF-palm','DEF-f_','DEF-thumb'))
HS={s_:(lambda w_:MF(w_[None])[0]-w_)(np.array(ad.bones['DEF-hand.'+s_].matrix_local)[:3,3].astype(float)) for s_ in 'LR'}
# taller, longer neck: one map moves every surface, shape key and joint of the bound actor
KIND=lambda n:'head' if n=='orig_head' else 'body' if n.endswith('_body') else 'skirt' if n.split('.')[0] in('skirt','petticoat','collider') else 'top' if n.split('.')[0] not in('orig_head','boots','soles') and 'boot' not in n else None
FIG=(lambda q,n:tall.figure(q,KIND(n)) if KIND(n) else q) if SRC[0]=='i' and os.environ.get('FIG','1')=='1' else (lambda q,n:q)
for o in list(ob):
    if o.type!='MESH':continue
    k_=o.data.shape_keys;n_=len(o.data.vertices);q=np.zeros(n_*3);(k_.key_blocks[0].data if k_ else o.data.vertices).foreach_get('co',q);q=q.reshape(-1,3)
    small=n_ and np.ptp(q,axis=0).max()<.045;c_=q.mean(0)[None];d_=(np.repeat(MF(FIG(c_,o.name))-c_,n_,0) if small else MF(FIG(q,o.name))-q)
    if SRC[0]=='i' and o.name.split('.')[0]=='bodice':   # the back of the neckline reaches up under the collar
        v_=np.clip((q[:,2]-1.47)/.06,0,1)*np.clip((q[:,1]-.10)/.05,0,1)*np.exp(-(q[:,0]/.075)**2);d_[:,2]+=.040*v_;d_[:,1]-=.006*v_
    if o.name==who+'_body':
        gn_=[g.name for g in o.vertex_groups];hw_=dict(L=np.zeros(n_),R=np.zeros(n_))
        for v in o.data.vertices:
            for g in v.groups:
                if isH(gn_[g.group]):hw_[gn_[g.group][-1]][v.index]+=g.weight
        for s_ in 'LR':w_=np.clip(hw_[s_],0,1);w_=(w_*w_*(3-2*w_))[:,None];d_=d_*(1-w_)+HS[s_]*w_
        print('HANDS stiff',{s_:(int((hw_[s_]>.5).sum()),HS[s_].round(3).tolist()) for s_ in 'LR'})
    if k_:
        for kb_ in k_.key_blocks:s_=np.zeros(n_*3);kb_.data.foreach_get('co',s_);kb_.data.foreach_set('co',(s_.reshape(-1,3)+d_).ravel())
    o.data.vertices.foreach_set('co',(q+d_).ravel());o.data.update()
bpy.context.view_layer.objects.active=A;bpy.ops.object.mode_set(mode='EDIT')
for e_ in ad.edit_bones:m_=np.array(e_.matrix);m_[:3,3]=m_[:3,3]+HS[e_.name[-1]] if isH(e_.name) else MF(m_[None,:3,3])[0];e_.matrix=Matrix(m_)
bpy.ops.object.mode_set(mode='OBJECT');REST={b.name:np.array(b.matrix_local) for b in ad.bones}
for D_ in(rest,):
    for b in D_:D_[b]=D_[b].copy();D_[b][:3,3]=MF(D_[b][None,:3,3])[0]
M[:,:3,3]=MF(M[:,:3,3]);tail={b:MF(np.array(tail[b])[None])[0] for b in tail};W0=MF(W0)
if SRC=='w5':
    import newhair;newhair.apply(HD)
# strands take the same map; the film moves them with the head (hair) or the shawl (fringe)
for o in list(ob):
    if o.type!='CURVES' or o.name.startswith('will_'):continue
    q=np.zeros(len(o.data.points)*3,np.float32);o.data.position_data.foreach_get('vector',q);M_=np.array(o.matrix_world);q=q.reshape(-1,3)@M_[:3,:3].T+M_[:3,3];o.parent=None;o.matrix_world=Matrix.Identity(4);o.data.position_data.foreach_set('vector',MF(q).astype(np.float32).ravel())
os_=__import__('os');os_.chdir('/root/s2');TG=os_.environ.get('TAG','');np.savez(who+TG+'_rig.npz',n=np.array(names),par=np.array([names.index(PAR[m]) if PAR[m] else -1 for m in names]),M=M,tail=np.array([tail[[d for d in MAP if MAP[d]==m][-1]] for m in names]),V=W0,
  dn=np.array(list(rest)),dm=np.array([names.index(MAP[b]) for b in rest]),dr=np.array([rest[b] for b in rest]),dp=np.array([REST[b] for b in rest]),eyes=np.array([rest['eye.L'][:3,3],rest['eye.R'][:3,3]]))
bpy.data.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=f'/root/s2/{who}{TG}_actor.blend');print('ACTOR',who,len(names),{m:hd[m].round(3).tolist() for m in('Hips','Head','LeftHand','LeftFoot')})
