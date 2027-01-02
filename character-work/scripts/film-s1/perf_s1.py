"""Scene 1 'The knock', film frames 0-1003 at 24 fps on the locked soundtrack. Will writes, hears three knocks, opens the door; Ina comes in."""
from gait import *
import json,sys,os
NF=1003;fr=np.arange(NF);tt=fr/24.;W=rig('w2');A=rig('i3');w=Act(W,NF,0);a=Act(A,NF,300)
PLL=np.array(eval(os.environ.get('PLL','(-.30,.30,-.90)')));NLL=eval(os.environ.get('NLL','(-.02,-.30,-.95)'));DLL=eval(os.environ.get('DLL','(.97,-.16,-.09)'));LN=dict(w1=36,i1=533,w2=669);KN=(281,304,327);PLATE=365
SH0,SH1=374,392                                   # chair goes back
G0,LAT,PULL0,RELD=467,471,478,512                 # ring: closes, latch, pulls, lets go
ln=json.load(open('lips.json'))
def nod(k,am):
    x=np.zeros(NF);e=np.array(ln[k]['env']);x[LN[k]:LN[k]+len(e)]=e/e.max();return am*(gf(x,2.8)-.6*gf(x,10))
eyeP=lambda act,L_,r_:(lambda D,P:P[:,act.I['Head']]+np.einsum('fij,j->fi',D[:,act.I['Head']],np.array([0,-.09,.10])*act.R.k))(*act.fk(L_,r_))
# ================= WILL: body =================
idl,rid,_=ual.clip(W,'Sitting_Idle_Loop');n=len(idl)-1;L,r=stretch((idl,rid),(fr*.40)%n);L,r=place(L,r,(0,0),np.radians(90),0);h0=r[0,:2].copy();r=r.copy();r[:,:2]+=np.array([-.955,-.03])-h0;r[:,2]+=.620-r[:300,2].mean()
UP=.13
for b,k in(('Spine',.45),('Spine1',.35),('Spine2',.5)):L=w.pitch(L,b,np.full(NF,-UP*k))
sh=gf(np.interp(fr,[0,SH0,SH0+4,SH0+9,SH0+14,SH1,NF],[0,0,.14,.55,.86,1,1]),1.8);sh[:SH0-3]=0;chair=-.285*sh;r[:,0]+=chair;r[:,1]+=w.noise(.004,24,1)
# rises: hand-made clip, then walks
ex,rx,_=ual.clip(W,'Sitting_Exit');te=np.interp(fr,[0,388,412,NF],[4,4,23.5,23.5]);Lx,rx=stretch((ex,rx),gf(te,1.5,mode='nearest'));Lx,rx=place(Lx,rx,(0,0),np.radians(90),0);rx=rx.copy();rx[:,:2]+=np.array([-1.24,-.03])-rx[0,:2];rx[:,2]+=(.620-rx[0,2])*(1-ss((fr-392)/16.))
k_=ss((fr-384)/12.);L=slerp(L,Lx,k_[:,None]);r=r*(1-k_)[:,None]+rx*k_[:,None]
T=trek(w,[(-.94,-.02),(-.92,.35),(-.78,.90),(-.44,1.46),(-.10,1.87),(-.03,1.97)],[(411,'Left'),(425,'Right'),(440,'Left'),(454,'Right'),(466,'Left')],90,168,go=400,wide=.070)
Lw,rw=loop(W,'Walk_Formal_Loop',T['phase']);Li_,ri_=loop(W,'Idle_Loop',fr*.55)
def turned(L_,y):L_=L_.copy();L_[:,0]=rz(y-yaw(L_)*0)@L_[:,0];return L_
Lw=turned(Lw,T['yaw']);Li_=turned(Li_,T['yaw'])
s_=ss((fr-(T['end']-10))/16.);B=slerp(Lw,Li_,s_[:,None]);k_=ss((fr-402)/12.);L=slerp(L,B,k_[:,None])
z_=(rw[:,2]-.012)*(1-s_)+ri_[:,2]*s_-.010;q_=np.c_[T['xy'],z_];r=r*(1-k_)[:,None]+q_*k_[:,None]
# draws back as the door comes
bx=w.spl([(0,(0,0)),(PULL0-3,(0,0)),(497,(-.02,-.03)),(512,(-.10,-.07)),(530,(-.235,-.13)),(550,(-.27,-.145)),(640,(-.25,-.12)),(NF,(-.25,-.12))],4);st=ss((fr-472)/20.)
r[:,:2]+=bx+st[:,None]*np.stack([w.noise(.006,17,3),w.noise(.005,21,4)],1)
yb=gf(np.interp(fr,[0,PULL0,520,548,712,748,790,NF],np.radians([0,0,-16,-24,-22,-4,30,42])),6);L=add(W,L,'Hips',np.array([0,0,1.])*yb[:,None])      # turns after her as she passes
PL,PR=T['plants']['Left'],T['plants']['Right'];ye=np.radians(168);eL,eR=PL[-1],PR[-1]
fl=[(0,376,(-.44,.155),np.radians(99)),(385,398,(-.74,.10),np.radians(100)),(411,PL[0][1],PL[0][2],PL[0][3]),(440,PL[1][1] if PL[1][1] else 456,PL[1][2],PL[1][3]),(466,497,eL[2],eL[3]),(511,757,eL[2]+[-.27,-.13],eL[3]-.34),(774,NF,eL[2]+[-.30,-.06],eL[3]+.35)]
fR=[(0,366,(-.475,-.215),np.radians(80)),(377,410,(-.68,-.17),np.radians(82)),(425,PR[0][1],PR[0][2],PR[0][3]),(454,521,eR[2],eR[3]),(538,740,eR[2]+[-.25,-.11],eR[3]-.42),(757,NF,eR[2]+[-.24,-.16],eR[3]+.10)]
wr=w.spl([(0,1),(278,1.02),(286,.80),(310,.45),(330,.55),(346,.62),(364,.40),(378,.45),(384,.9),(391,.55),(402,.30),(414,.1),(424,0),(NF,0)],3)
L=add(W,L,'Hips',w.ax(L,'Hips')*(.16*wr*(1-ss((fr-384)/20.)))[:,None])
L,r=feet(W,L,r,{'Left':fl,'Right':fR},NF,sit_until=400)
for b,k in(('Spine',.13),('Spine1',.10),('Spine2',.09)):L=w.pitch(L,b,wr*k)
pl=w.spl([(0,0),(452,0),(466,.10),(PULL0,.09),(496,.02),(514,-.07),(540,-.03),(600,.02),(NF,.02)],4)
for b in('Spine','Spine1','Spine2'):L=w.pitch(L,b,pl*.4)
L=w.upright(L,r,np.ones(NF),share=.7)
rate=np.interp(fr,[0,281,310,340,400,470,500,512,580,680,NF],[.24,.24,.24,.30,.38,.42,.40,.60,.46,.38,.34]);amp=gf(np.interp(fr,[0,279,283,325,336,400,466,480,488,515,560,NF],[1,1,.12,.12,1.3,1.5,1.4,.35,.35,2.0,1.6,1.3]),5);L,br,ph=w.breathe(L,rate,amp)
st_=w.spl([(0,0)]+[(k+d,v) for k,m in zip(KN,(1,.35,.45)) for d,v in((0,.0),(4,m),(14,m*.4))]+[(360,0),(NF,0)],1.2);see=w.spl([(0,0),(508,0),(518,1),(550,.6),(660,.3),(NF,.2)],2)
for q,k in(('Left',1),('Right',-1)):L=add(W,L,q+'Shoulder',w.ax(L,'Spine2',(0,-1.,0))*(-k*(.035*st_+.02*see))[:,None])
# ================= INA: body (outside, then in) =================
con=[(723,'Right'),(740,'Left'),(757,'Right'),(774,'Left'),(790,'Right'),(807,'Left'),(824,'Right'),(841,'Left'),(858,'Right'),(875,'Left')]
Q=trek(a,[(.70,3.05),(.66,2.55),(.62,1.95),(.70,1.35),(.82,.75),(.84,.05),(.84,-1.9)],con,-14,0,stop=False,go=707,wide=.055)
Lw,rw=loop(A,'Walk_Formal_Loop',Q['phase']);Lj,rj=loop(A,'Idle_Loop',fr*.5);y=Q['yaw'];Lw=turned(Lw,y);Lj=turned(Lj,y);k_=ss((fr-708)/16.);Li=slerp(Lj,Lw,k_[:,None]);ri=np.c_[Q['xy'],(rj[:,2]*(1-k_)+(rw[:,2]-.010)*k_)]
ri[:,:2]+=(1-k_)[:,None]*np.stack([a.noise(.005,20,3),a.noise(.004,23,4)],1)
f0=np.array([np.sin(np.radians(-14)),-np.cos(np.radians(-14))]);p0=np.array([-f0[1],f0[0]])
c0=np.array([.70,3.05]);pl_=Q['plants'];lft=[(0,723+4,c0+f0*.08+p0*.085,np.radians(-8))]+[(x[0],x[1],x[2],x[3]) for x in pl_['Left']];rgt=[(0,707,c0+f0*.10-p0*.085,np.radians(-22))]+[(x[0],x[1],x[2],x[3]) for x in pl_['Right']]
ri[884:]=ri[883];lft[-1]=(lft[-1][0],None,*lft[-1][2:]);rgt[-1]=(rgt[-1][0],None,*rgt[-1][2:]);Li,ri=feet(A,Li,ri,{'Left':lft,'Right':rgt},NF)
Li=a.upright(Li,ri,np.ones(NF),share=.8,free=.018)
rai=np.interp(fr,[0,533,620,NF],[.42,.40,.30,.26]);ai=np.full(NF,1.1);ai[531:618]=.5;Li,bi,phi=a.breathe(Li,rai,gf(ai,4))
shv=np.interp(fr,[0,480,520,533,560,640,720,NF],[.9,1,.9,.35,.3,.35,.15,.1]);shiver=shv*(np.sin(tt*2*np.pi*7.1)+.6*np.sin(tt*2*np.pi*9.3+1))*(.6+.4*np.sin(tt*2*np.pi*.8))
for q,k in(('Left',1),('Right',-1)):Li=add(A,Li,q+'Shoulder',a.ax(Li,'Spine2',(0,-1.,0))*(-k*(.075*(1-.6*k_)+.007*shiver))[:,None])
# ================= looks =================
ina_e=eyeP(a,Li,ri);door=np.array([.50,2.4,1.45]);plate=np.array([.22,.0,.76]);hnd=np.array([.2,2.33,1.03]);pg=np.array([-.26,-.10,.79])
def tgts(act,ks,d=3):
    y=np.broadcast_to(ks[0][1],(NF,3)).astype(float).copy()
    for f1,v in ks[1:]:u=ss((fr-f1)/float(d))[:,None];y=y*(1-u)+np.broadcast_to(v,(NF,3))*u
    return y
# the pen: words, small lifts, pauses to think
RUN=[(19,53),(82,110),(158,202),(209,233)];wy=np.full(NF,-.018);wx=np.full(NF,-.265);on=np.zeros(NF,bool);lift=np.full(NF,.010);y_=-.018
for a0,b0 in RUN:
    f=a0
    while f<b0-3:
        g=min(f+int(5+4*((f*7)%5)/5),b0);m=np.arange(f,g+1);on[m]=True;wy[m]=y_-(m-f)*.00095;y_=wy[g]-.003;nx=min(g+3,b0);wy[g+1:]=y_;f=nx+1
wy=gf(wy,.8);lift=np.where(on,0,gf((~on).astype(float),4)*.022);lift=gf(lift,1.);wx=wx+on*(.0042*np.sin(tt*2*np.pi*3.3+.6*np.sin(tt*4))+.002*np.sin(tt*2*np.pi*5.7+1));wx=gf(wx,.9);nib=np.stack([wx,wy,0*wx+.79],1)
eyeW=tgts(w,[(0,nib),(56,(-.05,.45,.95)),(78,nib),(112,(-.02,.3,1.05)),(152,nib),(236,(-.30,.05,.80)),(KN[0]+5,door),(KN[1]+4,(-.25,.10,.80)),(KN[1]+12,door),(343,(-.24,-.10,.79)),(PLATE,plate),(386,door),(400,(-.75,.8,.3)),(414,door),(452,hnd),(474,(.12,2.4,1.5)),(507,ina_e),(655,(.30,2.6,.75)),(667,ina_e),(NF,ina_e)])
headW=tgts(w,[(0,pg),(60,pg+[.1,.2,.2]),(82,pg),(118,pg+[.1,.15,.24]),(156,pg),(240,pg+[0,0,.1]),(KN[0]+12,door-[0,0,.1]),(KN[2]+4,door),(348,pg+[.05,.2,.25]),(PLATE+3,plate+[0,.2,.12]),(394,(-.25,.85,1.05)),(409,(.1,2.4,1.2)),(424,door),(455,(.30,2.4,1.46)),(480,(.40,2.4,1.50)),(516,ina_e-[0,0,.05]),(655,ina_e-[0,0,.25]),(672,ina_e-[0,0,.04]),(NF,ina_e-[0,0,.04])],14)
L=w.look(L,r,gf(headW,3,axis=0),w.spl([(0,.75),(279,.75),(300,.92),(NF,.92)],5),torso=.26,maxyaw=1.45)
L=add(W,L,'Head',w.n3((.013,.012,.015),10,11));L=w.pitch(L,'Head',nod('w1',.07)+nod('w2',.15)+w.spl([(0,0),(507,0),(518,-.07),(545,-.02),(676,0),(692,.05),(712,.02),(NF,0)],3))
will_e=eyeP(w,L,r)
eyeA=tgts(a,[(0,(.3,2.1,.85)),(500,(.3,2.1,.9)),(515,will_e),(596,(-.2,1.2,1.0)),(604,will_e),(716,(.4,1.2,.9)),(748,will_e),(770,(.9,-.2,.9)),(NF,(.9,-3.,.9))])
headA=tgts(a,[(0,(.35,2.1,1.0)),(505,(.3,2.1,1.0)),(522,will_e-[0,0,.03]),(716,(.4,1.0,1.1)),(752,will_e*.6+np.array([.9,-.2,1.2])*.4),(782,(.9,-1.5,1.2)),(NF,(.9,-3.,1.2))],16)
Li=a.look(Li,ri,gf(headA,4,axis=0),np.full(NF,.92),torso=.18,sm=4.);Li=add(A,Li,'Head',a.n3((.012,.010,.013),11,72)+.004*shiver[:,None]);Li=a.pitch(Li,'Head',nod('i1',.13));Li=add(A,Li,'Head',a.ax(Li,'Head',(0,-1.,0))*a.spl([(0,0),(530,0),(560,.05),(596,.02),(610,.09),(700,.06),(740,0),(NF,0)],6)[:,None])
# ================= the door =================
HX,HY,RR=1.12,2.40,.92
th=np.radians(Pch([0,PULL0,PULL0+5,PULL0+12,PULL0+22,RELD-6,RELD+6,RELD+22,RELD+42,RELD+62,NF],[0,0,1.2,5.,13,24,37,56,69,75,76])(fr));th=gf(th,2.2);th[:PULL0-1]=0
RT=np.stack([HX-RR*np.cos(th)+.070*np.sin(th),HY-RR*np.sin(th)-.070*np.cos(th),0*th+1.02],1)
# ================= Will: hands =================
L0a,L1a=346,370;PZ=.7905;lay=gf(np.interp(fr,[0,L0a+4,L1a-5,NF],[0,0,1,1]),3)
tip0=np.stack([wx,wy,PZ+lift],1);tip1=np.array([-.235,-.10,PZ+.004]);tip=tip0*(1-lay)[:,None]+tip1*lay[:,None];tip[:,2]+=.022*np.sin(np.pi*lay)**2;tip[L1a+2:]=tip1
dw=np.array([-.52,-.32,.80])+np.stack([.05*np.sin(tt*2*np.pi*3.3)*on,.04*np.sin(tt*2*np.pi*1.7)*on,0*tt],1);dw=gf(dw,1.,axis=0);dl=np.array([-.45,-.89,.028]);l2=np.where(fr>=L1a+2,1,lay);pd=dw*(1-l2)[:,None]+dl*l2[:,None];pd/=np.linalg.norm(pd,axis=1)[:,None];grip=tip+pd*.064
tl=lambda M:np.repeat(M,NF,0) if len(M)==1 else M
Rh=tl(handrot(W,'Right',np.array([.88,.34,-.30]),np.array([-.30,.52,-.80])));Rl=tl(handrot(W,'Right',np.array([.92,.25,-.12]),np.array([-.2,.18,-.96])));Re=tl(handrot(W,'Right',np.array([.98,.10,-.05]),np.array([-.02,.30,-.95])));Rh=slerp(slerp(Rh,Rl,lay),Re,ss((fr-L1a-1)/9.));Rh=w.wob(Rh,np.stack([w.noise(.03,7,22),w.noise(.035,8,23),.05*np.sin(tt*2*np.pi*1.1)*on+w.noise(.03,9,24)],1))
PH=np.load('pen_w2.npz');wv=np.stack([w.noise(.022,8,22),w.noise(.022,9,23),.035*np.sin(tt*2*np.pi*1.1)*on+w.noise(.02,9,24)],1)+np.stack([.05*np.sin(tt*2*np.pi*3.3)*on,.03*np.sin(tt*2*np.pi*1.7)*on,0*tt],1)*.5;WB=Ro.from_rotvec(gf(wv,1.,axis=0)).as_matrix();hold=1-lay;pw=WB@PH['pen'];pd=np.where((l2<=0)[:,None],pw,pw*(1-l2)[:,None]+dl*l2[:,None]);pd/=np.linalg.norm(pd,axis=1)[:,None];Rh=slerp(WB@PH['Q'],Rh,lay)      # tripod grip solved in penhold.py; the pen moves with the hand
HL=np.linalg.norm(W.h[W.i['RightHandMiddle1']]-W.h[W.i['RightHand']]);hf=handframe(W,'Right');loc=lambda R,x,y,c:np.einsum('fij,j->fi',R,hf@np.array([x,y,c]))
tw_=(tip+np.einsum('fij,j->fi',WB,PH['w']))*(1-lay)[:,None]+(tip+pd*.064-loc(Rh,HL*1.35,.02,.078))*lay[:,None]
def leave(tr,f0,ks):y=w.spl([(f0-1,tr[f0]),(f0,tr[f0])]+[(f,np.array(p)) for f,p in ks]+[(NF,np.array(ks[-1][1]))],1.5);m=ss((fr-f0+2)/5.)[:,None];return tr*(1-m)+y*m
tw_=leave(tw_,L1a,[(376,(-.50,-.25,.86)),(384,(-.545,-.26,.822)),(394,(-.560,-.26,.822)),(402,(-.70,-.24,.90)),(412,(-.95,-.22,.80))])          # presses on the table's edge to get up
wR=1-ss((fr-398)/14.);L,e1=w.arm(L,r,'Right',tw_,Rh,np.array([-.30,-.42,-.85]),wR)
Rm=tl(handrot(W,'Left',np.array(DLL),np.array(NLL)));Rn=tl(handrot(W,'Left',np.array([.95,-.25,-.05]),np.array([-.02,-.05,-1.])));Rm=w.wob(slerp(Rm,Rn,ss((fr-372)/10.)),np.stack([0*tt,0*tt,w.noise(.03,16,25)],1))
lt=np.array([-.455,.185,PZ+.030])+np.stack([w.noise(.003,14,26),w.spl([(0,0),(80,-.008),(240,-.016),(NF,-.016)]),.014*st_],1);lt=leave(lt,368,[(376,(-.50,.28,.86)),(384,(-.545,.30,.822)),(394,(-.560,.30,.822)),(402,(-.70,.30,.90)),(412,(-.95,.30,.80))])
wL=1-ss((fr-398)/14.);L,e3=w.arm(L,r,'Left',lt,Rm,PLL,wL)
from scipy.spatial.transform import Rotation as Ro
P0R=w.fk(L,r)[1]
kt=rz(.3*th);dr=np.einsum('fij,j->fi',kt,np.array([.10,.95,-.22]));nr=np.einsum('fij,j->fi',kt,np.array([-.5,0,-.85]));Rr=handrot(W,'Right',dr,nr);RH=np.load('ring_w2.npz');TL=np.radians(float(os.environ.get('TL','35')));Ty=Ro.from_rotvec([0,TL,0]).as_matrix();ce=np.array([0,0,.0555]);kt=rz(.4*th);Rr=kt@(Ty@RH['Q'])
fa=RT-P0R[:,W.i['RightArm']];fa/=np.linalg.norm(fa,axis=1)[:,None];Rf=handrot(W,'Right',fa+np.array([0,0,-.25]),-np.cross(fa,np.array([0,0,1.]))+np.array([0,0,-.5]))      # after letting go the hand follows the forearm
q0=Ro.from_matrix(Rr);dq=(q0.inv()*Ro.from_matrix(Rf)).as_rotvec();Rr=(q0*Ro.from_rotvec(dq*ss((fr-RELD+13)/19.)[:,None])).as_matrix()
gr=RT+np.einsum('fij,j->fi',kt,Ty@(RH['w']-ce)+ce)      # hook grip solved in ringhold.py
off=w.spl([(0,(-.05,-.16,-.10)),(444,(-.05,-.16,-.10)),(455,(-.015,-.085,-.03)),(461,(-.006,-.04,-.014)),(G0,(0,0,0)),(NF,(0,0,0))],1.);off[G0+2:]=0
lo=w.spl([(0,(0,0,0)),(RELD-1,(0,0,0)),(RELD+4,(0,.022,.012)),(RELD+9,(.05,.065,.012)),(RELD+15,(.18,.07,-.03)),(RELD+26,(.36,.03,-.14)),(RELD+45,(.45,.02,-.25)),(NF,(.45,.02,-.25))],1.);lo[:RELD-2]=0
tr=gr+off+np.stack([-np.cos(th),-np.sin(th),0*th],1)*lo[:,:1]+np.stack([np.sin(th),-np.cos(th),0*th],1)*lo[:,1:2]+np.outer(lo[:,2],[0,0,1.]);rw_=ss((fr-440)/22.)*(1-ss((fr-RELD-1)/17.));L,e2=w.arm(L,r,'Right',tr,Rr,np.array(eval(os.environ.get("RP","(-.3,-.35,-.9)"))),rw_)
L,vR=w.drag(L,r,'Right',1-np.maximum(wR,rw_));L,vL=w.drag(L,r,'Left',1-wL,seed=40)
PEN=np.array([.62,.72,1.02,1.12]);RING=np.array([.86,.92,.98,1.04]);EDGE=np.array([.10,.10,.12,.15]);wig=(.05*np.sin(tt*2*np.pi*3.3)*on)[:,None]*np.array([1,.8,.4,.3])
cR=w.spl([(0,PEN),(281,PEN),(285,PEN+.06),(L1a-12,PEN*.9),(L1a-1,REL+.15),(382,EDGE),(396,EDGE),(412,LIMP),(440,REL),(452,OPEN),(460,OPEN+.05),(G0,RING),(RELD-3,RING),(RELD+6,REL+.1),(RELD+30,LIMP),(NF,REL)],1.8)+wig+(np.tanh(vR/1.2)*.08*(1-rw_)*(1-wR))[:,None]
L=w.fingers(L,'Right',cR,w.spl([(0,.7),(L1a-10,.62),(L1a,.25),(382,.1),(412,.2),(448,.1),(458,-.05),(G0,.85),(RELD-3,.85),(RELD+8,.15),(NF,.22)],1.5),seed=50)
cL=w.spl([(0,FLAT+[.07,.09,.11,.13]),(281,FLAT+[.07,.09,.11,.13]),(286,FLAT+.22),(302,FLAT+.13),(366,FLAT+.10),(382,EDGE),(396,EDGE),(412,LIMP),(NF,REL)],2);L=w.fingers(L,'Left',cL,w.spl([(0,-.25),(372,-.25),(412,.2),(NF,.22)],2),seed=60,thumbin=w.spl([(0,.25),(372,.25),(412,.2),(NF,.2)],2))
L=clear(W,L,r,'Left',1-ss((fr-398)/6.),PLL);L=clear(W,L,r,'Right',ss((fr-L1a)/4.)*(1-ss((fr-398)/6.)),np.array([-.30,-.42,-.85]))
# ================= Ina: hands folded against the cold, then walking =================
D,P=a.fk(Li,ri);Z=rz(gf(yaw(Li),4));fwd=lambda x,y:np.einsum('fij,j->fi',Z,np.array([x,y,0.]));pel=gf(P[:,A.i['Spine']],2,axis=0);YW=Z@np.eye(3)
CP=np.load('clasp_i3.npz');fo=1-ss((fr-712)/26.);jit=a.n3((.003,.003,.003),16,75)+.0010*shiver[:,None];fL=pel+fwd(.086,-.186)+np.array([0,0,.020])+jit;fR_=fL+np.einsum('fij,j->fi',YW,CP['off']*A.k)
pole=lambda x:fwd(x,.42)+np.array([0,0,-.90])
Li,e5=a.arm(Li,ri,'Left',fL,YW@CP['HLeft'],pole(.34),fo);Li,e6=a.arm(Li,ri,'Right',fR_,YW@CP['HRight'],pole(-.34),fo)
ar=a.ax(Li,'Spine2',(0,-1.,0))
for q,k in(('Left',1),('Right',-1)):Li=add(A,Li,q+'Arm',ar*(k*float(os.environ.get('ADD','-.09'))*(1-fo))[:,None])       # arms hang close to her sides
Li,vr=a.drag(Li,ri,'Right',1-fo);Li,vl=a.drag(Li,ri,'Left',1-fo,seed=40)
for q,s0 in(('Right',80),('Left',90)):Li=a.fingers(Li,q,np.tile(REL+.04,(NF,1)),.22,seed=s0,thumbin=.2)
import thumb
L=thumb.blend(L,list(PH['rot']),[int(j) for j in PH['J']],gf(np.where(fr<L0a+8,1.,0.),3)*(1-ss((fr-L1a+8)/8.)))
L=thumb.blend(L,list(RH['rot']),[int(j) for j in RH['J']],w.spl([(0,0),(458,0),(G0,1),(RELD-2,1),(RELD+7,0),(NF,0)],1.))
for q in('Left','Right'):
    m=[i for i,x in enumerate(CP['names']) if str(x).startswith(q)];Li=thumb.blend(Li,[CP['rot'][i] for i in m],[A.i[str(CP['names'][i])] for i in m],fo)
np.savez('w2_perf.npz',L=L,r=r);np.savez('i3_perf.npz',L=Li,r=ri);np.savez('props.npz',door=th,chair=chair,tip=tip,pd=pd,ring=RT,eyeW=eyeW,eyeA=eyeA,ph=ph,amp=amp,phi=phi,ai=ai,br=br,on=on,wx=wx,wy=wy,shiver=shiver)
con_=lambda K:[(int(x[0]),int(x[1] if x[1] else NF)) for x in K]
json.dump(dict(NF=NF,KN=KN,PLATE=PLATE,G0=G0,LAT=LAT,PULL0=PULL0,RELD=RELD,lines=LN,contacts=dict(will=dict(Left=con_(fl),Right=con_(fR)),ina=dict(Left=con_(lft),Right=con_(rgt)))),open('score.json','w'))
mx=lambda e,x,y:(int(e[x:y].max()*1000),int(x+e[x:y].argmax()));print('short by mm: pen',mx(e1,0,396),'left',mx(e3,0,396),'ring',mx(e2,G0,RELD),'ina',mx(e5,0,712),mx(e6,0,712))
for nm,act,X,q in(('will',w,L,r),('ina',a,Li,ri)):
    D,P=act.fk(X,q);v=np.linalg.norm(np.gradient(P,axis=0),axis=2)*24;print(nm,'max speed',[(b,v[:,act.I[b]].max().round(2),int(v[:,act.I[b]].argmax())) for b in('Hips','Head','LeftHand','RightHand','LeftFoot','RightFoot')]);y=np.abs(np.gradient(np.degrees(np.unwrap(np.arctan2(*(D[:,act.I['Head']]@np.array([0,-1.,0]))[:,:2].T)))))*24;print('  head turn deg/s',y.max().round(),y.argmax())
