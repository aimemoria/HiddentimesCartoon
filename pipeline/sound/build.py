import sys;sys.argv=['x'];exec(open('cut.py').read().split("if __name__")[0])
import os
# knocks: one heavy door, recorded close; each of the three is a different strike, given the full natural tail
x=load('2-118624-A');xf=int(.05*SR);t3=.5
def knk(t,n,cross=.13):
    a=int((t-.006)*SR);b=int((t3-.006)*SR);c=int(cross*SR);y=x[b:b+int(1.05*SR)].copy();g=np.abs(x[a:a+int(.05*SR)]).max()/np.abs(y[:int(.05*SR)]).max();h=x[a:a+c].copy();w=np.linspace(0,1,xf);z=y*g;z[:c-xf]=h[:c-xf];z[c-xf:c]=h[c-xf:]*(1-w)+z[c-xf:c]*w
    f=int(.25*SR);z[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2;z=z/np.abs(z).max()*.85;fn=f'knock-door-{n}.wav';wavfile.write('lib/'+fn,SR,(z*32767).astype(np.int16));l=lic['2-118624-A'];SRC[fn]={'from':l[0],'link':l[1],'licence':'CC0','clip':'2-118624-A','at':t}
for i,t in enumerate((.1,.3,.5)): knk(t,i+1)
for c,T_ in(('1-155858-E',(.40,.94,1.48,2.01,2.56,3.10,3.64,4.18)),('1-155858-C',(.21,.78,1.33,1.79,2.38,3.48,4.0))):
    for t in T_: hit('step-hard-shoe',c,t,.44,.01,.10)
for t in(.06,.6,1.23,1.84,2.46,3.12): hit('step-soft-wood','4-198962-B',t,.5,.015,.12)
hit('door-creak-heavy','3-94355-A',.27,2.55,.01,.5);hit('door-creak-long','4-107122-A',.05,4.3,.01,.25);hit('door-creak-squeal','1-51805-A',.7,1.2,.03,.2)
for t in(.35,.9,2.2): hit('wood-crack','3-103401-A',t,.35,.02,.15)
hit('breath','1-30709-A',.0,1.3,0,.3);hit('breath','1-30709-A',1.75,1.3,.05,.4);hit('breath','1-30709-A',3.35,1.5,.05,.4);hit('breath-scared','3-166125-A',.0,.6,0,.1);hit('breath-scared','3-166125-A',1.0,1.2,.05,.3)
def loop(kind,n):
    y=load(n);c=int(.6*SR);w=np.sqrt(np.linspace(0,1,c));m=y[c:-c].copy() if 0 else y;z=m[c:].copy();z[-c:]=m[-c:]*w[::-1]+m[:c]*w;z=z/np.sqrt((z**2).mean())*.08;fn=kind+'.wav';wavfile.write('lib/'+fn,SR,(np.clip(z,-1,1)*32767).astype(np.int16));l=lic[n];SRC[fn]={'from':l[0],'link':l[1],'licence':'CC0','clip':n,'at':0,'loop':True}
for k,n in(('rain-indoors','2-72970-A'),('rain-outside','1-26222-A'),('rain-close','4-160999-A'),('fire','4-181563-A'),('fire-soft','1-17808-A'),('wind','5-117773-A'),('clock','1-42139-A')): loop(k,n)
json.dump(SRC,open('lib/SOURCES.json','w'),indent=1,default=float);print(len(SRC))
