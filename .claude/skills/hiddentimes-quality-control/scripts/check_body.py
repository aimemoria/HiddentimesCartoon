#!/usr/bin/env python3
"""Body, wrist, foot and hand check on a finished performance, before anything is drawn.

  check_body.py RIG.npz PERF.npz [--score score.json --who ina] [--scale 0.885] [--json out.json]

RIG  : <who>_rig.npz from prep.py (n names, par parents, M rest matrices, tail)
PERF : <who>_perf.npz from perf2.py (L local rotations frames x joints x 3 x 3, r hips position), 24 fps
SCORE: optional, gives the frames in which each foot is planted ("contacts")
Exit code 1 = at least one FAULT. A LOOK line needs a human eye. Limits come from what a person does in a quiet scene."""
import argparse,json,sys
import numpy as np
from scipy.ndimage import uniform_filter1d as uf
from scipy.spatial.transform import Rotation as Ro
FPS=24
def fk(L,r,h,par):
    F,B=L.shape[:2];D=np.zeros_like(L);P=np.zeros((F,B,3))
    for b in range(B):
        p=par[b]
        if p<0:D[:,b]=L[:,b];P[:,b]=r
        else:D[:,b]=D[:,p]@L[:,b];P[:,b]=P[:,p]+np.einsum('fij,j->fi',D[:,p],h[b]-h[p])
    return D,P
def runs(m):
    e=np.diff(np.r_[0,m.astype(int),0]);return list(zip(np.where(e==1)[0],np.where(e==-1)[0]-1))
def check(rig,perf,score=None,who=None,scale=None):
    n=[str(x) for x in rig['n']];I={k:i for i,k in enumerate(n)};par=rig['par'];h=rig['M'][:,:3,3]*(scale or 1.);L,r=perf['L'].astype(float),perf['r'].astype(float);D,P=fk(L,r,h,par);out=[]
    say=lambda lvl,what,msg,fr=None:out.append(dict(level=lvl,check=what,finding=msg,frames=None if fr is None else [int(fr[0]),int(fr[-1])]))
    ang=lambda b:np.degrees(np.linalg.norm(Ro.from_matrix(np.swapaxes(D[:-1,I[b]],1,2)@D[1:,I[b]]).as_rotvec(),axis=1))*FPS
    spd=lambda b:np.linalg.norm(np.diff(P[:,I[b]],axis=0),axis=1)*FPS
    # 1. wrists: roll against the forearm and bend
    for s in('Left','Right'):
        H=s+'Hand';G=D[:,I[s+'ForeArm']];W=D[:,I[H]];ax=h[I[H]]-h[I[s+'ForeArm']];ax=ax/np.linalg.norm(ax);q=Ro.from_matrix(np.swapaxes(G,1,2)@W).as_quat();tw=np.degrees((2*np.arctan2(q[:,:3]@ax,q[:,3])+np.pi)%(2*np.pi)-np.pi)
        d=h[I[H+'Middle1']]-h[I[H]];d/=np.linalg.norm(d);bend=np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f',W@d,G@ax),-1,1)));bad=(abs(tw)>95)|(bend>72)
        if bad.any():say('FAULT',s+' wrist',f'rolled {abs(tw).max():.0f} deg or bent {bend.max():.0f} deg, past what a person can do, in {int(bad.sum())} frames',np.where(bad)[0])
    # 2. speed: snaps and teleports
    for b,v,lim,u in[('Hips',spd('Hips'),1.2,'m/s'),('Head',spd('Head'),1.6,'m/s'),('LeftHand',spd('LeftHand'),1.7,'m/s'),('RightHand',spd('RightHand'),1.7,'m/s'),('Hips',ang('Hips'),150,'deg/s'),('Spine2',ang('Spine2'),170,'deg/s'),('Head',ang('Head'),200,'deg/s'),('LeftHand',ang('LeftHand'),420,'deg/s'),('RightHand',ang('RightHand'),420,'deg/s')]:
        if v.max()>lim:say('FAULT' if v.max()>1.5*lim else 'LOOK','sudden movement',f'{b} reaches {v.max():.1f} {u} (quiet-scene limit {lim})',np.where(v>lim)[0])
    # 3. frozen stretches: a living body never holds perfectly still for a second
    for b in('Head','Spine2','LeftHand','RightHand'):
        fz=(uf(spd(b),FPS)<.004)&(uf(ang(b),FPS)<1.2)
        for a,c in runs(fz):
            if c-a>=12:say('LOOK' if 'Hand' in b else 'FAULT','frozen',f'{b} is still for {(c-a+FPS)/FPS:.1f} s',(a,c))
    # 4. one connected body: tilt of the chest forward and sideways, seen from the hips' heading; does the head follow the back?
    f=D[:,0]@np.array([0,-1.,0]);y=np.arctan2(f[:,0],-f[:,1]);fw=np.stack([np.sin(y),-np.cos(y),0*y],1);sd=np.stack([np.cos(y),np.sin(y),0*y],1)
    up=lambda b:D[:,I[b]]@np.array([0,0,1.]);fwd=lambda b:np.degrees(np.arctan2((up(b)*fw).sum(1),up(b)[:,2]));side=lambda b:np.degrees(np.arctan2((up(b)*sd).sum(1),up(b)[:,2]))
    cs=side('Spine2');m=abs(cs)>14
    if m.sum()>6:say('FAULT' if abs(cs).max()>20 else 'LOOK','sideways lean',f'chest leans {abs(cs).max():.0f} deg sideways: turn the feet and hips to the object first',np.where(m)[0])
    cp=fwd('Spine2');hp=fwd('Head');i=int(cp.argmax());j=int(np.argmin(abs(cp-np.median(cp))));dc=cp[i]-cp[j]
    if dc>15:
        k=(hp[i]-hp[j])/dc
        if k<.20:say('FAULT','locked head',f'the back bends {dc:.0f} deg but the head follows only {100*k:.0f}% of it',(i,i))
    lr=D[:,I['Head']]@np.array([1.,0,0]);rl=np.degrees(np.arcsin(np.clip(lr[:,2],-1,1)));m=abs(rl)>22   # the head's own sideways tilt, whatever way it is turned
    if m.sum()>6:say('LOOK','tilted head',f'head is tipped {abs(rl).max():.0f} deg onto the shoulder for {m.sum()/FPS:.1f} s',np.where(m)[0])
    el={}
    for s in('Left','Right'):   # upper arm swung out to the side, seen from the chest
        a_=I[s+'Arm'];v=np.einsum('fji,fj->fi',D[:,I['Spine2']],P[:,I[s+'ForeArm']]-P[:,a_]);v/=np.linalg.norm(v,axis=1)[:,None];e=np.degrees(np.arcsin(v[:,0]*np.sign((h[a_]-h[I['Spine2']])[0])));el[s]=round(float(np.percentile(e,95)))
        for a,c in runs(e>40):
            if c-a>FPS:say('LOOK','elbow held out',f'{s} elbow sticks out up to {e[a:c+1].max():.0f} deg for {(c-a)/FPS:.1f} s; a relaxed arm stays under about 30',(a,c))
    # 5. planted feet
    con=(score or {}).get('contacts',{}).get(who or '',{});worst=0
    if con and not scale:say('LOOK','feet not checked','give --scale (the actor size used by the film, act.rig(who).k), otherwise the feet cannot be measured');con={}
    for s,iv in con.items():
        ball=P[:,I[s+'ToeBase'],:2]
        for a,b in iv:
            a+=2;b-=2
            if b-a>4:
                g=np.linalg.norm(ball[a:b+1]-np.median(ball[a:b+1],0),axis=1).max()*1000;worst=max(worst,g)
                if g>8:say('FAULT','sliding foot',f'{s} foot drifts {g:.0f} mm while planted',(a,b))
    # 6. fingers: bend added to the rest shape, all three joints, median over the film
    fing={}
    for s in('Left','Right'):
        v=np.degrees(np.linalg.norm(Ro.from_matrix(L[:,[I[f'{s}Hand{q}{k}'] for q in('Index','Middle','Ring','Pinky') for k in(1,2,3)]].reshape(-1,3,3)).as_rotvec(),axis=1)).reshape(len(L),4,3).sum(2);fing[s]=dict(median=np.median(v,0).round().tolist(),max=v.max(0).round().tolist(),still=round(float(np.abs(np.diff(v,axis=0)).mean()),3))
    m=dict(frames=len(L),elbow_out_deg=el,head_tilt_max=round(float(abs(rl).max())),chest_forward=[round(float(cp.min())),round(float(cp.max()))],chest_side=[round(float(cs.min())),round(float(cs.max()))],planted_drift_mm=round(float(worst),1),finger_bend_deg=fing)
    return dict(verdict='FAULT' if any(x['level']=='FAULT' for x in out) else 'LOOK' if out else 'PASS',findings=out,measured=m)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('rig');a.add_argument('perf');a.add_argument('--score');a.add_argument('--who');a.add_argument('--scale',type=float);a.add_argument('--json');o=a.parse_args()
    R=check(np.load(o.rig),np.load(o.perf),json.load(open(o.score)) if o.score else None,o.who,o.scale);print(R['verdict'])
    for x in R['findings']:print(' ',x['level'],x['check']+':',x['finding'],f"(frames {x['frames'][0]} to {x['frames'][1]})" if x['frames'] else '')
    print('  measured',json.dumps(R['measured']))
    if o.json:json.dump(R,open(o.json,'w'),indent=1)
    sys.exit(R['verdict']=='FAULT')
