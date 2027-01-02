# resumable frame renderer: render.py outdir W H SPP part parts threads ["frames"]
import sys,time;sys.path.insert(0,'/root/s3');from film import *
out,w,h,spp,i,n,th=sys.argv[1],*map(int,sys.argv[2:8]);bpy.ops.wm.open_mainfile(filepath=__import__('os').environ.get('FILM','/root/s3/film.blend'));sc=bpy.context.scene;settings(sc,w,h,spp,not os.environ.get('NOBLUR'));sc.render.threads_mode='FIXED';sc.render.threads=th;os.makedirs(out,exist_ok=True);live(sc)
F=list(map(int,sys.argv[8].split())) if len(sys.argv)>8 else list(range(NF))
for f in F[i::n]:
    p=f'{out}/{f:04d}.png'
    if os.path.exists(p):continue
    t=time.time();sc.render.motion_blur_position='START' if any(f==q[1] for q in SHOTS) else 'CENTER';sc.frame_set(f);sc.render.filepath=p+f'.{i}.tmp.png';bpy.ops.render.render(write_still=True);os.rename(sc.render.filepath,p);open(f'{out}/times.txt','a').write(f'{f} {SHOTS[shot_at(f)][0]} {time.time()-t:.2f}\n')
