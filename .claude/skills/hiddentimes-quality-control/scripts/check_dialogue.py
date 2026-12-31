#!/usr/bin/env python3
"""Two people talking: does the right mouth move, and does the listener stay alive?
  check_dialogue.py score.json lips.json --face will=w2_face.npz --face ina=i3_face.npz --who w=will,i=ina
score.json "lines" gives each line's first frame, lips.json its loudness curve (env, one value a frame); the first letter of a line's name says who speaks.
FAULT: the speaker's mouth stays shut, somebody else's mouth talks, or a listener's face holds still for over a second. Exit code 1 = FAULT."""
import argparse,json,sys
import numpy as np
def still(M):
    v=np.convolve(np.abs(np.diff(M,axis=1)).sum(0),np.ones(12)/12,'valid') if M.shape[1]>12 else np.zeros(0);run=best=0
    for x in v:run=run+1 if x<.035 else 0;best=max(best,run)
    return best+11 if best else 0
def check(score,lips,faces,who):
    out=[];M={}
    for k,f0 in score['lines'].items():
        if k not in lips:M[k]='no lip timing, not checked';continue
        me=who[k[0]];env=np.asarray(lips[k]['env'],float);R={}
        for p,(n,V) in faces.items():
            n=[str(x) for x in n];a,b=max(f0,0),min(f0+len(env),V.shape[1]);jaw=V[n.index('jawOpen'),a:b];mus=V[[i for i,q in enumerate(n) if not q.startswith(('eyeBlink','eyeLook'))],max(0,a-12):b+24]      # a short line is judged with the moment before and after it
            e=env[:b-a];c=max((np.corrcoef(jaw[max(0,l):len(jaw)+min(0,l)],e[max(0,-l):len(e)-max(0,l)])[0,1] if len(e)>8 and jaw.std()>1e-4 and e.std()>1e-6 else 0) for l in(-3,-2,-1,0,1,2,3))
            R[p]=dict(talk=float(np.abs(np.diff(jaw)).sum()*24/max(1,len(jaw))),follows=float(np.nan_to_num(c)),still=still(mus))
        s=R[me];at=f'line {k} (frames {f0} to {f0+len(env)})';M[k]={p:{q:round(x,2) for q,x in v.items()} for p,v in R.items()}
        if s['talk']<.35:out.append(('FAULT',f'{at}: {me} speaks but the mouth stays almost shut'))
        elif s['follows']<.25:out.append(('LOOK',f'{at}: {me}\'s mouth does not follow the loudness of the voice'))
        for p,v in R.items():
            if p==me:continue
            if v['talk']>max(.35,s['talk']*.6):out.append(('FAULT',f'{at}: {p} listens, yet {p}\'s mouth is talking'))
            if v['still']>24:out.append(('FAULT',f'{at}: {p} listens with a frozen face for {v["still"]/24:.1f} s'))
    return out,M
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('score');a.add_argument('lips');a.add_argument('--face',action='append',required=True);a.add_argument('--who',required=True);o=a.parse_args()
    F={}
    for x in o.face:p,f=x.split('=');z=np.load(f);F[p]=(z['names'],z['vals'])
    r,m=check(json.load(open(o.score)),json.load(open(o.lips)),F,dict(x.split('=') for x in o.who.split(',')));bad=any(x[0]=='FAULT' for x in r);print('FAULT' if bad else 'LOOK' if r else 'PASS')
    for x in r:print(' ',*x)
    for k,v in m.items():print('  measured',k,v)
    sys.exit(bad)
