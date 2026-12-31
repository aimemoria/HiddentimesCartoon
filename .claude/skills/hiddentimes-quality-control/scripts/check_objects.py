#!/usr/bin/env python3
"""Nothing moves, jumps or vanishes without a cause.
  check_objects.py props.npz --allow mug=0-172,376-472 [--allow lamp=] [--max-step 0.06]
Each named key holds a position per frame (frames x 3, metres). --allow gives the frames in which a hand or the ground is allowed to move it;
an empty list means it must never move. A key that is missing or not finite counts as vanished. Exit code 1 = FAULT."""
import argparse,sys
import numpy as np
def check(z,allow,step=.06,eps=2e-4):
    out=[]
    for k,iv in allow.items():
        if k not in z:out.append((k,'has no record: it would vanish'));continue
        p=np.asarray(z[k],float)
        if p.ndim!=2:out.append((k,'is not a position per frame'));continue
        if not np.isfinite(p).all():out.append((k,f'has no position in frame {int(np.where(~np.isfinite(p).all(1))[0][0])}'));continue
        d=np.linalg.norm(np.diff(p,axis=0),axis=1);ok=np.zeros(len(d),bool)
        for a,b in iv:ok[max(a-1,0):b]=True   # step i leads from frame i to i+1: the last allowed step arrives at b
        m=np.where((d>eps)&~ok)[0]
        if len(m):out.append((k,f'moves by itself in {len(m)} frames, first at {m[0]+1}, up to {d[m].max()*1000:.1f} mm a frame'))
        i=int(d.argmax()) if len(d) else 0;nb=np.r_[d[max(0,i-3):i],d[i+1:i+4]]
        if len(d) and d[i]>step and d[i]>3*max(np.median(nb),1e-3):out.append((k,f'jumps {d.max()*1000:.0f} mm in one frame at {int(d.argmax())+1}'))
    return out
def windows(s):k,v=s.split('=');return k,[tuple(map(int,x.split('-'))) for x in v.split(',') if x]
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('props');a.add_argument('--allow',action='append',required=True);a.add_argument('--max-step',type=float,default=.06);o=a.parse_args();r=check(np.load(o.props),dict(windows(x) for x in o.allow),o.max_step);print('FAULT' if r else 'PASS')
    for x in r:print('  FAULT',*x)
    sys.exit(bool(r))
