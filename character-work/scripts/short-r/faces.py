"""Acting of the faces: expression curves, blinks, eyelids, gaze and lips timed to the recorded lines"""
from act import *
import json
SCR=json.load(open('/root/r/score.json'));LN=SCR['lines'];NF=SCR['NF'];fr=np.arange(NF)
VIS={'AA':dict(o=.62),'AO':dict(o=.50,pr=.35),'AH':dict(o=.46),'AE':dict(o=.52,r=.15),'AW':dict(o=.58,pr=.30),'EH':dict(o=.36,r=.15),'EY':dict(o=.32,r=.35),'IH':dict(o=.26,r=.2),'IY':dict(o=.18,r=.42),'OW':dict(o=.34,pr=.6),'UH':dict(o=.24,pr=.5),'UW':dict(o=.16,pu=.7),'M':dict(c=.8),'B':dict(c=.8),'P':dict(c=.8),'F':dict(o=.08,e=.5),'V':dict(o=.08,e=.5),'W':dict(o=.10,pu=.85),'R':dict(o=.16,pr=.42),'L':dict(o=.26),'TH':dict(o=.20),'DH':dict(o=.18),'T':dict(o=.13,r=.1),'D':dict(o=.13,r=.1),'N':dict(o=.13,r=.08),'S':dict(o=.08,r=.25),'Z':dict(o=.08,r=.22),'JH':dict(o=.12,pr=.45),'SH':dict(o=.1,pr=.5),'G':dict(o=.22),'K':dict(o=.22),'NG':dict(o=.2),'HH':dict(o=.26),'Y':dict(o=.14,r=.3),'AY':dict(o=.54,r=.14),'ER':dict(o=.20,pr=.42),'OY':dict(o=.42,pr=.45),'CH':dict(o=.12,pr=.48),'ZH':dict(o=.1,pr=.48),'SIL':{}}
KEY=dict(o=[('jawOpen',.62),('mouthLowerDown',.45),('mouthUpperUp',.25)],pr=[('mouthFunnel',.9)],pu=[('mouthPucker',.95)],r=[('mouthStretch',.55),('mouthUpperUp',.2)],c=[('mouthClose',.0),('mouthPress',.8),('mouthRollLower',.35)],e=[('mouthRollLower',.7),('mouthUpperUp',.4)])
def lips(C,lines,gain=1.):
    J=json.load(open('/root/r/lips.json'));sub=np.arange(NF*4)/4.
    for k in lines:
        S=J[k];f0=LN[k];ev=np.interp(sub,f0+np.arange(len(S['env'])),S['env'],0,0);ev=np.clip(ev/np.percentile(S['env'],85),.45,1.15)
        for a,T in KEY.items():
            c=np.zeros(NF*4)
            for p,t0,t1 in S['ph']:c[(sub>=f0+(t0-.045)*24)&(sub<f0+(t1-.03)*24)]=VIS.get(p,{}).get(a,0)
            if a=='o':c=c*ev
            w=np.hanning(15);w/=w.sum();c=np.convolve(c,w,'same')[::4]*gain
            for n,g in T:C[n]=C.get(n,0)+c*g
def E(ks,sm=1.2):return gf(env(fr,ks),sm,mode='nearest')
def tw(n,seed,p=9):return np.maximum(0,np.clip(gf(np.random.default_rng(seed).normal(size=NF),p)*p**.5*1.9,-1,1)*n)
def blinks(ts):
    b=np.zeros(NF)
    for t in ts:
        for k,v in((-2,.25),(-1,.85),(0,1.),(1,.90),(2,.55),(3,.25),(4,.08)):
            if 0<=t+k<NF:b[t+k]=max(b[t+k],v)
    return b
def gaze(who,key,seed,lim=(.45,.55)):
    R=rig(who);d=np.load(f'/root/r/{who}_perf.npz');D,P=R.fk(d['L'],d['r']);h=R.i['Head'];ey=np.load(f'/root/r/{who}_rig.npz')['eyes'].mean(0)*R.k;e=P[:,h]+np.einsum('fij,j->fi',D[:,h],ey-R.h[h]);T=np.load('/root/r/props.npz')[key];v=np.einsum('fji,fj->fi',D[:,h],T-e);p=np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]));y=np.arctan2(v[:,0],-v[:,1]);print('  gaze yaw raw max',who,np.abs(np.degrees(y)).max().round(),'lim',np.degrees(lim[1]).round());cap=min(lim[1],np.radians(23));y=cap*np.tanh(y/cap);p=np.where(p<0,lim[0]*np.tanh(p/lim[0]),.28*np.tanh(p/.28))
    rng=np.random.default_rng(seed);c=np.zeros(2);j=np.zeros((NF,2))
    for f in range(NF):
        if rng.random()<.07:c=rng.normal(size=2)*[.014,.026]
        j[f]=c
    return gf(y,.6)+gf(j[:,1],.5),gf(p,.6)+gf(j[:,0],.5)
class Zd(dict):
    def __missing__(s,k):return np.zeros(NF)
def curves(who):
    """the acting of the scene is written in acting.py: SPEC[who]=dict(gaze,seed,tone=[(shape,keys)],lines,gain,blinks,asym,events,quiet)"""
    import acting,life
    S=acting.SPEC[who];C=Zd();y,p=gaze(who,S['gaze'],S['seed'])
    for n,ks in S['tone']:C[n]=C.get(n,0)+E(ks)
    lips(C,S['lines'],S['gain']);b=blinks(S['blinks']);asym=S['asym'];J=json.load(open('/root/r/lips.json'));sp=np.zeros(NF)
    for k in S['lines']:e_=np.array(J[k]['env'],float);a_=LN[k];sp[a_:a_+len(e_)]=np.maximum(sp[a_:a_+len(e_)],(e_/e_.max())[:NF-a_])
    pr_=np.load('/root/r/props.npz');TN=life.add(C,NF,sp,np.sin(pr_[dict(w2='ph',i3='phi',p4='php')[who]]),S['seed']*7,(E(S['quiet']) if S['quiet'] else None),S['events'])
    down=np.clip(-p-.04,0,.5);C['eyeBlink']=np.maximum(np.clip(down*1.05,0,.45),b);C['eyeWide']=C['eyeWide']*(1-b);C['eyeLookUp']=np.clip(p,0,.3)*1.2
    out={}
    C['cheekSquint']=C['cheekSquint']+.10*b;C['browDown']=C['browDown']+.05*b
    PAIR=('browOuterUp','browDown','eyeWide','eyeSquint','cheekSquint','noseSneer','mouthSmile','mouthFrown','mouthPress','mouthDimple','mouthUpperUp','mouthLowerDown','mouthStretch','eyeBlink','eyeLookUp')
    for n,c in C.items():
        c=c+TN.get(n,0)*(1 if n not in PAIR else 0);c=np.clip(c,-.3 if n in PAIR else 0,1.6)
        if n in PAIR:
            l=np.interp(fr-1.,fr,c)*asym if n not in('eyeBlink','eyeWide','eyeLookUp') else c;L_,R_=(l,c) if who in('w2','p4') else (c,l);L_,R_=np.clip(L_+TN.get(n+'Left',0),0,1.6),np.clip(R_+TN.get(n+'Right',0),0,1.6);out[n+'Left']=L_;out[n+'Right']=R_
        else:out[n]=c
    br=dict(inn=.0060*C['browInnerUp']-.0045*C['browDown'],out=.0055*C['browOuterUp']-.0012*C['browDown']-.0025*np.clip(C['browInnerUp']-C['browOuterUp'],0,1),dx=-.0026*C['browDown']);return out,y,p,br
if __name__=='__main__':
    for w in('w2','i3'):o,y,p,b=curves(w);print(w,len(o),'gaze yaw',np.degrees(y[::40]).round().tolist(),'pitch',np.degrees(p[::40]).round().tolist())
