#!/usr/bin/env python3
"""Does a face stay alive in every second, silent ones too?   check_face.py FACE.npz [--limit 36]
FACE.npz from faces.py/life.py: names (muscle shapes), vals (shapes x frames, 0..1). 24 fps. Blinks and gaze do not count as muscle life.
Exit code 1 = FAULT. Limit 36 frames (1.5 s) was set so the rejected draft fails and the newest scene passes."""
import argparse,sys
import numpy as np
def check(names,V,limit=36):
    n=[str(x) for x in names];F=V.shape[1];out=[];M=V[[i for i,k in enumerate(n) if not k.startswith(('eyeBlink','eyeLook'))]]
    v=np.abs(np.diff(M,axis=1)).sum(0);q=np.convolve(v,np.ones(12)/12,'same');run=best=at=0
    for f,x in enumerate(q):
        run=run+1 if x<.035 else 0
        if run>best:best,at=run,f
    if best>limit:out.append(('FAULT',f'face muscles hold still for {best/24:.1f} s (frames {at-best+1} to {at})'))
    if v.max()>2.5:out.append(('LOOK',f'expression jumps {v.max():.1f} in one frame at {int(v.argmax())}'))
    b=[i for i,k in enumerate(n) if k.startswith('eyeBlink')];gap=blinks=None
    if b:
        c=V[b].mean(0)>.5;s=np.where(np.diff(c.astype(int))==1)[0]+1;blinks=len(s);e=np.r_[0,s,F];gap=int(np.diff(e).max())
        d=np.diff(s)
        if len(d)>=5 and d.std()/d.mean()<.12:out.append(('FAULT',f'blinks repeat like a clock, every {d.mean()/24:.1f} s'))
        if gap>240:out.append(('LOOK',f'no blink for {gap/24:.0f} s'))
    if V.max()>1.6:out.append(('LOOK',f'{n[int(V.max(1).argmax())]} reaches {V.max():.2f}, check for a distorted face'))
    return out,dict(longest_still_frames=best,ends=at,blinks=blinks,longest_blink_gap=gap,mean_change=round(float(v.mean()),3))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('face');a.add_argument('--limit',type=int,default=36);o=a.parse_args();z=np.load(o.face);r,m=check(z['names'],z['vals'],o.limit);bad=any(x[0]=='FAULT' for x in r);print('FAULT' if bad else 'LOOK' if r else 'PASS',m)
    for x in r:print(' ',*x)
    sys.exit(bad)
