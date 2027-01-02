"""home: one scene of the unpublished Short (story notes removed from the public copy)"""
import json;from act import *
NF=330;LN=dict(w38=12,i30=74,w39=126,i31=151,w40=266)
json.dump(dict(NF=NF,lines=LN),open('score.json','w'));J=json.load(open('lips.json'))
if __name__=='__main__':
    W=rig('w2');A=rig('i3');w,a=Act(W,NF,5),Act(A,NF,13);fr=w.fr;dw=np.load('/root/s1/w2_perf.npz');da=np.load('/root/s1/i3_perf.npz')
    mw=668+34*np.sin(2*np.pi*fr/300);ma=592+55*np.sin(2*np.pi*fr/420+.4);np.save('ina_map.npy',ma);L,r=stretch((dw['L'],dw['r']),mw);Li,ri=stretch((da['L'],da['r']),ma)
    eye=lambda act,l,q:(lambda D,P:P[:,act.I['Head']]+np.einsum('fij,j->fi',D[:,act.I['Head']],np.array([0,-.09,.10])*act.R.k))(*act.fk(l,q));eW,eA=eye(w,L,r),eye(a,Li,ri);tr=lambda v:np.broadcast_to(np.array(v,float),(NF,3));low=tr((.1,2.35,.7));RM=tr((-.1,-1.6,1.2))
    def seq(ks,d):
        y=ks[0][1].astype(float).copy()
        for f,v in ks[1:]:u=ss((fr-f)/float(d))[:,None];y=y*(1-u)+v*u
        return y
    gW=[(0,eA),(52,low),(66,eA),(200,low),(216,eA)];gA=[(0,eW),(60,low),(78,eW),(104,low),(118,eW),(130,RM),(147,eW),(196,low),(212,eW),(282,low),(293,eW)];sf=lambda g:[(f+(2 if i else 0),v+np.array([0,0,-.04+(.55 if v[0,2]<.9 else 0)])) for i,(f,v) in enumerate(g)]
    def nod(ks,am):
        x=np.zeros(NF)
        for k in ks:e=np.array(J[k]['env'],float);n=min(len(e),NF-LN[k]);x[LN[k]:LN[k]+n]=e[:n]/e.max()
        return am*(gf(x,2.8)-.6*gf(x,10))
    L,_,ph=w.breathe(L,np.full(NF,.27),np.full(NF,.7));lw=w.spl([(0,0),(14,.02),(60,.05),(150,.03),(266,.06),(330,.04)],8)
    for b in('Spine1','Spine2'):L=w.pitch(L,b,lw*.5)
    L=w.look(L,r,gf(seq(sf(gW),15),3,axis=0),np.full(NF,.93),torso=.2);L=add(W,L,'Head',w.n3((.012,.011,.014),10,11));L=w.pitch(L,'Head',nod(('w38','w39','w40'),.11));L=add(W,L,'Head',w.ax(L,'Head',(0,-1.,0))*w.spl([(0,0),(20,.05),(120,-.02),(220,.05),(268,-.06),(330,-.04)],7)[:,None])
    Li,_,pa=a.breathe(Li,np.full(NF,.27),np.interp(fr,[0,150,262,300,330],[.7,.9,.8,1.2,1.]));la=a.spl([(0,0),(150,.01),(170,.05),(250,.03),(300,.0),(330,.0)],8)
    for b in('Spine1','Spine2'):Li=a.pitch(Li,b,la*.5)
    Li=a.look(Li,ri,gf(seq(sf(gA),16),4,axis=0),np.full(NF,.93),torso=.2,sm=4.);Li=add(A,Li,'Head',a.n3((.012,.010,.013),11,72));Li=a.pitch(Li,'Head',nod(('i30','i31'),.09));Li=add(A,Li,'Head',a.ax(Li,'Head',(0,-1.,0))*a.spl([(0,.03),(74,-.05),(140,.02),(160,.07),(240,-.03),(300,-.09),(330,-.08)],7)[:,None])
    np.savez('w2_perf.npz',L=L,r=r);np.savez('i3_perf.npz',L=Li,r=ri);eW,eA=eye(w,L,r),eye(a,Li,ri);p=np.load('/root/s1/props.npz');q={k:(np.repeat(p[k][700:701],NF,0) if p[k].shape else p[k]) for k in p.files};q['on']=np.zeros(NF,bool)
    q.update(eyeW=seq([(f,(eA if v is gA else v)) for f,v in gW],3),eyeA=seq(gA,3),ph=ph,phi=pa);np.savez('props.npz',**q)
    for n,act,l,t in(('w2',w,L,r),('i3',a,Li,ri)):D,P=act.fk(l,t);h=D[:,act.I['Head']]@np.array([0,-1.,0]);y=np.unwrap(np.arctan2(h[:,0],-h[:,1]));print(n,'deg/s',np.degrees(np.abs(np.gradient(y))*24).max().round(),'pitch',np.degrees(np.arcsin(h[:,2])).round()[[0,60,100,160,205,280,310]])
