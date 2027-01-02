"""Sound of the vertical Short: approved voices, recorded doors, steps, rain and fire, our own score. mix_short.py out.wav"""
import sys,json,numpy as np
OUT=sys.argv[1];sys.argv=[sys.argv[0],'none','x']
src=open('/home/claude/lw/film_audio/film_mix.py').read();exec(src[:src.index("if __name__=='__main__':")])
sys.path[:0]=['/root/s','/root/short'];import place as P;from cuts import CUTS;from scipy.io import wavfile
T0={};A0={};L0={};t_=0
for c in CUTS:T0[c[0]]=t_/24;A0[c[0]]=c[2];L0[c[0]]=c[3];t_+=c[3]
PIC=t_/24;END=PIC+2.3;at=lambda n,f:T0[n]+(f-A0[n])/24
s=Sc(306,40);lev=lambda x:x/(act_rms(x)+1e-9)*.1;CAP=[]
def part(id,a,b,t,db,vo,pan,text,verb=.25):
    x=voice(id,db,vo=vo);x=fade(x[int(a*SR):int(b*SR)],.01,.05);s.m.add('narration',x,t,0,pan,0,id)
    if not vo:i=int(t*SR);e=min(s.m.n,i+len(x));s.vs[i:e]+=x[:e-i,None]*verb*.62
    CAP.append((round(t,2),round(t+len(x)/SR,2),text))
def rec(k,t,db,pan=0,verb=.35,lpf=0,cut=0,stem='foley'):
    x=lev(P.pick(k) if '-' in k or k=='breath' else P.raw(k));x=x[:int(cut*SR)] if cut else x;x=lp(x,lpf) if lpf else x;s.fx(fade(x,.003,min(.3,len(x)/SR*.3)),t,db,pan,verb,stem,k)
SC=json.load(open('/root/d7/score.json'));LN=SC['lines'];L1=json.load(open('/root/s1/score.json'))['lines']
part('w3',0,1.50,.10,1.5,True,0,'[line]');part('w3',2.25,3.9,T0['drown']+.08,1.5,True,0,'[line]')
part('i1',0,2.12,at('fog',L1['i1']),.6,False,.05,'[line]');part('i1',2.28,3.3,at('fog',L1['i1'])+2.28,.6,False,.05,'[line]')
part('w2',0,1.68,at('always',L1['w2']),0,False,-.05,'[line]')
v6=T0['ring']+.15;part('w6',0,1.55,v6,1,True,0,'[line]');part('w6',2.0,4.80,v6+1.80,1,True,0,'[line]')
part('i2',0,.68,at('what',LN['i2']),4.5,False,.05,'What?');part('w4',0,.64,at('nothing',LN['w4']),3,False,-.05,'Nothing.')
part('i3',0,.7,at('good',LN['i3']),3.5,False,.05,'[line]');part('w5',0,1.32,at('just',LN['w5']),0,False,-.05,'[line]')
part('w7',0,1.66,T0['salt']+.72,1.2,True,0,'[line]');vs=T0['smile']+.35;part('w7',2.34,3.85,vs,1.2,True,0,'[line]')
# places: door open, then the warm kitchen
bed=lambda k,d:(lambda b:b/np.sqrt((b**2).mean())*.1)(P.bed(k,d,0));IN=T0['ring'];db=lambda v:10**(v/20);n=int(END*SR);tt=np.arange(n)/SR;ps=T0['salt'];hush=lambda lo:np.interp(tt,[ps-.03,ps+.02,ps+.95,ps+1.6],[1,lo,lo,.75])[:,None]
op=np.interp(tt,[0,IN-.35,IN+.05,PIC-.02,PIC+.02,END],[1,1,.0,0,.55,.4])[:,None];b1=bed('rain-outside',END+.2)[:n];b2=bed('rain-indoors',END+.2)[:n]
s.amb((b1*db(-16.5)*op+b2*db(-22)*(1-op))*hush(.18),0,0,.02,.6);s.amb(bed('wind',END+.2)[:n]*db(-27)*(op*.9+.1),0,0,.02,.6);s.amb(bed('fire-soft',PIC-IN+.6)*db(-23),IN-.3,0,.3,.3)
ck=lev(P.raw('clock'));ck=np.tile(ck,3);s.fx(fade(ck[:int((ps-IN)*SR)],.3,.02),IN,-30,.15,.35,'ambience','clock')
# actions
rec('door-creak-heavy',T0['stare']+.0,-27,.2,.4,cut=1.0)
for i,f in enumerate((740,757,774)):
    if A0['walks']<=f<A0['walks']+L0['walks']:rec('step-soft-wood',at('walks',f),-12+i,.1,.5);s.fx(sandstep(i),at('walks',f),-14,.1,.3)
s.fx(lev(cloth(6)),T0['walks']+.4,-19,.1);s.fx(lev(cloth(9)),T0['ring']+.2,-20,.1)
clay=lambda i,g=1.:(lambda u:(np.pad(china(i,.30),(0,len(u)))[:len(u)]*np.exp(-u/.035)*.5+modes(.35,[212,388,640,1130],[.035,.028,.02,.012],[.5,.4,.25,.12],i)*1.1+noise(len(u),120,900,i,-.4)*np.exp(-u/.012)*.35)*g)(T(.35))
s.fx(lev(clay(3)),at('ring',max(SC['PUT'],A0['ring']+1)),-9,.1,.45)
rec('breath',T0['nothing']-.05,-21,-.05)
u=T(.62);sip=noise(len(u),700,3600,77,-.35)*(np.sin(np.pi*u/.62)**.7)*(.55+.45*np.sin(2*np.pi*13*u+2*np.sin(2*np.pi*3*u)));s.fx(lev(sip),max(T0['drink']+.1,at('drink',SC['LIP0']+4)),-13,-.05,.3);s.fx(lev(gulp(4)),min(at('drink',SC['LIP1']+6),T0['good']-.25),-9,-.05,.3)
s.fx(lev(clay(14)),T0['salt']+.03,-15,.1,.4)
# score: cold hook, a small crooked waltz when tea is mentioned, silence on SALT, cold again on her smile
s.low(0,T0['fog']+.4,'A1',-13,.05,.8);s.pad(0,T0['fog']+1,'A2 E3 Bb3' if 'Bb3' in N else 'A2 E3',-20,.12,.3,1.2);s.key(T0['drown']+1.62,'A3',-15);s.key(T0['drown']+1.64,'Bb3',-21)
w0=at('always',L1['w2'])+1.0;q=.43;tune=['A3','C4','E4','A3','D4','F4','G#3' if 'G#3' in N else 'Ab3','B3','E4','A3','C4','E4','Bb3','D4','F4','A3','C4','E4','Ab3','B3','E4','A3','C4','E4','Bb3','D4','F4','Ab3','B3','D4']
k=0
while w0+k*q<ps-.45:
    t=w0+k*q;m=k%3;s.key(t,tune[k%len(tune)],-22 if m==0 else -26,.6)
    if m==0:s.key(t,('A2','D2','E2')[(k//3)%3],-19,.8)
    k+=1
s.low(T0['drink'],ps-.02,'D2',-19,1.,.02);s.key(ps+.05,'A1',-10);s.key(ps+.05,'Eb3',-17)
s.pad(T0['smile']-.2,PIC,'A2 Eb3 A3',-17,.12,.8,.02);s.low(T0['smile']-.3,PIC,'A1',-13,.8,.02)
hb=P.heart(60,78,PIC-T0['smile']+.3);s.fx(hb/np.abs(hb).max()*.3,T0['smile']-.3,-7,0,0,'effects','heart')
for i in range(3):rec('knock-door',PIC+.18+.52*i,-4.5,.1,.9,cut=.7,stem='effects')
s.done(END,(END+.35,END+3))
z=np.load(H+'stems/306.npz');G=dict(music=-4.5,ambience=-4.5,effects=-2.,foley=-1.5);x=sum(z[k][:n].astype(float)*10**(G.get(k,0)/20) for k in z.files if k!='D');x=sosfilt(butter(2,32,'high',fs=SR,output='sos'),x,axis=0);x=eq(x,('hi',8500,.8))
import pyloudnorm as pl
g0=10**((-14.5-pl.Meter(SR).integrated_loudness(x))/20);y=x*g0;p=np.abs(y).max(1);k=int(.004*SR);g=uniform_filter1d(minimum_filter1d(np.minimum(1,10**(-1.6/20)/np.maximum(p,1e-9)),2*k+1),2*k+1);y=y*g[:,None];f=int(.35*SR);y[-f:]*=np.linspace(1,0,f)[:,None];wavfile.write(OUT,SR,y.astype(np.float32))
print('length',round(END,2),'picture',round(PIC,2),'loudness',round(pl.Meter(SR).integrated_loudness(y),1),'peak',round(20*np.log10(np.abs(y).max()),1))
bad=[(a[2],b[2]) for a,b in zip(CAP,CAP[1:]) if a[1]>b[0]+.02];print('overlapping lines',bad)
r=lambda a,b:round(float(20*np.log10(np.sqrt((y[int(a*SR):int(b*SR)]**2).mean())+1e-9)),1)
v=z['narration'][:n].astype(float)*g0
for a,b,t in CAP:
    i,j=int(a*SR),int(b*SR);rest=y[i:j]-v[i:j];print(f'{a:5.2f} {b:5.2f}  voice over the rest {20*np.log10(np.sqrt((v[i:j]**2).mean())/np.sqrt((rest**2).mean())):.1f} dB  {t}')
json.dump(dict(cap=CAP,PIC=PIC,END=END,T0=T0),open('/root/short/caps.json','w'))
