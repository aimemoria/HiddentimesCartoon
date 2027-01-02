"""how far a person leans while walking (permanent check): back forward/side from upright, shoulder line, head nod; python3 lean.py i3 start stop step"""
import sys;sys.path[:0]=['/root/s1'];from drive import *
w=sys.argv[1];a,b,s=map(int,sys.argv[2:5]);R=rig(w);d=np.load(f'/root/s1/{w}_perf.npz');D,P=R.fk(d['L'],d['r']);I=R.i;up=np.array([0,0,1.])
def st(f):
    v=P[f,I['Neck']]-P[f,I['Hips']];x=D[f,I['Hips']]@[1.,0,0];x=x*[1,1,0];x/=np.linalg.norm(x);fw=np.cross(x,up)*1.;fw=fw if fw@(D[f,I['Hips']]@[0,-1.,0])>0 else -fw
    sh=P[f,I['LeftArm']]-P[f,I['RightArm']];h=D[f,I['Head']]@[0,-1.,0];g=lambda p,q:int(np.degrees(np.arctan2(p,q)));return dict(back_fwd=g(v@fw,v[2]),back_side=g(v@x,v[2]),shoulders=g(sh[2],np.hypot(*sh[:2])),head_down=-g(h[2],np.hypot(*h[:2])),neck=g((P[f,I['Head']]-P[f,I['Neck']])@fw,(P[f,I['Head']]-P[f,I['Neck']])[2]))
for f in range(a,b,s):print(f,st(f))
