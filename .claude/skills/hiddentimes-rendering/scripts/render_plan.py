#!/usr/bin/env python3
"""How long will it take, what is missing, what would it cost? Reads the times.txt that render.py writes (frame shot seconds).
  render_plan.py OUTDIR --frames 708 [--workers 2] [--film-seconds 600 --fps 24] [--rate 0.80 --speedup 6]
--rate/--speedup: dollars per GPU hour and measured speed-up. Never guess the speed-up: run the 3-frame test first."""
import argparse,os,re
import numpy as np
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('out');a.add_argument('--frames',type=int,required=True);a.add_argument('--workers',type=int,default=2);a.add_argument('--film-seconds',type=float);a.add_argument('--fps',type=float,default=24);a.add_argument('--rate',type=float);a.add_argument('--speedup',type=float);o=a.parse_args()
    T={}
    for l in open(o.out+'/times.txt'):
        q=l.split()
        if len(q)==3:T.setdefault(q[1],[]).append(float(q[2]))
    al=np.array([x for v in T.values() for x in v]);have={int(m[1]) for f in os.listdir(o.out) if (m:=re.fullmatch(r'(\d+)\.png',f))};miss=[f for f in range(o.frames) if f not in have];sm=[f for f in have if os.path.getsize(f'{o.out}/{f:04d}.png')<2000]
    print(f'{len(have)} of {o.frames} frames done, average {al.mean():.1f} s a frame'+(f', SUSPECT small files: {sorted(sm)[:9]}' if sm else ''))
    for k,v in sorted(T.items(),key=lambda x:-np.mean(x[1])):print(f'  {k:14} {np.mean(v):6.1f} s a frame ({len(v)} frames)')
    print(f'left: {len(miss)} frames, about {len(miss)*al.mean()/o.workers/3600:.1f} h with {o.workers} renderers at once'+('' if len(al)>=8 else ' (few samples: rough)'))
    if o.film_seconds:
        n=o.film_seconds*o.fps;h=n*al.mean()/3600;print(f'a film of {o.film_seconds/60:.0f} min: {n:.0f} frames, {h:.0f} machine hours, {h/o.workers:.0f} h with {o.workers} renderers')
        if o.rate and o.speedup:print(f'  on a rented GPU {o.speedup}x as fast at ${o.rate}/h: {h/o.speedup:.1f} h, ${h/o.speedup*o.rate:.2f}. Needs the owner\'s approval')
