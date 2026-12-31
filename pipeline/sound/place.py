"""Puts a recorded sound where it happens in the room: direction, distance, air and echo come from the world record, not from guesses."""
import numpy as np,json,glob
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
LIB='/root/s/lib/';SR=48000;_c={};_n={}
CAM={'s1':((1.12,1.22,1.30),(-.58,1.04,-.10)),'s2':((1.75,1.50,2.45),(-.52,.92,-1.15)),'s3':((.84,1.44,-.40),(.20,1.30,-2.10)),'s4':((.42,1.44,-1.20),(.60,1.40,-2.62)),'s6':((.42,1.44,-1.20),(.60,1.40,-2.62)),'s5':((.40,1.60,-2.40),(.03,1.62,-1.72))}
AT={'door':(.60,1.1,-2.3),'latch':(.25,1.05,-2.25),'window':(-1.25,1.35,-2.3),'hearth':(-2.1,.2,0),'ledger':(-.27,.76,.06),'chair':(-.85,.1,.06),'clock':(-.4,1.6,-2.2),'will_door':(.05,1.1,-1.8)}
def raw(name):
    if name not in _c:
        r,x=wavfile.read(LIB+name+'.wav');_c[name]=x.astype(float)/32768
    return _c[name].copy()
def pick(kind):
    """next variation of a kind: the same recording never plays twice in a row"""
    f=sorted(glob.glob(LIB+kind+'-*.wav'),key=lambda s:int(s.split('-')[-1][:-4]));i=_n.get(kind,0);_n[kind]=i+1;return raw(f[(i*5)%len(f) if len(f)%5 else i%len(f)].split('/')[-1][:-4])
def ears(shot,p):
    e,a=[np.array(v) for v in CAM[shot]];w=a-e;w/=np.linalg.norm(w);r=np.cross(w,[0,1,0]);r/=np.linalg.norm(r);d=np.array(p)-e;L=float(np.linalg.norm(d));return float(np.clip(np.dot(d,r)/max(L,.3),-1,1))*.75,L
def put(s,shot,x,t,p,db=0,stem='foley',near=1.6,name=''):
    pan,L=ears(shot,AT[p] if isinstance(p,str) else p);L=max(L,.6);g=-14*np.log10(L/near);f=min(17000,19000/(1+.16*L));x=sosfilt(butter(1,f,fs=SR,output='sos'),x);s.fx(x,t,db+g,pan,min(1.1,.18+.17*L),stem,name)
def bed(name,d,db):
    """a long natural bed from a short recording: overlapping passes that start at different points, left and right never the same"""
    y=raw(name);n=int(d*SR);o=np.zeros((n,2));g=np.random.default_rng(len(name))
    for c in(0,1):
        t=-int(g.uniform(.5,2)*SR)
        while t<n:
            l=int(g.uniform(2.6,3.8)*SR);k=int(g.integers(0,len(y)-1));z=np.roll(y,-k)[:l]*np.sin(np.linspace(0,np.pi,l))**.5*(.9+.2*g.random());a=max(0,t);b=min(n,t+l)
            if b>a:o[a:b,c]+=z[a-t:b-t]
            t+=l//2
    return o*10**(db/20)*.75
def heart(bpm0,bpm1,d):
    o=np.zeros(int((d+.6)*SR));t=0
    while t<d:
        for dt,a,f in((0,1,52),(.27,.62,61)):
            u=np.arange(int(.32*SR))/SR;b=np.sin(2*np.pi*(f*u-14*u*u))*np.exp(-u/.07)*(1-np.exp(-u/.008))*a;i=int((t+dt)*SR);m=min(len(b),len(o)-i);o[i:i+m]+=b[:m] if m>0 else 0
        t+=60/(bpm0+(bpm1-bpm0)*t/d)
    return o*.6
