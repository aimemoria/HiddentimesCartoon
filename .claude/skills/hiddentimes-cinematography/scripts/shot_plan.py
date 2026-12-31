#!/usr/bin/env python3
"""The shot plan form. No shot is animated until every field is filled and agrees with the film script.
  shot_plan.py new plan.json --film film.py --frames 708      writes the form, with names, seconds, lens and camera move already filled in from SHOTS
  shot_plan.py check plan.json [--film film.py --frames 708]  finds empty fields, lines too long for their shot, and plans that disagree with the film
For a scene that has no film script yet, write the shots by hand with the same fields. Write "none" where there is no spoken line. Exit code 1 = FAULT."""
import argparse,json,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_cuts import load
FIELDS=dict(name='',size='extreme wide, wide, full, medium, close or extreme close',angle='eye level, low, high, over the shoulder, from above, from the side',lens='vertical angle in degrees',camera='still, or the move and its reason',seconds='',who='who is seen',action='what the body does, first to last',line='exact words, or none',feels='what the person feels',hides='what they try not to show, or nothing',new='what the viewer learns here')
SIZES=('extreme wide','wide','full','medium','close','extreme close');BLANK=('','?','todo','tbd','...')
def form(S,fps=24):
    out=[]
    for s in S:
        v=float(np.linalg.norm(np.subtract(s[4],s[3])));r={k:'' for k in FIELDS};r.update(name=s[0],lens=s[7],seconds=round((s[2]-s[1])/fps,2),camera='still' if v<.03 else f'moves {v:.2f} m: ');out.append(r)
    return out
def number(x,lo,hi):
    try:return lo<float(x)<hi
    except(ValueError,TypeError):return False
def check(P,S=None,fps=24):
    out=[] if P else [('FAULT','the plan has no shots')]
    for i,r in enumerate(P):
        n=r.get('name') or f'shot {i+1}';miss=[k for k in FIELDS if str(r.get(k,'')).strip().lower() in BLANK or str(r.get(k,'')).rstrip().endswith(':')]
        if miss:out.append(('FAULT',f'{n}: not filled in: '+', '.join(miss)))
        if r.get('size') and not str(r['size']).lower().startswith(SIZES):out.append(('FAULT',f"{n}: size '{r['size']}' is not one of {', '.join(SIZES)}"))
        for k,lo,hi in(('seconds',0,600),('lens',0,180)):
            if k not in miss and not number(r[k],lo,hi):out.append(('FAULT',f'{n}: {k} {r[k]!r} is not a number between {lo} and {hi}'))
        if not number(r.get('seconds'),0,600):continue
        sec=float(r['seconds'])
        w=len(str(r.get('line','')).split()) if str(r.get('line','')).lower()!='none' else 0
        if w/sec>3.2:out.append(('FAULT',f'{n}: {w} words in {sec:.1f} s cannot be spoken naturally'))
        elif w/sec>2.6:out.append(('LOOK',f'{n}: {w} words in {sec:.1f} s is fast for a quiet scene'))
    same=[k for k in('feels','new') if len(P)>3 and len({str(r.get(k)).lower() for r in P})<len(P)/2]
    if same and not any('not filled' in x[1] for x in out):out.append(('LOOK',f"most shots share the same {' and '.join(same)}: does each one have its own job?"))
    if S:
        a,b=[r.get('name') for r in P],[s[0] for s in S]
        if a!=b:out.append(('FAULT',f'plan and film list different shots: {sorted(set(a)^set(b)) or "same names, other order"}'))
        for r in P:
            s=next((s for s in S if s[0]==r.get('name')),None)
            if s:
                for k,v,tol in(('seconds',(s[2]-s[1])/fps,.05),('lens',s[7],.5)):
                    try:
                        if abs(float(r[k])-v)>tol:out.append(('FAULT',f"{r['name']}: plan says {k} {r[k]}, film has {v:.2f}"))
                    except(KeyError,ValueError,TypeError):pass
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('do',choices=['new','check']);a.add_argument('plan');a.add_argument('--film');a.add_argument('--frames',type=int);a.add_argument('--fps',type=float,default=24);o=a.parse_args();S=load(o.film,o.frames) if o.film else None;p=Path(o.plan)
    if o.do=='new':
        if p.exists():sys.exit(f'{p} exists already, it is not overwritten')
        if not S:sys.exit('give --film and --frames')
        p.write_text(json.dumps(dict(help=FIELDS,shots=form(S,o.fps)),indent=1,ensure_ascii=False)+'\n');print('wrote',p,len(S),'shots');sys.exit()
    r=check(json.loads(p.read_text())['shots'],S,o.fps);bad=any(x[0]=='FAULT' for x in r);print('FAULT: do not animate yet' if bad else 'LOOK' if r else 'PASS: ready to animate')
    for x in r:print(' ',*x)
    sys.exit(bad)
