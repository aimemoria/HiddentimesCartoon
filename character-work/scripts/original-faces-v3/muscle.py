"""Facial muscles for the untouched original head. Each expression unit moves skin the way its muscle pulls it: the whole
region travels, volume gathers in front of the pull, and folds appear only while the muscle works. Rest is never changed.
python3 muscle.py Will|Ina   (reads out/<w>_head.npz, writes out/<w>_head2.npz)"""
import sys,numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
w=sys.argv[1];D=dict(np.load(f'out/{w}_head.npz'));P=D['P'];side=D['side'];LT=D['LT'];T=D['T'];n=len(P);x,y,z=P.T
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));ga=lambda d,r:np.exp(-(d/r)**2);mm=1e-3
FK={'Will':1.,'Ina':.62}[w];RIG={'Will':.0018,'Ina':.0026}[w];old={k[2:]:v.astype(float) for k,v in D.items() if k.startswith('S_')};SH={}
yF=LT[1][1];xm=LT[1][0];mx,mz=D['lipx'],D['lipz'];x0,x1=mx[0],mx[-1];xc=(x0+x1)/2;hf=(x1-x0)/2;lip=lambda q:np.interp(q,mx,mz);lz=lip(x);t=(x-xc)/hf;at=np.abs(t);low=(side==3)|((z<lz-2e-5)&(side==0));dzl=z-lz;chin=LT[152];top=LT[10][2]
eye=(side==1)|(side==2);skin=~eye
fade=(1-sm((y-(yF+.078))/.045))*sm((top+.006-z)/.016)*sm((z-(chin[2]-.052))/.03)*(1-sm((np.abs(x-xm)-.066)/.020))*skin
eyes=dict(R=D['eyes'][0],L=D['eyes'][1]);EC=dict(R=(LT[33]+LT[133])/2,L=(LT[263]+LT[362])/2)
lash={}   # the traced lash lines come back from the cut points themselves
co=np.round(P*1e7).astype(np.int64);_,wp=np.unique(co,axis=0,return_inverse=True);wp=wp.ravel()
for i,s in enumerate('RL'):
    m=np.zeros(wp.max()+1,bool);m[wp[side==i+1]]=True;q=np.zeros(wp.max()+1,bool);q[wp[side==0]]=True;e=(side==i+1)&(m&q)[wp];p=P[e];a,b=p[:,0].min(),p[:,0].max();mid=np.interp(p[:,0],[a,b],[p[p[:,0].argmin(),2],p[p[:,0].argmax(),2]])
    X=np.linspace(a,b,60);U,L=[],[];
    for q_ in X:k=np.abs(p[:,0]-q_)<.0011;U.append(p[k,2].max());L.append(p[k,2].min())
    f=lambda v:np.convolve(np.r_[[v[0]]*2,v,[v[-1]]*2],np.ones(5)/5,'valid');lash[s]=dict(x=X,u=f(np.array(U)),l=f(np.array(L)),x0=a,x1=b,pts=p[:,[0,2]])
rim=np.full(n,9.)
for s in 'RL':rim=np.minimum(rim,cKDTree(lash[s]['pts']).query(P[:,[0,2]])[0])
rm=sm((rim-.0008)/.0085)   # the lash line itself is moved only by the lids
def key(name,d,ey=1.):SH[name]=d*fade[:,None]
def vec(a,dx=0,dy=0,dz=0):return np.stack([a*dx,a*dy,a*dz],1)*mm
def curve(pts,k=80):
    pts=np.array(pts);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as Pc;u=np.linspace(0,s[-1],k);return np.stack([Pc(s,pts[:,i])(u) for i in(0,1)],1),np.linspace(0,1,k)
def fold(pts,sg,depth,width,bul,bw,ends=(.18,.25)):   # a crease along a line, with the flesh gathering on one side of it; returns outward push in mm
    C,u=curve(pts);d,i=cKDTree(C).query(P[:,[0,2]]);i=np.clip(i,1,len(C)-2);tg=C[i+1]-C[i-1];tg/=np.linalg.norm(tg,axis=1)[:,None];r=P[:,[0,2]]-C[i];sd=(tg[:,0]*r[:,1]-tg[:,1]*r[:,0])*sg;e=sm(u[i]/ends[0])*sm((1-u[i])/ends[1])*np.exp(-(np.maximum(d-np.abs(sd),0)/.003)**2)
    return (-depth*ga(sd,width*mm)+bul*ga(sd-bw*mm,bw*mm*.85)*(sd>-width*mm))*e
no=D['NO'];nx=no.copy();out=lambda a:nx*(a*mm)[:,None]   # push along the skin's own direction
brz={s:LT[{'R':105,'L':334}[s]][2] for s in 'RL'}
for s,N,sg in(('R','Right',-1),('L','Left',1)):
    G=lambda a,b:LT[a if s=='R' else b];co_=G(61,291);al=G(129,358);ap=G(205,425);un=G(119,348);md=(x-xm)*sg;hs=sm((md+.006)/.012);ou=(x-co_[0])*sg   # ou: beyond the mouth corner
    ins=np.clip((x-xc)*sg/hf,0,None);cz=co_[2];front=y<yF+.07
    cor=np.where(ou<0,np.clip(ins,0,1)**1.7,ga(ou,.021))*ga(z-cz,np.where(z>cz,.017,.015))*(md>-.002)
    nl=[(al[0]+sg*.0015,al[2]+.004),(al[0]+sg*.0065,al[2]-.004),((al[0]+co_[0])/2+sg*.0085,(al[2]+co_[2])/2),(co_[0]+sg*.0085,co_[2]+.004),(co_[0]+sg*.0100,co_[2]-.007)]
    chk=ga(x-ap[0],.019)*ga(z-(ap[2]+.006),.017);chu=ga(x-un[0],.022)*ga(z-(un[2]-.004),.014)
    nf=fold(nl,sg,1.7*FK,2.0,1.6*FK**.5,8.5) if True else 0
    # AU12 zygomatic major: corner up, out and back; cheek rides up and fills
    key('mouthSmile'+N,vec(cor,sg*5.6,4.2,6.6)+vec(chk*rm,sg*1.0,0,4.6)+out(chk*2.3+nf)+vec(np.where(at<1,1-at**2,0)*ga(dzl,.010)*hs,0,1.0,0)+out(-1.1*ga(np.hypot(ou-.006,(z-cz-.001)),.0045)))
    # AU6 orbicularis oculi: cheek lifts under the eye, fine folds at the outer corner
    oc=(lash[s]['x1'],lash[s]['u'][-1]) if s=='L' else (lash[s]['x0'],lash[s]['u'][0]);cf=0
    for a,l in((.55,.014),(.10,.016),(-.38,.015)):cf=cf+fold([(oc[0]+sg*.0045,oc[1]+np.sin(a)*.004),(oc[0]+sg*(.0045+l*.5*np.cos(a)),oc[1]+np.sin(a)*(.004+l*.5)),(oc[0]+sg*(.0045+l*np.cos(a)),oc[1]+np.sin(a)*(.004+l))],1,.55*FK,.9,.30*FK,2.2,(.3,.5))
    ub=fold([(EC[s][0]-sg*.013,EC[s][2]-.0125),(EC[s][0],EC[s][2]-.0150),(EC[s][0]+sg*.016,EC[s][2]-.0115)],-1,.7*FK,1.3,.9,3.4,(.3,.3))
    key('cheekSquint'+N,vec(chu*rm,sg*-.3,0,4.2)+out(chu*rm*2.0+cf+ub)+vec(ga(np.hypot(x-oc[0]-sg*.004,z-oc[1]),.010)*rm,-sg*1.0,0,.4))
    # AU9 levator labii alaeque nasi: wing of the nose and lip lift, wrinkles on the side of the nose
    alw=ga(x-al[0],.010)*ga(z-al[2]-.002,.012);bw_=ga(md-.011,.009)*ga(z-(al[2]+.024),.014);nw=0
    for k in(0,1,2):zz=al[2]+.020+.0058*k;nw=nw+fold([(xm+sg*.004,zz+.003),(xm+sg*.010,zz+.001),(xm+sg*.0165,zz-.004)],1,.75*FK,1.0,.4*FK,2.4,(.3,.35))
    ul=ga(ins-.45,.42)*np.where(low,0,1)*ga(np.maximum(dzl-.004,0),.012)*hs
    key('noseSneer'+N,vec(alw,sg*1.5,.6,3.4)+vec(bw_*rm,0,0,2.2)+vec(ul,0,-.3,2.4)+out(bw_*.9+nw+fold(nl[:3],sg,.8*FK,1.8,.8,6.,(.1,.35))))
    # AU10 / AU16 lips part from each other
    key('mouthUpperUp'+N,vec(ul*sm((1-at)/.35),0,-.6,4.4)+vec(alw,sg*.5,0,1.2)+out(fold(nl[:4],sg,.5*FK,1.9,.6,7.)))
    ll=ga(ins-.40,.45)*np.where(low,1,0)*ga(np.minimum(dzl+.005,0),.012)*hs*sm((1-at)/.35)
    key('mouthLowerDown'+N,vec(ll,sg*.4,.5,-4.6))
    # AU15 depressor anguli: corner down, fold beneath it
    mr=[(co_[0]+sg*.0035,co_[2]-.002),(co_[0]+sg*.0060,co_[2]-.010),(co_[0]+sg*.0065,co_[2]-.021)]
    key('mouthFrown'+N,vec(cor,sg*1.4,1.0,-6.2)+out(fold(mr,sg,.8*FK,2.4,.6*FK**.5,5.5,(.35,.5))+1.0*ga(x-chin[0],.014)*ga(z-(chin[2]+.016),.009)*.5)+vec(ga(x-chin[0],.018)*ga(z-(chin[2]+.018),.010)*.5,0,0,2.2))
    # AU20 risorius: corner straight out and back
    key('mouthStretch'+N,vec(cor,sg*6.0,4.0,-2.2)+out(fold(nl[1:],sg,.9*FK,1.7,.9,6.)))
    # AU23/24: lips pressed thin, small bulges above and below, a dent at the corner
    lpz=np.where(at<1,sm((1-at)/.4),0)*hs;pr=ga(np.abs(dzl)-.0045,.004)
    key('mouthPress'+N,vec(lpz*ga(dzl,.0055),0,1.5,0)*1.+vec(lpz*np.where(low,1,-1)*ga(np.abs(dzl)-.005,.0045),0,0,1.5)+out(lpz*.9*ga(np.abs(dzl)-.0115,.0045)-1.2*ga(np.hypot(ou-.003,z-cz),.004))+vec(cor,-sg*1.0,0,0))
    key('mouthDimple'+N,vec(cor,sg*3.4,3.2,.8)+out(-2.0*ga(np.hypot(ou-.007,z-cz-.002),.0045)))
    # brows: AU4 corrugator, AU1 and AU2 frontalis. The brow travels as one piece, the skin between it and the lashes follows
    E=lash[s];xx=np.clip(x,E['x0'],E['x1']);h=z-np.interp(xx,E['x'],E['u']);lidf=sm(h/.0072);hair=1-sm((z-(brz[s]+.006))/(top-brz[s]-.004));bf=lidf*np.maximum(hair,0)*front*(h>0);bz=brz[s]
    mw=sm((md+.004)/.010);inn=1-sm((md-.010)/.032);outr=sm((md-.016)/.022)*(1-sm((md-.056)/.012));gl=ga(md,.012)
    fr=0   # frown lines between the brows
    for a,dp in((.0062,1.25),):fr=fr+fold([(xm+sg*(a+.0022),bz-.011),(xm+sg*a,bz-.003),(xm+sg*(a+.0012),bz+.0085)],-sg,dp*FK**.7,1.9,.35,4.,(.4,.55))
    key('browDown'+N,vec(bf*(.45+.55*inn)*mw*(1-sm((md-.050)/.016)),-sg*2.0,-.5,-4.4)+out(1.2*ga(md-.009,.008)*ga(z-bz+.001,.007)*mw+fr))
    ds=(1-.0*z);Fz=top-bz;fw=0;fi=0
    for k,(u_,dp) in enumerate(((.24,.85),(.45,1.0),(.66,.75))):
        for c0,c1,wh in((-.004,.030,'i'),(.014,.050,'o')):
            q=np.linspace(c0,c1,6);zz=bz+Fz*u_-1.9*(q-.028)**2*(1 if wh=='o' else .8)+.0012*np.sin(q*230+k);r_=fold([(xm+sg*a,b) for a,b in zip(q,zz)],1,dp*FK,1.5,.6*FK,3.8,(.25,.3))
            if wh=='i':fi=fi+r_
            else:fw=fw+r_
    key('browOuterUp'+N,vec(bf*outr,sg*.3,.3,6.0)+out(fw));SH['_in'+N]=(vec(bf*inn*mw,-sg*.5,.2,6.2)+out(fi)+out(.5*fr))*fade[:,None]
    # lids: the lash line keeps its shape and slides; clean lid skin unfolds behind it
    i_=1 if s=='R' else 2;e=side==i_;q=P[e];yh=LinearNDInterpolator(q[:,[0,2]],q[:,1]);yn=NearestNDInterpolator(q[:,[0,2]],q[:,1])
    m=(np.abs(x-EC[s][0])<.032)&(np.abs(z-EC[s][2])<.026)&(y<EC[s][1]+.03)&skin;i=np.nonzero(m)[0];p=P[i];xq=np.clip(p[:,0],E['x0'],E['x1']);zu,zl=np.interp(xq,E['x'],E['u']),np.interp(xq,E['x'],E['l']);Dz=np.maximum(zu-zl,0);ox=np.maximum(np.maximum(E['x0']-p[:,0],p[:,0]-E['x1']),0);fx=1-sm(ox/.005);up=p[:,2]>(zu+zl)/2;hh=np.maximum(np.where(up,p[:,2]-zu,zl-p[:,2]),0)
    def lids(au,alw_,Hu=.0100,Hl=.0085,cr=0.):
        wu=(1-sm((hh-RIG)/(Hu-RIG)))*up;wl=(1-sm((hh-.001)/(Hl-.001)))*(~up);dz=(-au*Dz*wu+alw_*Dz*wl)*fx;d=np.zeros((n,3));z2=p[:,2]+dz;Y=yh(np.c_[xq,np.clip(z2,zl,zu)]);b=~np.isfinite(Y);Y[b]=yn(np.c_[xq,np.clip(z2,zl,zu)])[b];cov=((up&(z2<zu))|(~up&(z2>zl)))&(ox<=0)
        d[i,2]=dz;d[i,1]=np.where(cov,np.minimum(0,Y-.0010-p[:,1]),0.)-(cr*mm*np.where(up,ga(hh-.0045,.003),ga(hh-.0035,.0025))*fx)
        if au>.3:d[e,1]+=.0007
        return d
    SH['eyeBlink'+N]=lids(.90,.13);SH['eyeSquint'+N]=lids(.14,.27,cr=.7);SH['eyeWide'+N]=lids(-.27,-.10);SH['eyeLookDown'+N]=lids(.30,-.03);SH['eyeLookUp'+N]=lids(-.10,.03)
SH['browInnerUp']=SH.pop('_inRight')+SH.pop('_inLeft')
# jaw: a real hinge in front of the ears; the opening stays round because both lips share the corner's movement
pv=np.array([xm,(LT[234][1]+LT[454][1])/2+.004,(LT[234][2]+LT[454][2])/2-.004]);k=np.nonzero(low)[0];k=k[cKDTree(P[k]).query([xc,LT[14][1],lip(xc)-.0015])[1]];dg=old['jawOpen'][k];r=P[k]-pv;wj=sm((lz+.022-z)/.055);atc=np.clip(at,0,1);W=np.where(low,wj+(1-wj)*(1-atc**3.6)*np.where(at<1,1,0),wj*np.where(at<1,atc**2.6,1.));und=sm((z-(chin[2]-.045))/.035);W=W*und*(1-sm((y-(yF+.080))/.05))
best=min(np.linspace(.05,.5,200),key=lambda a:abs(-r[1]*np.sin(a)*-1*-1+r[2]*(np.cos(a)-1)-dg[2]) if 0 else abs((r[1]*np.sin(a)+r[2]*(np.cos(a)-1))-dg[2]));c_,s_=np.cos(best),np.sin(best);q=P-pv;R=np.stack([0*x,q[:,1]*(c_-1)-q[:,2]*s_,q[:,1]*s_+q[:,2]*(c_-1)],1);ty=dg[1]-R[k][1];R[:,1]+=ty;print('jaw angle deg',round(np.degrees(best),1),'old centre mm',(dg*1e3).round(1),'new',(R[k]*1e3).round(1))
if (R[k]@dg)<0:print('CHECK jaw direction')
ck=ga(np.abs(x-xm)-.036,.016)*ga(z-(lip(xc)+.004),.022)
key('jawOpen',R*W[:,None]+out(-1.6*ck)+vec(ck,0,0,-1.5));JW=W
jx=np.where(low,1,sm((lz+.010-z)/.03))*und*(1-sm((y-(yF+.06))/.05))*np.where(at<1,1-atc**3*.5,1);jx=np.where(low,jx,jx*atc**2)
key('jawLeft',vec(jx,6,0,0));key('jawRight',vec(jx,-6,0,0));key('jawForward',vec(jx,0,-5,0))
ring=ga(np.hypot((x-xc)/1.25,dzl),.017);key('mouthPucker',np.stack([-(x-xc)*.34*ring,-.0052*ga(np.hypot((x-xc)/1.1,dzl),.014),-dzl*.10*ring],1)+out(-1.0*ck))
fl=np.where(at<1,1-atc**2,0)*ga(np.abs(dzl)-.002,.009);key('mouthFunnel',np.stack([-(x-xc)*.26*ring,-.0046*ga(np.hypot((x-xc)/1.1,dzl),.013),np.where(low,-.0034,.0026)*fl],1))
key('mouthShrugLower',vec(ga(x-chin[0],.018)*ga(z-(chin[2]+.018),.012),0,-.8,3.4)+vec(np.where(low&(at<1),1-atc**2,0)*ga(dzl,.010),0,-1.2,2.0))
for k_ in old:
    if k_ not in SH:SH[k_]=old[k_]
# ---- inside of the lips: the red of the lip rolls inward, then a warm dark mouth behind the teeth
ed={}
for f in T:
    for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):ed.setdefault((min(a,b),max(a,b)),0);ed[(min(a,b),max(a,b))]+=1
be=[e for e,c in ed.items() if c==1];cnt=np.bincount(wp);LV=[]
for lower in(True,False):
    st_=set(i for e in be for i in e if (side[i]==3)==lower and cnt[wp[i]]>1 and abs(z[i]-lz[i])<.0006 and x0-.001<x[i]<x1+.001 and y[i]<LT[13][1]+.03);v=np.array(sorted(st_,key=lambda i:x[i]));LV.append(v[np.r_[True,np.diff(x[v])>1e-6]])
print('lip edge points lower/upper',[len(v) for v in LV])
# closed-mouth actions carry both lips together, so no gap can open at the corners
_lp=np.r_[LV[0],LV[1]];_dl,_nl=cKDTree(P[LV[0]][:,[0,2]]).query(P[:,[0,2]]);_fa=np.exp(-(_dl/.0035)**2)*(y<LT[13][1]+.03)
for k_ in SH:
    if k_.startswith(('mouthSmile','mouthStretch','mouthFrown','mouthDimple','mouthPress','cheekSquint','noseSneer','mouthLeft','mouthRight')):
        a_=np.stack([np.interp(x,x[LV[0]],SH[k_][LV[0]][:,i]) for i in range(3)],1);b_=np.stack([np.interp(x,x[LV[1]],SH[k_][LV[1]][:,i]) for i in range(3)],1);h_=(a_-b_)*.5*_fa[:,None];lw=low[:,None]
        SH[k_]=SH[k_]+np.where(lw,-h_,h_)
    if k_.startswith('eyeWide'):SH[k_]=SH[k_]*.68
eP,eU,eF,eD,eN,eM=[],[],[],{k:[] for k in SH},[],[];off=0
for v,sgn in zip(LV,(-1,1)):
    cd=np.where((side[:len(P)]==3)==(sgn<0))[0];cd=cd[np.abs(z[cd]-cz)<.02];cd=cd[y[cd]<LT[13][1]+.03];redv=cd[cKDTree(P[cd]).query(P[v]*[1,1,1]+np.stack([-(P[v][:,0]-xc)*.10,0*v,sgn*-.0030*np.clip((1-np.abs(t[v]))/.35,.15,1)],1))[1]]
    m=len(v);rows=((.0,.0),(.0012,.0002),(.0028,.0008),(.0045,.0020),(.0060,.0040),(.0066,.0065));tp=np.clip((1-np.abs(t[v]))/.18,.12,1)
    for j,(a,b) in enumerate(rows):
        q=P[v].copy();q[:,1]+=a*(.5+.5*tp)+(.0003 if j else 0);q[:,2]+=sgn*b*tp;q[:,0]=xc+(q[:,0]-xc)*(1-.010*j);eP.append(q);eU.append(D['UV'][v] if j==0 else D['UV'][redv]);eN.append(np.stack([0*q[:,0],-np.cos(j*.35)+0*q[:,0],-sgn*np.sin(j*.35)+0*q[:,0]],1))
        for k_ in SH:eD[k_].append(SH[k_][v])
    F_=[(off+j*m+i,off+j*m+i+1,off+(j+1)*m+i+1,off+(j+1)*m+i) for j in range(len(rows)-1) for i in range(m-1)];F_=[f if sgn>0 else f[::-1] for f in F_];eF+=F_;eM+=[0]*len(F_);off+=len(rows)*m
# the inside: a closed pocket that grows out of both lips, so nothing can show through at the corners
m0,m1=len(LV[0]),len(LV[1]);nr=len(rows);lo=np.concatenate(eP)[(nr-1)*m0:nr*m0];hi=np.concatenate(eP)[nr*m0+(nr-1)*m1:nr*m0+nr*m1];N_=48;g=np.linspace(0,1,N_)
def rs(A_,v):u=(x[v]-x[v][0])/(x[v][-1]-x[v][0]);return np.stack([np.interp(g,u,A_[:,k]) for k in range(A_.shape[1])],1)
lo,hi=rs(lo,LV[0]),rs(hi,LV[1]);ringP=np.r_[hi,lo[::-1]];up_=np.r_[np.ones(N_),-np.ones(N_)];ce_=np.sin(np.pi*np.r_[g,g[::-1]])**.6;KD={k_:np.r_[rs(SH[k_][LV[1]],LV[1]),rs(SH[k_][LV[0]],LV[0])[::-1]] for k_ in SH};c3=ringP.mean(0);R0=off
for j,(dy_,dz_,sx) in enumerate(((0,0,1.),(.004,.004,.99),(.010,.009,.97),(.018,.012,.95),(.028,.012,.91),(.040,.009,.80),(.050,.002,.60),(.054,-.006,.12))):
    q=ringP.copy();q[:,1]+=dy_;q[:,2]+=up_*dz_*(.35+.65*ce_);q[:,0]=xc+(q[:,0]-xc)*sx
    if j==7:q[:,2]=c3[2]+(q[:,2]-c3[2])*.1
    eP.append(q);eU.append(np.zeros((2*N_,2)));eN.append(np.stack([-(q[:,0]-xc)/.03,-.5+0*up_,-up_],1)/1.5);fd=1-sm(np.array(j/5.))
    for k_ in SH:eD[k_].append(KD[k_]*(max(fd,.75*(k_=='jawOpen')*(j<6))))
F_=[(R0+j*2*N_+i,R0+j*2*N_+(i+1)%(2*N_),R0+(j+1)*2*N_+(i+1)%(2*N_),R0+(j+1)*2*N_+i) for j in range(7) for i in range(2*N_)];eF+=F_;eM+=[1]*len(F_)
for k_ in list(D):
    if k_.startswith('S_'):del D[k_]
import cv2;from matplotlib.path import Path
img=cv2.imread(f'/root/af/{w}_basecolor.png').astype(np.float32);H_=img.shape[0];sam=lambda I:I[np.clip(((1-D['UV'][:,1])*H_).astype(int),0,H_-1),np.clip((D['UV'][:,0]*H_).astype(int),0,H_-1)]
lum=sam(cv2.GaussianBlur(img,(0,0),2)).mean(1);fc=np.median(lum[(np.linalg.norm(P-LT[205],axis=1)<.012)|(np.linalg.norm(P-LT[425],axis=1)<.012)]);print('skin brightness',fc);sk=sm((lum/fc-.52)/.25)
lb_=sam(cv2.GaussianBlur(cv2.dilate(img,np.ones((9,9))),(0,0),9)).mean(1);tn_=sm((np.maximum(lum,lb_)/fc-.40)/.16)   # skin, not hair: evened out over a small neighbourhood
_k=cKDTree(P);_q=np.arange(0,n,7);_m=cKDTree(P[_q]);_d,_i=_m.query(P,k=24);tn_=tn_[_q][_i].mean(1);tn_=sm((tn_-.25)/.5)
OL=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146];lp=LT[OL][:,[0,2]];ins_=Path(lp).contains_points(P[:,[0,2]]);dl=cKDTree(curve(np.r_[lp,lp[:1]],300)[0]).query(P[:,[0,2]])[0];lips=np.where(ins_,1,1-sm(dl/.0025))*(y<yF+.05)
eb=np.minimum(rim,9);eo=sm((eb-.003)/.006);nb_=(LT[98][2]+LT[327][2])/2;cz_=(LT[61][2]+LT[291][2])/2;ez=(EC['L'][2]+EC['R'][2])/2;dp=y-yF;ax=np.abs(x-xm)
zl_=np.interp(dp,[.012,.028,.042,.060,.085,.110],[nb_-.001,nb_-.004,cz_+.006,cz_+.016,ez-.030,ez-.012]);bd=sm((zl_-z)/.012+.25)*(1-sm((chin[2]-.030-z)/.022))*(1-sm((dp-.105)/.015))*(1-lips)*sk
bd*=1-.55*ga(ax,.006)*ga(z-(nb_-.004),.007);bd*=1-.6*ga(ax-.020,.009)*ga(z-(cz_-.013),.006)
fo=sm((z-(ez+.030))/.012)*(1-sm((ax-.045)/.015))*(dp<.06)*sk;fl_=np.clip(ga(np.hypot(ax-.038,z-(ez-.028)),.022)+.8*ga(np.hypot(ax,(z-LT[1][2])),.013),0,1)*sk
fr_=np.clip(ga(np.hypot((ax-.026)/1.25,z-(ez-.022)),.022)+.8*ga(np.hypot(ax/1.3,z-(LT[1][2]+.014)),.018),0,1)*sk*eo
cf_=ga(np.hypot(ax-(np.abs(LT[263][0]-xm)+.008),z-ez),.011)*sk;po=sk*eo*(1-lips)*(.45+.55*np.clip(ga(np.hypot(ax-.030,z-(ez-.030)),.026)+ga(np.hypot(ax,z-LT[1][2]),.017),0,1))
pad=lambda a:np.r_[a].astype(np.float32);D.update(M_beard=pad(bd),M_fore=pad(fo),M_flush=pad(fl_),M_freck=pad(fr_),M_crow=pad(cf_),M_pore=pad(po),M_skin=pad(sk*eo*(1-lips)),M_tone=pad(np.where(side[:len(x)]>0,np.where(side[:len(x)]<3,0,1),1)*tn_*(1-.45*lips)))
np.savez(f'out/{w}_head2.npz',**D,**{'S_'+k:v.astype(np.float32) for k,v in SH.items()},**{'X_'+k:np.concatenate(v).astype(np.float32) for k,v in eD.items()},inP=np.concatenate(eP),inU=np.concatenate(eU),inN=np.concatenate(eN),inF=np.array(eF),inM=np.array(eM))
print('saved',w,len(SH),{k:round(float(np.linalg.norm(v,axis=1).max()*1e3),1) for k,v in SH.items() if k.endswith('Left') or k in('jawOpen','browInnerUp','mouthPucker')},'finite',all(np.isfinite(v).all() for v in SH.values()))
