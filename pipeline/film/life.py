"""A face is never still: slow muscle tone, speech carried by the whole face, small events while listening. Used by every scene; it only adds to the acted curves."""
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
TONE=dict(browInnerUp=(.10,13),browOuterUp=(.07,15),browDown=(.08,14),eyeSquint=(.10,10),cheekSquint=(.07,12),noseSneer=(.05,11),mouthSmile=(.07,14),mouthFrown=(.06,16),mouthPress=(.08,11),mouthStretch=(.05,12),mouthDimple=(.06,13),mouthRollLower=(.04,12),mouthShrugLower=(.06,13),jawOpen=(.012,12),mouthLeft=(.05,18),mouthRight=(.05,18),mouthUpperUp=(.03,12))
PAIRS=('browOuterUp','browDown','eyeSquint','cheekSquint','noseSneer','mouthSmile','mouthFrown','mouthPress','mouthStretch','mouthDimple','mouthUpperUp')
# small things a silent face does: shape -> (frames after start, amount)
EV=dict(swallow=dict(mouthPress=[(0,0),(4,.35),(9,.25),(15,0)],mouthShrugLower=[(0,0),(5,.40),(12,0)],mouthClose=[(0,0),(5,.05),(12,0)],jawOpen=[(0,0),(5,-.02),(9,.02),(15,0)]),
  lips=dict(mouthPress=[(0,0),(5,.42),(11,.30),(18,0)],mouthRollLower=[(0,0),(6,.30),(12,.18),(18,0)],cheekSquint=[(0,0),(6,.10),(18,0)]),
  part=dict(jawOpen=[(0,0),(4,.055),(12,.035),(20,0)],mouthUpperUp=[(0,0),(5,.10),(20,0)]),
  browflick=dict(browInnerUp=[(0,0),(3,.28),(8,.18),(16,0)],browOuterUp=[(0,0),(3,.20),(9,.08),(16,0)]),
  frown=dict(browDown=[(0,0),(6,.30),(16,.22),(28,0)],eyeSquint=[(0,0),(6,.22),(16,.16),(28,0)],noseSneer=[(0,0),(7,.10),(26,0)]),
  corner=dict(mouthDimple=[(0,0),(5,.35),(14,.2),(22,0)],mouthLeft=[(0,0),(5,.16),(14,.08),(22,0)],cheekSquint=[(0,0),(6,.14),(22,0)]))
def noise(n,p,rng):q=gf(rng.normal(size=n+8*int(p)+40),p)[4*int(p)+20:][:n];return q/(q.std()+1e-9)
def event(C,name,f0,amt=1.,n=None):
    n=n or len(next(iter(C.values())))
    for k,ks in EV[name].items():
        x=np.arange(n)-f0;t=[a for a,_ in ks];v=[b for _,b in ks];C[k]=C.get(k,np.zeros(n))+gf(np.interp(x,t,v,0,0),1.1)*amt
def add(C,out_n,speech,breath,seed,quiet=None,events=(),amount=1.):
    """C shape curves (changed in place); speech 0..1 per frame; breath -1..1; quiet 0..1 holds the face back where stillness is the acting; events [(name,frame,amount)] placed by the story, the rest are drawn at random"""
    n=out_n;rng=np.random.default_rng(seed);q=np.ones(n) if quiet is None else 1-quiet;lag=gf(np.interp(np.arange(n)-2,np.arange(n),speech),2.2);T={}
    for k,(a,p) in TONE.items():
        for s in(('Left','Right') if k in PAIRS else ('',)):
            T[k+s]=(noise(n,p,rng)*a*.62+noise(n,4.5,rng)*a*.18)*amount*q
    # the two sides share most of a movement and differ a little
    for k in PAIRS:m=(T[k+'Left']+T[k+'Right'])/2;d=(T[k+'Left']-T[k+'Right'])/2;T[k+'Left']=m*1.25+d*.6;T[k+'Right']=m*1.25-d*.6
    beat=np.maximum(0,np.gradient(gf(speech,1.5)))*6
    for k,g in dict(browInnerUp=.16,browOuterUp=.12,cheekSquint=.20,noseSneer=.10,mouthDimple=.18,mouthStretch=.10,eyeSquint=.08).items():C[k]=C.get(k,np.zeros(n))+g*lag+.12*np.clip(gf(beat,2),0,1)*(k.startswith('brow'))
    C['noseSneer']=C.get('noseSneer',np.zeros(n))+.045*np.clip(breath,0,1)*q;C['jawOpen']=C.get('jawOpen',np.zeros(n))+.006*breath*q*(1-lag)
    for e in events:event(C,*e,n=n)
    f=int(rng.integers(14,40));taken=[e[1] for e in events]
    while f<n-24:
        if speech[max(0,f-4):f+20].max()<.08 and all(abs(f-t)>26 for t in taken) and q[f]>.4:event(C,str(rng.choice(['swallow','lips','part','browflick','frown','corner'],p=[.16,.18,.22,.20,.12,.12])),f,.55+.45*rng.random(),n=n)
        f+=int(rng.integers(30,66))
    return T
