# still previews from the dressed characters: python3 stills.py will|ina  w h samples  name...
import sys;sys.path.insert(0,'/root/v7');import bpy,numpy as np,time
who=sys.argv[1];K=float(sys.argv[2]);spp=int(sys.argv[3]);want=sys.argv[4:]
bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{who}_dressed.blend')
from studio import *;from scipy.spatial import cKDTree
o=bpy.data.objects[who+'_body'];ks=o.data.shape_keys.key_blocks;n=len(o.data.vertices)
def co(k):a=np.zeros(n*3);ks[k].data.foreach_get('co',a);return a.reshape(-1,3)
B=co('Basis');fi=np.nonzero(B[:,2]>1.5)[0];T=cKDTree(B[fi]);CU={}
for k in('brows','lash','stubble','beard','fuzz'):
    if k in bpy.data.objects:
        c=bpy.data.objects[k].data;p=np.zeros(len(c.points)*3,np.float32);c.position_data.foreach_get('vector',p);p=p.reshape(-1,3);m=len(c.curves);S=p.reshape(m,-1,3);d,j=T.query(S[:,0],4);w=1/(d+1e-4)**2;w/=w.sum(1)[:,None];CU[k]=(c,S,fi[j],w)
EX=dict(
 neutral={},soft=dict(mouthSmile=.38,cheekSquint=.25,eyeSquint=.12,browInnerUp=.12),
 worried=dict(browInnerUp=1.5,eyeWide=.5,mouthFrown=.9,mouthStretch=.3,jawOpen=.09),
 warm=dict(mouthSmile=1.25,cheekSquint=1.0,eyeSquint=.40,browInnerUp=.40,browOuterUp=.35,mouthDimple=.6,jawOpen=.10,mouthUpperUp=.45),
 shock=dict(eyeWide=1.5,browInnerUp=1.3,browOuterUp=1.2,jawOpen=.50,mouthStretch=.25,mouthFrown=.2),
 tender=dict(mouthSmile=.62,browInnerUp=1.15,eyeSquint=.25,cheekSquint=.35),
 angry=dict(browDown=1.3,eyeSquint=.75,noseSneer=1.1,mouthPress=.5,mouthFrown=1.2,cheekSquint=.5,mouthStretch=.4,jawForward=.4),
 sad=dict(browInnerUp=1.6,mouthFrown=1.1,eyeBlink=.22,eyeLookDown=.3,mouthShrugLower=.6),
 speak=dict(jawOpen=.26,mouthUpperUp=.4,mouthLowerDown=.45,browInnerUp=.5,mouthSmile=.2))
BR=dict(worried=(.0080,-.0040,.0015),sad=(.0095,-.0060,.001),angry=(-.0062,-.0010,-.0030),shock=(.0100,.0085,0),tender=(.0060,-.0020,0),warm=(.0035,.0030,0),speak=(.003,.001,0))   # brow acting: inner end, outer end, pull together
from mathutils.bvhtree import BVHTree
FS=[tuple(p.vertices) for p in o.data.polygons if p.material_index==3]
def face(e):
    for k in ks[1:]:k.slider_max=2;k.value=0
    D=np.zeros_like(B)
    for k,v in EX[e].items():
        for q in(k,k+'Left',k+'Right'):
            if q in ks:ks[q].value=v;D+=v*(co(q)-B)
    tr=BVHTree.FromPolygons([tuple(v) for v in B+D],FS)
    for q,(c,S,j,w) in CU.items():
        X=S+(D[j]*w[...,None]).sum(1)[:,None]
        if q=='brows' and e in BR:
            a,b_,dx=BR[e];R0=S[:,0];ax=np.abs(R0[:,0]);t=((ax-ax.min())/(ax.max()-ax.min()))[:,None];t=t[:,0];sh=np.stack([np.sign(R0[:,0])*dx*(1-t),0*t,a*(1-t)**1.2+b_*t**1.3],1)
            _,jj=cKDTree(B[fi]).query(R0,40);X=S+(D[fi[jj]].mean(1)*[1,1,.35]+sh)[:,None]
            for i in range(len(X)):
                p=X[i,0];h0=tr.ray_cast(Vector((p[0],p[1]-.05,p[2])),Vector((0,1,0)))
                if h0[0]:X[i,:,1]+=h0[0].y-p[1]
        c.position_data.foreach_set('vector',X.astype(np.float32).ravel());c.update_tag()
sc=bpy.context.scene;import os;ENG=os.environ.get('ENG','CYCLES')
for l in[x for x in bpy.data.objects if x.type in('LIGHT','CAMERA')]:bpy.data.objects.remove(l)
for x in bpy.data.objects:
    if x.name.startswith('WGT'):x.hide_render=True
c=studio(1.77,spp,ENG)
if ENG!='CYCLES':sc.eevee.taa_render_samples=spp;sc.eevee.use_raytracing=True
TAG='' if ENG=='CYCLES' else 'ev_'
light('catch',(-.35,-1.5,2.1),(0,0,1.75),2.2,.16,(1,.93,.84));e=np.array([v[2] for v in B[fi]]);z=1.755
wh=lambda a,b:(int(a*K),int(b*K))
r=bpy.data.objects[who+'_rig']
for name in want:
    t=time.time()
    if name in EX:face(name);s=1 if who[0]=='w' else -1;shot(c,(.33*s,-1.38,z+.0),(0.0,.03,z-.035),112,wh(640,720),f'/tmp/st_{TAG}{who}_{name}.png')
    elif name.startswith('full'):
        face('neutral');i=int(name[4]);[bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.type=='LIGHT']
        light('k',(-1.8,-3.2,2.7),(0,0,1.1),150,1.3,(1,.82,.62));light('f',(2.6,-2.6,1.6),(0,0,1),45,2.,(.66,.78,1));light('r',(1.6,2.6,2.8),(0,0,1.2),150,1.,(.60,.76,1));light('r2',(-2.2,2.2,2.2),(0,0,1.1),70,1.,(1,.76,.52))
        shot(c,((0,-6,1.05),(3.6,-4.7,1.1),(-3,5,1.15))[i],(0,.05,.955),96,wh(560,1080),f'/tmp/st_{who}_{name}.png')
    elif name.startswith('hand'):
        face('neutral');b=r.pose.bones['hand_fk.L'];h=r.matrix_world@b.matrix.to_translation()
        for l in bpy.data.objects:
            if l.type=='LIGHT':l.location.z-=.0
        p={'hand1':(h.x+.70,h.y-.62,h.z+.10),'hand2':(h.x-.05,h.y-1.0,h.z+.02),'hand3':(h.x+.95,h.y+.15,h.z+.0)}[name];zz=h.z
        if name=='hand1' or not globals().get('HL'):
            HL=[light('hk',(h.x-.2,h.y-1.1,h.z+.5),h,9,.5,(1,.84,.66)),light('hr',(h.x+.9,h.y+.7,h.z+.4),h,10,.4,(.62,.76,1)),light('hf',(h.x+1.,h.y-.7,h.z),h,3,.8,(.8,.85,1))]
        shot(c,p,(h.x,h.y-.015,h.z-.055),120,wh(560,640),f'/tmp/st_{TAG}{who}_{name}.png')
    print(name,round(time.time()-t,1),'s')
