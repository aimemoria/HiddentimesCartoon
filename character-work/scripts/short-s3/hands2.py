"""Real hands (the owner, Dec 30): nails, knuckle folds, palm creases, tendons, veins and fine skin lines, painted by formula in millimetres
on a map made for the hands alone, so close-ups stay sharp. Works on any bound actor with our body.
use: hands2.apply(body_object, rig_npz, who)   who starts with w (man) or i (woman)"""
import numpy as np,bpy
from scipy.ndimage import gaussian_filter as G2,gaussian_filter1d as g1
FN=('f_index','f_middle','f_ring','f_pinky','thumb');SW,SH=512,2048;PW=1024;AW=SW*5+PW*2;PMM=130.          # strips of 512 px round each finger, 130 mm along; two panels (back, palm) of 130 x 65 mm... see lay()
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def frames(RB,P,W,gn,s):
    """per finger: joints, dorsal directions, radius and full length (metres), all measured on the mesh"""
    H=RB[f'DEF-hand.{s}'][:3,3];kn=[RB[f'DEF-{f}.01.{s}'][:3,3] for f in FN[:4]];f0=kn[1]-H;ac=kn[3]-kn[0];D=nz(np.cross(f0,ac));D*=(1 if s=='L' else -1)   # out of the back of the hand
    o={}
    for f in FN:
        M=[RB[f'DEF-{f}.0{k}.{s}'] for k in(1,2,3)];C=[m[:3,3] for m in M];ys=[nz(m[:3,1]) for m in M];d=[]
        for k in range(3):
            v=(D if f!='thumb' else nz(D*.62-nz(ac)*.80))
            if k:                                   # carry the back of the finger round each bend
                c_=np.cross(ys[k-1],ys[k]);q_=d[-1];v=q_+np.cross(c_,q_)+np.cross(c_,np.cross(c_,q_))/(1+ys[k-1]@ys[k])
            d.append(nz(v-ys[k]*(v@ys[k])))
        L=[np.linalg.norm(C[1]-C[0]),np.linalg.norm(C[2]-C[1])];q=P[W[:,gn.index(f'DEF-{f}.03.{s}')]>.5];L.append(((q-C[2])@ys[2]).max());o[f]=dict(C=C,y=ys,d=d,L=L)
    return o,H,D,nz(f0),nz(ac),kn
def centre(P,W,gn,fr,f,s):      # true middle line and half width of each finger bone: the bones do not run through the middle of the flesh
    fr['m']=[];fr['r']=[]
    for k in range(3):
        y,d=fr['y'][k],fr['d'][k];x=np.cross(y,d);w=W[:,gn.index(f'DEF-{f}.0{k+1}.{s}')];r=P-fr['C'][k];t=r@y;L=fr['L'][k];m=(w>.8)&(t>L*.15)&(t<L*(.8 if k==2 else .95))
        if m.sum()<6:m=w>.6
        a,b=r[m]@x,r[m]@d;fr['m'].append(((a.min()+a.max())/2,(b.min()+b.max())/2));fr['r'].append(np.ptp(a)/2)
    if f=='thumb':fr['m'][1]=fr['m'][2];fr['r'][1]=fr['r'][2]*1.05
    return fr
def coords(p,fr,k):
    C,y,d=fr['C'][k],fr['y'][k],fr['d'][k];r=p-C;t=r@y;q=r-np.outer(t,y);x=np.cross(y,d);u,v=q@x-fr['m'][k][0],q@d-fr['m'][k][1];return np.arctan2(u,v),t+sum(fr['L'][:k]),np.hypot(u,v)
def apply(o,rig,who,strength=1.,packed=True):
    me=o.data;n=len(me.vertices);P=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3).astype(float);gn=[g.name for g in o.vertex_groups];W=np.zeros((n,len(gn)))
    for v in me.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    Z=np.load(rig);RB={b:Z['dp'][i] for i,b in enumerate(list(Z['dn']))};nl=len(me.loops);lv=np.zeros(nl,int);me.loops.foreach_get('vertex_index',lv);uv=np.full((nl,2),-1.,np.float32);mk=np.zeros(nl,np.float32)
    VN=np.zeros(n*3,np.float32);me.vertices.foreach_get('normal',VN);VN=VN.reshape(-1,3);meas={}
    for s in('L','R'):
        fr,H,D,f0,ac,kn=frames(RB,P,W,gn,s);sg=1. if s=='L' else -1.;fw=np.stack([W[:,[gn.index(f'DEF-{f}.0{k}.{s}') for k in(1,2,3)]].sum(1) for f in FN],1);hw=W[:,[i for i,g in enumerate(gn) if g.endswith('.'+s) and any(q in g for q in('f_','thumb','palm','hand'))]].sum(1)
        A={}
        for i,f in enumerate(FN):
            centre(P,W,gn,fr[f],f,s);c=[coords(P,fr[f],k) for k in range(3)];l1,l2=fr[f]['L'][0],sum(fr[f]['L'][:2]);t=c[0][1].copy()
            w3=W[:,[gn.index(f'DEF-{f}.0{k}.{s}') for k in(1,2,3)]];kk=w3.argmax(1);ph=np.choose(kk,[q[0] for q in c]);T=np.choose(kk,[q[1] for q in c]);R_=np.choose(kk,[q[2] for q in c])
            A[f]=(ph*sg,T);meas.setdefault(f,[]).append((l1*1e3,l2*1e3,(l2+fr[f]['L'][2])*1e3,fr[f]['r'][2]*1e3,fr[f]['r'][1]*1e3))
        for p in me.polygons:
            li=np.array(p.loop_indices);vi=lv[li]
            if hw[vi].min()<.30:continue
            j=fw[vi].mean(0).argmax();a=fw[vi,j]
            if a.mean()>.5:
                ph,T=A[FN[j]];ph=ph[vi];T=T[vi]
                tip=T>meas[FN[j]][-1][2]*1e-3-.0025                          # at the very tip the angle has no meaning: take the neighbours'
                if tip.any() and not tip.all():ph=np.where(tip&(np.abs(np.angle(np.exp(1j*(ph-np.angle(np.exp(1j*ph[~tip]).sum())))))>1.2),np.angle(np.exp(1j*ph[~tip]).sum()),ph)
                m0=np.angle(np.exp(1j*ph).sum());ph=m0+np.angle(np.exp(1j*(ph-m0)))
                uv[li,0]=(SW*j+SW/2+ph/np.pi*SW*.42)/AW;uv[li,1]=(T*1e3+10)/PMM;mk[li]=sm((a-.35)/.4)*sm((T*1e3+4)/10)
            else:
                nd=nz(VN[vi].mean(0))@D;q=P[vi]-H;al=q@f0*1e3;ab=q@ac*1e3-(kn[1]-H)@ac*1e3;pn=0 if nd>0 else 1
                uv[li,0]=(SW*5+PW*pn+PW/2+ab/60*PW/2*.95)/AW;uv[li,1]=(al+20)/PMM;mk[li]=sm((abs(VN[vi]@D)-.12)/.40)*sm(hw[vi]/.8)*sm((al+18)/22)
        if s=='L':
            K=[((k-H)@f0*1e3,(k-kn[1])@ac*1e3) for k in kn];TH=((RB[f'DEF-thumb.02.{s}'][:3,3]-H)@f0*1e3,(RB[f'DEF-thumb.02.{s}'][:3,3]-kn[1])@ac*1e3)
    for nm in('hand',):
        if nm in me.uv_layers:me.uv_layers.remove(me.uv_layers[nm])
    act=me.uv_layers.active_index;u=me.uv_layers.new(name='hand',do_init=False);u.data.foreach_set('uv',uv.ravel());me.uv_layers.active_index=act
    if 'handmask' in me.attributes:me.attributes.remove(me.attributes['handmask'])
    a=me.attributes.new('handmask','FLOAT','CORNER');a.data.foreach_set('value',mk)
    M_={f:np.mean(meas[f],0) for f in FN};print('hands2',who,{f:M_[f].round(1).tolist() for f in FN},'knuckles',np.round(K,0).tolist())
    col,hgt,rgh=paint(who,M_,K,TH);mat(o,who,col,hgt,rgh,strength)
def paint(who,M_,K,TH):
    man=who[0]=='w';rng=np.random.default_rng(5);hg=np.zeros((SH,AW),np.float32);co=np.ones((SH,AW,3),np.float32);ro=np.zeros((SH,AW),np.float32);v=(np.arange(SH)+.5)/SH*PMM;gs=lambda x,w:np.exp(-(x/w)**2)
    def nse(sy,sx,sh):q=G2(rng.normal(size=sh),(sy,sx),mode='wrap');return q/q.std()
    def tint(a,c,w):a*=1+(np.asarray(c,np.float32)-1)*w[...,None]
    for i,f in enumerate(FN):
        l1,l2,S,r3,r2=M_[f];th=f=='thumb';ph=((np.arange(SW)+.5)-SW/2)/(SW*.42)*np.pi;PH,V=np.meshgrid(ph,v-10);x3=PH*r3;x2=PH*r2;h=np.zeros_like(V);c=np.ones(V.shape+(3,),np.float32);rr=np.zeros_like(V);dors=sm((1.75-abs(PH))/.6);palm=1-dors;wb=nse(26,26,V.shape)*.35
        # knuckle folds on the back: curved lines that bow apart, deepest in the middle
        def folds(s0,off,dep,half,r_):
            q=np.zeros_like(V);X=PH*r_
            for k,(oo,d_) in enumerate(zip(off,dep)):
                y=V-s0-oo*(1-.55*(X/half)**2)+wb*.8+nse(9,40,V.shape)*.10;q+=d_*gs(y,.24+.08*rng.random())*np.exp(-(abs(X)/half)**3)
            return q
        dj,pj=(l2,l1) if not th else (l2,l1)
        k_=1.7 if man else 1.15
        if not th:h-=k_*folds(pj,(-5.2,-3.4,-1.9,-.4,1.2,2.9,4.6),(.10,.17,.24,.28,.25,.18,.10),r2*1.15,r2)
        h-=k_*folds(dj,(-2.6,-1.2,.2,1.6,3.0),(.10,.17,.21,.16,.09),r3*1.15,r3)
        if not th:tint(c,(1.0,.80,.76),dors*(.75*gs(V-pj,6.)+.55*gs(V-dj,4.5)))
        else:tint(c,(1.0,.82,.78),dors*.6*gs(V-dj,6.))
        # creases across the palm side
        for s0,dd in((dj,((0,.30),)),(pj,((-1.4,.30),(1.3,.26)))) if not th else ((dj,((-1.2,.28),(1.4,.24))),):
            for oo,d_ in dd:h-=palm*d_*gs(V-s0-oo+wb*.7+.6*np.cos(PH),.32);tint(c,(.93,.68,.62),palm*.55*gs(V-s0-oo+wb*.7+.6*np.cos(PH),.55))
        tint(c,(1.0,.74,.70),(.35+.35*palm)*sm((V-(S-11))/9))                     # rosy fingertips
        # fine lattice of skin lines
        lat=np.abs(np.sin((V*1.0+x2*.62+nse(7,7,V.shape)*.55)*3.1))**.35*np.abs(np.sin((V*.95-x2*.70+nse(7,7,V.shape)*.55)*3.0))**.35;h+=(lat-.75)*.12*(.45+.55*dors)*(1.25 if man else .85)
        rg_=np.sin((V*np.cos(PH*.4)+x3*.5+nse(20,20,V.shape)*.5)*2*np.pi/.55);h+=rg_*.012*palm*sm((V-l2)/6)
        # nail
        hw_=min(r3*(.80 if not th else .86),8.2 if th else 6.6);L=hw_*(1.85 if man else 2.15);s1=S-(1.6 if man else .9);s0=s1-L;X=x3;y=(V-s0)/L
        side=hw_*(1-.10*np.clip(1-y,0,1)**2);base=s0+1.9*(1-np.sqrt(np.clip(1-(X/side)**2,0,1)))*1.0;end=s1-1.1*(X/side)**2
        d=np.minimum(np.minimum(side-abs(X),V-base),end-V);ins=sm(d/.28+.35)                                 # distance to the nail's edge, mm
        vis=(abs(PH)<1.7)
        ins*=vis;h=h*(1-ins)+ins*(.10+.16*(1-(X/side)**2)+.012*np.sin(X*7+nse(200,3,V.shape)*.5))
        fold=np.exp(-((d+.28)/.26)**2)*vis*(V<end+.1);h-=.34*fold;ridge=np.exp(-((d+1.15)/.62)**2)*vis*(V<s1-1.2);h+=.20*ridge;h+=.14*np.exp(-((V-base+1.5)/.8)**2)*(abs(X)<side)*vis
        tint(c,(.80,.52,.46),.85*fold);NC=np.array((1.26,1.13,1.12) if man else (1.30,1.16,1.18),np.float32)
        lun=sm((1.9-(V-base)+0*X)/.8)*sm((side*.62-abs(X))/1.2);free=sm((V-(end-(.75 if man else 1.5)))/.25)
        nail=NC*np.ones_like(c);tint(nail,(1.12,1.24,1.28),.8*lun);nail=nail*(1-free[...,None])+np.array((1.50,1.90,2.15),np.float32)*free[...,None];tint(nail,(1.0,.88,.86),.5*gs(V-(end-(.95 if man else 1.75)),.35))
        c=c*(1-ins[...,None])+nail*ins[...,None];rr=ins
        sl=np.s_[:,SW*i:SW*(i+1)];hg[sl]=h;co[sl]=c;ro[sl]=rr
    ab=((np.arange(PW)+.5)-PW/2)/(PW/2*.95)*60;B,Al=np.meshgrid(ab,v-20)
    for pn in(0,1):
        h=np.zeros_like(B);c=np.ones(B.shape+(3,),np.float32);wb=nse(30,30,B.shape)
        lat=np.abs(np.sin((Al+B*.6+nse(8,8,B.shape)*.6)*2.6))**.35*np.abs(np.sin((Al*.95-B*.75+nse(8,8,B.shape)*.6)*2.5))**.35;h+=(lat-.75)*.13*(1.25 if man else .85)
        if pn==0:
            am=1. if man else .55
            for (ka,kb) in K:       # tendons fan out from the wrist to each knuckle
                u=np.clip(Al/ka,0,1.2);cb=kb*(.22+.78*u);h+=am*.55*gs(B-cb+.4*wb,1.7+.5*u)*sm((Al-6)/18)*sm((ka-3-Al)/12)
                h-=k0(man)*.16*sum(gs(Al-ka-oo+.02*(B-kb)**2+wb*.4,.30)*gs(B-kb,6.5) for oo in(-3.,-.8,1.4));tint(c,(1.,.80,.75),.60*gs(np.hypot(Al-ka,B-kb),7.5))
            V_=[[(0,6),(18,10),(34,4),(50,9),(66,(K[2][1]+K[3][1])/2)],[(34,4),(48,-3),(62,-8),(74,(K[0][1]+K[1][1])/2)],[(4,-14),(20,-12),(34,4)],[(18,10),(36,17),(54,(K[3][1]+3))]]
            from scipy.interpolate import CubicSpline as CS
            for q in V_:
                q=np.array(q,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];cs=CS(t,q);pt=cs(np.linspace(0,t[-1],160));pt+=np.c_[g1(rng.normal(size=160),9)*2.2,g1(rng.normal(size=160),9)*2.2]
                from scipy.spatial import cKDTree
                ds=cKDTree(pt).query(np.c_[Al.ravel(),B.ravel()])[0].reshape(B.shape);wr=sm((Al-16)/22);h+=(.34 if man else .15)*gs(ds,1.35)*wr;tint(c,(.84,.91,.97),(.45 if man else .28)*gs(ds,1.8)*wr)
        else:
            W3=TH[1]
            for q,dp,wd in(([(76,-26),(66,-10),(58,8),(57,26)],.42,.55),([(70,-28),(55,-12),(40,6),(28,20)],.40,.55),([(70,-28),(52,-22),(32,-14),(8,-8)],.46,.6)):
                from scipy.interpolate import CubicSpline as CS;from scipy.spatial import cKDTree
                q=np.array(q,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];pt=CS(t,q)(np.linspace(0,t[-1],200));ds=cKDTree(pt).query(np.c_[Al.ravel(),B.ravel()])[0].reshape(B.shape);h-=dp*gs(ds,wd);tint(c,(.92,.68,.62),.6*gs(ds,.9))
            tint(c,(1.,.88,.84),np.full(B.shape,.35,np.float32)*sm((Al-5)/20))
        sl=np.s_[:,SW*5+PW*pn:SW*5+PW*(pn+1)];hg[sl]=h;co[sl]=c
    import os
    if os.environ.get('DBG'):
        for i in range(5):
            ph=((np.arange(SW)+.5)-SW/2)/(SW*.42)*np.pi;c=np.ones((SH,SW,3),np.float32)*.3;c[:,abs(ph)<.8]=(1.8,.1,.1);c[:,ph>2.2]=(.1,.1,1.9);c[:,ph<-2.2]=(.1,.1,1.9);c[np.abs(((v-10)%10))<.6]=.0;co[:,SW*i:SW*(i+1)]=c
    return co,hg,ro
k0=lambda man:1.2 if man else .7
def mat(o,who,co,hg,ro,strength):
    def im(nm,a):
        nm=f'{who}_{nm}'
        if nm in bpy.data.images:bpy.data.images.remove(bpy.data.images[nm])
        import os;q=int(os.environ.get('HRES','1'))
        if q>1:a=a.reshape(SH//q,q,AW//q,q,-1).mean((1,3))
        sh_,aw_=a.shape[:2]
        I=bpy.data.images.new(nm,aw_,sh_,alpha=True,float_buffer=True,is_data=True);b=np.ones((sh_,aw_,4),np.float32);b[...,:a.shape[2]]=a;I.pixels.foreach_set(b.ravel());p=f'/root/s3/tex_{nm}.exr';I.filepath_raw=p;I.file_format='OPEN_EXR';I.save();I.pack();return I
    A=im('hand_colour',co*.5);B=im('hand_relief',np.stack([hg*.5+.5,ro,0*ro],2))
    m=[x for x in o.data.materials if x and x.name.split('.')[0].endswith('_Arms')][0];nt=m.node_tree;N,L=nt.nodes,nt.links;pb=[x for x in N if x.type=='BSDF_PRINCIPLED'][0]
    for x in[x for x in N if x.name.startswith('H2_')]:N.remove(x)
    def nw(t,nm):x=N.new(t);x.name='H2_'+nm;return x
    uv=nw('ShaderNodeUVMap','uv');uv.uv_map='hand';mk=nw('ShaderNodeAttribute','mk');mk.attribute_name='handmask';T=[]
    for i,I in enumerate((A,B)):t=nw('ShaderNodeTexImage',f't{i}');t.image=I;t.interpolation='Cubic';t.extension='EXTEND';L.new(uv.outputs[0],t.inputs[0]);T.append(t)
    def mth(op,a,b,nm):
        x=nw('ShaderNodeMath',nm);x.operation=op
        for k,v in enumerate((a,b)):
            if hasattr(v,'is_linked'):L.new(v,x.inputs[k])
            else:x.inputs[k].default_value=v
        return x.outputs[0]
    src=pb.inputs['Base Color'].links[0].from_socket;sc=nw('ShaderNodeVectorMath','x2');sc.operation='SCALE';sc.inputs['Scale'].default_value=2.;L.new(T[0].outputs[0],sc.inputs[0]);mu=nw('ShaderNodeVectorMath','mul');mu.operation='MULTIPLY';L.new(src,mu.inputs[0]);L.new(sc.outputs[0],mu.inputs[1])
    mx=nw('ShaderNodeMix','mix');mx.data_type='RGBA';L.new(mk.outputs['Fac'],mx.inputs[0]);L.new(src,mx.inputs[6]);L.new(mu.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],pb.inputs['Base Color'])
    sp=nw('ShaderNodeSeparateColor','sp');L.new(T[1].outputs[0],sp.inputs[0]);hh=mth('MULTIPLY',mth('MULTIPLY',mth('SUBTRACT',sp.outputs[0],.5,'h0'),2.,'h1'),mk.outputs['Fac'],'h2')
    bp=nw('ShaderNodeBump','bump');bp.inputs['Strength'].default_value=strength;bp.inputs['Distance'].default_value=.001;L.new(hh,bp.inputs['Height']);old=[x for x in N if x.type=='BUMP' and not x.name.startswith('H2_')][0];L.new(bp.outputs[0],old.inputs['Normal'])
    nl=mth('MULTIPLY',sp.outputs[1],mk.outputs['Fac'],'nail');rs=pb.inputs['Roughness'].links[0].from_socket;mr=nw('ShaderNodeMix','rough');L.new(nl,mr.inputs[0]);L.new(rs,mr.inputs[2]);mr.inputs[3].default_value=.30;L.new(mr.outputs[0],pb.inputs['Roughness'])
    old.inputs['Strength'].default_value=.85
