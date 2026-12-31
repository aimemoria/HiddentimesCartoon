#!/usr/bin/env python3
"""Is each contact heard on its frame, and is the mix at the right level?
  check_sound.py mix.wav report.json [--lufs -15.5] [--hits cup,step-hard,wood-crack,knock]
report.json comes from mix.py: events with sound, frame, time (seconds in the mix). For every sharp hit it looks for the steepest rise within 4 frames.
More than 1 frame off (42 ms) where the hit stands clear of other sounds = FAULT; hits buried under a voice or a longer sound are listed, not judged.
On a full mix this is weaker than sync.py on the separate effects stem: use sync.py when the stems exist. Exit code 1 = FAULT."""
import argparse,json,sys
import numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import butter,sosfilt
def check(x,sr,ev,lufs=None,hits=('cup','step-hard','wood-crack','knock')):
    x=x if x.ndim==2 else x[:,None];out=[];dur=len(x)/sr;L=pl.Meter(sr).integrated_loudness(x);tp=20*np.log10(max(np.abs(x).max(),1e-9));m=dict(seconds=round(dur,2),loudness=round(float(L),1),peak=round(float(tp),1),hits=0,clear=0)
    if tp>-1:out.append(('FAULT',f'peak {tp:.1f} dBFS, keep it at -1 or lower'))
    if lufs is not None and abs(L-lufs)>1.5:out.append(('FAULT',f'loudness {L:.1f} LUFS, wanted {lufs}'))
    y=sosfilt(butter(2,400,'high',fs=sr,output='sos'),x.mean(1).astype(float));h=sr//500;e=np.sqrt(np.convolve(y**2,np.ones(sr//200)/(sr//200),'same'))[::h];w=int(4/24*500)
    for v in ev:
        t=v['time']
        if t>dur:out.append(('FAULT',f"{v['sound']} at {t:.2f} s lies after the end"));continue
        if not v['sound'].split()[0].startswith(tuple(hits)):continue
        m['hits']+=1;c=int(t*500);a=max(1,c-w);b=min(c+w,len(e)-5);d=e[a+5:b+5]-e[a:b] if b>a else e[:0]
        if not len(d):continue
        i=int(d.argmax());o=(a+i+4-c)/500*24;clear=d[i]>2.5*np.median(e[max(0,c-3*w):c+3*w])
        if any(u is not v and abs(u['time']-t)<4/24 and abs(u['time']-t)>1/48 for u in ev if not u['sound'].startswith(('cloth','skirt','breath','sip'))):clear=False
        m['clear']+=bool(clear)
        if clear and abs(o)>1.25:out.append(('FAULT',f"{v['sound']} at frame {v['frame']} is heard {o:+.1f} frames off"))
    return out,m
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('wav');a.add_argument('report');a.add_argument('--lufs',type=float);a.add_argument('--hits');o=a.parse_args();x,sr=sf.read(o.wav);k={'hits':tuple(o.hits.split(','))} if o.hits else {};r,m=check(x,sr,json.load(open(o.report))['events'],o.lufs,**k);bad=any(q[0]=='FAULT' for q in r);print('FAULT' if bad else 'PASS',m)
    for q in r:print(' ',*q)
    sys.exit(bad)
