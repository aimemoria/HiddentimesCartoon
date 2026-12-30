# human.py: Will and Ina on the Reom base (CC-BY, ComplexAce & Hope), stylised for our cinematic cartoon look
import bpy,numpy as np,os,sys,math
from mathutils import Vector
R='/root/dl2/CharMorph-db/characters/reom/'
SL=['Sclera_Cornea','Iris','Pupil','Face','Torso','Arms','Legs','Mouth','Tongue','Gums','Teeth']
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def topo():
    with bpy.data.libraries.load(R+'char.blend') as (a,b):b.objects=['cm_reom']
    o=b.objects[0];me=o.data;n=len(me.vertices);F=[tuple(p.vertices) for p in me.polygons];mi=np.array([p.material_index for p in me.polygons]);uv=np.zeros(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv)
    ls=np.array([p.loop_start for p in me.polygons]);bpy.data.objects.remove(o);return n,F,mi,uv
N,F,MI,UV=topo();BASE=np.load(R+'morphs/L1/Default.npy').astype(float)
def morph(k):
    p=R+'morphs/'+k
    if 'eyeWide' in p:return -.34*morph('L3/eyeBlink'+p.split('eyeWide')[1])   # empty in the source library, built from its opposite
    if os.path.exists(p+'.npz'):z=np.load(p+'.npz');d=np.zeros((N,3));d[z['idx']]=z['delta'];return d
    return np.load(p+'.npy').astype(float)
def vs(*names):
    q=set()
    for f,m in zip(F,MI):
        if SL[m] in names:q.update(f)
    return np.array(sorted(q))
EYE=vs('Sclera_Cornea','Iris','Pupil')
from designs import CFG
def build_positions(who):
    c=CFG[who];V=BASE.copy()
    for q in('L2','L3'):
        for k,v in c[q].items():V+=morph(q+'/'+k)*v
    return V
class Style:   # smooth cartoon proportions; used for the resting face and for every expression, so shapes stay consistent
    def __init__(s,who):
        s.c=CFG[who];V=build_positions(who);s.V=V;e=V[EYE];l=e[e[:,0]>0];s.ec=(l.min(0)+l.max(0))/2;s.er=(l.max(0)-l.min(0)).max()/2;h=V[vs('Face')];s.top=V[:,2].max();s.neck=s.ec[2]-.115
        m=V[vs('Teeth')];s.mouth=np.array([0,m[:,1].min()-.012,m[:,2].mean()]);f=h[np.abs(h[:,0])<.012];f=f[(f[:,2]<s.ec[2]-.01)&(f[:,2]>s.mouth[2]+.01)];s.tip=f[f[:,1].argmin()]
    def __call__(s,p):
        c=s.c;p=np.array(p,float).copy();ax=np.abs(p[:,0]);sg=np.sign(p[:,0]);sg[sg==0]=1;ez=s.ec[2]
        front=sm((-p[:,1]+s.ec[1]+.05)/.05)               # 1 at the face plane, 0 at the back of the skull
        # fleshy cheeks and fuller lower face: soft volume, no hollows under the cheekbone
        ck=np.array([s.ec[0]*1.28,s.ec[1]-.004,ez-.045]);d=np.sqrt(((ax-ck[0])/.034)**2+((p[:,1]-ck[1])/.05)**2+((p[:,2]-ck[2])/.036)**2);w=np.exp(-d**2)
        n=np.stack([sg*.72,np.full(len(p),-.62),np.full(len(p),.05)],1);q=p+n*(w*c['cheek'])[:,None]
        jl=np.array([s.ec[0]*1.35,s.ec[1]+.028,s.mouth[2]-.010]);d=np.sqrt(((ax-jl[0])/.036)**2+((p[:,1]-jl[1])/.05)**2+((p[:,2]-jl[2])/.034)**2);q+=np.stack([sg*.95,np.full(len(p),-.25),np.zeros(len(p))],1)*(np.exp(-d**2)*c['low'])[:,None]
        p=q;ax=np.abs(p[:,0])
        # jaw width
        w=sm((ez-.035-p[:,2])/.05)*sm((p[:,2]-s.neck+.035)/.04);p[:,0]*=1+c['jaw']*w
        w=np.exp(-((ax/.034)**2+((p[:,1]-s.mouth[1]-.006)/.04)**2+((p[:,2]-s.mouth[2]+.034)/.026)**2));p[:,2]-=w*c['chin'][0];p[:,1]-=w*c['chin'][1]
        # nose: size and a rounder tip
        t=s.tip;d=np.sqrt((p[:,0]/.024)**2+((p[:,1]-t[1]-.006)/.030)**2+((p[:,2]-t[2]-.008)/.036)**2);w=np.exp(-d**2*1.1);p=p+(p-np.array([0,t[1]+.022,t[2]+.012]))*(w*c['nose'])[:,None];
        d=np.linalg.norm((p-t)/[.013,.013,.012],axis=1);u=p-(t+[0,.010,0]);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;p=p+u*(np.exp(-d**2)*c['tip'])[:,None]
        # lips a little fuller
        d=np.sqrt((p[:,0]/.024)**2+((p[:,1]-s.mouth[1])/.016)**2+((p[:,2]-s.mouth[2])/.012)**2);p[:,1]-=np.exp(-d**2)*c['lip']
        # ears
        w=sm((np.abs(p[:,0])-.066)/.010)*(p[:,2]>s.neck+.03);cc=np.stack([sg*.068,np.full(len(p),s.ec[1]+.095),np.full(len(p),ez-.012)],1);near=np.exp(-np.sum(((p-cc)/[.05,.05,.06])**2,1));p=p+(p-cc)*(w*near*c['ears']*1.6)[:,None]
        return p
    def solve(s):   # eyes grow about 1.6x and the skin around them follows as one smooth sheet (bi-Laplacian on the mesh), so there are no rings or hollows
        from scipy.sparse import coo_matrix,diags,vstack;from scipy.sparse.linalg import spsolve
        c=s.c;P=s(s.V);e=np.array(sorted({(min(a,b),max(a,b)) for f in F for a,b in zip(f,f[1:]+f[:1])}));A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(N,N)).tocsr();dg=np.asarray(A.sum(1)).ravel();L=diags(1/np.maximum(dg,1))@A-diags(np.ones(N));B=L.T@(L.T@L)@L if False else L.T@L
        k=c['eye'];r=s.er;D=np.zeros((N,3));G=np.zeros(N);wt=np.zeros(N);ce=np.zeros(N,bool)
        blink=np.linalg.norm(morph('L3/eyeBlinkLeft')+morph('L3/eyeBlinkRight'),axis=1);lid=blink>blink.max()*.30
        eyes=np.zeros(N,bool);eyes[EYE]=True
        for sx in(1,-1):
            c0=s.ec*[sx,1,1];d=P-c0;q=np.linalg.norm(d,axis=1);m=(P[:,0]*sx>0)&(eyes|((lid|(q<r*1.12))&(q<r*1.7)))
            D[m]=k*d[m]+[sx*r*c['eyesep'],.84*r*k,r*c.get('eyeup',.0)];G[m]=k;wt[m]=1e3;ce|=m
        q=np.minimum(np.linalg.norm(P-s.ec,axis=1),np.linalg.norm(P-s.ec*[-1,1,1],axis=1));far=(q>r*c.get('reach',4.6))&~ce;wt[far]=1e3
        tip=np.linalg.norm(P-s.tip,axis=1)<.012;wt[tip&~ce]=30;mouth=(np.linalg.norm((P-s.mouth)*[.6,1,1],axis=1)<.020)&~ce;wt[mouth]=1e3
        M=(B+diags(wt*1.)).tocsc();s.D=np.stack([spsolve(M,wt*D[:,i]) for i in range(3)],1);s.G=np.clip(spsolve(M,wt*G),0,k);mid=np.abs(P[:,0])<1e-5;s.D[mid,0]=0;s.P=P+s.D
        ir=vs('Iris','Pupil');g=c.get('iris',1.10)
        for sx in(1,-1):
            q=ir[s.P[ir,0]*sx>0];m=(s.P[q].min(0)+s.P[q].max(0))/2;s.P[q,0]=m[0]+(s.P[q,0]-m[0])*g;s.P[q,2]=m[2]+(s.P[q,2]-m[2])*g
            sc=vs('Sclera_Cornea');sc=sc[s.P[sc,0]*sx>0];b=s.P[sc];o=(b.min(0)+b.max(0))/2;R_=(b[:,2].max()-b[:,2].min())/2;lim=R_*.885;a=np.hypot(s.P[q,0]-o[0],s.P[q,2]-o[2]);s.P[q,1]=np.maximum(s.P[q,1],o[1]-np.sqrt(np.maximum(lim**2-a**2,0))-(a<R_*.12)*0)
        for sx in(1,-1):   # each eye looks straight out of the middle of its opening
            q=EYE[s.P[EYE,0]*sx>0];b=s.P[q];o=(b.min(0)+b.max(0))/2;a,u=np.radians(c.get('out',7.)*sx),np.radians(c.get('up',-5.));Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);Rx=np.array([[1,0,0],[0,np.cos(u),np.sin(u)],[0,-np.sin(u),np.cos(u)]]);s.P[q]=(b-o)@(Rz@Rx).T+o
    def head(s,p):
        c=s.c;p=np.array(p,float);tt=vs('Tongue');p[tt]+=[0,.004,-.0055];te=vs('Teeth','Gums');up=te[morph('L3/jawOpen')[te,2]>-.010];p[up,2]-=.0055   # tongue rests low, upper teeth show when the mouth opens
        # bigger, rounder head on the same neck
        o=np.array([0,s.ec[1]+.07,s.neck]);w=sm((p[:,2]-(s.neck-.035))/.085)*(np.abs(p[:,0])<.2);k=c['head']-1;p=p+(p-o)*(w*k)[:,None]*[1.03,1.0,c['hv']]
        ez=s.ec[2];u=np.clip((p[:,2]-s.neck)/(ez-s.neck),0,1)*(np.abs(p[:,0])<.2);u=u*u*(3-2*u)*.5+u*.5
        p[:,2]+=c.get('long',0)*u;p[:,0]*=1+c.get('wid',0)*sm((p[:,2]-s.neck+.02)/.05)*(np.abs(p[:,0])<.2)
        zb=s.ec[2]+c.get('long',0)+.030;hi=p[:,2]>zb;p[hi,2]=zb+(p[hi,2]-zb)*(1-c.get('brow_h',.09)*sm((p[hi,2]-zb)/.03))   # a lower, more natural forehead
        a=c.get('asym',(1,1,1));mz=s.mouth[2]+c.get('long',0)*.3;fr=sm((s.ec[1]+.06-p[:,1])/.05)   # nobody's face is a mirror image
        p[:,2]+=fr*(a[0]*.0011*np.tanh(p[:,0]/.02)*np.exp(-((p[:,2]-ez-.012)/.034)**2)+a[1]*.0011*np.tanh(p[:,0]/.015)*np.exp(-((p[:,2]-mz)/.014)**2));p[:,0]+=fr*a[2]*.0013*np.exp(-((p[:,2]-s.tip[2]-.006)/.02)**2-(p[:,0]/.03)**2)
        return p
    def rest(s):
        s.solve();s.HO=np.zeros((N,3));s.jd=np.full(N,1.);s.kn=np.zeros(N);W0=s.head(s.P);s.hands(W0);s.W=W0+s.HO;return s.W
    def hands(s,W):   # fuller joints, blunter tips and raised knuckles: a finger is not a cone
        from rig import table
        J={k[6:]:(W[i]*w[:,None]).sum(0)/w.sum() for k,(i,w) in table('joints/rigify.npz').items()};man=s.c.get('girth',0.);A=vs('Arms')
        for sx,m in((1,A[W[A,0]>0]),(-1,A[W[A,0]<0])):
            fl=np.array([sx,1,1.]);best=np.full(len(m),9.);off=np.zeros((len(m),3));jd=np.full(len(m),1.);kn=np.zeros(len(m))
            for fi,f in enumerate(('f_index','f_middle','f_ring','f_pinky','thumb')):
                C=np.array([J['thumb.01.L_head'] if f=='thumb' else J[f'palm.0{fi+1}.L_tail']]+[J[f'{f}.0{k}.L_tail'] for k in(1,2,3)])*fl
                p=W[m]
                for k in range(3):
                    a,b=C[k],C[k+1];d=b-a;L=np.linalg.norm(d);u=d/L;t=(p-a)@u;tc=np.clip(t,0,L*(1.25 if k==2 else 1));q=a+tc[:,None]*u;rv=p-q;r=np.linalg.norm(rv,axis=1);z=(r<best)&(r<.017)&((t>-.004) if f!='thumb' or k else (t>L*.5))
                    near0=np.exp(-(t/.0065)**2);near1=np.exp(-((t-L)/.0060)**2)*(k<2);tip=np.exp(-((t-L*.93)/.0055)**2)*(k==2);g=man+.10*near0*(k>0)+.10*near1+.16*tip-.03*np.sin(np.pi*np.clip(t/L,0,1))
                    off[z]=(rv*g[:,None])[z];best[z]=r[z];s_=np.where(t<L/2,t,t-L);s_=np.where((k==0)&(t<L/2),1.,s_);s_=np.where((k==2)&(t>=L/2),1.,s_);jd[z]=s_[z];kn[z]=np.maximum(near0*(k>0),near1)[z]
                if f!='thumb':
                    w=np.exp(-(np.linalg.norm(p-C[0],axis=1)/.011)**2)*(p[:,2]>C[0][2]);off+=np.array([0,0,.0016])*w[:,None];kn=np.maximum(kn,w)
            s.HO[m]=off;s.jd[m]=jd;s.kn[m]=kn
    def shape(s,d):
        return s.head(s.P+d*(1+s.G)[:,None])+s.HO
AF={'w5':'Will','i5':'Ina'}
FRAME={'w5':(1.073,0.,.052),'i5':(1.130,-.0065,.055)}   # tailoring frame: size and y shift that line these bodies up with the clothing patterns; real height is set in the film
class Fit:   # an approved outside character: our movable base wrapped onto it (see /root/af/fit.py, eyes_tex.py)
    def __init__(s,who):
        z=np.load(f'/root/af/{AF[who]}_fit.npz');s.z=z;s.c=CFG[who];s.k,dx,dy=FRAME[who];s.W=z['W'].astype(float)*s.k+[dx,dy,0];s.V=s.W;s.HO=np.zeros((N,3));s.jd=np.full(N,1.);s.kn=np.zeros(N);W=s.W
        e=W[EYE];s.ec=np.array([np.abs(e[:,0]).mean(),e[:,1].mean(),e[:,2].mean()]);b=e[e[:,0]>0];s.er=(b.max(0)-b.min(0)).max()/2;s.top=W[:,2].max();s.neck=s.ec[2]-.115
        m=W[vs('Teeth')];s.mouth=np.array([0,m[:,1].min()-.012,m[:,2].mean()]);h=W[vs('Face')];f=h[np.abs(h[:,0])<.012];f=f[(f[:,2]<s.ec[2]-.01)&(f[:,2]>s.mouth[2]+.01)];s.tip=f[f[:,1].argmin()]
    def rest(s):Style.hands(s,s.W);s.W=s.W+s.HO*s.c.get('knuckle',.6);return s.W
    def key(s,n):return s.W+s.z['S_'+n]*s.k
def mat(n,col=(.8,.8,.8),rough=.5):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m,m.node_tree.nodes,m.node_tree.links,b
IMG={}
def img(p,data=False):
    if p not in IMG:i=bpy.data.images.load(R+'textures/'+p);i.colorspace_settings.name='Non-Color' if data else 'sRGB';IMG[p]=i
    return IMG[p]
def tex(N_,p,data=False):t=N_.new('ShaderNodeTexImage');t.image=img(p,data);return t
def mix(N_,L_,a,b,f,mode='MIX'):
    x=N_.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=mode
    for k,v in((0,f),(6,a),(7,b)):
        if hasattr(v,'links') or hasattr(v,'is_linked'):L_.new(v,x.inputs[k])
        else:x.inputs[k].default_value=v if k==0 else (*v,1)
    return x.outputs[2]
def math_(N_,L_,op,a,b=None,cl=False):
    x=N_.new('ShaderNodeMath');x.operation=op;x.use_clamp=cl
    for k,v in((0,a),(1,b)):
        if v is None:continue
        if hasattr(v,'is_linked'):L_.new(v,x.inputs[k])
        else:x.inputs[k].default_value=v
    return x.outputs[0]
def skin(who,part):
    m,n,l,b=mat(who+'_'+part);K='8K' if part=='Face' and os.path.exists(R+'textures/8K/LightSkin_Face_BaseColor.jpg') else '4K';T=tex(n,f'{K}/LightSkin_{part}_BaseColor.jpg');P=tex(n,f'4K/{part}_ChannelPack.png',True);s=n.new('ShaderNodeSeparateColor');l.new(P.outputs[0],s.inputs[0])
    tone=CFG[who]['tone']
    hs=n.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=tone[1];hs.inputs['Value'].default_value=tone[2];l.new(T.outputs[0],hs.inputs['Color']);c=mix(n,l,hs.outputs[0],tone[0],1.,'MULTIPLY')
    ez=n.new('ShaderNodeAttribute');ez.attribute_name='eyezone';c=mix(n,l,c,(.54,.25,.17) if who[0]=='w' else (.62,.345,.28),math_(n,l,'MULTIPLY',ez.outputs['Fac'],.42))
    # living colour: blood under the skin varies softly (cheeks, nose, ears, knuckles come from a vertex layer)
    at=n.new('ShaderNodeAttribute');at.attribute_name='blush';c=mix(n,l,c,mix(n,l,c,(1.,.55,.48),1.,'MULTIPLY'),at.outputs['Fac'])
    ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=38;ns.inputs['Detail'].default_value=4;co=n.new('ShaderNodeAttribute');co.attribute_name='rest';l.new(co.outputs['Vector'],ns.inputs['Vector']);f=math_(n,l,'MULTIPLY',ns.outputs[0],.30);c=mix(n,l,c,mix(n,l,c,(.98,.66,.56),1.,'MULTIPLY'),f);n2=n.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=190;n2.inputs['Detail'].default_value=3;l.new(co.outputs['Vector'],n2.inputs['Vector']);c=mix(n,l,c,mix(n,l,c,(.90,.74,.66),1.,'MULTIPLY'),math_(n,l,'MULTIPLY',n2.outputs[0],.30))   # fine mottling, as in real skin
    fk=n.new('ShaderNodeTexVoronoi');fk.inputs['Scale'].default_value=330;fk.inputs['Randomness'].default_value=1;l.new(co.outputs['Vector'],fk.inputs['Vector']);sv=n.new('ShaderNodeSeparateColor');l.new(fk.outputs['Color'],sv.inputs[0]);dt=n.new('ShaderNodeMapRange');dt.inputs[1].default_value=.42;dt.inputs[2].default_value=.16;l.new(fk.outputs['Distance'],dt.inputs[0]);fa=n.new('ShaderNodeAttribute');fa.attribute_name='freckle'
    pick=n.new('ShaderNodeMath');pick.operation='GREATER_THAN';l.new(sv.outputs[0],pick.inputs[0]);pick.inputs[1].default_value=.62;c=mix(n,l,c,mix(n,l,c,(.62,.40,.27),1.,'MULTIPLY'),math_(n,l,'MULTIPLY',math_(n,l,'MULTIPLY',dt.outputs[0],pick.outputs[0]),fa.outputs['Fac']))   # freckles and small marks
    if part=='Face':
        lp=tex(n,'ReomLipMask.png',True);c=mix(n,l,c,CFG[who]['lipc'],math_(n,l,'MULTIPLY',lp.outputs[0],.50))
        bm=tex(n,'Head_ScalpBeardShadowMask.png',True);sp=n.new('ShaderNodeSeparateColor');l.new(bm.outputs[0],sp.inputs[0])
        c=mix(n,l,c,tuple(CFG[who]['hairc'][0]),math_(n,l,'MULTIPLY',sp.outputs[1],.80))
        if who[0]=='w':c=mix(n,l,c,(.13,.085,.065),math_(n,l,'MULTIPLY',sp.outputs[2],math_(n,l,'MULTIPLY',ns.outputs[0],.30)))
    if who in AF and part=='Face':   # the approved face's own colours, with fine pores and living mottling on top
        bk=n.new('ShaderNodeTexImage');im=bpy.data.images.load(f'/root/af/{AF[who]}_Face.png',check_existing=True);bk.image=im;bk.interpolation='Cubic'
        c=mix(n,l,bk.outputs[0],mix(n,l,bk.outputs[0],(1.,.70,.60),1.,'MULTIPLY'),math_(n,l,'MULTIPLY',ns.outputs[0],.16));c=mix(n,l,c,mix(n,l,c,(.88,.74,.66),1.,'MULTIPLY'),math_(n,l,'MULTIPLY',n2.outputs[0],.22))
        c=mix(n,l,c,CFG[who].get('grade',(1,1,1)),1.,'MULTIPLY')
        nq=n.new('ShaderNodeAttribute');nq.attribute_name='nostril';c=mix(n,l,c,(.095,.034,.022) if who[0]=='w' else (.034,.022,.018),math_(n,l,'MULTIPLY',nq.outputs['Fac'],.62 if who[0]=='w' else .92))
    if who in AF and part=='Face':   # LIDT: closed lids are warm skin, not the shadow painted around the source's eyes
        ld=n.new('ShaderNodeAttribute');ld.attribute_name='lid';c=mix(n,l,c,CFG[who]['lidc'],math_(n,l,'MULTIPLY',ld.outputs['Fac'],.8));q=math_(n,l,'ADD',math_(n,l,'MULTIPLY',ld.outputs['Fac'],-.50),.55);q=math_(n,l,'MULTIPLY',q,math_(n,l,'SUBTRACT',1.,nq.outputs['Fac']));LQ=q
    l.new(c,b.inputs['Base Color'])
    r=n.new('ShaderNodeMapRange');r.inputs[1].default_value=.25;r.inputs[2].default_value=.65;r.inputs[3].default_value=.50;r.inputs[4].default_value=.70;l.new(s.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value=.34;b.inputs['Subsurface Weight'].default_value=.85;b.inputs['Subsurface Radius'].default_value=(1,.45,.30);b.inputs['Subsurface Scale'].default_value=.0062
    if who in AF:b.inputs['Subsurface Weight'].default_value=.55;b.inputs['Subsurface Radius'].default_value=(1,.52,.38);b.inputs['Subsurface Scale'].default_value=.0028
    if who in AF and part=='Face':l.new(LQ,b.inputs['Subsurface Weight'])
    bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.85;bp.inputs['Distance'].default_value=.0011;pn=n.new('ShaderNodeTexVoronoi');pn.inputs['Scale'].default_value=900;l.new(co.outputs['Vector'],pn.inputs['Vector']);h=math_(n,l,'ADD',s.outputs[1],math_(n,l,'MULTIPLY',pn.outputs[0],.10))
    if who[0]=='w':h=math_(n,l,'ADD',h,math_(n,l,'MULTIPLY',s.outputs[2],.22))
    if part=='Arms':   # skin folds over the finger joints
        jd=n.new('ShaderNodeAttribute');jd.attribute_name='jd';x=jd.outputs['Fac'];q_=math_(n,l,'MULTIPLY',x,x);en=math_(n,l,'EXPONENT',math_(n,l,'MULTIPLY',q_,-55000.));cr=math_(n,l,'MULTIPLY',math_(n,l,'POWER',math_(n,l,'ABSOLUTE',math_(n,l,'SINE',math_(n,l,'MULTIPLY',x,1500.))),.5),en);h=math_(n,l,'SUBTRACT',h,math_(n,l,'MULTIPLY',math_(n,l,'SUBTRACT',en,cr),.9))
    l.new(h,bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal']);return m
def materials(who):
    M={p:skin(who,p) for p in('Face','Torso','Arms','Legs')}
    m,n,l,b=mat(who+'_iris',rough=.35);t=tex(n,'4K/Iris_BaseColor_Edit.jpg');tint=(.55,.40,.26) if who[0]=='w' else (.30,.55,.50)
    hs=n.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.9 if who[0]=='w' else .25;hs.inputs['Value'].default_value=1.7 if who[0]=='w' else 2.6;l.new(t.outputs[0],hs.inputs['Color']);c=mix(n,l,hs.outputs[0],tint,1.,'MULTIPLY')
    ln=n.new('ShaderNodeUVMap');v=n.new('ShaderNodeVectorMath');v.operation='DISTANCE';v.inputs[1].default_value=(.5,.5,0);l.new(ln.outputs[0],v.inputs[0]);rg=n.new('ShaderNodeMapRange');rg.inputs[1].default_value=.38;rg.inputs[2].default_value=.5;l.new(v.outputs['Value'],rg.inputs[0]);c=mix(n,l,c,(.012,.008,.006),math_(n,l,'MULTIPLY',rg.outputs[0],.85));l.new(c,b.inputs['Base Color']);b.inputs['Emission Strength'].default_value=.0;M['Iris']=m
    m,n,l,b=mat(who+'_pupil',(.002,.002,.002),.4);b.inputs['Specular IOR Level'].default_value=0;M['Pupil']=m
    m,n,l,b=mat(who+'_sclera',rough=.06);t=tex(n,'4K/EyeSclera_BaseColor.jpg');op=tex(n,'4K/EyeSclera_Cornea_Opacity.jpg',True);c=mix(n,l,t.outputs[0],(.86,.82,.78),.72);l.new(c,b.inputs['Base Color']);b.inputs['Subsurface Weight'].default_value=.3;b.inputs['Subsurface Scale'].default_value=.003;b.inputs['IOR'].default_value=1.38
    tr=n.new('ShaderNodeBsdfTransparent');gl=n.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.03;fr=n.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.55;cm=n.new('ShaderNodeMixShader');l.new(fr.outputs[0],cm.inputs[0]);l.new(tr.outputs[0],cm.inputs[1]);l.new(gl.outputs[0],cm.inputs[2]);mx=n.new('ShaderNodeMixShader');l.new(op.outputs[0],mx.inputs[0]);l.new(cm.outputs[0],mx.inputs[1]);l.new(b.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs['Surface']);M['Sclera_Cornea']=m
    # clear window over the iris drawn by formula (the texture gave rings): v runs from the back of the eye to the front pole
    uv=n.new('ShaderNodeUVMap');sp=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs[0],sp.inputs[0]);rw=n.new('ShaderNodeMapRange');rw.interpolation_type='SMOOTHSTEP'
    for k,v in((1,.826),(2,.842),(3,1.),(4,0.)):rw.inputs[k].default_value=v
    l.new(sp.outputs[1],rw.inputs[0]);l.new(rw.outputs[0],mx.inputs[0])
    rd=n.new('ShaderNodeMapRange');rd.interpolation_type='SMOOTHSTEP'
    for k,v in((1,.72),(2,.42),(3,0.),(4,1.)):rd.inputs[k].default_value=v
    l.new(sp.outputs[1],rd.inputs[0]);l.new(mix(n,l,(.80,.765,.73),(.70,.42,.36),rd.outputs[0]),b.inputs['Base Color'])
    m,n,l,b=mat(who+'_eye',rough=.045);at=n.new('ShaderNodeAttribute');at.attribute_name='gaze';sp=n.new('ShaderNodeSeparateXYZ');l.new(at.outputs['Vector'],sp.inputs[0])
    ang=math_(n,l,'ARCTAN2',math_(n,l,'SQRT',math_(n,l,'ADD',math_(n,l,'MULTIPLY',sp.outputs[0],sp.outputs[0]),math_(n,l,'MULTIPLY',sp.outputs[2],sp.outputs[2]))),math_(n,l,'MULTIPLY',sp.outputs[1],-1.))
    def st(a,b_):
        q=n.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs[1].default_value=a;q.inputs[2].default_value=b_;l.new(ang,q.inputs[0]);return q.outputs[0]
    A=CFG[who].get('irisA',.50);pol=math_(n,l,'ARCTAN2',sp.outputs[2],sp.outputs[0]);cb=n.new('ShaderNodeCombineXYZ');l.new(math_(n,l,'COSINE',pol),cb.inputs[0]);l.new(math_(n,l,'SINE',pol),cb.inputs[1]);l.new(math_(n,l,'MULTIPLY',ang,.9),cb.inputs[2]);fb=n.new('ShaderNodeTexNoise');fb.inputs['Scale'].default_value=9;fb.inputs['Detail'].default_value=5;l.new(cb.outputs[0],fb.inputs['Vector'])
    dk,md,lt=CFG[who]['iris3']
    fc=n.new('ShaderNodeMapRange');fc.inputs[1].default_value=.32;fc.inputs[2].default_value=.68;l.new(fb.outputs[0],fc.inputs[0]);ir=mix(n,l,md,lt,fc.outputs[0]);low=n.new('ShaderNodeMapRange');low.inputs[1].default_value=.30;low.inputs[2].default_value=-.42;l.new(sp.outputs[2],low.inputs[0]);ir=mix(n,l,mix(n,l,ir,dk,.62),ir,low.outputs[0])   # brighter towards the bottom, like light caught inside the eye
    ir=mix(n,l,ir,dk,st(A*.70,A*.98));ir=mix(n,l,(.001,.001,.001),ir,st(A*.36,A*.42));w_=mix(n,l,(.80,.765,.73),(.62,.34,.29),st(1.0,1.65));c=mix(n,l,ir,w_,st(A*.95,A*1.05));l.new(c,b.inputs['Base Color']);b.inputs['Subsurface Weight'].default_value=.0;b.inputs['Coat Weight'].default_value=.6;b.inputs['Coat Roughness'].default_value=.02;M['Sclera_Cornea']=m
    for k,cl,r in(('Mouth',(.22,.045,.04),.45),('Tongue',(.45,.15,.13),.42),('Gums',(.45,.14,.13),.4),('Teeth',(.72,.66,.56),.28)):
        m,n,l,b=mat(who+'_'+k,cl,r);b.inputs['Subsurface Weight'].default_value=.3;b.inputs['Subsurface Scale'].default_value=.004;M[k]=m
    return M
def make(who,shapes=True):
    S=(Fit if who in AF else Style)(who);V=S.V;W=S.rest();me=bpy.data.meshes.new(who+'_body');me.from_pydata([tuple(v) for v in W],[],F);u=me.uv_layers.new(name='UVMap');u.data.foreach_set('uv',UV);M=materials(who)
    for k in SL:me.materials.append(M[k])
    me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',[True]*len(F));me.update();o=bpy.data.objects.new(who+'_body',me);bpy.context.scene.collection.objects.link(o);o['who']=who
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',W.ravel())
    E=S.ec;ax=np.abs(V[:,0]);bl=.0*ax
    g=lambda c,r,k:k*np.exp(-(((ax-c[0])/r[0])**2+((V[:,1]-c[1])/r[1])**2+((V[:,2]-c[2])/r[2])**2))
    bl=bl+g((E[0]*1.25,E[1]-.005,E[2]-.042),(.022,.05,.019),CFG[who]['blush'])+g((0,S.tip[1],S.tip[2]),(.016,.02,.014),.09)+.30*sm((ax-.068)/.012)*(V[:,2]>S.neck+.03)*(ax<.12)
    hd=vs('Arms');z=np.zeros(N);z[hd]=1;xh=np.abs(V[:,0]);bl=bl+z*.30*sm((xh-np.percentile(xh[hd],62))/.05)
    bl=bl+.55*S.kn;a=me.attributes.new('jd','FLOAT','POINT');a.data.foreach_set('value',S.jd)
    q=np.minimum(np.linalg.norm(V-E,axis=1),np.linalg.norm(V-E*[-1,1,1],axis=1));a=me.attributes.new('eyezone','FLOAT','POINT');a.data.foreach_set('value',sm((S.er*3.0-q)/(S.er*1.4)))
    gz=np.zeros((N,3))
    for sx in(1,-1):
        q=EYE[W[EYE,0]*sx>0];b_=W[vs('Sclera_Cornea')];b_=b_[b_[:,0]*sx>0];o_=(b_.min(0)+b_.max(0))/2;d_=(W[q]-o_)/((b_.max(0)-b_.min(0))/2);t=np.radians(CFG[who].get('out',7.)*sx*.0+3*sx);u_=np.radians(CFG[who].get('gup',-3.));d_=d_@np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]);gz[q]=d_@np.array([[1,0,0],[0,np.cos(u_),-np.sin(u_)],[0,np.sin(u_),np.cos(u_)]]);print('eye half-axes',((b_.max(0)-b_.min(0))/2).round(4))
    a=me.attributes.new('gaze','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',gz.ravel())
    a=me.attributes.new('blush','FLOAT','POINT');a.data.foreach_set('value',np.clip(bl,0,1))
    fz=CFG[who].get('freckle',.15)*np.exp(-((ax/.075)**2+((V[:,2]-E[2]+.028)/.030)**2))*(V[:,1]<S.ec[1]+.05)+.10;a=me.attributes.new('freckle','FLOAT','POINT');a.data.foreach_set('value',np.clip(fz,0,1))
    if who in AF:
        dl=np.maximum(*[np.linalg.norm(S.z['S_eyeBlink'+k],axis=1) for k in('Left','Right')]);lt=np.load(f'/root/af/{AF[who]}_fitA.npz')['LT'];sh_=S.z['W'][EYE[0]]-S.z['X'][EYE[0]];nd=np.full(N,9.)
        for j_ in(98,327):q_=((lt[2]*.5+lt[j_]*.5)+sh_)*S.k+np.array(FRAME[who][1:]+(0.,));nd=np.minimum(nd,np.linalg.norm(W-q_,axis=1))
        fm_=np.zeros(N,bool);fm_[vs('Face')]=True;print('nostril mm',(nd[fm_].min()*1e3).round(1));a=me.attributes.new('nostril','FLOAT','POINT');a.data.foreach_set('value',(np.clip(1-(nd-.0015)/.0045,0,1)*fm_).astype(np.float32))
        a=me.attributes.new('lid','FLOAT','POINT');a.data.foreach_set('value',np.clip(dl/dl.max()*2.2-.30,0,1).astype(np.float32))
    if shapes:
        o.shape_key_add(name='Basis')
        for f in sorted(os.listdir(R+'morphs/L3')):
            Y=S.key(f[:-4]) if who in AF else S.shape(morph('L3/'+f[:-4]));k=o.shape_key_add(name=f[:-4],from_mix=False);k.value=0;k.data.foreach_set('co',Y.ravel())
    s=o.modifiers.new('sub','SUBSURF');s.levels=0;s.render_levels=1;return o,S,W
