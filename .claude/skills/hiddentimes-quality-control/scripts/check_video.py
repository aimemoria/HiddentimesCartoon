#!/usr/bin/env python3
"""Technical check of a finished clip with ffmpeg only.   check_video.py clip.mp4 [--size 1920x1080] [--fps 24] [--lufs -15.5] [--cuts 104,160,...]
Finds: wrong size or frame rate, black or frozen stretches, one-frame flashes and unplanned jumps, sound length, loudness, clipping, dead silence.
It cannot judge acting, beauty or whether a sound feels right: those stay with a person. Exit code 1 = FAULT."""
import argparse,json,re,subprocess,sys
import numpy as np
def sh(*a,**k):return subprocess.run(a,capture_output=True,**k)
def check(p,size=None,fps=24,lufs=None,cuts=None):
    out=[];say=lambda l,m:out.append((l,m));j=json.loads(sh('ffprobe','-v','error','-show_streams','-show_format','-of','json',p).stdout or '{}');st=j.get('streams',[]);v=next((s for s in st if s['codec_type']=='video'),None);a=next((s for s in st if s['codec_type']=='audio'),None)
    if not v:return [('FAULT','no picture stream')],{}
    n,d=map(int,v['avg_frame_rate'].split('/'));r=n/max(d,1);dur=float(j['format']['duration']);m=dict(size=f"{v['width']}x{v['height']}",fps=round(r,3),seconds=round(dur,2))
    if size and m['size']!=size:say('FAULT',f"size is {m['size']}, wanted {size}")
    if abs(r-fps)>.05:say('FAULT',f'{r:.2f} pictures a second, wanted {fps}')
    if v.get('pix_fmt')!='yuv420p':say('LOOK',f"pixel format {v.get('pix_fmt')}: phones want yuv420p")
    w,h=160,90;raw=sh('ffmpeg','-v','error','-i',p,'-vf',f'scale={w}:{h},format=gray','-f','rawvideo','-').stdout;G=np.frombuffer(raw,np.uint8)[:len(raw)//(w*h)*w*h].reshape(-1,h,w).astype(np.int16);m['frames']=len(G);mean=G.mean((1,2))
    def runs(b):
        e=np.diff(np.r_[0,b.astype(int),0]);return list(zip(np.where(e==1)[0],np.where(e==-1)[0]-1))
    for x,y in runs(mean<4):
        if x>int(.6*r) and y<len(G)-int(1.2*r):say('FAULT',f'black picture, frames {x} to {y}')
    if len(G)>2:
        df=np.abs(np.diff(G,axis=0)).mean((1,2))
        for x,y in runs((df<.02)&(mean[1:]>4)):
            if y-x>=int(.75*r):say('FAULT',f'picture stands still for {(y-x+1)/r:.1f} s, frames {x} to {y+1}')
        g2=np.abs(G[2:]-G[:-2]).mean((1,2));fl=[i+1 for i in range(len(g2)) if min(df[i],df[i+1])>6 and g2[i]<.35*min(df[i],df[i+1])]
        if fl:say('FAULT',f'one-frame flash at {fl[:5]}')
        jumps=[int(i)+1 for i in np.where(df>14)[0] if df[i]>4*np.median(df[max(0,i-12):i+13])];m['cuts_found']=jumps
        if cuts is not None:
            bad=[x for x in jumps if min((abs(x-c) for c in cuts),default=99)>1]
            if bad:say('FAULT',f'picture jumps where no cut is planned: {bad[:8]}')
    if not a:say('LOOK','no sound')
    else:
        q=np.frombuffer(sh('ffmpeg','-v','error','-i',p,'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','-').stdout,np.float32);m['sound_seconds']=round(len(q)/16000,2)
        if abs(len(q)/16000-len(G)/r)>.5:say('LOOK',f'sound is {len(q)/16000-len(G)/r:+.1f} s longer than the picture')
        e=sh('ffmpeg','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-').stderr.decode();I=re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS',e);T=re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS',e);L,tp=float(I[-1]),float(T[-1]);m.update(loudness=L,true_peak=tp)
        if tp>-1:say('FAULT',f'peaks at {tp} dBFS: keep it at -1 or lower')
        if lufs is not None and abs(L-lufs)>1.5:say('FAULT',f'loudness {L} LUFS, wanted {lufs}')
        k=1600;z=np.sqrt((q[:len(q)//k*k].reshape(-1,k)**2).mean(1)) if len(q)>=k else np.zeros(1)
        for x,y in runs(z<1e-5):
            if y-x>=5 and y<len(z)-8:say('LOOK',f'complete digital silence from {x/10:.1f} to {(y+1)/10:.1f} s: planned?')
    return out,m
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('video');a.add_argument('--size');a.add_argument('--fps',type=float,default=24);a.add_argument('--lufs',type=float);a.add_argument('--cuts');o=a.parse_args();r,m=check(o.video,o.size,o.fps,o.lufs,[int(x) for x in o.cuts.split(',')] if o.cuts else None);bad=any(x[0]=='FAULT' for x in r);print('FAULT' if bad else 'LOOK' if r else 'PASS',json.dumps(m))
    for x in r:print(' ',*x)
    sys.exit(bad)
