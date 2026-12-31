# professional control rig (Blender's Rigify) fitted to our characters, with Reom's painted weights
import bpy,numpy as np,time
from mathutils import Vector
from human import R,N
def table(f):
    z=np.load(R+f);nm=z['names'].tobytes().split(b'\0');nm=[x.decode() for x in nm if x];o=np.r_[0,np.cumsum(z['cnt'].astype(int))];return {n:(z['idx'][o[i]:o[i+1]].astype(int),z['weights'][o[i]:o[i+1]].astype(float)) for i,n in enumerate(nm)}
def addon():
    import addon_utils;addon_utils.enable('rigify',default_set=True)
def metarig(W,who):
    with bpy.data.libraries.load(R+'rigs.blend') as (a,b):b.objects=['metarig']
    m=b.objects[0];bpy.context.scene.collection.objects.link(m);m.name=who+'_meta';J={k[6:]:(W[i]*w[:,None]).sum(0)/w.sum() for k,(i,w) in table('joints/rigify.npz').items()}
    for k in list(J):
        if '.L' in k:J[k.replace('.L','.R')]=J[k]*[-1,1,1]
    bpy.context.view_layer.objects.active=m;m.select_set(True);bpy.ops.object.mode_set(mode='EDIT');miss=[]
    for e in m.data.edit_bones:
        roll=e.matrix.to_3x3().col[2].copy()
        h=J.get(e.name+'_head');t=J.get(e.name+'_tail')
        if h is None and e.parent:h=J.get(e.parent.name+'_tail')
        if h is None or t is None:miss.append((e.name,h is None,t is None))
        if h is not None:e.head=h
        if t is not None:e.tail=t
        e.align_roll(roll)
    hd=m.data.edit_bones['spine.006']   # the face is driven by the 52 sculpted expressions, so its bones are not needed
    for b in list(hd.children_recursive):m.data.edit_bones.remove(b)
    bpy.ops.object.mode_set(mode='OBJECT');print('no joint data:',miss[:12],len(miss))
    for i,c in enumerate(m.data.collections_all):c.rigify_ui_row=i//2+1
    return m
def generate(W,who):
    addon();m=metarig(W,who);t=time.time();bpy.ops.object.select_all(action='DESELECT');m.select_set(True);bpy.context.view_layer.objects.active=m;m.data.rigify_rig_basename=who+'_rig' if hasattr(m.data,'rigify_rig_basename') else '';bpy.ops.pose.rigify_generate();r=bpy.context.view_layer.objects.active;print('rig',r.name,len(r.data.bones),round(time.time()-t,1),'s');m.hide_render=True;m.hide_set(True);r.name=who+'_rig'
    from human import EYE
    bpy.ops.object.select_all(action='DESELECT');r.select_set(True);bpy.context.view_layer.objects.active=r;bpy.ops.object.mode_set(mode='EDIT');par=r.data.edit_bones['DEF-spine.006']
    for sx,k in((1,'L'),(-1,'R')):
        e=W[EYE];e=e[e[:,0]*sx>0];c=(e.min(0)+e.max(0))/2;b=r.data.edit_bones.new('eye.'+k);b.head=c;b.tail=c+[0,-.04,0];b.roll=0;b.parent=par
    bpy.ops.object.mode_set(mode='OBJECT');return r
def bind(o,rig,src=None):
    b={x.name for x in rig.data.bones};lost=[]
    from human import EYE
    A={}
    for k,(i,w) in table('weights/rigify.npz').items():
        q=k if k in b else 'DEF-spine.006'
        if q!=k:lost.append(k)
        A.setdefault(q,np.zeros(N));np.add.at(A[q],i,w)
    for k in A:A[k][EYE]=0
    tot=sum(A.values());eye=np.zeros(N,bool);eye[EYE]=True
    ex=np.array([v.co.x for v in o.data.vertices])
    for k,s_ in(('eye.L',1),('eye.R',-1)):A[k]=(eye&(ex*s_>0)).astype(float)
    print('unweighted',int(((tot<1e-4)&~eye).sum()))
    for k,w in A.items():
        g=o.vertex_groups.new(name=k);w=np.where(eye,w,w/np.maximum(tot,1e-6))
        for a in np.nonzero(w>1e-4)[0]:g.add([int(a)],float(w[a]),'REPLACE')
    md=o.modifiers.new('rig','ARMATURE');md.object=rig;md.use_deform_preserve_volume=True;o.modifiers.move(len(o.modifiers)-1,0);o.parent=rig;print('merged into head:',len(lost),[l for l in lost if not any(t in l for t in('brow','lid','lip','cheek','nose','ear','jaw','chin','tongue','teeth','forehead','temple'))])
if __name__=='__main__':
    import sys;bpy.ops.wm.read_factory_settings(use_empty=True)
    from human import make
    who=sys.argv[1];o,S,W=make(who,False);r=generate(W,who);bind(o,r)
    print(sorted(b.name for b in r.pose.bones if not b.name.startswith(('DEF-','ORG-','MCH-','VIS')))[:400])
    dg=bpy.context.evaluated_depsgraph_get();q=o.evaluated_get(dg).to_mesh();A=np.zeros(len(q.vertices)*3);q.vertices.foreach_get('co',A);print('bind shift',np.abs(A.reshape(-1,3)[:N]-W).max());z=W[:,2];print('height',z.min(),z.max(),'x',np.abs(W[:,0]).max(),'hand z',W[np.abs(W[:,0]).argmax()])
