import sys;sys.path.insert(0,'/root/bl')
from film2 import *;from cams_r2 import *
from bpy_extras.object_utils import world_to_camera_view as wc
blend,out,fr=sys.argv[1:4];S=float(sys.argv[4]) if len(sys.argv)>4 else .11
bpy.ops.wm.open_mainfile(filepath=blend);sc=bpy.context.scene;settings(sc,2400,1000,12);sc.render.threads_mode='FIXED';sc.render.threads=1
for t in fr.split():
    w,f=t.split(':');f=int(f);c=next(c for c,a,b in CUTS if a<=f<b);sc.frame_set(f);setcam(sc.camera,*CAM[c](f));bpy.context.view_layer.update()
    e=[o for o in bpy.data.objects if o.name.startswith(w+'_eye_')];u=sum((wc(sc,sc.camera,o.matrix_world.translation) for o in e),Vector())/2
    sc.render.use_border=True;sc.render.use_crop_to_border=True;sc.render.border_min_x=u.x-S/2.4*1.3;sc.render.border_max_x=u.x+S/2.4*1.3;sc.render.border_min_y=u.y-S;sc.render.border_max_y=u.y+S
    sc.render.filepath=f'{out}_{w}{f}.png';bpy.ops.render.render(write_still=True)
