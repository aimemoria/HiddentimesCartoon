"""Applies recorded performance (<who>_perf.npz) to an actor: flat skeleton keys, twist spread along the arm, extra 'skirt' frame."""
import bpy,numpy as np
from mathutils import Matrix
from scipy.spatial.transform import Rotation as Ro
from base import *
def fcu(o,path,idx,vals,f0=0,interp='LINEAR'):
    if not o.animation_data:o.animation_data_create()
    ad=o.animation_data
    if not ad.action:ad.action=bpy.data.actions.new(o.name+'_act')
    ac=ad.action
    try:c=ac.fcurve_ensure_for_datablock(o,path,index=idx)
    except AttributeError:c=ac.fcurves.new(path,index=idx)
    n=len(vals);c.keyframe_points.clear();c.keyframe_points.add(n);a=np.empty(2*n);a[0::2]=np.arange(n)+f0;a[1::2]=vals;c.keyframe_points.foreach_set('co',a);c.keyframe_points.foreach_set('interpolation',[dict(CONSTANT=0,LINEAR=1)[interp]]*n);c.update();return c
def bones(who):   # world matrix of every deforming bone for every frame, in the actor's own scale
    R=rig(who);k=R.k;d=np.load(f'/root/d7/{who}_perf.npz');z=np.load(f'/root/d7/{who}_rig.npz');D,P=R.fk(d['L'],d['r']);dn=[str(x) for x in z['dn']];F=len(D);T=np.zeros((F,len(dn),4,4));T[:,:,3,3]=1
    for j,b in enumerate(dn):
        m=z['dm'][j];r0=z['dr'][j];Dj=D[:,m]
        for a,en in(('forearm','Hand'),('upper_arm','ForeArm')):
            if a in b:   # share the twist of the next joint along the limb, like a real forearm
                q='Left' if '.L' in b else 'Right';e=R.i[q+en];ax=R.h[e]-R.h[m];ax/=np.linalg.norm(ax);
                rel=np.swapaxes(D[:,m],1,2)@D[:,e];rv=Ro.from_matrix(rel).as_quat();t=2*np.arctan2(rv[:,:3]@ax,rv[:,3]);t=(t+np.pi)%(2*np.pi)-np.pi;t=np.unwrap(t)
                w=(.70 if b.endswith('001') else .22) if a=='forearm' else (.30 if b.endswith('001') else .0)
                if a=='upper_arm':  # upper half stays with the shoulder: take back some of its own roll
                    s=R.i[q+'Shoulder'];rs=np.swapaxes(D[:,s],1,2)@D[:,m];qv=Ro.from_matrix(rs).as_quat();t=2*np.arctan2(qv[:,:3]@ax,qv[:,3]);t=np.unwrap((t+np.pi)%(2*np.pi)-np.pi);w=0 if b.endswith('001') else -.45
                Dj=Dj@Ro.from_rotvec(ax*(t*w)[:,None]).as_matrix()
        T[:,j,:3,:3]=Dj@r0[:3,:3];T[:,j,:3,3]=(P[:,m]+np.einsum('fij,j->fi',D[:,m],r0[:3,3]*k-R.h[m]))/k
    return R,D,P,dn,T
def apply(A,who,extra=None,pre=0):
    R,D,P,dn,T=bones(who)
    if extra:dn=dn+[extra[0]];T=np.concatenate([T,extra[1][:,None]],1)
    if pre:T=np.concatenate([np.repeat(T[:1],pre,0),T])
    for j,b in enumerate(dn):
        pb=A.pose.bones[b];pb.rotation_mode='QUATERNION';M=np.linalg.inv(np.array(A.data.bones[b].matrix_local))@T[:,j];q=Ro.from_matrix(M[:,:3,:3]).as_quat()[:,[3,0,1,2]];s=np.sign((q[1:]*q[:-1]).sum(1));s[s==0]=1;q[1:]*=np.cumprod(s)[:,None]
        for i in range(3):fcu(A,f'pose.bones["{b}"].location',i,M[:,i,3])
        for i in range(4):fcu(A,f'pose.bones["{b}"].rotation_quaternion',i,q[:,i])
    A.scale=(R.k,)*3;return R,D,P,dn,T
def upright(R,D,P):   # a frame that hangs straight down from the hips: the skirt keeps this shape and swings behind it
    F=len(D);f=D[:,0]@np.array([0,-1.,0]);y=gf(np.unwrap(np.arctan2(f[:,0],-f[:,1])),3,mode='nearest');Z=rz(y);T=np.zeros((F,4,4));T[:,3,3]=1;T[:,:3,:3]=Z;p=P[:,0]-0;h=R.h[0];q=(p-np.einsum('fij,j->fi',Z,h));q[:,2]=(P[:,0,2]-h[2])*.6;T[:,:3,3]=np.stack([gf(q[:,j],1.5,mode='nearest') for j in range(3)],1)/R.k;return T
