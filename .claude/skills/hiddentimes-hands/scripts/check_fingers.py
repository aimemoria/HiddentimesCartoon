#!/usr/bin/env python3
"""Finger check on a finished performance: claws, stiff spread fingers, thumbs below folded hands, dead-still fingers.
  check_fingers.py RIG.npz PERF.npz [--rest 200-350,500-700]     (--rest: frames in which the hands should look relaxed)
Angles are the total bend from palm to fingertip as the body model holds it. Relaxed, the four fingers bend about 20 to 75 degrees, more from index to little finger.
Exit code 1 = FAULT."""
import argparse,os,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'hiddentimes-quality-control'/'scripts'))
from check_body import fk
Q=('Index','Middle','Ring','Pinky')
def ang(a,b):return np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.linalg.norm(a,axis=-1)/np.linalg.norm(b,axis=-1),-1,1)))
def check(R,d,rest=None):
    n=[str(x) for x in R['n']];I={k:i for i,k in enumerate(n)};h=R['M'][:,:3,3];T=R['tail'];D,P=fk(d['L'].astype(float),d['r'].astype(float),h,R['par']);F=len(D);sel=np.zeros(F,bool)
    for a,b in rest or [(0,F)]:sel[a:b]=True
    out=[];M={}
    for s in('Left','Right'):
        H=I[s+'Hand'];V={}
        for q in Q:
            j=[I[f'{s}Hand{q}{k}'] for k in(1,2,3)];pts=[h[H],*h[j],T[j[2]]];V[q]=[D[:,b]@(pts[i+1]-pts[i]) for i,b in enumerate([H,*j])]
        B=np.stack([sum(ang(V[q][i],V[q][i+1]) for i in range(3)) for q in Q],1);med=np.median(B[sel],0);M[s]=dict(bend=med.round().tolist())
        sp=[float(np.median(ang(V[a][1],V[b][1])[sel])) for a,b in zip(Q,Q[1:])];M[s]['spread']=[round(x) for x in sp]
        if med.max()>95:out.append(('FAULT',f'{s}: fingers curl {med.max():.0f} deg at rest, reads as a claw'))
        if med.min()<12:out.append(('LOOK',f'{s}: a finger is almost ruler-straight ({med.min():.0f} deg)'))
        if max(sp)>22:out.append(('LOOK',f'{s}: fingers spread {max(sp):.0f} deg at rest'))
        if B.max()>270:out.append(('FAULT',f'{s}: a finger bends {B.max():.0f} deg in all, more than a fist'))
        st=np.abs(np.diff(B,axis=0)).mean();M[s]['motion_per_frame']=round(float(st),3)
        if st<.02:out.append(('LOOK',f'{s}: fingers never move'))
    # folded hands: where the palms meet, the thumbs lie above the little fingers
    near=np.linalg.norm(P[:,I['LeftHand']]-P[:,I['RightHand']],axis=1)<.30;low=np.zeros(F,bool)
    for s in('Left','Right'):low|=near&(P[:,I[s+'HandIndex1'],2]<P[:,I[s+'HandPinky1'],2]-.01)   # the thumb side must not hang below the little-finger side
    M['folded_frames']=int(near.sum())
    if low.sum()>6:out.append(('FAULT',f'hands folded with the thumbs underneath in {int(low.sum())} frames, first {int(np.where(low)[0][0])}'))
    return out,M
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('rig');a.add_argument('perf');a.add_argument('--rest');o=a.parse_args();r,m=check(np.load(o.rig),np.load(o.perf),[tuple(map(int,x.split('-'))) for x in o.rest.split(',')] if o.rest else None);bad=any(x[0]=='FAULT' for x in r);print('FAULT' if bad else 'LOOK' if r else 'PASS',m)
    for x in r:print(' ',*x)
    sys.exit(bad)
