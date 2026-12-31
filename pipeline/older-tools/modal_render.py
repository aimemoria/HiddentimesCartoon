"""GPU render of a Blender scene on Modal, with a hard cost ceiling. NOT RUN YET: needs the owner's go-ahead and a current look at the Modal usage page.
Benchmark (5 frames):  modal run --env lowwater modal_render.py --blend film.blend --frames 20,60,185,350,515 --width 1920 --height 800 --samples 48
Whole scene:           modal run --env lowwater modal_render.py --blend film.blend --frames 0-531 --width 1920 --height 800 --samples 48 --workers 4 --max-usd 4
Stops by itself: every worker has a time limit, and frames stop being handed out when the estimated cost reaches --max-usd. Finished frames are kept on the volume, so a second run continues."""
import modal,time
USD_PER_HOUR=1.15          # L4 GPU + 4 CPU cores + 16 GB, rounded up. Check modal.com/pricing before a run
image=modal.Image.debian_slim(python_version="3.13").apt_install("libxi6","libxxf86vm1","libxfixes3","libxrender1","libgl1","libegl1","libxkbcommon0","libsm6","libice6").pip_install("bpy==5.3.1","numpy","scipy")
app=modal.App("blender-film",image=image);vol=modal.Volume.from_name("blender-film",create_if_missing=True)
@app.function(gpu="L4",cpu=4,memory=16384,volumes={"/v":vol},timeout=3600,max_containers=4,scaledown_window=10)
def render(blend,scripts,frames,w,h,spp,out):
    import sys,os,bpy;os.makedirs("/tmp/s",exist_ok=True)
    for n,t in scripts.items():open("/tmp/s/"+n,"w").write(t)
    sys.path.insert(0,"/tmp/s");vol.reload();bpy.ops.wm.open_mainfile(filepath="/v/"+blend);from cams import CAM,CUTS;from film import settings,setcam
    sc=bpy.context.scene;settings(sc,w,h,spp);p=bpy.context.preferences.addons["cycles"].preferences;p.compute_device_type="OPTIX";p.get_devices()
    for d in p.devices:d.use=d.type=="OPTIX"
    assert any(d.use for d in p.devices),"no GPU found";sc.cycles.device="GPU";sc.cycles.denoiser="OPTIX";os.makedirs("/v/"+out,exist_ok=True);R=[]
    for f in frames:
        q=f"/v/{out}/{f:04d}.png"
        if os.path.exists(q):continue
        t=time.time();c=next(c for c,a,b in CUTS if a<=f<b);sc.frame_set(f);setcam(sc.camera,*CAM[c](f));sc.render.filepath=q;bpy.ops.render.render(write_still=True);R.append((f,c,round(time.time()-t,2)))
    vol.commit();return R
@app.local_entrypoint()
def main(blend:str,frames:str,width:int=1920,height:int=800,samples:int=48,workers:int=1,max_usd:float=1.0,out:str="frames"):
    import os;F=[]
    for p in frames.split(","):a,_,b=p.partition("-");F+=list(range(int(a),int(b or a)+1))
    with vol.batch_upload(force=True) as u:u.put_file(blend,"/"+os.path.basename(blend))
    S={n:open(os.path.join(os.path.dirname(__file__),"../scripts",n)).read() for n in("cams.py","film.py","pv.py","base.py")}
    spent=0.;done=[];k=8
    for i in range(0,len(F),k*workers):
        part=F[i:i+k*workers];t=time.time();res=list(render.starmap([(os.path.basename(blend),S,part[j::workers],width,height,samples,out) for j in range(workers) if part[j::workers]]));spent+=(time.time()-t)*workers/3600*USD_PER_HOUR
        for r in res:done+=r
        print(f"{len(done)} frames, {sum(x[2] for x in done)/max(1,len(done)):.1f} s a frame, about ${spent:.2f}")
        if spent>=max_usd:print("stopped at the cost limit");break
