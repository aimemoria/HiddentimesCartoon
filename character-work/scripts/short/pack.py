"""every finished cut -> one near-lossless clip in the project folder (survives the machine). pack.py"""
import os,subprocess,sys;sys.path.insert(0,'/root/short');from order import CUTS
D='/mnt/project-files/blender-film/asset-first/short-full-cuts';os.makedirs(D,exist_ok=True)
for c in CUTS:
    o=f'{D}/{c[0]}.mp4'
    if not os.path.exists(o) and all(os.path.exists(f'final/{c[0]}_{k:03d}.png') for k in range(c[3])):
        t=f'/tmp/{c[0]}.mp4';subprocess.run(['nice','ffmpeg','-v','error','-y','-framerate','24','-i',f'final/{c[0]}_%03d.png','-c:v','libx264','-crf','12','-preset','fast','-threads','1','-pix_fmt','yuv444p',t],check=True);subprocess.run(['cp',t,o],check=True);print(c[0],os.path.getsize(o)//1000,'kB',end='; ')
