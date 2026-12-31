"""Quaternius Universal Animation Library (CC0): hand-made human movements on our rig. clip(R,name) -> L,r at 24 fps, facing -y"""
import json,numpy as np,os
from mot import C,rmin
from scipy.spatial.transform import Rotation as Ro,Slerp
B='/mnt/project-files/blender-film/asset-first/library/quaternius-ual-cc0/glTF/AnimationLibrary_Godot_Standard.'
J=json.load(open(B+'gltf'));BIN=open(B+'bin','rb').read();N=J['nodes'];PAR={c:i for i,n in enumerate(N) for c in n.get('children',[])};ID={n.get('name'):i for i,n in enumerate(N)}
FM={'Hips':'DEF-hips','Spine':'DEF-spine.001','Spine1':'DEF-spine.002','Spine2':'DEF-spine.003','Neck':'DEF-neck','Head':'DEF-head'}
for s,q in(('L','Left'),('R','Right')):
    for a,b in(('Shoulder','shoulder'),('Arm','upper_arm'),('ForeArm','forearm'),('Hand','hand'),('UpLeg','thigh'),('Leg','shin'),('Foot','foot'),('ToeBase','toe')):FM[q+a]=f'DEF-{b}.{s}'
UCH={'Arm':'ForeArm','ForeArm':'Hand','UpLeg':'Leg','Leg':'Foot'}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];return np.frombuffer(BIN,np.float32,a['count']*k,o).reshape(a['count'],k)
def world(name,fps=24.):
    A=next(a for a in J['animations'] if a['name']==name);T1=max(J['accessors'][s['input']]['max'][0] for s in A['samplers']);t=np.arange(0,T1+1e-6,1/fps);F=len(t)
    R={};P={}
    for i,n in enumerate(N):R[i]=np.repeat(Ro.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()[None],F,0);P[i]=np.repeat(np.array(n.get('translation',[0,0,0.]))[None],F,0)
    for c in A['channels']:
        s=A['samplers'][c['sampler']];x=acc(s['input'])[:,0];y=acc(s['output']).astype(float);i=c['target']['node'];p=c['target']['path'];tt=np.clip(t,x[0],x[-1])
        if p=='rotation':R[i]=(Slerp(x,Ro.from_quat(y))(tt) if len(x)>1 else Ro.from_quat(np.repeat(y,F,0))).as_matrix()
        if p=='translation':P[i]=np.stack([np.interp(tt,x,y[:,k]) for k in range(3)],1)
    GR,GP={},{}
    def go(i):
        if i in GR:return
        if i in PAR:p=PAR[i];go(p);GR[i]=GR[p]@R[i];GP[i]=GP[p]+np.einsum('fij,fj->fi',GR[p],P[i])
        else:GR[i]=R[i];GP[i]=P[i]
    for i in range(len(N)):go(i)
    return {n:(C@GR[ID[n]]@C.T,GP[ID[n]]@C.T) for n in ID if n}
_T=None
def clip(R,name):
    global _T
    if _T is None:_T=world('A_TPose')
    W=world(name);F=len(W['DEF-hips'][0]);D=np.tile(np.eye(3),(F,len(R.n),1,1));I=R.i
    for t,q in FM.items():
        if t not in I:continue
        A=np.eye(3);sd=next((x for x in('Left','Right') if t.startswith(x)),'');k=t[len(sd):]
        src=(k if k in UCH else 'ForeArm' if k=='Hand' else None) if sd else None
        if src:A=rmin(R.h[I[sd+UCH[src]]]-R.h[I[sd+src]],_T[FM[sd+UCH[src]]][1][0]-_T[FM[sd+src]][1][0])
        D[:,I[t]]=W[q][0]@_T[q][0][0].T@A
    for j,k in enumerate(R.n):
        if k not in FM and R.par[j]>=0:D[:,j]=D[:,R.par[j]]
    g=lambda a,b:np.linalg.norm(_T[a][1][0]-_T[b][1][0]);sc=(np.linalg.norm(R.h[I['LeftUpLeg']]-R.h[I['LeftLeg']])+np.linalg.norm(R.h[I['LeftLeg']]-R.h[I['LeftFoot']]))/(g('DEF-thigh.L','DEF-shin.L')+g('DEF-shin.L','DEF-foot.L'))
    return R.loc(D),W['DEF-hips'][1]*sc,sc
if __name__=='__main__':
    import sys;sys.argv=['x'];exec(open('/tmp/arm.py').read().split("W=rig('w2')")[0])
    from base import rig
    print(rig('w2').n[:24]);print('T dirs',{k:(_T or world('A_TPose'))[FM[k]][1][0].round(2).tolist() for k in('Hips','Head','LeftArm','LeftHand','LeftFoot','LeftToeBase')})
    W=rig('w2')
    for n in('Sitting_Enter','Sitting_Idle_Loop','Sitting_Talking_Loop','Walk_Formal_Loop','Walk_Loop','PickUp_Table','Interact','Idle_Loop'):
        L,r,s=clip(W,n);F=np.linspace(0,len(L)-1,8).astype(int);print('scale',round(s,2),len(L));rep(W,L,r,F,n);D,P=W.fk(L,r);print('  hips',r[F].round(2).tolist());print('  Lhand',P[F,W.i['LeftHand']].round(2).tolist()[::3],'Rhand',P[F,W.i['RightHand']].round(2).tolist()[::3],'Lfoot',P[F,W.i['LeftFoot']].round(2).tolist()[::3])
