# close look at the cup and the hands: close.py frame out dx dy dz fov
from film import *
bpy.ops.wm.open_mainfile(filepath=__import__('os').environ.get('FILM','/root/s3/film.blend'));sc=bpy.context.scene;settings(sc,640,480,16,False);sc.render.threads_mode='FIXED';sc.render.threads=3;live(sc);import film
for a in sys.argv[1:]:
    f,x,y,z,fv=a.split(',');f=int(f)
    def cam_(c,_f,p=(float(x),float(y),float(z)),fv=float(fv)):
        e=np.load('/root/s3/props.npz')['mug'][f]+[0,0,.05];c.location=e+np.array(p);c.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler();c.data.sensor_fit='VERTICAL';c.data.angle_y=math.radians(fv);c.data.dof.use_dof=False
    film.setcam=cam_;sc.frame_set(f);sc.render.filepath=f'/tmp/cl_{f}_{x}.png';bpy.ops.render.render(write_still=True)
