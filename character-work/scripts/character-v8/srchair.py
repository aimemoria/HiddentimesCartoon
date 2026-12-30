"""The approved sculpted hair as its own object, cut from the source model"""
from human import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
PALE={'Will':(.10,.20),'Ina':(.10,.20)}
def c_med(U,T,PX,p,first,u,ff,iu):
    h,wd=PX.shape[:2];q=iu.mean(1);c=PX[np.clip((q[:,1]%1)*h,0,h-1).astype(int),np.clip((q[:,0]%1)*wd,0,wd-1).astype(int)];c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);l_=c@np.array([.2126,.7152,.0722]);print('X hair lum pct',np.percentile(l_,[5,25,50,75,90,97]).round(3),'median',np.median(c,0).round(3));return np.median(c,0)
def hair(who,W):
    w=AF[who];S=np.load(f'/root/af/{w}_src.npz',allow_pickle=True);V,T,U,PX=S['V'].astype(float),S['T'],S['TUV'],S['px'];z=np.load(f'/root/af/{w}_fit.npz');X=z['X'].astype(float);e=EYE[0];sh=z['W'][e].astype(float)-X[e];LT=np.load(f'/root/af/{w}_fitA.npz')['LT']
    h,wd=PX.shape[:2];uv=U.mean(1);c=PX[np.clip((uv[:,1]%1)*h,0,h-1).astype(int),np.clip((uv[:,0]%1)*wd,0,wd-1).astype(int)];C=V[T].mean(1);bz=np.nanmax(LT[[105,334],2]);lum=c.mean(1)
    dark=(lum<.44)&(C[:,2]>LT[152][2]-.09)
    front=(C[:,1]<LT[[234,454],1].mean()-.0)&(C[:,2]<bz+.010)&(np.abs(C[:,0]-LT[1][0])<abs(LT[454][0]-LT[1][0])*.80);dark&=~front
    head=C[:,2]>LT[152][2]-.09;f=np.nonzero(dark)[0]
    # close small holes, then keep the big connected piece
    vk=np.zeros(len(V));vn=np.zeros(len(V));Th=T[head]
    np.add.at(vk,Th.ravel(),np.repeat(dark[head],3).astype(float));np.add.at(vn,Th.ravel(),1)
    p=vk/np.maximum(vn,1)
    for _ in range(5):
        fm=p[Th].mean(1);a=np.zeros(len(V));np.add.at(a,Th.ravel(),np.repeat(fm,3));p=a/np.maximum(vn,1)
    ff=Th[(p[Th].mean(1)>.10)];iu=U[head][(p[Th].mean(1)>.10)]
    key=np.round(V*2e5).astype(np.int64);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();g=inv[ff];n=inv.max()+1;A=coo_matrix((np.ones(len(g)*2),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(n,n));_,lab=connected_components(A,False);cnt=np.bincount(lab[g[:,0]]);k=cnt[lab[g[:,0]]]>max(60,cnt.max()*.01);ff,iu,g=ff[k],iu[k],g[k]
    u,ix=np.unique(g,return_inverse=True);first=np.zeros(n,int);first[inv]=np.arange(len(V));kf,dx,dy=FRAME[who];P=(V[first[u]]+sh)*kf+[dx,dy,0];me=bpy.data.meshes.new('srchair');me.from_pydata([tuple(q) for q in P],[],[tuple(int(a) for a in t) for t in ix.reshape(-1,3)])
    ok=len(me.polygons)==len(iu);ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',iu.ravel());o=bpy.data.objects.new(who+'_srchair',me);bpy.context.scene.collection.objects.link(o);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    p_=f'/root/af/{w}_basecolor.png'
    if not os.path.exists(p_):g_=bpy.data.images.new('bc',wd,h);g_.pixels.foreach_set(np.concatenate([PX,np.ones((h,wd,1),np.float32)],2).ravel());g_.filepath_raw=p_;g_.file_format='PNG';g_.save()
    m,n_,l,b=mat(who+'_srchair',rough=.56);t=n_.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p_,check_existing=True);t.interpolation='Cubic';c=mix(n_,l,t.outputs[0],CFG[who].get('hairgrade',(1,1,1)),1.,'MULTIPLY');bw=n_.new('ShaderNodeRGBToBW');l.new(t.outputs[0],bw.inputs[0]);pm=n_.new('ShaderNodeMapRange');pm.interpolation_type='SMOOTHSTEP';pm.inputs[1].default_value=PALE[w][0];pm.inputs[2].default_value=PALE[w][1];l.new(bw.outputs[0],pm.inputs[0]);cc=PX.reshape(-1,3)[::7];lm=cc@[.2126,.7152,.0722];sel=c_med(U,T,PX,p,first,u,ff,iu);c=mix(n_,l,c,tuple(sel),pm.outputs[0],'MIX');l.new(c,b.inputs['Base Color']);bp=n_.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.004;l.new(bw.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.28;b.inputs['Coat Weight'].default_value=.0
    q=p[first[u]];zc=LT[152][2]+(.004 if w=='Ina' else -.02);q=q*np.clip((V[first[u]][:,2]-zc)/.012,0,1)
    a_=me.attributes.new('hm','FLOAT','POINT');a_.data.foreach_set('value',q.astype(np.float32));at=n_.new('ShaderNodeAttribute');at.attribute_name='hm';mr=n_.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.35;mr.inputs[2].default_value=.75;l.new(at.outputs['Fac'],mr.inputs[0]);l.new(mr.outputs[0],b.inputs['Alpha'])
    me.update();nn=np.zeros(len(P)*3);me.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3);P2=P+nn*(.0011*np.clip((q-.45)/.4,-1,1))[:,None];me.vertices.foreach_set('co',P2.ravel());me.update()
    me.materials.append(m);print('X hair faces',len(me.polygons),ok);return o
