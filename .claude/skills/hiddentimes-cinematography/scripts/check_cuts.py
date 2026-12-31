#!/usr/bin/env python3
"""Reads the SHOTS list of a film script and checks the plan before drawing.
  check_cuts.py film.py --frames 708 [--line X1,Y1,X2,Y2] [--fps 24]
SHOTS row: (name, first, last, camera start, camera end, target start, target end, fov, ...). --line: floor positions of the two people talking.
Checks gaps and overlaps, very short or long shots, near-identical neighbours (jump cuts), camera drift speed, and cameras that cross the line between the two people. Exit code 1 = FAULT."""
import argparse,re,sys
import numpy as np
def load(p,NF):return eval(re.search(r'SHOTS=(\[.*?\n\])',open(p).read(),re.S)[1],{'__builtins__':{},'NF':NF})
def check(S,NF,line=None,fps=24):
    out=[]
    if S[0][1]!=0 or S[-1][2]!=NF:out.append(('FAULT',f'shots cover {S[0][1]} to {S[-1][2]}, film has 0 to {NF}'))
    side=[]
    for i,s in enumerate(S):
        n,a,b=s[:3];e0,e1,t0,t1=(np.array(x,float) for x in s[3:7]);sec=(b-a)/fps
        if i and S[i-1][2]!=a:out.append(('FAULT',f'{S[i-1][0]} ends at {S[i-1][2]} but {n} starts at {a}'))
        if sec<1:out.append(('LOOK',f'{n} lasts {sec:.1f} s: too short to read?'))
        if sec>7:out.append(('LOOK',f'{n} lasts {sec:.1f} s: does something change in it?'))
        if np.linalg.norm(e1-e0)/max(sec,.1)>.6:out.append(('LOOK',f'{n}: camera travels {np.linalg.norm(e1-e0)/sec:.1f} m a second'))
        if i:
            q=S[i-1];u=np.array(q[6],float)-np.array(q[4],float);w=t0-e0;ang=np.degrees(np.arccos(np.clip(u@w/np.linalg.norm(u)/np.linalg.norm(w),-1,1)));k=np.tan(np.radians(q[7]/2))*np.linalg.norm(u)/(np.tan(np.radians(s[7]/2))*np.linalg.norm(w))
            if ang<20 and .75<k<1.33:out.append(('LOOK',f'{q[0]} to {n}: nearly the same view ({ang:.0f} deg apart), reads as a jump'))
        if line:x1,y1,x2,y2=line;side.append((n,float(np.sign((x2-x1)*(e0[1]-y1)-(y2-y1)*(e0[0]-x1)))))
    if side:
        m=np.sign(sum(x for _,x in side)) or 1;bad=[n for n,x in side if x!=m]
        if bad:out.append(('LOOK','camera crosses the line between the two people in: '+', '.join(bad)))
    return out,dict(shots=len(S),average_seconds=round(NF/fps/len(S),2))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('film');a.add_argument('--frames',type=int,required=True);a.add_argument('--line');a.add_argument('--fps',type=float,default=24);o=a.parse_args();r,m=check(load(o.film,o.frames),o.frames,[float(x) for x in o.line.split(',')] if o.line else None,o.fps);bad=any(x[0]=='FAULT' for x in r);print('FAULT' if bad else 'LOOK' if r else 'PASS',m)
    for x in r:print(' ',*x)
    sys.exit(bad)
