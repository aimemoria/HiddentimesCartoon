"""The standard 10-second movement test: the same routine for every character, run again after every change to a body, hand or outfit.
  movement_test.py WHO OUT [--draw PART PARTS THREADS] [--every 2]      WHO = w2 (Will) or i3 (Ina); run from the film folder, with SKILLS=<repo>/.claude/skills
Routine: stand and breathe, walk, stop, look left and right, reach at table height and close the hand, sit down, rest. Recorded and hand-animated clips, so a fault here is the body's fault, not the scene's.
Writes OUT/<who>_perf.npz and test.json (planted feet, rest frames), runs the body and finger checks, and lists every number that changed since the last run in OUT. --draw makes grey pictures, front and side, in a folder named after this body and performance. Exit code 1 = FAULT."""
import sys,os,json,time,argparse,subprocess;sys.path.insert(0,'/root/d7')
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('who');a.add_argument('out');a.add_argument('--draw',nargs=3,type=int);a.add_argument('--every',type=int,default=2);o=a.parse_args()
os.environ.setdefault('PYTHONWARNINGS','ignore');from ground import *;import ual
RF=dict(w2='w2h',i3='i3f').get(o.who,o.who);SC_={'w2':'0.93197','i3':'0.88496'}[o.who];OUT=os.path.abspath(o.out);os.makedirs(OUT,exist_ok=True);PF=f'{OUT}/{o.who}_perf.npz';NF=240
def build():
    R=rig(o.who);A=Act(R,NF,17)
    walk=raw(R,'41_02',303,442);idle=raw(R,'113_21',0,274)
    s0=stretch(idle,np.arange(0,40)*.5);i,j,_=best(R,s0,walk,20,28,8,50);c=follow(s0,walk,i,j,14)                       # stand, then walk
    c=c[0][:i+74],c[1][:i+74];i,j,_=best(R,c,idle,len(c[0])-22,len(c[0])-9,8,120);c=follow(c,idle,i,j,16);stop=i;c=c[0][:128],c[1][:128]
    sit=ual.clip(R,'Sitting_Enter')[:2];si=ual.clip(R,'Sitting_Idle_Loop')[:2];n=170                                       # sit at 7 s
    t=np.clip((np.arange(NF-n+14))*.72,0,len(sit[0])-1.01);s=stretch(sit,t);u=ss((np.arange(len(t))-36)/14.);b=stretch(si,(np.arange(len(t))*.45)%(len(si[0])-1.01));s=slerp(s[0],b[0],u[:,None]),s[1]*(1-u[:,None])+b[1]*u[:,None]
    hold=np.minimum(np.arange(n+7)-0,127);tail=127+0*hold;c=(np.concatenate([c[0],np.repeat(c[0][-1:],n+7-128,0)]),np.concatenate([c[1],np.repeat(c[1][-1:],n+7-128,0)]))
    sp=place(s[0],s[1],c[1][-1][:2],yaw(c[0])[-1],0);L,r=join(c,sp,14);L,r=L[:NF],r[:NF];assert len(L)==NF,len(L)
    con=contacts(R,L,r,vt=.36);con={q:[list(x[:2]) for x in v] for q,v in con.items() if q in('Left','Right')}
    for q in con:
        con[q]=[x for x in con[q] if x[1]-x[0]>3 and x[0]<stop+6] or [[0,20]]
        con[q][-1][1]=max(con[q][-1][1],NF-1)                                                                               # after the last step both feet stay where they are
        if con[q][0][0]<12:con[q][0][0]=0
    L,info,r=lockfeet2(R,L,r,{q:[tuple(x) for x in v] for q,v in con.items()});L=flattoes(R,L,r);L=ground(R,L,r)
    L,_,_=A.breathe(L,np.full(NF,.32),np.ones(NF))
    D,P=R.fk(L,r);Z=rz(gf(yaw(L),4));h=P[:,R.i['Head']];side=A.spl([(0,0),(stop+4,0),(stop+16,1),(stop+26,1),(stop+42,-1),(stop+50,-1),(stop+62,0),(NF,0)],2);tgt=h+np.einsum('fij,fj->fi',Z,np.stack([side*1.3,-np.full(NF,1.5),-.12+0*side],1));L=A.look(L,r,tgt,A.spl([(0,0),(stop,0),(stop+10,1),(NF,1)],3))
    k=A.spl([(0,0),(128,0),(148,1),(158,1),(174,0),(NF,0)],2);L=A.pitch(L,'Spine1',.10*k);D,P=R.fk(L,r);H=R.i['RightHand'];sh=P[:,R.i['RightArm']];ln=np.linalg.norm(R.h[R.i['RightForeArm']]-R.h[R.i['RightArm']])+np.linalg.norm(R.h[H]-R.h[R.i['RightForeArm']])
    f=np.einsum('fij,j->fi',Z,np.array([.05,-.98,-.05]));n_=np.einsum('fij,j->fi',Z,np.array([.92,.05,-.30]));Rm=handrot(R,'Right',f,n_);t=sh+np.einsum('fij,j->fi',Z,np.array([.10,-.80,-.52]))*ln*.93;pole=np.einsum('fij,j->fi',Z,np.array([-.25,.35,-1.]));L,_=A.arm(L,r,'Right',t,Rm,pole,k)
    cl=A.spl([(0,0),(144,0),(152,1),(160,1),(170,0),(NF,0)],1.5)[:,None];L=A.fingers(L,'Right',LIMP*(1-cl)+WRAP*cl,.25+.55*cl[:,0],seed=61);L=A.fingers(L,'Left',LIMP,.25,seed=71)
    np.savez(PF,L=L,r=r);json.dump(dict(NF=NF,contacts={'x':con},rest=[[20,140],[190,240]],stop=int(stop)),open(f'{OUT}/test.json','w'));return con
def draw(i,n,th):
    import hashlib;q_=hashlib.sha256()                                                                                       # pictures belong to one body and one performance: any change starts a new picture folder
    for p in(PF,f'/root/d7/{RF}_rig.npz',f'/root/d7/{RF}_actor.blend'):q_.update(open(p,'rb').read())
    PIC=f'{OUT}/pictures_{o.who}_{q_.hexdigest()[:8]}';os.makedirs(PIC,exist_ok=True)
    import bpy,drive;from mathutils import Vector;real=np.load
    drive.np.load=lambda p,*x,**k:real(PF if str(p).endswith(f'/{o.who}_perf.npz') else p,*x,**k)                          # same skeleton code as the film, other performance
    bpy.ops.wm.open_mainfile(filepath=f'/root/d7/{RF}_actor.blend');sc=bpy.context.scene;A=next(x for x in bpy.data.objects if x.type=='ARMATURE');R,D,P,dn,T=drive.apply(A,o.who);A.hide_render=True
    for q in list(bpy.data.objects):
        if q.type in('LIGHT','CAMERA'):bpy.data.objects.remove(q);continue
        if q.type=='MESH' and q.name.split('.')[0]!='skirt':q.scale=(R.k,)*3
        if q.type=='CURVES' or q.name.split('.')[0] in('petticoat','collider','shawl','laybody') or q.name.startswith('fringe'):q.hide_render=True
    from film import settings;settings(sc,384,432,4,False);m=bpy.data.materials.new('clay');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.5,.5,1)
    for l in sc.view_layers:l.material_override=m
    sc.cycles.max_bounces=1;sc.render.use_simplify=True;sc.render.simplify_subdivision_render=0;sc.render.threads_mode='FIXED';sc.render.threads=th;bpy.ops.mesh.primitive_plane_add(size=30)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5;s=bpy.data.lights.new('s','SUN');s.energy=2.5;s.angle=.3;so=bpy.data.objects.new('s',s);sc.collection.objects.link(so);so.rotation_euler=(.7,.3,.4)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.sensor_fit='VERTICAL';cam.data.angle_y=.62;c=gf(P[:,0],12,axis=0,mode='nearest');y=yaw(real(PF)['L'])[60];fw=np.array([np.sin(y),-np.cos(y),0]);sd=np.array([np.cos(y),np.sin(y),0])
    J=[(f,v) for f in range(0,NF,o.every) for v in('front','side')][i::n];t0=time.time()
    for f,v in J:
        p=f'{PIC}/{v}_{f:04d}.png'
        if os.path.exists(p):continue
        sc.frame_set(f);t=Vector((c[f][0],c[f][1],.88));e=t+Vector(((fw*.94+sd*.34) if v=='front' else -sd)*3.6)+Vector((0,0,.25));cam.location=e;cam.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();sc.render.filepath=p+f'.{i}.tmp.png';bpy.ops.render.render(write_still=True);os.rename(sc.render.filepath,p)
    print('drawn',len(J),'pictures in',round(time.time()-t0),'s in',PIC)
if o.draw:draw(*o.draw);sys.exit()
con=build();K=next((p for p in(os.environ.get('SKILLS',''),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../.claude/skills')) if p and os.path.isdir(p)),None)
if not K:sys.exit('set SKILLS to the .claude/skills folder of the repository, for the checks')
sys.path[:0]=[f'{K}/hiddentimes-quality-control/scripts',f'{K}/hiddentimes-hands/scripts'];import check_body,check_fingers
z=np.load(f'/root/d7/{RF}_rig.npz');d=np.load(PF);g=check_body.check(z,d,dict(contacts={'x':con}),'x',float(SC_));q=check_fingers.check(z,d,[(20,140),(190,240)]);F=[x for x in g['findings']]+[dict(check='fingers',level=l,what=m) for l,m in q[0]]
print(o.who,'FAULT' if any(x['level']=='FAULT' for x in F) else 'LOOK' if F else 'PASS')
for x in F:print('  ',x)
def flat(x,p=''):return {k:v for q in(x.items() if isinstance(x,dict) else enumerate(x)) for k,v in flat(q[1],f'{p}{q[0]} ').items()} if isinstance(x,(dict,list,tuple)) else {p.strip():x}
new=json.loads(json.dumps({k:v for k,v in g.items() if k!='findings'},default=float));rp=f'{OUT}/{o.who}_result.json'
if os.path.exists(rp):                                                                                                      # what changed since the last run in this folder
    A_,B_=flat(json.load(open(rp))['numbers']),flat(new);ch=[(k,A_.get(k),v) for k,v in B_.items() if A_.get(k)!=v];print('  changed since the last run:',ch or 'nothing')
json.dump(dict(who=o.who,findings=F,numbers=new,fingers=q[1]),open(rp,'w'),default=float,indent=1)
sys.exit(any(x['level']=='FAULT' for x in F))
