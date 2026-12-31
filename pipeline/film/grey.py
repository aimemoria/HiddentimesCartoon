"""Grey draft: the real scene, cameras, movement and faces in one plain material. No colour, hair strands or cloth thickness, so it is quick.
  grey.py OUT PART PARTS THREADS ["frames"] [every]      run from the film folder; skips finished frames, logs seconds in times.txt
Approve movement, framing and timing on this before anything is drawn in colour. It cannot judge skin, hair, light or fabric."""
import sys,time;sys.path.insert(0,'/root/d7');from film import *
def clay(sc):
    m=bpy.data.materials.new('clay');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.5,.5,.5,1);b.inputs['Roughness'].default_value=.8
    for l in sc.view_layers:l.material_override=m
    for o in bpy.data.objects:
        if o.type=='CURVES' or o.name in('glass','rain'):o.hide_render=True     # strands are slow; grey glass and rain would hide the room
        for q in o.modifiers:
            if q.type=='SOLIDIFY':q.show_render=False
    sc.cycles.max_bounces=1;sc.render.use_simplify=True;sc.render.simplify_subdivision_render=0
if __name__=='__main__':
    out,i,n,th=sys.argv[1],*map(int,sys.argv[2:5]);every=int(sys.argv[6]) if len(sys.argv)>6 else 1
    F=list(map(int,sys.argv[5].split())) if len(sys.argv)>5 and sys.argv[5] else list(range(0,NF,every))
    bpy.ops.wm.open_mainfile(filepath=os.environ.get('FILM','/root/d7/film.blend'));sc=bpy.context.scene;settings(sc,512,288,4,False);sc.render.threads_mode='FIXED';sc.render.threads=th;os.makedirs(out,exist_ok=True);live(sc);clay(sc)
    for f in F[i::n]:
        p=f'{out}/{f:04d}.png'
        if os.path.exists(p):continue
        t=time.time();sc.frame_set(f);sc.render.filepath=p+f'.{i}.tmp.png';bpy.ops.render.render(write_still=True);os.rename(sc.render.filepath,p);open(f'{out}/times.txt','a').write(f'{f} {SHOTS[shot_at(f)][0]} {time.time()-t:.2f}\n')
