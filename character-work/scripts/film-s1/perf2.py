import os
"""Scene 'Salt': Will sits down, Ina brings the cup, he drinks. One timeline for both people and every object."""
from ground import *
import json
from scipy.optimize import least_squares
CW_,CA_,BB_,IW_,IA_=eval(__import__('os').environ.get('GR','(.024,.032,-.010,.28,.42)'))   # fit of the grip to these hands: palm distance (Will, Ina), height, extra index curl
NF=708;fr=np.arange(NF);tt=fr/24.;W=rig('w2');A=rig('i3');w=Act(W,NF,0);a=Act(A,NF,300)
def rsm(A_,sg):
    F,B=A_.shape[:2];U,_,V=np.linalg.svd(gf(A_.reshape(F,-1),sg,axis=0,mode='nearest').reshape(-1,3,3));return (U@V).reshape(A_.shape)
GR,LIFT,LIP0,LIP1,DOWN,REL1=368,378,414,440,470,476     # Will: grips, lifts, drinks, sets down, lets go
PUT0,PUT,LET=140,172,180                                 # Ina: reaches, cup touches the table, fingers open
L_=dict(i2=264,w4=302,i3=468,w5=516,w7=606)              # spoken lines
CH=-.005                                                  # Will's chair stands a little back from the table, and stays there
MUG=np.array([-.360,-.335,.742]);HR=.082;hrest=np.array([np.cos(np.radians(10)),np.sin(np.radians(10)),0])
# ================= WILL =================
import ual
en,ren,_=ual.clip(W,'Sitting_Enter');idl,rid,_=ual.clip(W,'Sitting_Idle_Loop')      # hand-animated sit, CC0 library: calm arms, straight back
t=gf(np.concatenate([np.interp(np.arange(46),[0,30,45],[2.5,24,31]),np.full(NF-46,31.)]),1.5,mode='nearest');L,r=stretch((en,ren),t);n_=len(idl)-1;ti=(np.arange(NF)*.42)%n_;Lb,rb=stretch((idl,rid),ti);k_=ss((fr-36)/14.);L=slerp(L,Lb,k_[:,None]);r=r*(1-k_[:,None])+rb*k_[:,None]
L,r=place(L,r,(0,0),np.radians(90),300);z0=r[300,2];ztop=r[0,2];dn=np.clip((ztop-r[:,2])/(ztop-z0),0,1);seat=np.array([-.985+CH+.035,-.03]);r[:,:2]+=seat-r[300,:2];r[:,2]+=dn*(.620-z0)
r[:,0]-=.055*(1-ss((fr-4)/24.));sd_=ss((fr-70)/30.);r[:,1]+=sd_*w.noise(.004,24,1);r[:,0]+=sd_*w.noise(.003,28,2)
UPR=.13;L=w.pitch(L,'Spine',np.full(NF,-UPR*.45)*ss((fr-14)/30.));L=w.pitch(L,'Spine1',np.full(NF,-UPR*.35)*ss((fr-14)/30.));L=w.pitch(L,'Spine2',np.full(NF,-UPR*.5)*ss((fr-14)/30.))
D,P=W.fk(L,r);f0={}
for q in('Left','Right'):b=W.i[q+'ToeBase'];f0[q]=P[:,b].copy()
LN=float(os.environ.get('LN','.20'))   # how far he leans in to reach the cup
lean=w.spl([(0,0),(34,.0),(60,.02),(92,.09),(116,.07),(200,.08),(GR-26,.08),(GR-4,LN),(LIFT,LN-.02),(LIP0-8,.04),(LIP0+8,-.02),(LIP1,-.03),(DOWN-14,.10),(DOWN,LN),(REL1+4,LN-.02),(REL1+34,.08),(L_['w5'],.05),(620,.07),(NF,.10)],4)
L=add(W,L,'Hips',w.ax(L,'Hips')*(lean*.62)[:,None])     # leans from the hips, the way people do; the feet stay where they are
yawf=lambda q,f:float(np.arctan2(*((D[f,W.i[q+'Foot']]@np.array([0,-1.,0]))[:2]*[1,-1])))
C=dict(Left=[(0,NF-1,(-.44,.155),np.radians(99))],Right=[(0,NF-1,(-.475,-.215),np.radians(80))])
L,inf,r=lockfeet2(W,L,r,C);L=flattoes(W,L,r);wc=inf
for q in('Left','Right'):
    k_=[list(x[:4]) for x in C[q]]
    if k_[0][0]>0:k_[0][0]=0
    k_[-1][1]=NF;L=shuffle(W,L,r,q,k_,10**6)
L=ground(W,L,r)
L=slerp(rsm(L,1.),rsm(L,4.),ss((fr-60)/40.)[:,None]) if 0 else L
L=w.pitch(L,'Spine',lean*.40);L=w.pitch(L,'Spine2',lean*.25)
rate=np.interp(fr,[0,60,110,200,262,302,360,404,446,470,520,600,NF],[.45,.42,.30,.26,.34,.30,.34,.30,.40,.36,.28,.34,.42]);amp=gf(np.interp(fr,[0,56,64,110,200,206,226,240,404,410,446,452,480,590,NF],[1,1.2,1.8,1,.9,.2,.2,1.3,1.1,.12,.12,1.9,1.2,1.1,1.7]),5)
L,br,ph=w.breathe(L,rate,amp)
sw=w.spl([(0,0),(LIP0,0),(LIP1+4,0),(LIP1+9,1),(LIP1+17,0),(NF,0)],1.5)     # the swallow
for q,k in(('Left',1),('Right',-1)):L=add(W,L,q+'Shoulder',w.ax(L,'Spine2',(0,-1.,0))*(-k*.05*sw)[:,None])
# ================= INA =================
src=raw(A,'41_02',303,442);t=np.concatenate([np.linspace(0,8,14),8+np.cumsum(np.full(NF-14,1.0))]);t=np.minimum(t,138);nw=int(np.argmax(t>=137.5));Li,ri=stretch(src,t[:nw]);
idle=raw(A,'113_21',0,274);i,j,c=best(A,(Li,ri),idle,nw-16,nw-6,4,60);print('walk->stand',i,j,round(c,2));Bi=stretch(idle,np.concatenate([np.arange(0,j+12),j+11+np.cumsum(np.full(NF,.36))]).clip(0,272));Li,ri=follow((Li,ri),Bi,i,j,14);Li,ri=Li[:NF],ri[:NF];N0=i
END=np.array([-.645,-.775]);STA=np.array([.98,-1.66]);L0,r0=Li,ri
def bent(p,full=False):
    k=p[0]+p[1]*ss((fr-20)/50.)+p[2]*ss((fr-60)/50.)+p[3]*ss((fr-88)/40.);d=np.diff(r0,axis=0,prepend=r0[:1]);sc=1+(p[4]-1)*ss((fr-10)/20.)*(1-ss((fr-N0+4)/12.));d[:,:2]*=sc[:,None];q=r0.copy();q[:,:2]=r0[0,:2]+np.cumsum(d,0)[:,:2];q[:,:2]+=STA-q[0,:2];l,q=path(L0,q,k)
    if full:return l,q
    y=yaw(l);return np.concatenate([(q[N0+10,:2]-END)*6,[(y[N0+10]-np.radians(-178))*1.6,(p[4]-1)*.8],np.asarray(p[:4])*.30,[np.maximum(0,q[40:110,1]+1.28).sum()]])
s_=min((least_squares(bent,[a_,b,-.3,-.3,1.1]) for a_ in(-.3,.2) for b in(-.4,0)),key=lambda q:q.cost);print('ina path',np.degrees(s_.x[:4]).round(),s_.x[4].round(2),'cost',round(s_.cost,3))
Li,ri=bent(s_.x,True);print([(int(f),ri[f].round(2).tolist(),int(np.degrees(yaw(Li)[f]))) for f in list(range(0,150,12))+[300,700]])
Ci=contacts(A,Li,ri,vt=.36);cl=[list(x) for x in Ci['Left']];cr=[list(x) for x in Ci['Right']];cl[-1][1]=cr[-1][1]=NF-1
cl[0]=[0,41] if len(cl)>4 else cl[0];cl=[cl[0]]+[x for x in cl[1:] if x[0]>45];cr=[x for x in cr if x[0]!=9 and x[0]!=8];cr=[[0,20]]+[x for x in cr if x[0]>25];print('ina feet',cl,cr)
ri=ri.copy();wsh=a.spl([(0,(0,0)),(200,(0,0)),(250,(.012,-.006)),(330,(-.010,.006)),(440,(.012,.0)),(560,(-.008,.008)),(NF,(.008,0))],8);ri[:,:2]+=wsh+ss((fr-140)/30.)[:,None]*np.stack([a.noise(.004,20,3),a.noise(.004,23,4)],1)
reach=a.spl([(0,0),(PUT0-8,0),(PUT-6,1),(LET+8,1),(LET+40,.0),(NF,0)],4)
ri[:,:2]+=reach[:,None]*np.array([.125,.190]);ri[:,2]-=.022*reach;ub_=np.array([0,0,1.]);Li=add(A,Li,'Hips',ub_*(-.24*reach)[:,None]);Li=add(A,Li,'Hips',a.ax(Li,'Hips')*(.30*reach)[:,None])   # she turns to the cup, then bends from the hips; knees give
xa,xb=ri[97,0],ri[150,0];xs=xa+(xb-xa)*ss((fr-97)/53.);wx=ss((fr-94)/8.)*(1-ss((fr-144)/10.));ri[:,0]+=(xs-ri[:,0])*wx          # the hips come to rest over the feet without swinging back
Li,ia,ri=lockfeet2(A,Li,ri,{'Left':[tuple(x) for x in cl],'Right':[tuple(x) for x in cr]});Li=flattoes(A,Li,ri);Li=ground(A,Li,ri)
CT={'will':{k:[(int(x),int(y)) for x,y,_,_ in v[2]] for k,v in wc.items() if k!='over'},'ina':{k:[(int(x),int(y)) for x,y,_,_ in v[2]] for k,v in ia.items() if k!='over'}}
yw=gf(yaw(Li),4);Z=rz(yw);fwd=lambda x,y:np.einsum('fij,j->fi',Z,np.array([x,y,0.]))
good=a.spl([(0,0),(440,0),(L_['i3']-4,1),(L_['i3']+40,.7),(560,.15),(NF,.1)],6)      # leans in, hungry for the answer
rl=np.interp(fr-3.,fr,reach)                          # the bend travels up the back, each part a moment later
for b_,p_,y_,q_ in(('Spine',.15,.06,reach),('Spine1',.13,.07,rl),('Spine2',.11,.07,rl)):Li=add(A,Li,b_,ub_*(-.45*y_*q_)[:,None]);Li=a.pitch(Li,b_,p_*q_+.033*good)
rai=np.interp(fr,[0,130,180,262,440,470,560,NF],[.42,.40,.30,.30,.26,.34,.24,.20]);ai=gf(np.interp(fr,[0,140,150,176,186,200,440,450,466,500,560,NF],[1.2,1.1,.3,.3,1.5,1,.9,.3,.6,1.1,.6,.4]),5);Li,bi,phi=a.breathe(Li,rai,ai)
# ================= THE CUP: carried, set down, lifted, set down in the same place =================
head=lambda act,L_,r_:(lambda D,P:(D[:,act.I['Head']],P[:,act.I['Head']]))(*act.fk(L_,r_))
eyeP=lambda act,L_,r_:(lambda D,P:P+np.einsum('fij,j->fi',D,np.array([0,-.09,.10])*act.R.k))(*head(act,L_,r_))
cz=1.045+gf(np.gradient(gf(ri[:,2],2))*0,1)+(gf(ri[:,2],2)-ri[60:120,2].mean())*.5
carry=gf(ri[:,:2],3,axis=0);carry=np.c_[carry,cz]+fwd(-.055,-.305)+a.n3((.003,.003,.002),9,60);aC=np.unwrap(np.arctan2(*(fwd(-.93,-.36)[:,[1,0]].T)));aR=np.arctan2(hrest[1],hrest[0]);aR=aR+2*np.pi*np.round((aC[PUT]-aR)/(2*np.pi))
u=a.spl([(0,0),(PUT0-6,0),(PUT0+10,.36),(PUT-8,.93),(PUT,1),(NF,1)],1.6);u[PUT:]=1
arc=np.stack([0*u,0*u,.055*np.sin(np.pi*np.clip(u,0,1))**1.3],1);mug=carry*(1-u)[:,None]+MUG*u[:,None]+arc;mug[PUT:]=MUG;ma=aC*(1-u)+aR*u;tilt=np.zeros(NF)
# Will lifts it to his lips
W0=L.copy();hw=np.zeros((NF,3))
WL=[(0,(-.66,-.30,1.2)),(14,(.95,-1.5,1.4)),(60,(.9,-1.6,1.4)),(100,(-.1,-1.5,1.4))]

for b_,q_ in(('Spine',-.045),('Spine1',-.050),('Spine2',-.040),('Neck',-.09),('Head',.07)):Li=a.pitch(Li,b_,q_*(1-reach))     # the recorded walker stoops and leans: she carries herself upright
Li=a.upright(Li,ri,np.ones(NF),share=.88,free=.018);ina_e=eyeP(a,Li,ri);cup=MUG+[0,0,.05];ihand=np.array([-.45,-.55,.86])
def blendtgt(act,ks,d=3):   # targets may be arrays that move
    y=np.broadcast_to(ks[0][1],(NF,3)).astype(float).copy()
    for f1,v in ks[1:]:u_=ss((fr-f1)/float(d))[:,None];y=y*(1-u_)+np.broadcast_to(v,(NF,3))*u_
    return y
side=np.array([.35,.5,.76]);floor_=np.array([.2,-.7,.0]);salt=np.array([.15,-.38,.80]);fire=np.array([-1.9,.9,.3])
eyeW=blendtgt(w,[(0,(-.5,.3,.45)),(24,(-.2,-.1,.75)),(52,ina_e),(118,ina_e-[0,0,.35]),(138,mug+[0,0,.05]),(188,ihand),(212,ihand+[-.10,-.08,.06]),(238,ina_e),(286,(-.2,.15,.8)),(296,ina_e),(326,cup),(388,mug+[0,0,.06]),(402,ina_e),(424,(.2,-.6,1.0)),(446,(.3,.1,.78)),(458,cup),(474,ina_e),(510,(-.3,-.3,.8)),(518,ina_e),(556,ina_e+[0,0,-.02]),(596,cup),(626,salt),(NF,salt)])
headW=blendtgt(w,[(0,(-.45,.4,.7)),(20,(.0,-.2,.9)),(50,ina_e-[0,0,.10]),(128,mug+[0,0,.22]),(192,ihand+[0,0,.12]),(234,ina_e-[0,0,.05]),(288,ina_e-[.0,-.10,.30]),(322,cup+[0,0,.16]),(380,(.30,-.36,1.02)),(452,cup+[0,0,.30]),(478,ina_e-[0,0,.10]),(590,cup+[0,0,.25]),(624,salt+[0,0,.22]),(NF,salt+[0,0,.22])],16)
L=w.look(L,r,gf(headW,3,axis=0),np.full(NF,.92),torso=w.spl([(0,.28),(GR-26,.28),(GR-6,.12),(DOWN+4,.12),(DOWN+30,.28),(NF,.28)],4),maxyaw=1.75)
ln=json.load(open('lips.json')) if __import__('os').path.exists('lips.json') else {}
def nod(k,am):
    x=np.zeros(NF)
    if k in ln:e=np.array(ln[k]['env']);x[L_[k]:L_[k]+len(e)]=e/e.max()
    return am*(gf(x,2.8)-.6*gf(x,10))
drink=w.spl([(0,0),(LIP0-6,0),(LIP0+8,1),(LIP1-6,1),(LIP1+6,0),(NF,0)],3)
L=add(W,L,'Head',w.n3((.013,.012,.015),10,11));fz=lambda act,L_:act.ax(L_,'Head',(0,-1.,0))
L=w.pitch(L,'Head',-.10*drink+nod('w4',.12)+nod('w5',.15)+w.spl([(0,0),(L_['w5']+4,0),(L_['w5']+14,.09),(L_['w5']+30,.0),(NF,0)],3)-.02*sw);L=add(W,L,'Head',fz(w,L)*w.spl([(0,0),(230,0),(250,.05),(330,.02),(500,.0),(530,-.06),(590,-.02),(NF,.05)],6)[:,None])
D,P=w.fk(L,r);HD,HP=D[:,W.i['Head']],P[:,W.i['Head']];lipW=np.load('mouth.npz')['w2'] if __import__('os').path.exists('mouth.npz') else np.array([0,-.09,.05]);lip=HP+np.einsum('fij,j->fi',HD,lipW*W.k);hf_=np.einsum('fij,j->fi',HD,np.array([0,-1.,0]));hh=hf_*[1,1,0];hh/=np.linalg.norm(hh,axis=1)[:,None]
MR,MH=.040,.088                                    # cup radius and height
th=drink*.52;tl=gf(th,1)                           # tips toward his mouth
up=np.stack([0*tt,0*tt,np.cos(tl)],1)-hh*np.sin(tl)[:,None]   # cup axis leans back to him
rim=lip+hh*.006-np.array([0,0,.004]);out_=np.cross(np.cross(up,hh),up);out_/=np.linalg.norm(out_,axis=1)[:,None];base=rim+out_*MR-up*MH
g=w.spl([(0,0),(LIFT,0),(LIFT+14,.18),(LIP0-10,.90),(LIP0-1,1),(LIP1,1),(LIP1+8,.90),(DOWN-12,.10),(DOWN,0),(NF,0)],1.8);g[:LIFT-1]=0;g[DOWN+2:]=0
mug=np.where((fr>=PUT)[:,None],MUG*(1-g)[:,None]+base*g[:,None]+np.stack([0*g,0*g,.03*np.sin(np.pi*g)],1),mug)
hang=np.arctan2(hh[:,1],hh[:,0])+np.radians(90);hang=aR+((hang-aR+np.pi)%(2*np.pi)-np.pi);ma=np.where(fr>=PUT,aR+(gf(hang,3)-aR)*g,ma);upv=np.array([0,0,1.])*(1-g)[:,None]+up*g[:,None];upv/=np.linalg.norm(upv,axis=1)[:,None]
upv[:PUT]+=(a.n3((.02,.02,0),8,66))[:PUT]*(1-u[:PUT,None]);upv/=np.linalg.norm(upv,axis=1)[:,None]
h_=np.stack([np.cos(ma),np.sin(ma),0*ma],1);h_-=(h_*upv).sum(1)[:,None]*upv;h_/=np.linalg.norm(h_,axis=1)[:,None];dh_=np.cross(upv,h_)
MM=np.stack([h_,dh_,upv],2)                        # cup frame: handle, forward, up
hc=mug+upv*.057+h_*HR                              # middle of the handle
HLw=np.linalg.norm(W.h[W.i['RightHandMiddle1']]-W.h[W.i['RightHand']]);HLa=np.linalg.norm(A.h[A.i['RightHandMiddle1']]-A.h[A.i['RightHand']])
def handle_rot(act,twist=0.):   # fingers go through the handle, palm toward the cup
    d=dh_*np.cos(.35)-upv*np.sin(.35)*.6;return handrot(act.R,'Right',d,-h_*.96-upv*.10)
PHI=np.radians(-126)                               # Will's palm lies on the wall of the cup, well away from the handle
ew=h_*np.cos(PHI)+dh_*np.sin(PHI);Rw=handrot(W,'Right',np.cross(upv,ew)+upv*.28,-ew);Ra=handle_rot(a)
# --- Will's hands
gw=w.grip('Right',Rw,mug+upv*.065+ew*(MR+.002),HLw*.98,.0,.0195)
offw=w.spl([(0,(-.10,-.10,.04)),(GR-22,(-.11,-.10,.06)),(GR-9,tuple(ew[GR]*.062+[0,0,.012])),(GR,(0,0,0)),(NF,(0,0,0))],1.4);offw[GR+2:]=0;offw=offw+w.spl([(0,(0,0,0)),(REL1,(0,0,0)),(REL1+8,tuple(ew[REL1]*.062+[0,0,.012])),(REL1+20,(-.10,-.10,.05)),(NF,(-.10,-.10,.05))],1.4)*(fr>REL1-2)[:,None]
restR=np.array([-.550,-.185,.790])+w.n3((.002,.003,.0),14,26);Rrest=w.wob(np.repeat(handrot(W,'Right',np.array([.96,.20,-.08]),np.array([-.05,.05,-1.])),NF,0),w.n3((.0,.0,.03),15,25))
onT=w.spl([(0,1),(GR-34,1),(GR-14,0),(REL1+12,0),(REL1+36,1),(NF,1)],3);k_=onT[:,None];tR=(gw+offw)*(1-k_)+restR*k_;RR=slerp(Rw,Rrest,onT)
wR=ss((fr-74)/26.);tR=tR+np.sin(np.pi*wR)[:,None]*np.array([-.13,-.02,.10]);L,e1=w.arm(L,r,'Right',tR,RR,np.array([-.30,-.42,-.85]),wR)
restL=np.array([-.470,.275,.790])+w.n3((.002,.003,0),16,28);restL[:,0]+=w.spl([(0,0),(220,0),(250,.02),(420,-.01),(NF,.01)],8);Rl=w.wob(np.repeat(handrot(W,'Left',np.array([.96,-.20,-.10]),np.array([-.02,-.04,-1.])),NF,0),w.n3((0,0,.03),17,29))
wL=ss((fr-66)/28.);restL=restL+np.sin(np.pi*wL)[:,None]*np.array([-.13,.02,.10]);L,e2=w.arm(L,r,'Left',restL,Rl,np.array([-.30,.42,-.85]),wL)
fr_=dict(R=1-wR,L=1-wL);L,vR=w.drag(L,r,'Right',fr_['R']);L,vL=w.drag(L,r,'Left',fr_['L'],seed=40)
tense=w.spl([(0,0),(212,0),(224,.11),(262,.06),(330,.0),(600,.0),(640,.13),(NF,.15)],4)[:,None]
cR=w.spl([(0,LIMP),(80,REL),(110,FLAT+.04),(GR-34,FLAT+.04),(GR-16,OPEN+.12),(GR-6,OPEN+.25),(GR+1,WRAP+[IW_,0,0,.1]),(REL1-1,WRAP+[IW_,0,0,.1]),(REL1+7,OPEN+.12),(REL1+34,FLAT+.05),(NF,FLAT+.06)],1.8)+tense*(onT>.9)[:,None]
tr_=w.spl([(0,.2),(110,-.1),(GR-10,-.25),(GR+2,.75),(REL1-1,.75),(REL1+8,-.15),(REL1+36,.0),(NF,.05)],1.6);L=w.fingers(L,'Right',cR,tr_,seed=50)
cL=w.spl([(0,LIMP),(70,REL),(98,FLAT+[.07,.09,.11,.13]),(NF,FLAT+[.08,.10,.12,.14])],2)+tense*.45;L=w.fingers(L,'Left',cL,w.spl([(0,.2),(98,.30),(NF,.34)],2),seed=60,thumbin=w.spl([(0,.1),(98,.7),(NF,.7)],2))
# --- Ina's eyes and head
will_e=eyeP(w,L,r)
eyeA=blendtgt(a,[(0,mug+[0,0,.05]),(34,(-.4,-.6,.8)),(56,will_e),(84,mug+[0,0,.08]),(104,cup),(LET+11,will_e),(258,will_e),(330,cup),(352,will_e),(404,mug+[0,0,.06]),(424,will_e),(NF,will_e)])
headA=blendtgt(a,[(0,mug+[0,0,.10]),(17,(-.5,-.7,1.1)),(46,will_e-[0,0,.10]),(90,mug*0+cup+[0,0,.25]),(140,cup+[0,0,.02]),(LET+14,will_e-[0,0,.05]),(326,will_e-[0,0,.18]),(348,will_e-[0,0,.03]),(NF,will_e-[0,0,.03])],16)
Li=a.look(Li,ri,gf(headA,5,axis=0),np.full(NF,.92),torso=.18,sm=5.)
still=1-.75*ss((fr-560)/20.)                      # at the end she hardly moves: something is wrong with her
Li=add(A,Li,'Head',a.n3((.013,.011,.014),11,72)*still[:,None]);Li=a.pitch(Li,'Head',nod('i2',.10)+nod('i3',.12)-.05*good)
Li=add(A,Li,'Head',a.ax(Li,'Head',(0,-1.,0))*a.spl([(0,0),(238,0),(L_['i2'],.07),(330,.04),(L_['i3']-10,.03),(L_['i3']+4,-.11),(556,-.06),(596,.10),(NF,.12)],6)[:,None])
# --- Ina's hands
RT=eval(__import__('os').environ.get('RT','((.020,-.068,.021),(-.05,-.17,.08))'))
ga=a.grip('Right',Ra,hc,HLa*1.22,BB_,CA_)
ga=ga+h_*float(__import__('os').environ.get('HS','.013'))          # the bar of the handle lies in the crook of her fingers, not in the joint
HG=np.load(__import__('os').environ['HG']) if __import__('os').environ.get('HG') else None      # solved by handle.py: two fingers on the bar
if HG is not None:
    from scipy.spatial.transform import Rotation as Ro_
    Q_=Ro_.from_rotvec(HG['o'][3:]).as_matrix();Ra=np.einsum('fij,jk,flk,flm->fim',MM,Q_,MM,Ra);ga=ga+np.einsum('fij,j->fi',MM,Q_@(HG['wr']-HG['kn'])+HG['kn']+HG['o'][:3]-HG['wr'])
D,P=a.fk(Li,ri);sp=A.i['Spine2'];rel=lambda q,b=sp:P[:,b]+np.einsum('fij,fj->fi',Z,np.broadcast_to(q,(NF,3)))
fz_=lambda x,y,z:fwd(x,y)+np.array([0,0,z])
retr=a.spl([(0,(0,0,0)),(LET,(0,0,0)),(LET+8,RT[0]),(LET+20,RT[1]),(NF,RT[1])],1.3)*(fr>=LET-1)[:,None]
pel=gf(P[:,A.i['Spine']],2,axis=0);foldR=pel+fwd(-.080,-.222)+np.array([0,0,.030])+a.n3((.003,.003,.003),16,75);foldL=pel+fwd(.086,-.186)+np.array([0,0,.020])+a.n3((.003,.003,.003),17,78)
lift_=a.spl([(0,0),(L_['i3']-22,0),(L_['i3']-2,1),(L_['i3']+36,.8),(572,0),(NF,0)],6)[:,None];foldR=foldR+lift_*[0,0,.05];foldL=foldL+lift_*[0,0,.05]
fo=a.spl([(0,0),(LET+16,0),(LET+48,1),(NF,1)],4);RfR=handrot(A,'Right',fz_(.80,-.04,-.58),fz_(.0,1.,-.12));RfL=handrot(A,'Left',fz_(-.80,-.06,-.58),fz_(.0,1.,-.12))
CP=np.load('/root/s1/clasp_i3.npz');YW=np.stack([fz_(1.,0,0),fz_(0,1.,0),np.tile([0,0,1.],(NF,1))],2) if fwd(0,1).ndim>1 else np.tile(np.stack([fz_(1.,0,0),fz_(0,1.,0),np.array([0,0,1.])],1),(NF,1,1))     # folded hands taken from the approved still pose
RfR=YW@CP['HRight'];RfL=YW@CP['HLeft'];foldR=foldL+np.einsum('fij,j->fi',YW,CP['off']*A.k)

tA=(ga+retr)*(1-fo)[:,None]+foldR*fo[:,None];tA+=fwd(0,-1)*(.05*np.sin(np.pi*fo))[:,None];Li,e3=a.arm(Li,ri,'Right',tA,slerp(Ra,RfR,fo),fz_(-.34,.42,-.90),np.ones(NF))
hs=mug+upv*.045-h_*.0;nl=h_*.55+dh_*.35;nl/=np.linalg.norm(nl,axis=1)[:,None]      # left palm steadies the side of the cup
nl_=fwd(-.90,.35);dl=fwd(-.35,-.90)+np.array([0,0,.20]);RsL=handrot(A,'Left',dl,nl_);gl=a.grip('Left',RsL,hs-nl_*(MR+.003)/np.linalg.norm(nl_,axis=1)[:,None],HLa*.95,.0,.022)   # left hand curves round the far side of the cup, wrist in line with the forearm
offL=a.spl([(0,0),(PUT0+2,0),(PUT0+16,1),(NF,1)],2);mid=pel+fwd(.115,-.185)+np.array([0,0,.0]);tl_=gl*(1-offL)[:,None]+mid*offL[:,None];tl_=tl_-nl_/np.linalg.norm(nl_,axis=1)[:,None]*(.075*a.spl([(0,0),(PUT0+1,0),(PUT0+7,1),(PUT0+18,0),(NF,0)],1.3))[:,None];tl_=tl_*(1-fo)[:,None]+foldL*fo[:,None];Li,e4=a.arm(Li,ri,'Left',tl_,slerp(slerp(RsL,RfL,offL*.8),RfL,fo),fz_(.34,.42,-.90),np.ones(NF))
wrp=a.spl([(0,WRAP+[IA_,0,0,.1]),(LET-2,WRAP+[IA_,0,0,.1]),(LET+7,OPEN+.36),(LET+20,REL+.26),(LET+48,REL+.12),(NF,REL+.05)],1.6);Li=a.fingers(Li,'Right',wrp,a.spl([(0,.75),(LET-2,.75),(LET+6,.42),(LET+18,.62),(LET+48,.45),(NF,.30)],1.5),seed=80,thumbin=a.spl([(0,0),(LET-2,0),(LET+7,.75),(LET+30,.6),(LET+48,.3),(NF,.3)],1.5))
Li=a.fingers(Li,'Left',a.spl([(0,REL+.06),(PUT0,REL+.06),(PUT0+18,REL),(NF,REL+.02)],2),a.spl([(0,-.15),(PUT0,-.15),(PUT0+24,.2),(NF,.2)],3),seed=90)
if __import__('os').environ.get('FAST'):
    D,P=a.fk(Li,ri);i_=A.i;an=lambda x,y:np.degrees(np.arccos(np.clip((x*y).sum(1)/np.linalg.norm(x,axis=1)/np.linalg.norm(y,axis=1),-1,1)));up_=np.array([[0,0,1.]])
    sh,wr=P[:,i_['RightArm']],P[:,i_['RightHand']];cf=np.einsum('fij,j->fi',D[:,i_['Spine2']],np.array([0,-1.,0]));cu=np.einsum('fij,j->fi',D[:,i_['Spine2']],np.array([0,0,1.]));cx=np.einsum('fij,j->fi',D[:,i_['Spine2']],np.array([1.,0,0]));hf=np.einsum('fij,j->fi',D[:,i_['Head']],np.array([0,-1.,0]));hx=np.einsum('fij,j->fi',D[:,i_['Head']],np.array([1.,0,0]));dg=lambda x:np.degrees(np.arcsin(np.clip(x,-1,1)))
    for f in range(116,232,8):print(f,'miss',int(e3[f]*1000),'reach',np.linalg.norm(P[f,i_['RightHand']]-sh[f]).round(3),'chest fwd',int(-dg(cf[f,2])),'side',int(dg(cx[f,2])),'yaw',int(np.degrees(np.arctan2(cf[f,0],-cf[f,1]))),'| head fwd',int(-dg(hf[f,2])),'side',int(dg(hx[f,2])),'pel',ri[f].round(2).tolist())
    raise SystemExit
if __import__('os').environ.get('INA'):
    D,P=a.fk(Li,ri);J=[A.i[f'RightHand{n}{k}'] for n in('Index','Middle','Ring','Pinky') for k in(2,3)];X=P[:,J];tip=X[:,1::2]+(X[:,1::2]-X[:,0::2])*.9;X=np.concatenate([X,tip],1);o=[]
    for f in range(LET,LET+30,2):
        q=X[f]-MUG;g_=.048-np.hypot(q[:,0],q[:,1]);g_=g_[q[:,2]<.095];o.append(int(max(g_.max()*1000,0)) if len(g_) else 0)
    print('PEN',__import__('os').environ['RT'],o,'wrist',(P[LET,A.i['RightHand']]-MUG).round(3));raise SystemExit
if __import__('os').environ.get('WILL'):np.savez('w2_perf.npz',L=L,r=r);raise SystemExit
import thumb;from act import handframe     # thumbs press on top of the handle while they hold the cup
TT=np.array([-.020,-.012,.047])
import wrap
f_=GR+6;_q,_k=wrap.solve(W,L,r,'Right',f_,mug[f_],upv[f_],MR,hand=np.linalg.qr(np.eye(3))[0]@handframe(W,'Right') if 0 else handframe(W,'Right'));gw_=w.spl([(0,0),(GR-9,0),(GR+2,1),(REL1,1),(REL1+10,0),(NF,0)],1.);gt_=w.spl([(0,0),(GR-26,0),(GR-12,1),(REL1+9,1),(REL1+22,0),(NF,0)],1.5);L=thumb.blend(L,_q,_k,gw_)
bt=None
for az_ in(28,45,62):
    for zz in(.060,.078):
        pt_=PHI-np.radians(az_);TW=np.array([-HR+(MR+.0225)*np.cos(pt_),(MR+.0225)*np.sin(pt_),zz-.057]);_t,_j=thumb.solve(W,L,r,'Right',f_,MM[f_],hc[f_],TW,handframe(W,'Right'))
        if bt is None or thumb.LAST<bt[0]:bt=(thumb.LAST,_t,_j,az_,zz)
print('THUMB best',bt[0],bt[3:]);_t,_j=bt[1:3]
L=thumb.blend(L,_t,_j,gt_)
_t,_j=thumb.solve(A,Li,ri,'Right',LET-20,MM[LET-20],hc[LET-20],TT,handframe(A,'Right'));Li=thumb.blend(Li,_t,_j,a.spl([(0,1),(LET-2,1),(LET+7,0),(NF,0)],1.2))
if HG is not None:Li=thumb.blend(Li,list(HG['rot']),list(HG['k']),a.spl([(0,1),(LET-2,1),(LET+8,0),(NF,0)],1.2))
for q_ in('Left','Right'):
    m_=[i for i,n in enumerate(CP['names']) if str(n).startswith(q_)];Li=thumb.blend(Li,[CP['rot'][i] for i in m_],[A.i[str(CP['names'][i])] for i in m_],fo)
P1=np.array([-.30,-.42,-.85]);P2=np.array([-.30,.42,-.85])
L=clear(W,L,r,'Right',1-w.spl([(0,0),(GR-8,0),(GR-2,1),(REL1,1),(REL1+5,0),(NF,0)],1.),P1*1.) if 1 else L
L=clear(W,L,r,'Left',np.ones(NF),P2)
for q,Q,x in(('ina R',e3,range(20,181,16)),('ina L',e4,range(20,141,16))):print(q,'miss mm',[(f,int(Q[f]*1000)) for f in x])
np.savez('w2_perf.npz',L=L,r=r);np.savez('i3_perf.npz',L=Li,r=ri)
np.savez('props.npz',mug=mug,MM=MM,eyeW=eyeW,eyeA=eyeA,chair=CH,ph=ph,amp=amp,phi=phi,ai=ai)
json.dump(dict(NF=NF,GR=GR,LIFT=LIFT,LIP0=LIP0,LIP1=LIP1,DOWN=DOWN,REL1=REL1,PUT=PUT,LET=LET,lines=L_,contacts=CT),open('score.json','w'))
print('reach mm: will R %.1f  L %.1f | ina R %.1f L %.1f'%(e1[110:].max()*1000,e2[100:].max()*1000,e3.max()*1000,e4.max()*1000),'at',e1.argmax(),e3.argmax(),e4.argmax());print('contacts',CT)
def chk(nm,act,L,r):
    D,P=act.fk(L,r);v=np.linalg.norm(np.gradient(P,axis=0),axis=2)*24;ac=np.linalg.norm(np.gradient(np.gradient(P,axis=0),axis=0),axis=2)*576
    print(nm,'max speed',[(b,v[:,act.I[b]].max().round(2),int(v[:,act.I[b]].argmax())) for b in('Hips','Head','LeftHand','RightHand','LeftFoot','RightFoot')],'max accel',[(b,ac[:,act.I[b]].max().round(0),int(ac[:,act.I[b]].argmax())) for b in('Head','LeftHand','RightHand')]);y=np.abs(np.gradient(np.degrees(np.unwrap(np.arctan2(*(D[:,act.I['Head']]@np.array([0,-1.,0]))[:,:2].T)))))*24;print('  head turn deg/s',y.max().round(),y.argmax())
chk('will',w,L,r);chk('ina',a,Li,ri)
print('miss at contacts mm: put %.1f..%.1f  grip %.1f..%.1f  down %.1f rest %.1f/%.1f'%(e3[PUT-6:LET].min()*1000,e3[PUT-6:LET].max()*1000,e1[GR:LIFT].min()*1000,e1[GR:REL1].max()*1000,e1[DOWN]*1000,e1[125:GR-30].max()*1000,e2[125:].max()*1000))
