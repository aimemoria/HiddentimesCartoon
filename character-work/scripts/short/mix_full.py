"""Sound of the vertical Short: approved voices, recorded doors, steps, rain and fire, our own score. mix_full.py out.wav"""
import sys,json,numpy as np
OUT=sys.argv[1];sys.argv=[sys.argv[0],'none','x']
src=open('/home/claude/lw/film_audio/film_mix.py').read();exec(src[:src.index("if __name__=='__main__':")])
sys.path[:0]=['/root/s','/root/short'];import place as P;from order import CUTS;from scipy.io import wavfile
T0={};A0={};L0={};t_=0
for c in CUTS:T0[c[0]]=t_/24;A0[c[0]]=c[2];L0[c[0]]=c[3];t_+=c[3]
PIC=t_/24;END=PIC+1.6;at=lambda n,f:T0[n]+(f-A0[n])/24
s=Sc(307,124);lev=lambda x:x/(act_rms(x)+1e-9)*.1;CAP=[]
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
K=json.load(open('/root/s2/score.json'))['lines'];a2=T0['s_open'];q2=lambda k:a2+K[k]/24
S_=lambda key,k,a,b,db,vo,pan,text,off=0.:part(key,a,b,q2(k)+off,db,vo,pan,text)
S_('w18','s18',1.40,3.10,1.2,True,0,'[line]');S_('p2','p2',0,1.5,.5,False,.1,'[line]')
S_('w19','s19',0,1.75,.5,False,-.1,'[line]')
S_('p8','p8a',0,3.02,.5,False,.1,'[line]');S_('p8','p8a',3.08,4.0,.5,False,.1,'[line]',3.08)
S_('p8','p8b',4.70,6.9,.8,False,.1,'[line]')
S_('w25','k1',.10,1.35,1,False,-.1,'[line]');S_('w25','k2',4.05,5.55,1,False,-.1,'[line]');S_('w25','k3',5.80,6.95,1,False,-.1,'[line]')
S_('w25','k4',7.42,9.92,1,False,-.1,'[line]');S_('w25','k4',9.96,10.9,1,False,-.1,'[line]',2.54);S_('w25','k5',15.35,17.1,1,False,-.1,'[line]')
S_('p9','p9b',1.45,2.70,1,False,.1,'[line]');S_('p10','p10',0,3,1.5,False,.1,'[line]')
S_('i18','i18',0,3,1.5,False,0,'[line]');S_('w26','w26',0,2,1.5,False,-.1,'[line]');S_('i20','i20',0,1.75,1.5,False,0,'[line]');S_('w28','w28',0,2,1,False,-.1,'[line]')
S_('p11','p11',0,1.3,1.5,False,.1,'[line]');S_('i21','i21',0,1.5,1,False,0,'[line]');S_('i22','i22',0,1.9,1,False,0,'[line]')
S_('i24','c1',2.12,3.62,3,False,0,'[line]');S_('w31','w31',0,2.05,1,False,-.1,'[line]')
R=json.load(open('/root/r/score.json'))['lines'];c=at('r_ina',R['c2']);part('i24',4.55,6.80,c,3.5,False,0,'[line]',.12);part('i25',0,1.1,c+2.75,1,False,0,'[line]',.12);part('i25',1.15,2.36,c+3.90,1,False,0,'[line]',.12)
part('p14',1.05,1.75,at('r_count',R['nine']),9,False,.1,'[line]',.12);part('p14',2.05,2.95,at('r_count',R['come']),2,False,.1,'[line]',.12);part('p14',3.92,4.45,T0['r_turn']+1.35,13,False,.2,'[line]',.12);part('p15',0,1,at('r_eleven',R['eleven']),6,False,.1,'[line]',.12)
h=T0['r_home']+.15
for a_,b_,x_ in((0,2.3,'[line]'),(2.5,3.75,'[line]'),(4.3,5.3,'[line]')):part('b6',a_,b_,h+a_*.97,3,False,0,x_,.12)
h=T0['r_dawn']+.15
for a_,b_,x_ in((0,1.45,'[line]'),(1.80,2.95,'[line]'),(3.50,5.0,'[line]')):part('w37',a_,b_,h+a_*.96,1.2,True,0,x_)
G3=json.load(open('/root/s3/score.json'))['lines'];a3=lambda k:T0['h_live']+G3[k]/24
part('w38',0,.9,a3('w38'),1,False,-.05,'[line]');part('w38',1.06,2.15,a3('w38')+1.06,1,False,-.05,'[line]')
part('i30',0,1.7,a3('i30'),1,False,.05,'[line]');part('w39',0,1,a3('w39'),1,False,-.05,'[line]')
part('i31',0,.8,a3('i31'),1,False,.05,'[line]');part('i31',1.2,2.25,a3('i31')+1.2,1,False,.05,'[line]');part('i31',2.85,4.1,a3('i31')+2.85,1,False,.05,'[line]')
part('w40',0,1,a3('w40'),1,False,-.05,'[line]');x=voice('i32',-3,vo=False);s.m.add('narration',fade(x,.01,.2),T0['h_smile']+.25,0,.05,0,'i32')
part('i3',0,.7,at('good',LN['i3']),3.5,False,.05,'[line]');part('w5',0,1.32,at('just',LN['w5']),0,False,-.05,'[line]')
part('w7',0,1.66,T0['salt']+.72,1.2,True,0,'[line]');vs=T0['smile']+.35;part('w7',2.34,3.85,vs,1.2,True,0,'[line]')
# places: the open door, the warm kitchen, the shore, the door again
bed=lambda k,d:(lambda b:b/np.sqrt((b**2).mean())*.1)(P.bed(k,d,0));IN=T0['ring'];db=lambda v:10**(v/20);n=int(END*SR);tt=np.arange(n)/SR;ps=T0['salt'];SH=T0['r_ina'];DA=T0['r_dawn'];HO=T0['h_live'];CO=T0['cottage'];wt=at('i_watch',626)+1.3;dr=at('two',662)
env=lambda ks:np.interp(tt,[k[0] for k in ks],[k[1] for k in ks])[:,None]
qt=env([(0,1),(ps-.03,1),(ps+.02,.18),(ps+.95,.18),(ps+1.6,.75),(T0['s_open'],.9),(wt-.1,.9),(wt+.25,.10),(T0['i_not'],.10),(T0['i_careful'],.55),(SH,.8),(SH+.1,1),(END,1)])
kit=env([(0,0),(IN-.35,0),(IN+.05,1),(SH-.25,1),(SH+.15,0),(END,0)]);out=env([(0,1),(IN-.35,1),(IN+.05,0),(HO-.3,0),(HO+.1,1),(CO-.02,1),(CO+.1,1.25),(END,.9)]);sho=env([(0,0),(SH-.3,0),(SH+.1,1),(HO-.3,1),(HO+.1,0),(CO,0),(CO+.3,.35),(END,.3)])
fit=lambda b:b[:n] if len(b)>=n else np.pad(b,((0,n-len(b)),(0,0)))
s.amb(fit(bed('rain-outside',END+.2))*db(-16.5)*out*qt+fit(bed('rain-indoors',END+.2))*db(-22.5)*kit*qt,0,0,.02,.6);s.amb(fit(bed('wind',END+.2))*(db(-27)*(1-sho)+db(-21)*sho)*qt,0,0,.02,.6)
se=sea(END+.2);se=se/np.sqrt((se**2).mean())*.1;s.amb(fit(se)*db(-15)*sho*env([(0,1),(DA,1),(DA+.5,.7),(END,.7)]),0,0,.02,.6);s.amb(fit(bed('fire-soft',END+.6))*db(-23)*kit*qt,0,0,.02,.3)
ck=lev(P.raw('clock'));ck=np.tile(ck,12)
for a_,b_ in((IN,ps),(T0['s_open'],wt)):s.fx(fade(ck[:int((b_-a_)*SR)],.3,.02),a_,-31,.15,.35,'ambience','clock')
# actions
rec('door-creak-heavy',T0['stare']+.0,-27,.2,.4,cut=1.0)
for i,f in enumerate((740,757,774)):
    if A0['walks']<=f<A0['walks']+L0['walks']:rec('step-soft-wood',at('walks',f),-12+i,.1,.5);s.fx(sandstep(i),at('walks',f),-14,.1,.3)
s.fx(lev(cloth(6)),T0['walks']+.4,-19,.1);s.fx(lev(cloth(9)),T0['ring']+.2,-20,.1)
clay=lambda i,g=1.:(lambda u:(np.pad(china(i,.30),(0,len(u)))[:len(u)]*np.exp(-u/.035)*.5+modes(.35,[212,388,640,1130],[.035,.028,.02,.012],[.5,.4,.25,.12],i)*1.1+noise(len(u),120,900,i,-.4)*np.exp(-u/.012)*.35)*g)(T(.35))
s.fx(lev(clay(3)),at('ring',max(SC['PUT'],A0['ring']+1)),-9,.1,.45)
u=T(.62);sip=noise(len(u),700,3600,77,-.35)*(np.sin(np.pi*u/.62)**.7)*(.55+.45*np.sin(2*np.pi*13*u+2*np.sin(2*np.pi*3*u)));s.fx(lev(sip),max(T0['drink']+.1,at('drink',SC['LIP0']+4)),-13,-.05,.3);s.fx(lev(gulp(4)),min(at('drink',SC['LIP1']+6),T0['good']-.25),-9,-.05,.3)
s.fx(lev(clay(14)),T0['salt']+.03,-15,.1,.4)
# the supper: cloth, the watch case, sea water on the floor, a far horn
s.fx(lev(cloth(5)),T0['p_ring']+.3,-21,.1);s.fx(lev(modes(.5,[2100,3350,5200],[.10,.07,.04],[.4,.3,.2],3)),T0['i_ring1']+.15,-22,.1,.5);s.fx(lev(cloth(8)),at('i_watch',616),-19,.1);s.fx(lev(modes(.6,[1750,2900,4400],[.16,.10,.05],[.4,.3,.2],5)),at('i_watch',628),-17,.1,.5)
def drop(i):u=T(.22);f=900+320*np.sin(i*2.3);return np.sin(2*np.pi*(f*u+2600*u*u))*np.exp(-u/.028)*(1-np.exp(-u/.002))+noise(len(u),1200,6000,i+300,-.3)*np.exp(-u/.006)*.35
k=0;t=dr-.55
while t<T0['i_careful']-.2:s.fx(lev(drop(k)),t,-12-3*(k%3)-(6 if t>T0['i_not'] else 0),(-.35,.3,.05)[k%3],.55,'effects','drop');t+=(.43,.31,.52,.38)[k%4];k+=1
for t_,g_ in((T0['horn']+.05,-18),(T0['r_will']+2.1,-21)):s.fx(horn(),t_,g_,-.4,1.2,'effects','horn')
# the shore: two people wade in, the bell, the humming
for i,f in enumerate(range(133,206,17)):s.fx(splash(i),at('r_walk',f),-11-i,(-.15,.15)[i%2],.4)
pl_=np.load('/root/r/pull.npy')
def bells(t0,t1,base,g,near):
    t=t0
    while t<t1:s.fx(fade(bellrope(int(t*7)%5,near),.001,.8),t,g,.12,1.,'effects','bell');t+=54/24
bt=at('r_count',208+27)
bells(bt-54/24*2,bt-.1,0,-25,.25);bells(bt,T0['r_home']-.2,0,-19,1.);bells(bt+54/24*4,T0['h_live']-1.2,0,-24,.35)
for i in range(7):s.fx(splash(40+i,.6),T0['r_home']+.2+i*.72,-19,.2-.06*i,.5)
hu=hum(TUNE1,9,1.5);s.fx(hu,T0['r_home']+5.15,-16,.05,.5,'effects','hum');hu=hum(TUNE0,5,1.3);s.fx(hu,T0['r_turn']+.1,-17,-.1,.8,'effects','hum')
s.fx(lev(cloth(11)),T0['h_live']+.2,-22,.1)
# score
s.low(0,T0['fog']+.4,'A1',-13,.05,.8);s.pad(0,T0['fog']+1,'A2 E3',-20,.12,.3,1.2);s.key(T0['drown']+1.62,'A3',-15);s.key(T0['drown']+1.64,'Bb3',-21)
q=.43;tune=['A3','C4','E4','A3','D4','F4','Ab3','B3','E4','A3','C4','E4','Bb3','D4','F4','A3','C4','E4','Ab3','B3','E4','A3','C4','E4','Bb3','D4','F4','Ab3','B3','D4']
def waltz(t0,t1,g=0,slow=1.):
    k=0
    while t0+k*q*slow<t1:
        t=t0+k*q*slow;m=k%3;s.key(t,tune[k%len(tune)],(-22 if m==0 else -26)+g,.6)
        if m==0:s.key(t,('A2','D2','E2')[(k//3)%3],-19+g,.8)
        k+=1
waltz(at('always',L1['w2'])+1.0,ps-.45)
s.low(T0['drink'],ps-.02,'D2',-19,1.,.02);s.key(ps+.05,'A1',-10);s.key(ps+.05,'Eb3',-17);s.pad(T0['smile']-.2,T0['s_open']+.3,'A2 Eb3 A3',-17,.12,.8,.8);s.low(T0['smile']-.3,T0['s_open']+.3,'A1',-13,.8,.8)
s.low(T0['p_ring'],T0['w_wife']+.3,'D2',-18,1.5,1.);s.key(at('i_ring2',250),'A3',-18);s.key(at('i_ring2',250)+1.15,'Bb3',-20)
s.pad(q2('k2')-.1,q2('p9b')-.2,'F2 C3 A3',-22,.08,1.2,1.);s.key(q2('k2')+.1,'C4',-22);s.key(q2('k3')+.1,'A3',-22);s.key(q2('k4')+.2,'F3',-21);s.key(q2('k5')+.1,'E4',-20)
s.low(T0['p_more'],wt,'A1',-15,1.2,.03);s.key(wt-.1,'A1',-8);s.key(wt-.1,'Eb3',-15);s.key(wt-.08,'E3',-20)
hb=P.heart(54,66,T0['i_not']-wt);s.fx(hb/np.abs(hb).max()*.3,wt+.2,-9,0,0,'effects','heart')
s.pad(q2('i18')-.2,T0['horn'],'D3 A3 F4',-22,.08,1.5,1.5);s.low(q2('i20'),T0['horn'],'D2',-20,1.5,1.)
s.low(T0['horn'],T0['r_walk'],'D2',-13,.8,.8);s.pad(T0['r_ina']-.3,T0['r_count'],'D3 F3 A3 E4',-17,.12,1.2,1.2)
k=0;t=T0['r_walk']
while t<T0['r_eleven']+.6:s.key(t,('D2','D2','F2','D2','Bb1','C2')[k%6],-15+min(4,k*.4));s.key(t+.28,('A3','D4','F4','E4')[k%4],-22);t+=.56;k+=1
s.low(T0['r_count'],T0['r_eleven']+.8,'D1',-12,1.,.5);s.pad(T0['r_eleven']+.7,T0['r_dawn'],'F3 A3 C4 F4',-17,.08,.6,1.5);s.low(T0['r_eleven']+.7,T0['r_dawn'],'F1',-16,.6,1.5)
s.pad(T0['r_dawn'],T0['h_live']-.2,'D3 A3 D4',-20,.08,1.2,1.6);s.key(T0['r_dawn']+5.0,'A3',-20)
waltz(a3('w39')+.1,a3('i31')+4.3,-1,1.25)
s.pad(a3('w40')+.3,END-.1,'F2 C3 A3 E4',-16,.08,.9,1.4);s.low(a3('w40')+.3,END-.1,'F1',-17,.9,1.4)
for i,n_ in enumerate(('A3','C4','E4','F4','E4','C4')):s.key(a3('w40')+1.0+i*.62,n_,-19)
s.done(END,(END+.35,END+3))
z=np.load(H+'stems/307.npz');G=dict(music=-4.5,ambience=-4.5,effects=-2.,foley=-1.5);dk=np.zeros(n)
for a_,b_,_ in CAP:dk[max(0,int((a_-.08)*SR)):int((b_+.05)*SR)]=1
dk=uniform_filter1d(dk,int(.16*SR))[:,None];DU=dict(music=-3.5,ambience=-3,effects=-6.5,foley=-2)
x=sum(z[k][:n].astype(float)*10**((G.get(k,0)+DU.get(k,0)*dk)/20) for k in z.files if k!='D');x=sosfilt(butter(2,32,'high',fs=SR,output='sos'),x,axis=0);x=eq(x,('hi',8500,.8))
import pyloudnorm as pl
g0=10**((-14.5-pl.Meter(SR).integrated_loudness(x))/20);y=x*g0;p=np.abs(y).max(1);k=int(.004*SR);g=uniform_filter1d(minimum_filter1d(np.minimum(1,10**(-1.6/20)/np.maximum(p,1e-9)),2*k+1),2*k+1);y=y*g[:,None];f=int(.35*SR);y[-f:]*=np.linspace(1,0,f)[:,None];wavfile.write(OUT,SR,y.astype(np.float32))
print('length',round(END,2),'picture',round(PIC,2),'loudness',round(pl.Meter(SR).integrated_loudness(y),1),'peak',round(20*np.log10(np.abs(y).max()),1))
CAP.sort()
bad=[(a[2],b[2]) for a,b in zip(CAP,CAP[1:]) if a[1]>b[0]+.02];print('overlapping lines',bad)
r=lambda a,b:round(float(20*np.log10(np.sqrt((y[int(a*SR):int(b*SR)]**2).mean())+1e-9)),1)
v=z['narration'][:n].astype(float)*g0
for a,b,t in CAP:
    i,j=int(a*SR),int(b*SR);rest=y[i:j]-v[i:j];print(f'{a:5.2f} {b:5.2f}  voice over the rest {20*np.log10(np.sqrt((v[i:j]**2).mean())/np.sqrt((rest**2).mean())):.1f} dB  {t}')
json.dump(dict(cap=CAP,PIC=PIC,END=END,T0=T0),open('/root/short/caps_full.json','w'))
