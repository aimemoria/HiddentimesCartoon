"""A short moving test of one face: blinks, glances, a smile, one recorded line, then worry and shock. clip.py w5|i5 part of total K spp"""
import sys,os,time;sys.path[:0]=['/root/of','/root/v6'];import bpy,numpy as np,json
who,PT,OF,K,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
NF=168;f=np.arange(NF);sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def env(*ks):   # (frame,value) keys, eased
    k=np.array(ks,float);i=np.clip(np.searchsorted(k[:,0],f,'right')-1,0,len(k)-2);w=sm((f-k[i,0])/(k[i+1,0]-k[i,0]));return k[i,1]*(1-w)+k[i+1,1]*w
from exprs import EX
C={}
def add(e,w,g=1.):
    for n,v in EX[e].items():
        if n!='g':C[n]=C.get(n,0)+v*w*g
add('smile',env((0,0),(26,0),(40,1),(58,.9),(74,.15),(167,.0)),.9)
add('worried',env((0,0),(112,0),(124,1),(138,.8),(146,.2),(167,.1)));add('shock',env((0,0),(138,0),(145,1),(156,.9),(167,.75)),.85)
J=json.load(open('/root/d6/lips.json'));KEY={'w5':'w5','i5':'i3'}[who];L0=80;s=open('/root/d6/faces.py').read();ns={}
exec('import numpy as np\n'+'\n'.join(l for l in s.split('\n') if l.startswith(('VIS=','KEY='))).replace('KEY=','KY='),ns);S=J[KEY];sub=np.arange(NF*4)/4.;ev=np.interp(sub,L0+np.arange(len(S['env'])),S['env'],0,0);ev=np.clip(ev/np.percentile(S['env'],85),.45,1.15)
for a,T in ns['KY'].items():
    c=np.zeros(NF*4)
    for p,t0,t1 in S['ph']:c[(sub>=L0+(t0-.045)*24)&(sub<L0+(t1-.03)*24)]=ns['VIS'].get(p,{}).get(a,0)
    if a=='o':c=c*ev
    w=np.hanning(15);w/=w.sum();c=np.convolve(c,w,'same')[::4]
    for n,g in T:C[n]=C.get(n,0)+c*g*.8
bl=np.zeros(NF)
for t in(9,62,110,161):
    for k,v in((-2,.25),(-1,.85),(0,1.),(1,.9),(2,.55),(3,.25),(4,.08)):
        if 0<=t+k<NF:bl[t+k]=v
C['eyeBlink']=np.maximum(C.get('eyeBlink',0),bl)
r=np.random.default_rng(4);jit=np.repeat(r.normal(size=(NF//14+1,2))*[.00025,.00012],14,0)[:NF];gx=env((0,0),(14,0),(17,.0030),(30,.0030),(33,0),(104,0),(107,-.0026),(132,-.0026),(135,0),(167,0))+jit[:,0];gz=env((0,0),(104,0),(107,-.0012),(132,-.0012),(135,.0003),(167,.0003))+jit[:,1]
yaw=env((0,0),(18,0),(32,.13),(44,.02),(80,-.02),(96,.05),(110,-.10),(132,-.10),(144,.03),(167,.02));pit=env((0,0),(30,0),(42,-.05),(60,.0),(86,.05),(98,.0),(114,.07),(136,.05),(146,-.05),(167,-.03));rol=env((0,0),(30,0),(46,.05),(70,0),(114,-.04),(140,0),(167,0))
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=f'/root/of/out/{who}_new.blend');from studio import *;from mathutils import Euler,Matrix;O=bpy.data.objects
    for x in[x for x in O if x.type in('LIGHT','CAMERA')]:O.remove(x)
    h=O[who+'_head'];b=O[who+'_body'];c=studio(1.77,spp);z=1.745;sc=bpy.context.scene
    ad=bpy.data.armatures.new('turn');A=bpy.data.objects.new('turn',ad);sc.collection.objects.link(A);bpy.context.view_layer.objects.active=A;bpy.ops.object.mode_set(mode='EDIT');pv=Vector((0,.085,1.575))
    for n,p in(('still',Vector((0,.085,1.3))),('low',pv),('high',pv+Vector((0,-.01,.075)))):e=ad.edit_bones.new(n);e.head=p;e.tail=p+Vector((0,0,.06))
    ad.edit_bones['high'].parent=ad.edit_bones['low'];bpy.ops.object.mode_set(mode='OBJECT')
    ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    for o in(h,b):
        n=len(o.data.vertices);q=np.zeros(n*3);o.data.vertices.foreach_get('co',q);q=q.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]
        if o is b:   # the body keeps its own rig; only the mouth parts move with the head
            q=q.copy();in_=(q[:,2]>1.60)&(np.abs(q[:,0])<.05)&(q[:,1]<.08);wh=in_*1.;wl=0*wh
        else:zz=q[:,2]+.35*np.clip(q[:,1]-.08,-.2,.2)*-1;wl=ss((zz-1.545)/.06);wh=ss((zz-1.60)/.07);wl=wl*(1-wh)
        gs=[o.vertex_groups.new(name=g) for g in('still','low','high')]
        for g,w in zip(gs,(1-wl-wh,wl,wh)):
            r_=np.round(w,2)
            for v in np.unique(r_):
                if v>0:g.add(np.nonzero(r_==v)[0].tolist(),float(v),'REPLACE')
        m=o.modifiers.new('turn','ARMATURE');m.object=A
    MB=A.pose.bones
    for n in('low','high'):MB[n].rotation_mode='QUATERNION'
    from pathlib import Path;out=Path(f'/root/of/clip_{who}');out.mkdir(exist_ok=True)
    def turn(n,R):b_=MB[n];M=ad.bones[n].matrix_local.to_3x3();b_.rotation_quaternion=(M.inverted()@R.to_matrix()@M).to_quaternion()
    keys=[o.data.shape_keys.key_blocks for o in(h,b) if o.data.shape_keys]
    todo=[int(x) for x in sys.argv[6:]] or list(range(PT,NF,OF));fw,fh=int(720*K),int(720*K)
    for i in todo:
        p=out/f'{i:04d}.png'
        if p.exists() and not sys.argv[6:]:continue
        t0=time.time()
        for ks in keys:
            for k in ks[1:]:k.slider_max=2;k.value=0
            for n,v in C.items():
                for q in(n,n+'Left',n+'Right'):
                    if q in ks:ks[q].value=float(min(1.6,v[i]))
        h['gazeL']=h['gazeR']=[float(gx[i]),0.,float(gz[i])];h.update_tag()
        for m in h.data.materials:m.node_tree.update_tag()
        for n,a in(('low',.45),('high',.55)):turn(n,Euler((pit[i]*a,rol[i]*a,yaw[i]*a)))
        bpy.context.view_layer.update();sc.cycles.seed=i;shot(c,Vector((.30-.10*i/NF,-1.44,z-.01)),Vector((0,.06,z-.03)),205,(fw,fh),str(p));print(i,round(time.time()-t0,1),flush=True)
