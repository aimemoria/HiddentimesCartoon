"""Walking on a floor plan (reusable): give way points and the frames where each heel lands; returns path, heading, foot plants and walk phase.
feet(): puts both feet where the plan says, with heel strike, roll and toe-off; planted feet never slide."""
from ground import *
import ual
def curve(way,n=400):
    w=np.array(way,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))];from scipy.interpolate import CubicSpline
    s=np.linspace(0,d[-1],n);q=CubicSpline(d,w)(s);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.linspace(0,l[-1],n);return u,np.stack([np.interp(u,l,q[:,j]) for j in range(2)],1)
def trek(a,way,con,yaw0,yaw1,stop=True,go=None,wide=.075,ahead=.10,settle=10):
    """con=[(frame,'Left'),...] heel landings. yaw0/yaw1 in degrees (0 faces -y, 90 faces +x, 180 faces +y)"""
    fr=a.fr;c=[x[0] for x in con];T=np.mean(np.diff(c));go=go or int(c[0]-.9*T);end=c[-1]+(settle if stop else T)
    v=ss((fr-go)/(T*1.2))*((1-ss((fr-c[-1]+T*.35)/(T*.35+settle))) if stop else (fr<=end+40));u,q=curve(way);s=np.cumsum(v);k=(u[-1])/s[int(min(end+2,a.NF-1))] ;s=np.minimum(s*k,u[-1]) if stop else s*k
    xy=np.stack([np.interp(s,u,q[:,j]) for j in range(2)],1);over=np.maximum(s-u[-1],0);t_=q[-1]-q[-8];t_/=np.linalg.norm(t_);xy+=over[:,None]*t_
    xy=gf(xy,1.5,axis=0,mode='nearest');tg=np.stack([np.interp(np.minimum(s+.18,u[-1]),u,q[:,j])-np.interp(np.maximum(np.minimum(s+.18,u[-1])-.12,0),u,q[:,j]) for j in range(2)],1);y=np.unwrap(np.arctan2(tg[:,0],-tg[:,1]));y+=2*np.pi*np.round((np.radians(yaw0)-y[0])/(2*np.pi))
    on=ss((fr-go+4)/(T*1.3));y=np.radians(yaw0)*(1-on)+y*on
    if stop:of=ss((fr-c[-1]+T*.6)/(T*.6+settle));y=y*(1-of)+np.radians(yaw1)*of
    y=gf(y,3,mode='nearest');P={'Left':[],'Right':[]}
    for i,(f,sd) in enumerate(con):
        m=int(min(f+T*.5,a.NF-1));last=stop and i>=len(con)-1;pen=stop and i>=len(con)-2
        x=xy[m] if not pen else xy[int(min(end+4,a.NF-1))];h=y[m] if not pen else np.radians(yaw1);F=np.array([np.sin(h),-np.cos(h)]);R=np.array([-F[1],F[0]])*(1 if sd=='Left' else -1)
        P[sd].append([int(f),None if pen else int(round(f+T*1.12)),x+F*(ahead if not pen else ahead+(.04 if last else -.17))+R*(wide if not pen else wide+.035),h+(.10 if sd=='Left' else -.10)*(1 if not pen else 1.6)])
    ph=np.interp(fr,[go]+c+[c[-1]+T],[0 if con[0][1]=='Right' else 16]+[ (16*(i+1)+(0 if con[0][1]=='Right' else 16)) for i in range(len(c)+1)])      # loop: left heel lands at 0, right at 16
    w=ss((fr-go+2)/(T*.9))*((1-ss((fr-c[-1])/(settle+4.))) if stop else 1.);print('trek length %.2f m, speed %.2f m/s, step %.2f'%(u[-1],k*24,k*T));return dict(xy=xy,yaw=y,plants=P,phase=ph,w=w,go=go,end=int(end))
def loop(R,name,ph):
    L,r,_=ual.clip(R,name);n=len(L)-1;return stretch((L,r),np.asarray(ph)%n)
def feet(R,L,r,pl,NF,lift=.075,sit_until=0):
    """pl[side]=[(first,last,(x,y) of the ball of the foot,yaw)]. Hips sink a little where a leg would be too short."""
    fr=np.arange(NF,dtype=float);G={}
    for q in('Left','Right'):
        fo,to=R.i[q+'Foot'],R.i[q+'ToeBase'];b0=R.h[to]-R.h[fo];z=R.h[fo][2];K=pl[q];T=np.zeros((NF,3));Y=np.zeros(NF);pit=np.zeros(NF)
        for i,(a,b,c,y) in enumerate(K):
            a=0 if i==0 else a;b=NF if i==len(K)-1 else b;m=(fr>=a)&(fr<=b);T[m,:2]=c;Y[m]=y
            if i:
                a0,c0,y0=K[i-1][1],np.array(K[i-1][2],float),K[i-1][3];d=a-a0;ln=np.linalg.norm(np.array(c)-c0);wk=float(np.clip((ln-.12)/.3,0,1))*(a0>sit_until);m=(fr>a0)&(fr<a);v=(fr[m]-a0)/d;u=ss(v)*.55+v*v*(3-2*v)*.45;T[m,:2]=c0*(1-u)[:,None]+np.array(c)*u[:,None];Y[m]=y0*(1-u)+y*u;T[m,2]+=lift*(.55+.45*wk)*np.sin(np.pi*v**.85)**1.3
                po,st=.30+.55*wk,.10+.20*wk;hu=5+3*wk                                         # toe-off, toes up at landing
                pit+=po*np.where(fr<=a0+1,ss((fr-(a0-hu))/(hu+1.)),1-ss((fr-a0-1)/(d*.45)))*(fr<=a0+d);e=np.where(fr<=a,ss((fr-(a-d*.5))/(d*.45)),1-ss((fr-a)/4.));e=e*(fr>a0+d*.4);pit-=st*e;T[:,2]+=st*e*.085
        RY=rz(Y);RP=Ro.from_rotvec(np.array([1.,0,0])*pit[:,None]).as_matrix();Rf=RY@RP;an=T-np.einsum('fij,j->fi',Rf,b0*[1,1,0]+[0,0,-z]);G[q]=(gf(an,.7,axis=0,mode='nearest'),Rf)
    r=r.copy()
    for _ in range(8):
        o=np.zeros(NF);X=L
        for q in('Left','Right'):X,e=ik(R,X,r,q+'UpLeg',q+'Leg',q+'Foot',*G[q]);o=np.maximum(o,e)
        if o.max()<.002:break
        o[884:]=0;r[:,2]-=gf(maximum_filter1d(np.minimum(np.maximum(o,0)*1.5,.05),11),3)
    print('feet: longest leg still short by mm',round(o[:830].max()*1000,1),'at',int(o[:830].argmax()));X=X.copy()
    for q in('Left','Right'):X[:,R.i[q+'ToeBase']]=np.eye(3)
    X=flattoes(R,X,r);return ground(R,X,r),r
