import sys;sys.path.insert(0,'/root/v5')
from human import *
from rig import table
import bpy
def srcw(w):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'/mnt/project-files/blender-film/asset-first/handoff/characters/source/{w}_approved_source.glb');o=bpy.data.objects['char1'];nm=[g.name for g in o.vertex_groups];Wt=np.zeros((len(o.data.vertices),len(nm)),np.float32)
    for v in o.data.vertices:
        for g in v.groups:Wt[v.index,g.group]=g.weight
    return nm,Wt
for w in('Will','Ina'):
    nm,Wt=srcw(w);np.savez(f'/root/af/{w}_w.npz',nm=np.array(nm),W=Wt);S=np.load(f'{w}_src.npz',allow_pickle=True);V=S['V'];dom=np.array(nm)[Wt.argmax(1)]
    B=np.load(f'{w}_base.npz')['V'];T=table('weights/rigify.npz');kb=list(T);Q=np.zeros((N,len(kb)));[Q[:,j].__setitem__(T[k][0],T[k][1]) for j,k in enumerate(kb)];db=np.array(kb)[Q.argmax(1)];eyes=np.zeros(N,bool);eyes[EYE]=1
    tors=np.isin(dom,['Hips','Spine','Spine01','Spine02','LeftShoulder','RightShoulder','neck']);tb=np.array([any(t in k for t in('spine','pelvis','breast','shoulder')) for k in db])&~eyes
    for nme,P,m in(('src',V,tors),('base',B,tb)):
        q=P[m];print('X',w,nme,'torso z',q[:,2].min().round(3),q[:,2].max().round(3))
        H=1.80 if (w,nme)==('Will','src') else 1.68 if nme=='src' else 1.835
        for f in np.arange(.46,.90,.03):
            s=q[np.abs(q[:,2]-f*H)<.02]
            if len(s):print('X',f.round(2),'hw',np.abs(s[:,0]).max().round(3),'dep',(s[:,1].max()-s[:,1].min()).round(3),end=' | ')
        print()
    c=lambda P,m,z:(np.ptp(P[m][np.abs(P[m][:,2]-z)<.02],axis=0)/2).round(3)[:2]
    L=np.isin(dom,['LeftUpLeg']);print('X thigh src',[c(V,L,z).tolist() for z in(.8,.7,.6)],'calf',[c(V,np.isin(dom,['LeftLeg']),z).tolist() for z in(.4,.3,.2)])
    print('X thigh base',[c(B,np.array(['thigh.L' in k for k in db]),z).tolist() for z in(.85,.72,.62)],'calf',[c(B,np.array(['shin.L' in k for k in db]),z).tolist() for z in(.4,.3,.2)])
