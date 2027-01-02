"""sup: one scene of the unpublished Short (story notes removed from the public copy)"""
import json,sys,os;from act import *
T=dict(s18=.3,p2=2.1,s19=4.0,p8a=6.1,p8b=10.4,k1=13.3,k2=14.7,k3=16.35,k4=17.7,k5=21.7,p9b=24.1,p10=26.1,i18=29.8,w26=31.3,i20=32.2,w28=34.4,p11=35.6,i21=37.0,i22=38.8,c1=41.3,w31=43.1)
SRC=dict(s18=('w18',1.40,3.10),s19=('w19',0,1.75),p8a=('p8',0,4.15),p8b=('p8',4.70,7.0),k1=('w25',.10,1.35),k2=('w25',4.05,5.55),k3=('w25',5.8,6.95),k4=('w25',7.42,10.9),k5=('w25',15.35,17.2),p9b=('p9',1.45,2.70),c1=('i24',2.12,3.60))
NF=1085;S=lambda s:int(round(s*24))
def sub(J,k):
    n,a,b=SRC.get(k,(k,0,99));q=J[n];e=q['env'][int(a*24):int(min(b*24,len(q['env'])))];return dict(env=e,ph=[[p,max(x-a,0),min(y,b)-a] for p,x,y in q['ph'] if y>a and x<b])
if __name__=='__main__':
    J=json.load(open('lips.json'));J.update({k:sub(J,k) for k in T if k in SRC});json.dump(J,open('lips.json','w'));L_={k:S(v) for k,v in T.items()};json.dump(dict(NF=NF,lines=L_),open('score.json','w'))
    W=rig('w2');A=rig('i3');Y=rig('p4');w,a,p=Act(W,NF,3),Act(A,NF,9),Act(Y,NF,31);fr=w.fr
    dw=np.load('/root/d7/w2_perf.npz');da=np.load('/root/d7/i3_perf.npz')
    mw=612+78*np.sin(2*np.pi*fr/590);ma=536+32*np.sin(2*np.pi*fr/430+.6);mp=612+78*np.sin(2*np.pi*(fr+260)/640+1.)
    np.save('ina_map.npy',ma)
    L,r=stretch((dw['L'],dw['r']),mw);Li,ri=stretch((da['L'],da['r']),ma);Lp,rp=stretch((dw['L'],dw['r']),mp)
    F=np.diag([-1.,-1,1]);Lp=Lp.copy();Lp[:,0]=F@Lp[:,0];rp=rp@F+np.array([-.045,-.085,0])
    D0,P0=w.fk(L,r);hand0={q:(P0[:,W.i[q+'Hand']].copy(),D0[:,W.i[q+'Hand']].copy()) for q in('Left','Right')}
    Dp,Pp=p.fk(Lp,rp);ph0={q:(Pp[:,Y.i[q+'Hand']].copy(),Dp[:,Y.i[q+'Hand']].copy()) for q in('Left','Right')}
    eye=lambda act,l,q:(lambda D,P:P[:,act.I['Head']]+np.einsum('fij,j->fi',D[:,act.I['Head']],np.array([0,-.09,.10])*act.R.k))(*act.fk(l,q))
    eW,eA,eP=eye(w,L,r),eye(a,Li,ri),eye(p,Lp,rp);tr=lambda v:np.broadcast_to(np.array(v,float),(NF,3))
    RING=tr((.205,-.035,.765));WATCH=tr((.315,.085,.76));WIN=tr((-1.2,2.3,1.35));OWN=tr((-.35,-.15,.75));CUP=tr((-.36,-.335,.79));DOWN_=tr((-.3,.3,.6))
    def seq(ks,d):
        y=ks[0][1].astype(float).copy()
        for s,v in ks[1:]:u=ss((fr-s*24)/float(d))[:,None];y=y*(1-u)+v*u
        return y
    WIW=tr((1.2,.75,1.35));gW=[(0,OWN),(1.1,eP),(3.6,OWN),(4.3,eP),(8.0,RING),(10.0,eP),(10.9,RING),(12.9,eP),(14.4,eA),(15.6,eP),(16.3,eA),(17.5,eP),(20.0,eA),(21.3,eP),(21.9,eA),(23.6,eP),(25.7,WATCH),(28.9,CUP),(30.1,eA),(41.1,WIW),(42.4,eP),(44.3,WIW)]
    gA=[(0,eW),(2.0,eP),(4.1,eW),(6.0,eP),(8.2,RING),(12.0,eP),(13.3,eW),(18.6,DOWN_),(19.6,eW),(24.0,eP),(25.9,WATCH),(28.4,DOWN_),(29.3,eW),(35.5,eP),(38.6,DOWN_),(39.4,eP),(40.9,WIN),(42.9,eW)]
    gP=[(0,eW),(2.9,eA),(3.5,eW),(7.3,RING),(9.0,eW),(10.3,RING),(11.6,eA),(13.2,eW),(15.0,eA),(15.9,eW),(18.0,RING),(19.2,eW),(23.2,WATCH),(24.3,eW),(26.9,eA),(28.3,eW),(30.0,eA),(31.4,eW),(32.4,eA),(34.5,eW),(35.5,eA),(41.0,WIN),(42.4,eA),(43.2,eW)]
    early=lambda g,d:[(max(t-d,0) if i else 0,v) for i,(t,v) in enumerate(g)]
    eyeW,eyeA,eyeP=seq(gW,3),seq(gA,3),seq(gP,3);soft=lambda g,c:[(t+.10,v+np.array([0,0,c+(.30 if v[0,2]<.85 else 0)])) if i else (t,v+np.array([0,0,c])) for i,(t,v) in enumerate(g)]
    ln=J;env_=lambda k:(lambda e:e/max(e.max(),1e-6))(np.array(ln[k]['env'],float))
    def nod(act,ks,am):
        x=np.zeros(NF)
        for k in ks:e=env_(k);n=min(len(e),NF-L_[k]);x[L_[k]:L_[k]+n]=e[:n]
        return am*(gf(x,2.8)-.6*gf(x,10)),gf(x,6)
    nW,sW=nod(w,('s19','k1','k2','k3','k4','k5','w26','w28','w31'),.13);nA,sA=nod(a,('i18','i20','i21','i22','c1'),.10);nP,sP=nod(p,('p2','p8a','p8b','p9b','p10','p11'),.12)
    sec=lambda act,ks,sm=6:act.spl([(t*24,v) for t,v in ks],sm)
    # --- Will: leans in when he defends her, sinks when the watch appears, straightens for the last line
    lean=sec(w,[(0,0),(13,.01),(14.6,.07),(21,.05),(22.5,.10),(24,.05),(26.2,.03),(27.4,-.05),(33.5,-.03),(41,.0),(43.1,.07),(45.2,.09)])
    L,br,phW=w.breathe(L,np.interp(fr,[0,620,700,NF],[.26,.27,.36,.30]),np.interp(fr,[0,600,640,700,NF],[.7,.7,.25,1.1,.9]))
    for b,k in(('Spine',.4),('Spine1',.35),('Spine2',.25)):L=w.pitch(L,b,lean*k)
    L=w.look(L,r,gf(seq(soft(gW,-.05),21),4,axis=0),np.full(NF,.93),torso=.26,maxyaw=1.5);L=add(W,L,'Head',w.n3((.013,.012,.015),10,11));L=w.pitch(L,'Head',nW);L=add(W,L,'Head',w.ax(L,'Head',(0,-1.,0))*sec(w,[(0,0),(14.2,.05),(18,-.03),(21.8,.06),(25,0),(30,-.05),(34.4,.05),(45,.0)])[:,None])
    for q,pole in(('Right',(-.30,-.42,-.85)),('Left',(-.30,.42,-.85))):L,e=w.arm(L,r,q,hand0[q][0],hand0[q][1],np.array(pole),np.ones(NF));print('will',q,'miss mm',(e.max()*1000).round(1))
    # --- Ina: only the upper body moves a little; clasped hands travel with the chest
    Li,_,phA=a.breathe(Li,np.full(NF,.24),np.interp(fr,[0,640,700,NF],[.5,.4,.9,.8]));la=sec(a,[(0,0),(13.3,.0),(18,.03),(26,.0),(29.8,.05),(32,.04),(36.9,.03),(41.3,.05),(45,.02)],8)
    for b in('Spine1','Spine2'):Li=a.pitch(Li,b,la*.5)
    Li=a.look(Li,ri,gf(seq(soft(gA,-.03),17),4,axis=0),np.full(NF,.93),torso=.20,maxyaw=1.35,sm=4.);Li=add(A,Li,'Head',a.n3((.012,.010,.013),11,72));Li=a.pitch(Li,'Head',nA);Li=add(A,Li,'Head',a.ax(Li,'Head',(0,-1.,0))*sec(a,[(0,.05),(13.3,.0),(16,.08),(21,.03),(26,0),(29.8,-.08),(34,-.04),(37,.04),(45,0)])[:,None])
    # --- Pryce: upright, patient; his right hand covers the watch, then lifts away
    Lp,_,phP=p.breathe(Lp,np.full(NF,.25),np.full(NF,.8));lp=sec(p,[(0,0),(5.9,.0),(7.4,.13),(12.5,.09),(14,.0),(23.9,.02),(25.5,.13),(27.5,.08),(35.6,.10),(41,.0),(45,.03)])
    for b,k in(('Spine',.4),('Spine1',.35),('Spine2',.25)):Lp=p.pitch(Lp,b,lp*k)
    Lp=p.look(Lp,rp,gf(seq(soft(gP,-.05),17),3,axis=0),np.full(NF,.93),torso=.24,maxyaw=1.4);Lp=add(Y,Lp,'Head',p.n3((.012,.011,.014),10,14));Lp=p.pitch(Lp,'Head',nP)
    lz=ph0['Left'][0];Lp,e=p.arm(Lp,rp,'Left',lz,ph0['Left'][1],np.array([.30,-.42,-.85]),np.ones(NF));print('pryce L miss',(e.max()*1000).round(1))
    HL=np.linalg.norm(Y.h[Y.i['RightHandMiddle1']]-Y.h[Y.i['RightHand']])
    cover=np.array([.315+.085,.090,.818]);ptR=np.array([.390,-.010,.805]);off=np.array([.430,.215,.800])
    k=sec(p,[(0,0),(6.6,0),(7.5,1),(9.4,1),(10.2,0),(45.2,0)],3)[:,None];o=sec(p,[(0,0),(25.55,0),(26.45,1),(45.2,1)],3)[:,None];tg=cover*(1-k)+ptR*k;tg=tg*(1-o)+off*o;tg=tg+np.stack([0*fr,0*fr,.035*np.sin(np.pi*o[:,0])+.03*np.sin(np.pi*np.clip(k[:,0],0,1))],1)+p.n3((.0015,.002,0),15,26)
    dirc=np.tile([-.985,.02,-.17],(NF,1));R0=handrot(Y,'Right',dirc,np.tile([0,0,-1.],(NF,1)));R1=handrot(Y,'Right',np.tile([-.96,-.10,-.10],(NF,1)),np.tile([.05,-.10,-1.],(NF,1)));Lp,e=p.arm(Lp,rp,'Right',tg,slerp(R0,R1,o[:,0]),np.array([.34,.42,-.85]),np.ones(NF));print('pryce R miss',(e.max()*1000).round(1))
    c0=np.array([.14,.16,.20,.26]);cp=np.array([.03,.34,.50,.60]);Lp=p.fingers(Lp,'Right',c0*(1-k)*(1-o)+cp*k+np.array([.12,.14,.18,.24])*o,sec(p,[(0,.25),(45,.3)]),seed=50,thumbin=.6)
    eW,eA,eP=eye(w,L,r),eye(a,Li,ri),eye(p,Lp,rp);eyeW,eyeA,eyeP=seq([(t,v) for t,v in gW],3),seq(gA,3),seq(gP,3)
    for n,l,q in(('w2',L,r),('i3',Li,ri),('p4',Lp,rp)):np.savez(f'{n}_perf.npz',L=l,r=q)
    pr=np.load('/root/d7/props.npz');np.savez('props.npz',eyeW=eyeW,eyeA=eyeA,eyeP=eyeP,ph=phW,phi=phA,php=phP,mug=np.repeat(pr['mug'][600:601],NF,0),MM=np.repeat(pr['MM'][600:601],NF,0),chair=pr['chair'],amp=np.ones(NF))
    for n,act,l,q in(('w2',w,L,r),('i3',a,Li,ri),('p4',p,Lp,rp)):
        D,P=act.fk(l,q);v=np.linalg.norm(np.diff(P,axis=0),axis=2)*24;h=D[:,act.I['Head']]@np.array([0,-1.,0]);ya=np.unwrap(np.arctan2(h[:,0],-h[:,1]));pi_=np.arcsin(h[:,2]);print(n,'max joint speed',v.max().round(2),'head deg/s',np.degrees(np.abs(np.gradient(ya))*24).max().round(),'pitch',np.degrees(pi_.min()).round(),np.degrees(pi_.max()).round(),'head',P[300,act.I['Head']].round(2),'RH',P[[100,200,700],act.I['RightHand']].round(3).tolist())
