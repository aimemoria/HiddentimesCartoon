"""Sound of the salt-tea scene. Every contact comes from the animation data; direction, distance and echo come from the camera of that shot. mix.py out.wav report.json"""
import sys,json,re,ast,numpy as np
OUT,REP=sys.argv[1:3];sys.argv=[sys.argv[0],'none','x']
src=open('/home/claude/lw/film_audio/film_mix.py').read();exec(src[:src.index("if __name__=='__main__':")])
exec([l for l in open('/home/claude/lw/film_audio/mix_lw.py') if l.startswith('def scribble')][0])
sys.path.insert(0,'/root/s');import place as P
from scipy.io import wavfile
from scipy.signal import resample_poly
sys.path.insert(0,'/root/d7');from act import rig
F=24;BLACK=10;SCR=json.load(open('/root/d7/score.json'));NF=SCR['NF'];at=lambda f:(BLACK+f)/F;END=at(NF);s=Sc(305,36);LOG=[];LN=SCR['lines']
t=open('/root/d7/film.py').read();SHOTS=eval(re.search(r'SHOTS=(\[.*?\n\])',t,re.S)[1],{'NF':NF});y=lambda p:(p[0],p[2],-p[1])
for i,q in enumerate(SHOTS):P.CAM[i]=(y([(a+b)/2 for a,b in zip(q[3],q[4])]),y([(a+b)/2 for a,b in zip(q[5],q[6])]))
shot=lambda f:next((i for i,q in enumerate(SHOTS) if q[1]<=f<q[2]),len(SHOTS)-1)
lev=lambda x:x/(act_rms(x)+1e-9)*.1
def onset(x):e=uniform_filter1d(np.abs(x),int(.003*SR));return int(np.argmax(e>.25*e.max()))
def log(k,f):LOG.append(dict(sound=k,shot=SHOTS[shot(f)][0],frame=int(f),time=round(at(f),3)))
def hit(k,f,p,db,lpf=0,dur=0,x=None):
    x=lev(P.pick(k) if x is None else x);o=onset(x);x=lp(x,lpf) if lpf else x
    if dur:x=fade(x[:int(dur*SR)+o],.002,min(.45,dur*.35))
    P.put(s,shot(f),x,at(f)-o/SR,p,db,'foley',1.6,k);log(k,f)
def soft(x,f,p,db,k):P.put(s,shot(f),lev(x),at(f),p,db,'foley',1.6,k);log(k,f)
def take(n,f0,f1,f,p,db,hp=0,pad=.04):
    r,q=wavfile.read('/root/s/takes/'+n+'.wav');q=q.astype(float)/32768;q=q if q.ndim==1 else q.mean(1);q=resample_poly(q,SR,r) if r!=SR else q;q=q[int((f0/F-pad)*SR):int((f1/F+pad)*SR)];q=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),q) if hp else q;soft(fade(q,pad,pad*2),f-1,p,db,'chair take')
W,A=rig('w2'),rig('i3');dw,da=(np.load(f'/root/d7/{k}_perf.npz') for k in('w2','i3'));_,Qw=W.fk(dw['L'],dw['r']);_,Qa=A.fk(da['L'],da['r']);PR=np.load('/root/d7/props.npz')
w=lambda b,f:y(Qw[min(f,NF-1),W.i[b]]);n=lambda b,f:y(Qa[min(f,NF-1),A.i[b]]);cup=lambda f:y(PR['mug'][min(f,NF-1)])
vary=lambda x,r:np.interp(np.arange(int(len(x)/r))*r,np.arange(len(x)),x)
def br(kind,f,p,db,r=1.,lpf=0):x=vary(P.pick(kind),r);soft(lp(x,lpf) if lpf else x,f,p,db,kind)
def clay(i,g=1.):   # a full stoneware cup on oak: dull knock of wood, short ring damped by the tea
    u=T(.35);return (china(i,.30)[:len(u)]*np.exp(-u/.035)*.5+modes(.35,[212,388,640,1130],[.035,.028,.02,.012],[.5,.4,.25,.12],i)*1.1+noise(len(u),120,900,i,-.4)*np.exp(-u/.012)*.35)*g
# Will sits
soft(cloth(3),4,w('Spine2',4),-22,'cloth');hit('step-soft-wood',12,w('LeftFoot',12),-17);hit('step-hard-shoe',28,w('RightFoot',28),-19,3200);soft(cloth(4),24,w('Hips',24),-19,'cloth')
take('s2-32',17,33,38,'chair',-9);hit('wood-crack',45,'chair',-19,2600);soft(cloth(6),44,w('Hips',44),-17,'cloth');br('breath',50,w('Head',50),-19,.88);take('s2-32',19,33,60,'chair',-17);hit('step-hard-shoe',60,w('RightFoot',60),-23,2600);hit('step-hard-shoe',72,w('LeftFoot',72),-22,2800);soft(cloth(9),78,w('RightForeArm',78),-22,'cloth');hit('step-soft-wood',98,w('LeftHand',98),-25,1500,.12)
# Ina's boots and skirt
k=0
for sd in('Left','Right'):
    for a,b in SCR['contacts']['ina'][sd]:
        if a<8:continue
        p=n(sd+'Foot',a);p=(p[0],0,p[2]);hit('step-hard-shoe',a,p,-14.5-(k%2)*1.2,3800);hit('step-soft-wood',a,p,-20);k+=1
for f in range(12,136,15):soft(vary(cloth(40+f),.82),f,n('Hips',f),-21-(f%4)*.6,'skirt')
soft(cloth(71),146,n('Spine2',146),-21,'cloth')
hit('cup',SCR['PUT'],cup(172),-8,x=clay(3));soft(cloth(72),SCR['LET']+14,n('RightForeArm',194),-23,'cloth');soft(cloth(73),222,n('Hips',222),-24,'skirt')
br('breath-scared',206,w('Head',206),-20,.96)
# he takes the cup, drinks, puts it down
soft(cloth(80),350,w('RightForeArm',350),-19,'cloth');take('s2-32',19,33,352,'chair',-19);hit('cup touch',SCR['GR'],cup(368),-22,x=clay(8)[:int(.12*SR)]);u=T(.16);hit('cup lifts',SCR['LIFT']+1,cup(380),-21,x=noise(len(u),260,1700,5,-.5)*np.sin(np.pi*u/.16)**2);soft(cloth(81),392,w('RightForeArm',392),-21,'cloth')
u=T(.62);sip=noise(len(u),700,3600,77,-.35)*(np.sin(np.pi*u/.62)**.7)*(.55+.45*np.sin(2*np.pi*13*u+2*np.sin(2*np.pi*3*u)))+sum(gulp(20+i)[:1]*0 for i in range(1)).sum();soft(sip,SCR['LIP0']+4,w('Head',418),-19,'sip');soft(gulp(4),SCR['LIP1']+9,w('Neck',449),-15,'swallow')
br('breath',456,w('Head',456),-20,1.06);hit('cup',SCR['DOWN'],cup(470),-11.5,x=clay(14));soft(cloth(83),482,w('RightForeArm',482),-22,'cloth');hit('wood-crack',500,'chair',-27,1800)
for p_,am,who,hd in((PR['ph'],PR['amp'],'w2',w),(PR['phi'],PR['ai'],'i3',n)):
    p_=np.broadcast_to(p_,(NF,));q=0
    for f in range(80,NF):
        if np.sin(p_[f-1])<0<=np.sin(p_[f]) and not any(LN[l]-6<f<LN[l]+34 for l in('i2','w4','i3','w5')) and not any(abs(f-x)<22 for x in(206,456)) and not 404<f<452:br('breath',f,hd('Head',f),(-26 if who=='w2' else -29)+3*min(1.4,float(np.broadcast_to(am,(NF,))[f])),((.9,1.04,.97) if who=='w2' else (1.24,1.31,1.2))[q%3]);q+=1
br('breath-scared',640,w('Head',640),-21,.88)
for l,who,db,vb in(('i2','i3',-.8,.2),('w4','w2',-2.4,.2),('i3','i3',-.8,.2),('w5','w2',-1.4,.2)):
    p=(n if who=='i3' else w)('Head',LN[l]);pan,_=P.ears(shot(LN[l]),p);s.say(l,at=at(LN[l]),db=db,pan=pan*.35,verb=vb);log('voice '+l,LN[l])
s.vo('w7',at=at(LN['w7']),db=.4);log('voice over w7',LN['w7'])
tt=np.arange(int((END+.4)*SR))/SR;L=len(tt);cuts=[at(q[1]) for q in SHOTS]+[END]
def per(v,ramp=.05):
    a=[];b=[]
    for i,q in enumerate(v):a+=[cuts[i]+(ramp if i else -1),cuts[i+1]-.01];b+=[q,q]
    return np.interp(tt,a,b)[:,None]
bed=lambda k:(lambda b:(b/np.sqrt((b**2).mean())*.1)[:L])(P.bed(k,END+.4,0));db=lambda v:10**(v/20);v0=at(LN['w7']);sink=np.interp(tt,[0,v0-2,v0+.5,END],[1,1,.45,.35])[:,None]
s.amb(bed('rain-indoors')*db(-19)*sink,0,0,.4,0);s.amb(bed('wind')*db(-27),0,0,.4,0);s.amb(bed('fire-soft')*db(-22)*sink*per([{'wide':1.2,'ina_what':.55,'ina_good':.55,'ina_smile':.45,'salt':.9}.get(q[0],.9) for q in SHOTS]),0,0,.3,0)
hush=at(SCR['LIP1']+4);ck=lev(P.raw('clock'));ck=np.tile(ck,int(np.ceil(END/(len(ck)/SR)))+1);s.fx(fade(ck[:int(hush*SR)],.3,.25),.1,-29,.15,.35,'ambience','clock');c1=at(560);s.fx(fade(ck[:int((END-c1)*SR)],1.2,.3),c1,-27,.15,.45,'ambience','clock')
h0,h1=at(566),END-.3;hb=P.heart(54,84,h1-h0);hb=hb/np.abs(hb).max()*.26;s.fx(hb*np.interp(np.arange(len(hb))/SR,[0,3,h1-h0],[.05,.6,1]),h0,-7,0,0,'effects','heart')
# score: warm while she comes, holds its breath for the sip, and turns cold with her smile
s.pad(at(6),at(210),'D3 A3 F4' if all(q in N for q in('A3','F4')) else 'D3','' and 0 or -26,.12,3,2.5);s.key(at(110),'D4',-23);s.key(at(172)+.4,'A3' if 'A3' in N else 'D4',-24);s.pad(at(250),at(404),'D2 A2',-25,.10,2,1.)
s.low(at(446),at(500),'D2',-21,.8,1.2);s.key(at(448),'Eb3',-19);s.key(at(560),'D3',-20);s.pad(at(556),END,'D2 A2 Eb3',-21,.10,2.4,.6);s.low(at(590),END,'A1',-17,2.2,.5);s.key(at(650),'Eb4' if 'Eb4' in N else 'Eb3',-20)
s.done(END,(END+.35,END+3))
z=np.load(H+'stems/305.npz');x=sum(z[k][:int(END*SR)].astype(float) for k in z.files if k!='D');x=sosfilt(butter(2,28,'high',fs=SR,output='sos'),x,axis=0);x=eq(x,('lo',95,.5),('hi',8500,.6))
import pyloudnorm as pl
g0=10**((-17.-pl.Meter(SR).integrated_loudness(x))/20);z_=x*g0;p=np.abs(z_).max(1);k=int(.004*SR);c=10**(-2./20);g=uniform_filter1d(minimum_filter1d(np.minimum(1,c/np.maximum(p,1e-9)),2*k+1),2*k+1);z_=z_*g[:,None];f=int(.5*SR);z_[-f:]*=np.linspace(1,0,f)[:,None];wavfile.write(OUT,SR,z_.astype(np.float32));print('length',round(END,2),'loudness',round(pl.Meter(SR).integrated_loudness(z_),1),'peak',round(20*np.log10(np.abs(z_).max()),1))
for k in z.files:
    if k!='D':print(k,round(20*np.log10(np.sqrt((z[k].astype(float)**2).mean())+1e-9)+20*np.log10(g0),1),end=' ')
json.dump(dict(events=LOG),open(REP,'w'),indent=1)
