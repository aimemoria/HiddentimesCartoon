"""shore: one scene of the unpublished Short (story notes removed from the public copy)"""
import json;from act import *;from gait import loop
SEG=dict(A=(0,130),B=(130,208),C=(208,386),D=(386,448),E=(448,580),F=(580,704));NF=704;LN=dict(c2=6,nine=230,come=260,eleven=354)
ROPE=(4.02,.56);SUB=dict(c2=('i24',4.55,6.85),nine=('p14',1.05,1.72),come=('p14',2.05,2.95),eleven=('p15',0,.96))
sand=lambda y:np.where(y>0,0,.16*np.asarray(y,float))
if __name__=='__main__':
    J=json.load(open('lips.json'))
    for k,(n,a_,b_) in SUB.items():
        q=J[n];J[k]=dict(env=q['env'][int(a_*24):int(min(b_*24,len(q['env'])))],ph=[[p,max(x-a_,0),min(y,b_)-a_] for p,x,y in q['ph'] if y>a_ and x<b_])
    json.dump(J,open('lips.json','w'));json.dump(dict(NF=NF,lines=LN),open('score.json','w'))
    W=rig('w2');A=rig('i3');Y=rig('p4');w,a,p=Act(W,NF,5),Act(A,NF,13),Act(Y,NF,31);fr=w.fr;dw=np.load('/root/s1/w2_perf.npz');da=np.load('/root/s1/i3_perf.npz');d7=np.load('/root/d7/i3_perf.npz')
    def put(L,r,ang,src,dst):   # rigid move, also for cloth
        M=rz(np.array([np.radians(ang)]))[0];L=L.copy();L[:,0]=M@L[:,0];return L,(r-np.array([*src,0]))@M.T+dst
    vT=lambda V,ang,src,dst:(V-np.array([*src,0]))@rz(np.array([np.radians(ang)]))[0].T+dst
    A0,A1=SEG['A'];B0,B1=SEG['B'];nA=A1-A0;nB=B1-B0
    # Ina
    ma=536+30*np.sin(2*np.pi*np.arange(nA)/300);La,ra=stretch((d7['L'],d7['r']),ma);sA=ra[:,:2].mean(0);zA=np.array([-.27,.40,0]);La,ra=put(La,ra,178+24,sA,zA)
    mb=727+np.arange(nB)*1.0;Lb,rb=stretch((da['L'],da['r']),mb);sB=rb[0,:2].copy();Lb,rb=put(Lb,rb,0,sB,np.array([-.34,-.55,0]));zb=gf(sand(rb[:,1]),3,mode='nearest');rb[:,2]+=zb
    Li=np.zeros((NF,)+La.shape[1:]);ri=np.zeros((NF,3));Li[:]=La[-1:];ri[:]=ra[-1:];Li[A0:A1]=La;ri[A0:A1]=ra;Li[B0:B1]=Lb;ri[B0:B1]=rb;Li[B1:]=Lb[-1:];ri[B1:]=rb[-1:]
    sk10=np.load('/root/d7/skirt10.npy',mmap_mode='r');sk1=np.load('/root/s1/skirt.npy',mmap_mode='r');sk=np.zeros((B1,33600,3),np.float32)
    for S,m,k0,ang,src,dst,z,o in((sk10,ma,0,178+24,sA,zA,np.zeros(nA),A0),(sk1,mb,478,0,sB,np.array([-.34,-.55,0]),zb,B0)):
        for f,x in enumerate(m-k0):i=int(x);u=x-i;sk[o+f]=vT(S[i]*(1-u)+S[min(i+1,len(S)-1)]*u,ang,src,dst)+[0,0,z[f]]
    np.save('skirt_r.npy',sk)
    # Will: stands beside her, then walks in at her pace
    mw=670+33*np.sin(2*np.pi*np.arange(nA)/260);Lw,rw=stretch((dw['L'],dw['r']),mw);Lw,rw=put(Lw,rw,-131-22,rw[:,:2].mean(0),np.array([.33,.42,0]))
    rate=1.0;ph=np.arange(nB)*rate+8;Lx,rx=loop(W,'Walk_Formal_Loop',ph);D,P=w.fk(Lx,np.zeros((nB,3)));ft=P[:,[W.i['LeftFoot'],W.i['RightFoot']]];yv=np.diff(ft[...,1],axis=0);st=np.where(ft[1:,0,2]<ft[1:,1,2],yv[:,0],yv[:,1]);v=np.median(st);print('walk step speed m/frame',v.round(4),'her',((rb[-1,1]-rb[0,1])/nB).round(4))
    k=abs((rb[-1,1]-rb[0,1])/nB/v);ph=np.arange(nB)*rate*k+8;Lx,rx=loop(W,'Walk_Formal_Loop',ph);yy=-.48+(rb[:,1]-rb[0,1]);Lx,_=put(Lx,np.zeros((nB,3)),np.degrees(-yaw(Lx).mean()),(0,0),np.zeros(3));rx=np.c_[np.full(nB,.34),yy,rx[:,2]+gf(sand(yy),3,mode='nearest')]
    for q_,g_ in(('Left',1),('Right',-1)):Lx=add(W,Lx,q_+'Arm',np.einsum('fij,j->fi',w.fk(Lx,rx)[0][:,0],np.array([0,-1.,0]))*(-g_*.16))      # arms hang close to the coat
    L=np.zeros((NF,)+Lw.shape[1:]);r=np.zeros((NF,3));L[:]=Lx[-1:];r[:]=rx[-1:];L[A0:A1]=Lw;r[A0:A1]=rw;L[B0:B1]=Lx;r[B0:B1]=rx
    # Pryce at the bell
    mp=672+32*np.sin(2*np.pi*fr/340);Lp,rp=stretch((dw['L'],dw['r']),mp);Lp,rp=put(Lp,rp,-131-4,rp[:,:2].mean(0),np.array([ROPE[0]-.03,ROPE[1]+.32,0]))
    C0=SEG['C'][0];per=54.;pull=.5-.5*np.cos(2*np.pi*(fr-C0)/per);pull=ss(pull)*.9+.1*pull;np.save('pull.npy',pull)
    Lp,_,pp=p.breathe(Lp,np.full(NF,.42),np.full(NF,1.1))
    for b,q in(('Spine',.05),('Spine1',.05),('Spine2',.04)):Lp=p.pitch(Lp,b,q*pull)
    eye=lambda act,l,q:(lambda D,P:P[:,act.I['Head']]+np.einsum('fij,j->fi',D[:,act.I['Head']],np.array([0,-.09,.10])*act.R.k))(*act.fk(l,q));eW,eA,eP=eye(w,L,r),eye(a,Li,ri),eye(p,Lp,rp);tr=lambda v:np.broadcast_to(np.array(v,float),(NF,3))
    SEA=tr((-.1,-9,1.1));FAR=tr((.1,-14,.9));HND=tr((.16,-.25,1.12));o1=tr((1.5,-12,.9));o2=tr((6.5,-12,.9));o3=tr((3.5,-10,.7))
    def seq(ks,d):
        y=ks[0][1].astype(float).copy()
        for f,v in ks[1:]:u=ss((fr-f)/float(d))[:,None];y=y*(1-u)+v*u
        return y
    gA=[(0,SEA),(34,eW),(112,SEA)];gW=[(0,SEA),(52,eA),(84,HND),(106,eA),(124,SEA)];gP=[(0,o1),(224,o2),(244,o1),(276,o3),(330,o1),(349,o2),(372,o3),(600,o1),(650,o2)]
    wi=(fr<B0).astype(float)
    Li2=a.look(Li,ri,gf(seq(gA,15),3,axis=0),np.full(NF,.93),torso=.2,sm=4.);L2=w.look(L,r,gf(seq([(f,v+np.array([0,0,.28 if v is HND else 0])) for f,v in gW],15),3,axis=0),np.full(NF,.93),torso=.2)
    Li2[B0:]=Li[B0:];L2[B0:]=L[B0:];Li,L=Li2,L2                # seen from behind: the recorded walk stays as it is
    def nod(ks,am):
        x=np.zeros(NF)
        for k in ks:e=np.array(J[k]['env'],float);x[LN[k]:LN[k]+len(e)]=e/e.max()
        return am*(gf(x,2.8)-.6*gf(x,10))
    Li=a.pitch(Li,'Head',nod(('c2',),.09));Li=add(A,Li,'Head',a.n3((.010,.009,.011),11,72));L=add(W,L,'Head',w.n3((.010,.009,.011),10,11))
    Lp=p.look(Lp,rp,gf(seq(gP,14),3,axis=0),np.full(NF,.93),torso=.22);Lp=p.pitch(Lp,'Head',nod(('nine','come','eleven'),.13)+.05*pull);Lp=add(Y,Lp,'Head',p.n3((.012,.011,.014),10,14))
    HL=np.linalg.norm(Y.h[Y.i['RightHandMiddle1']]-Y.h[Y.i['RightHand']]);rope=np.tile([ROPE[0],ROPE[1],0.],(NF,1))
    for sd,sg,z0 in(('Right',1,1.40),('Left',-1,1.20)):
        pt=rope.copy();pt[:,2]=z0-.21*pull;Rm=handrot(Y,sd,np.tile([-sg*.18,-.95,.25],(NF,1)),np.tile([sg*.97,-.18,0.],(NF,1)));tg=p.grip(sd,Rm,pt,HL*.98,0,.020);Lp,e=p.arm(Lp,rp,sd,tg,Rm,np.array([-sg*.55,.35,-.80]),np.ones(NF));print('rope',sd,'miss mm',(e[C0:].max()*1000).round(1));Lp=p.fingers(Lp,sd,WRAP+np.array([.42,.36,.34,.34]),1.55,seed=40+sg,thumbin=.9)
        import thumbwrap;f_=230;ix=p.fk(Lp[f_:f_+1],rp[f_:f_+1])[1][0,Y.i[sd+'HandIndex2']];Lp=thumbwrap.close(p,Lp,rp,sd,f_,rope[f_],np.array([ROPE[0]+sg*.010,ROPE[1]+.024,ix[2]+.004]))
    eW,eA=eye(w,L,r),eye(a,Li,ri);gA=[(0,SEA),(34,eW),(112,SEA)];gW=[(0,SEA),(52,eA),(84,HND),(106,eA),(124,SEA)]
    for n,l,q in(('w2',L,r),('i3',Li,ri),('p4',Lp,rp)):np.savez(f'{n}_perf.npz',L=l,r=q)
    np.savez('props.npz',eyeW=seq(gW,3),eyeA=seq(gA,3),eyeP=seq(gP,3),ph=fr*.07,phi=fr*.065,php=pp)
    for n,act,l,t,rg in(('w2',w,L,r,(0,116)),('i3',a,Li,ri,(0,116)),('p4',p,Lp,rp,(208,386))):D,P=act.fk(l,t);h=D[:,act.I['Head']]@np.array([0,-1.,0]);y=np.unwrap(np.arctan2(h[:,0],-h[:,1]));s_=slice(*rg);print(n,'deg/s',np.degrees(np.abs(np.gradient(y))*24)[s_].max().round(),'yaw',np.degrees(y[s_])[::30].round(),'pitch',np.degrees(np.arcsin(h[s_,2]))[::30].round(),'head',P[rg[0]+5,act.I['Head']].round(2))
