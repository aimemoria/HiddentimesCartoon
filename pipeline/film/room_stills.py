"""Pictures of the empty room from several angles, to approve a set before anyone acts in it.
  room_stills.py OUT [--anchor X,Y,Z] [--size 960x540] [--samples 8] [--frame 0] [--only corner,reverse,...] [--hide cup]
corner = three-quarter view, reverse = the opposite corner, anchor = close on the object that names the room, walk = five steps through it at eye height. People and what they carry (--hide) are hidden, the light is the film's own."""
import sys,time,argparse;sys.path.insert(0,'/root/d7')
a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('out');a.add_argument('--anchor',default='0,0,.8');a.add_argument('--size',default='960x540');a.add_argument('--samples',type=int,default=8);a.add_argument('--frame',type=int,default=0);a.add_argument('--only');a.add_argument('--hide',default='cup');o=a.parse_args()
import film;from film import *
bpy.ops.wm.open_mainfile(filepath=os.environ.get('FILM','/root/d7/film.blend'));sc=bpy.context.scene;w,h=map(int,o.size.split('x'));settings(sc,w,h,o.samples,False);os.makedirs(o.out,exist_ok=True)
bpy.context.view_layer.update();fl=bpy.data.objects['floor'];b=np.array([fl.matrix_world@Vector(c) for c in fl.bound_box])
wall=[x for x in bpy.data.objects if x.name.startswith('wall')];C=np.array([w_.matrix_world@Vector(c) for w_ in wall for c in w_.bound_box]) if wall else b
lo,hi=np.maximum(b.min(0),C.min(0))[:2]+.45,np.minimum(b.max(0),C.max(0))[:2]-.45
for q in bpy.data.objects:
    if 'who' in q or q.name.startswith(('w2_','i3_')) or(q.parent and q.parent.name in o.hide.split(',')):q.hide_render=True
L=bpy.data.lights.new('still_fill','AREA');L.energy=18;L.size=2.;K=bpy.data.objects.new('still_fill',L);sc.collection.objects.link(K);K.location=((lo+hi)/2).tolist()+[2.3]     # the per-shot key lights belong to the actors, so an even soft fill stands in
A=np.array([float(x) for x in o.anchor.split(',')]);c=np.r_[(lo+hi)/2,.95]
V=dict(corner=((hi[0],lo[1],1.65),c,62),reverse=((lo[0],hi[1],1.65),c,62),anchor=(tuple(A+[.75,-.75,.45]),A,34))
for i,u in enumerate(np.linspace(0,1,5)):e=np.r_[np.array([hi[0]-.2,lo[1]+.3])*(1-u)+np.array([hi[0]-.4,hi[1]-.3])*u,1.6];V[f'walk{i+1}']=(tuple(e),np.r_[c[:2],1.05],56)
sys.path.insert(0,'/root/v7');cam=sc.camera;cam.data.dof.use_dof=False;cam.data.sensor_fit='VERTICAL'
for n,(e,t,fov) in V.items():
    if o.only and not n.startswith(tuple(o.only.split(','))):continue
    t0=time.time();sc.frame_set(o.frame);cam.location=e;cam.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();cam.data.angle_y=math.radians(fov);sc.render.filepath=f'{o.out}/room_{n}.png';bpy.ops.render.render(write_still=True);print('ROOM',n,np.round(e,2).tolist(),round(time.time()-t0,1),'s')
