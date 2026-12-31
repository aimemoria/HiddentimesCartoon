# finds jumps, snaps and frozen stretches. every limit is about what a person does in a quiet scene
from mot import *
from scipy.ndimage import uniform_filter1d as uf
import sys
bad=0
for who in('will','ina'):
    W=Rig(who+'_rig.npz');d=np.load(who+'_perf.npz');L,r=d['L'],d['r'];D,P=W.fk(L,r);I=W.i;a0=0 if who=='will' else 400
    sp=lambda b:np.linalg.norm(np.diff(P[:,I[b]],axis=0),axis=1)*24;ang=lambda b:np.degrees(np.linalg.norm(Ro.from_matrix((np.swapaxes(D[:-1,I[b]],1,2)@D[1:,I[b]])).as_rotvec(),axis=1))*24
    jerk=lambda b:np.linalg.norm(np.diff(P[:,I[b]],3,axis=0),axis=1)*24**3
    for n,v,lim in[('hips m/s',sp('Hips'),1.2),('head m/s',sp('Head'),1.6),('L foot',sp('LeftFoot'),2.6),('R foot',sp('RightFoot'),2.6),('L hand',sp('LeftHand'),1.7),('R hand',sp('RightHand'),1.7),('hips turn',ang('Hips'),150),('chest turn',ang('Spine2'),170),('head turn',ang('Head'),200),('L hand turn',ang('LeftHand'),420),('R hand turn',ang('RightHand'),420),('L hand jerk',jerk('LeftHand'),260),('R hand jerk',jerk('RightHand'),260),('head jerk',jerk('Head'),180),('hips jerk',jerk('Hips'),150)]:
        v=v[a0:];k=int(v.argmax());f='  <-- over' if v[k]>lim else '';bad+=v[k]>lim;print(f'{who:5}{n:12} max {v[k]:7.2f} at {k+a0}{f}')
    for b in('Head','Spine2','RightHand','LeftHand'):
        m=uf(sp(b),24)[a0:];q=uf(ang(b),24)[a0:];fz=(m<.004)&(q<1.2);print(who,b,'frozen frames',int(fz.sum()),'quietest second %.1f cm/s %.1f deg/s'%(m[12:-12].min()*100,q[12:-12].min()))
print('OVER',int(bad))
