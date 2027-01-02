"""Acting of the faces: expression curves, blinks, eyelids, gaze and lips timed to the recorded lines"""
from act import *
import json
SCR=json.load(open('/root/d7/score.json'));LN=SCR['lines'];NF=SCR['NF'];fr=np.arange(NF)
VIS={'AA':dict(o=.62),'AO':dict(o=.50,pr=.35),'AH':dict(o=.46),'AE':dict(o=.52,r=.15),'AW':dict(o=.58,pr=.30),'EH':dict(o=.36,r=.15),'EY':dict(o=.32,r=.35),'IH':dict(o=.26,r=.2),'IY':dict(o=.18,r=.42),'OW':dict(o=.34,pr=.6),'UH':dict(o=.24,pr=.5),'UW':dict(o=.16,pu=.7),'M':dict(c=.8),'B':dict(c=.8),'P':dict(c=.8),'F':dict(o=.08,e=.5),'V':dict(o=.08,e=.5),'W':dict(o=.10,pu=.85),'R':dict(o=.16,pr=.42),'L':dict(o=.26),'TH':dict(o=.20),'DH':dict(o=.18),'T':dict(o=.13,r=.1),'D':dict(o=.13,r=.1),'N':dict(o=.13,r=.08),'S':dict(o=.08,r=.25),'Z':dict(o=.08,r=.22),'JH':dict(o=.12,pr=.45),'SH':dict(o=.1,pr=.5),'G':dict(o=.22),'K':dict(o=.22),'NG':dict(o=.2),'HH':dict(o=.26),'Y':dict(o=.14,r=.3),'AY':dict(o=.54,r=.14),'ER':dict(o=.20,pr=.42),'OY':dict(o=.42,pr=.45),'CH':dict(o=.12,pr=.48),'ZH':dict(o=.1,pr=.48),'SIL':{}}
KEY=dict(o=[('jawOpen',.62),('mouthLowerDown',.45),('mouthUpperUp',.25)],pr=[('mouthFunnel',.9)],pu=[('mouthPucker',.95)],r=[('mouthStretch',.55),('mouthUpperUp',.2)],c=[('mouthClose',.0),('mouthPress',.8),('mouthRollLower',.35)],e=[('mouthRollLower',.7),('mouthUpperUp',.4)])
def lips(C,lines,gain=1.):
    J=json.load(open('/root/d7/lips.json'));sub=np.arange(NF*4)/4.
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
    R=rig(who);d=np.load(f'/root/d7/{who}_perf.npz');D,P=R.fk(d['L'],d['r']);h=R.i['Head'];ey=np.load(f'/root/d7/{who}_rig.npz')['eyes'].mean(0)*R.k;e=P[:,h]+np.einsum('fij,j->fi',D[:,h],ey-R.h[h]);T=np.load('/root/d7/props.npz')[key];v=np.einsum('fji,fj->fi',D[:,h],T-e);p=np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]));y=np.arctan2(v[:,0],-v[:,1]);print('  gaze yaw raw max',who,np.abs(np.degrees(y)).max().round(),'lim',np.degrees(lim[1]).round());cap=min(lim[1],np.radians(23));y=cap*np.tanh(y/cap);p=np.where(p<0,lim[0]*np.tanh(p/lim[0]),.28*np.tanh(p/.28))
    rng=np.random.default_rng(seed);c=np.zeros(2);j=np.zeros((NF,2))
    for f in range(NF):
        if rng.random()<.07:c=rng.normal(size=2)*[.014,.026]
        j[f]=c
    return gf(y,.6)+gf(j[:,1],.5),gf(p,.6)+gf(j[:,0],.5)
def curves(who):
    C={};add=lambda n,ks,m=1.:C.__setitem__(n,C.get(n,0)+E(ks)*m)
    if who=='w2':
        G,Lp,D,D2=SCR['GR'],SCR['LIP0'],SCR['LIP1'],SCR['DOWN'];y,p=gaze(who,'eyeW',2)
        add('browInnerUp',[(0,.10),(50,.15),(110,.35),(186,.30),(200,1.05),(240,.85),(264,.95),(292,.55),(318,.60),(360,.75),(410,.55),(436,.35),(443,0),(455,0),(466,.70),(474,.70),(516,.75),(560,.85),(600,.75),(634,1.25),(NF,1.35)])
        add('browOuterUp',[(0,.05),(186,.08),(200,.45),(228,.25),(264,.40),(292,.15),(444,.05),(470,.20),(520,.35),(560,.25),(610,.10),(634,.45),(NF,.35)])
        add('browDown',[(0,.25),(20,.45),(60,.20),(110,.05),(330,.10),(372,.22),(436,.10),(443,1.5),(454,1.35),(463,.25),(472,.05),(NF,0)])
        add('eyeWide',[(0,0),(186,.0),(198,.55),(226,.35),(262,.45),(290,.10),(440,0),(470,.15),(600,.1),(632,.60),(NF,.50)])
        add('eyeSquint',[(0,.18),(60,.15),(180,.10),(196,0),(296,.10),(312,.35),(332,.15),(438,.15),(443,1.0),(454,.90),(463,.30),(470,.12),(518,.15),(544,.45),(588,.42),(612,.10),(628,0),(NF,0)])
        add('cheekSquint',[(0,0),(306,0),(316,.28),(334,.10),(440,.1),(444,.85),(455,.7),(464,.1),(528,.1),(546,.50),(590,.42),(616,.05),(NF,0)]);add('noseSneer',[(0,0),(439,0),(444,1.6),(455,1.4),(465,0),(NF,0)])
        add('mouthSmile',[(0,0),(60,.05),(110,.22),(182,.18),(198,0),(300,0),(312,.48),(334,.30),(362,.10),(458,0),(480,.12),(516,.18),(546,.45),(590,.42),(612,.18),(634,.03),(NF,0)])
        add('mouthFrown',[(0,.15),(60,.12),(110,0),(196,.20),(240,.30),(300,.05),(360,.18),(436,.05),(446,.80),(457,.72),(465,.25),(480,.10),(600,.05),(640,.50),(NF,.55)])
        add('mouthPress',[(0,.15),(20,.35),(60,.10),(280,.15),(296,.35),(301,0),(320,.10),(372,.30),(406,.25),(410,0),(441,0),(445,.3),(456,.3),(466,.15),(508,.2),(514,0),(556,.1),(NF,.10)])
        add('jawOpen',[(0,.02),(38,.05),(52,.10),(62,.02),(194,.02),(206,.09),(230,.04),(262,.05),(408,.02),(415,.20),(424,.17),(437,.14),(442,.02),(449,.05),(453,0),(478,.05),(620,.02),(646,.12),(NF,.10)])
        add('mouthFunnel',[(0,0),(407,0),(414,.45),(437,.40),(443,.05),(NF,0)]);add('mouthRollLower',[(0,0),(442,0),(448,.35),(462,0),(NF,0)])
        add('mouthStretch',[(0,0),(442,0),(447,1.4),(456,1.2),(465,0),(NF,0)]);add('mouthLeft',[(0,0),(443,0),(448,.7),(456,.55),(465,0),(NF,0)]);add('mouthShrugLower',[(0,0),(442,0),(447,1.),(456,.9),(465,0),(NF,0)])
        lips(C,('w4','w5'),1.1);b=blinks([18,57,101,139,187,233,247,288,331,357,388,409,443,466,507,541,575,601,617,655,690]);asym=.86
        for n,s in(('browInnerUp',1),('mouthPress',2),('mouthSmile',3)):C[n]=C.get(n,0)+tw(.10,s)
    else:
        y,p=gaze(who,'eyeA',7)
        add('browInnerUp',[(0,.10),(60,.15),(120,.10),(186,.25),(250,.20),(264,.55),(292,.50),(330,.25),(400,.35),(450,.55),(468,.95),(492,.80),(545,.55),(580,.20),(NF,.05)])
        add('browOuterUp',[(0,.05),(130,.05),(190,.15),(256,.12),(264,.75),(290,.40),(330,.12),(404,.18),(450,.30),(468,.70),(500,.45),(556,.35),(590,.22),(NF,.18)])
        add('browDown',[(0,.18),(130,.22),(176,.10),(200,0),(NF,0)])
        add('eyeWide',[(0,0),(250,0),(264,.35),(300,.15),(400,.10),(430,.45),(470,.55),(520,.30),(566,.25),(596,.60),(NF,.65)])
        add('eyeSquint',[(0,.15),(130,.22),(190,.30),(250,.20),(264,.0),(330,.18),(400,.10),(430,0),(546,.0),(566,.35),(592,.12),(NF,.05)])
        add('mouthSmile',[(0,.12),(120,.10),(184,.42),(240,.46),(258,.20),(290,.15),(320,.36),(360,.30),(410,.12),(466,.18),(486,.42),(530,.30),(548,.40),(574,.70),(620,.74),(NF,.72)])
        add('cheekSquint',[(0,0),(180,.1),(240,.2),(262,0),(330,.12),(420,0),(556,.05),(576,.55),(600,.25),(NF,.12)]);add('mouthDimple',[(0,0),(556,0),(580,.5),(NF,.5)])
        add('jawOpen',[(0,.01),(170,.02),(250,.02),(418,.02),(436,.10),(462,.07),(500,.06),(530,.02),(NF,.02)]);add('mouthPress',[(0,.05),(130,.25),(176,.20),(190,0),(NF,0)])
        add('mouthUpperUp',[(0,0),(558,0),(580,.03),(NF,.03)])
        lips(C,('i2','i3'),1.05);b=blinks([31,70,109,150,193,236,257,301,327,366,407,455,505,548]);asym=.90
        for n,s in(('browInnerUp',11),('mouthSmile',13)):C[n]=C.get(n,0)+tw(.07,s)*(fr<560)
    import life
    J=json.load(open('/root/d7/lips.json'));sp=np.zeros(NF)
    for k in(('w4','w5') if who=='w2' else ('i2','i3')):e_=np.array(J[k]['env'],float);a_=LN[k];sp[a_:a_+len(e_)]=np.maximum(sp[a_:a_+len(e_)],(e_/e_.max())[:NF-a_])
    pr_=np.load('/root/d7/props.npz');bt_=np.sin(pr_['ph' if who=='w2' else 'phi']);st_=E([(0,0),(560,0),(580,.42),(NF,.45)]) if who=='i3' else E([(0,0),(436,0),(443,.8),(456,.8),(464,0),(NF,0)])    # Ina goes unnaturally calm at the end
    ev_=[('lips',294,.9),('frown',286,.8),('swallow',326,1.),('browflick',303,.8),('part',216,1.),('frown',238,.9),('corner',318,.9),('swallow',574,.8),('frown',602,.8),('part',640,1.)] if who=='w2' else [('part',216,.8),('browflick',258,.8),('lips',300,.7),('corner',330,.8),('part',430,1.),('browflick',444,.7),('lips',520,.6)]
    TN=life.add(C,NF,sp,bt_,21 if who=='w2' else 57,st_,ev_)
    down=np.clip(-p-.04,0,.5);C['eyeBlink']=np.maximum(np.clip(down*1.05,0,.45),b);C['eyeWide']=C['eyeWide']*(1-b);C['eyeLookUp']=np.clip(p,0,.3)*1.2
    out={}
    C['cheekSquint']=C['cheekSquint']+.10*b;C['browDown']=C['browDown']+.05*b
    PAIR=('browOuterUp','browDown','eyeWide','eyeSquint','cheekSquint','noseSneer','mouthSmile','mouthFrown','mouthPress','mouthDimple','mouthUpperUp','mouthLowerDown','mouthStretch','eyeBlink','eyeLookUp')
    for n,c in C.items():
        c=c+TN.get(n,0)*(1 if n not in PAIR else 0);c=np.clip(c,-.3 if n in PAIR else 0,1.6)
        if n in PAIR:
            l=np.interp(fr-1.,fr,c)*asym if n not in('eyeBlink','eyeWide','eyeLookUp') else c;L_,R_=(l,c) if who=='w2' else (c,l);L_,R_=np.clip(L_+TN.get(n+'Left',0),0,1.6),np.clip(R_+TN.get(n+'Right',0),0,1.6);out[n+'Left']=L_;out[n+'Right']=R_
        else:out[n]=c
    br=dict(inn=.0060*C['browInnerUp']-.0045*C['browDown'],out=.0055*C['browOuterUp']-.0012*C['browDown']-.0025*np.clip(C['browInnerUp']-C['browOuterUp'],0,1),dx=-.0026*C['browDown']);return out,y,p,br
if __name__=='__main__':
    for w in('w2','i3'):o,y,p,b=curves(w);print(w,len(o),'gaze yaw',np.degrees(y[::40]).round().tolist(),'pitch',np.degrees(p[::40]).round().tolist())
