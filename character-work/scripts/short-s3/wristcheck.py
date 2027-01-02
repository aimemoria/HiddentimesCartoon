"""Permanent check: no wrist or forearm bent or rolled past what a person can do, and chest, neck and head move together. python3 wristcheck.py"""
import sys;sys.path.insert(0,'/root/s3')
from ground import *
from scipy.spatial.transform import Rotation as Ro
for w,o in(('w2','Will'),('i3','Ina')):
    R=rig(w);d=np.load(w+'_perf.npz');D,P=R.fk(d['L'],d['r']);I=R.i
    for s in('Left','Right'):
        G=D[:,I[s+'ForeArm']];H=D[:,I[s+'Hand']];U=D[:,I[s+'Arm']];ax=R.h[I[s+'Hand']]-R.h[I[s+'ForeArm']];ax=ax/np.linalg.norm(ax);q=Ro.from_matrix(np.einsum('fji,fjk->fik',G,H)).as_quat();tw=2*np.arctan2(q[:,:3]@ax,q[:,3]);tw=np.degrees((tw+np.pi)%(2*np.pi)-np.pi)
        f=np.einsum('fij,j->fi',H,handframe(R,s)[:,0]);fa=np.einsum('fij,j->fi',G,ax);bend=np.degrees(np.arccos(np.clip((f*fa).sum(1),-1,1)))
        bad=(abs(tw)>95)|(bend>72);sp=np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('fji,fjk->fik',H[:-1],H[1:])).as_rotvec(),axis=1)).max()
        print(o,s,'roll',tw.min().round(),tw.max().round(),'at',abs(tw).argmax(),'bend max',bend.max().round(),'at',bend.argmax(),'fastest turn deg/frame',sp.round(1),'BAD frames',int(bad.sum()),np.nonzero(bad)[0][[0,-1]].tolist() if bad.any() else '')
    c=D[:,I['Spine2']];h=D[:,I['Head']];a=np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('fji,fjk->fik',c,h)).as_rotvec(),axis=1));print(o,'head against chest max',a.max().round(),'at',a.argmax())
