"""puts the untouched original head, with its movement, on a dressed character. use: h=head.attach(who)"""
import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,numpy as np,bmesh
from orig import FR,SRC
TONE=(.755,.61,.475)   # the owner, Dec 30: a warmer, light brown skin for both; one tint for face, neck, ears and hands
def attach(who,grow=True):
    nm,k,dx,dy=FR[who];D=np.load(f'/root/of/out/{nm}_head2.npz');P,UV,NO,T,side=[D[x] for x in('P','UV','NO','T','side')]
    from human import EYE,SL
    z=np.load(f'/root/af/{nm}_fit.npz');sh=z['W'][EYE[0]].astype(float)-z['X'][EYE[0]];Y=lambda q:(q+sh)*k+[dx,dy,0]
    b0=set(bpy.data.objects);m0=set(bpy.data.materials);bpy.ops.import_scene.gltf(filepath=SRC+nm+'_approved_source.glb');mt=[m for m in bpy.data.materials if m not in m0 and m.use_nodes and any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes) and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes)][0];mt.name=nm+'_original';mt.use_fake_user=True
    for x in[x for x in bpy.data.objects if x not in b0]:bpy.data.objects.remove(x)
    n=len(P);R=[D['ext0'],D['ext1']];ef=D['extf'];ip=n+len(R[0])+len(R[1]);IP=D['inP'];AP=np.r_[P,R[0],R[1],IP];FS=[tuple(int(a) for a in q) for q in T]+[tuple(int(a)+n+i*len(R[0]) for a in q) for i in(0,1) for q in ef]+[tuple(int(a)+ip for a in q) for q in D['inF']]
    me=bpy.data.meshes.new('head');me.from_pydata([tuple(v) for v in Y(AP)],[],FS);h=bpy.data.objects.new(who+'_head',me);bpy.context.scene.collection.objects.link(h)
    lv=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);u=np.r_[UV,np.zeros((ip-n,2)),D['inU']][lv];l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',u.ravel().astype(np.float32));me.polygons.foreach_set('use_smooth',[True]*len(FS))
    a=me.attributes.new('raw','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',AP.ravel().astype(np.float32));e=np.r_[np.zeros(n),np.ones(len(AP)-n)];a=me.attributes.new('ext','FLOAT','POINT');a.data.foreach_set('value',e.astype(np.float32))
    sd=np.r_[side,[1]*len(R[0]),[2]*len(R[1]),[0]*len(IP)];fs=np.array([sd[f[0]] for f in FS]);me.materials.append(mt)
    for i,s in enumerate('RL'):me.materials.append(eyemat(mt,nm,s,D['eyes'][i]))
    me.materials.append(mouthmat());mi=np.where(fs==1,1,np.where(fs==2,2,0));mi[-len(D['inM']):]=np.where(D['inM']==1,3,0);me.polygons.foreach_set('material_index',mi);me.update()
    en=np.r_[np.tile([0,-1.,0],(ip-n,1)),D['inN']];me.normals_split_custom_set([tuple(v) for v in np.r_[NO,en][lv]])
    h.shape_key_add(name='Basis')
    for q in D.files:
        if q.startswith('S_'):kb=h.shape_key_add(name=q[2:],from_mix=False);kb.slider_max=2;kb.value=0;d=np.zeros((len(AP),3));d[:n]=D[q];d[ip:]=D['X_'+q[2:]];
        else:continue
        if 'eyeBlink' in q:i=1 if q.endswith('Left') else 0;d[n+i*len(R[0]):n+(i+1)*len(R[0]),1]+=.0009
        kb.data.foreach_set('co',(Y(AP)+d*k).ravel())
    for q in D.files:
        if q.startswith('M_'):a=me.attributes.new(q,'FLOAT','POINT');a.data.foreach_set('value',np.r_[D[q],np.zeros(len(AP)-n,np.float32)])
    skinlayer(mt,nm,D['LT']);h['skin_detail']=1.;h['skin_tone']=1.
    h['gazeR']=[0.,0.,0.];h['gazeL']=[0.,0.,0.]
    b=bpy.data.objects[who+'_body'];names=[m.name if m else '' for m in b.data.materials];drop=[i for i,s in enumerate(SL) if s=='Face' or 'ye' in s or 'Iris' in s or 'Sclera' in s or 'Cornea' in s or 'Pupil' in s or 'lash' in s.lower()];print('SL',SL,'dropped',[SL[i] for i in drop])
    bm=bmesh.new();bm.from_mesh(b.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in drop],context='FACES_ONLY');bm.to_mesh(b.data);bm.free()
    for m in b.data.materials:
        if m and m.name.split('_')[-1].split('.')[0] in('Torso','Arms','Legs','Nails'):
            nt=m.node_tree;pb=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];l=pb.inputs['Base Color'].links
            if l:q=l[0].from_socket;x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1.;x.inputs[7].default_value=(TONE[0]*.91,TONE[1]*1.02,TONE[2]*1.09,1);nt.links.new(q,x.inputs[6]);nt.links.new(x.outputs[2],pb.inputs['Base Color'])
    if grow:import tall;tall.apply(who)
    for x in('hair_shell','hair0','brows','lash','fuzz','stubble','beard'):
        if x in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[x])
    return h
def mouthmat():   # wet, warm and dark, never black
    m=bpy.data.materials.new('mouth_inside');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.20,.045,.040,1);b.inputs['Roughness'].default_value=.45;b.inputs['Emission Color'].default_value=(.22,.046,.040,1);b.inputs['Emission Strength'].default_value=.6;return m
def eyemat(src,nm,s,E):
    m=src.copy();m.name=f'{nm}_eye{s}';nt=m.node_tree;N,L=nt.nodes,nt.links;pb=[n for n in N if n.type=='BSDF_PRINCIPLED'][0];bl=[l for l in L if l.to_socket==pb.inputs['Base Color']][0];base=bl.from_socket
    def mth(op,a,b=None):
        x=N.new('ShaderNodeMath');x.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[0]
    at=lambda name,t='GEOMETRY':(lambda x:(setattr(x,'attribute_name',name),setattr(x,'attribute_type',t),x)[-1])(N.new('ShaderNodeAttribute'))
    r=N.new('ShaderNodeSeparateXYZ');L.new(at('raw').outputs['Vector'],r.inputs[0]);g=N.new('ShaderNodeSeparateXYZ');L.new(at('gaze'+s,'OBJECT').outputs['Vector'],g.inputs[0])
    def uv(ox,oz):
        c=N.new('ShaderNodeCombineXYZ');L.new(mth('ADD',mth('DIVIDE',mth('SUBTRACT',mth('SUBTRACT',r.outputs[0],float(E[0])),ox),.044),.5),c.inputs[0]);L.new(mth('ADD',mth('DIVIDE',mth('SUBTRACT',mth('SUBTRACT',r.outputs[2],float(E[2])),oz),.044*500/700),.5),c.inputs[1]);return c.outputs[0]
    def tex(f,v,ext):
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/root/of/out/{nm}_{s}_{f}.png',check_existing=True);t.extension=ext;t.interpolation='Cubic';L.new(v,t.inputs[0]);return t
    bg=tex('bg',uv(0.,0.),'EXTEND');ir=tex('iris',uv(g.outputs[0],g.outputs[2]),'CLIP');ir.image.alpha_mode='CHANNEL_PACKED'
    def mix(a,b,f):x=N.new('ShaderNodeMix');x.data_type='RGBA';L.new(f,x.inputs[0]);L.new(a,x.inputs[6]);L.new(b,x.inputs[7]);return x.outputs[2]
    comp=mix(bg.outputs[0],ir.outputs[0],ir.outputs[1]);mag=mth('ADD',mth('ABSOLUTE',g.outputs[0]),mth('ABSOLUTE',g.outputs[2]));f=mth('MINIMUM',mth('ADD',mth('DIVIDE',mag,.0004),at('ext').outputs['Fac']),1.);L.new(mix(base,comp,f),pb.inputs['Base Color']);return m

def skinlayer(m,nm,LT):
    """pores, fine lines, marks and (for him) a shaved beard, laid over the untouched original colours. skin_detail=0 shows the pure original"""
    nt=m.node_tree;N,L=nt.nodes,nt.links;pb=[n for n in N if n.type=='BSDF_PRINCIPLED'][0];man=nm=='Will'
    def M(op,a,b=None,cl=False):
        x=N.new('ShaderNodeMath');x.operation=op;x.use_clamp=cl
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[0]
    def at(name,t='GEOMETRY'):x=N.new('ShaderNodeAttribute');x.attribute_name=name;x.attribute_type=t;return x.outputs
    raw=at('raw')['Vector'];on=at('skin_detail','OBJECT')['Fac'];A={k:at('M_'+k)['Fac'] for k in('beard','fore','flush','freck','crow','pore','skin')}
    def mp(s,rot=(0,0,0)):x=N.new('ShaderNodeMapping');x.inputs['Scale'].default_value=s;x.inputs['Rotation'].default_value=rot;L.new(raw,x.inputs[0]);return x.outputs[0]
    def noi(sc,det=3,v=None):x=N.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;L.new(v or raw,x.inputs['Vector']);return x.outputs
    def vor(sc,v=None,f='F1'):x=N.new('ShaderNodeTexVoronoi');x.inputs['Scale'].default_value=sc;x.feature=f;L.new(v or raw,x.inputs['Vector']);return x.outputs
    def rg(v,a,b,lo=0.,hi=1.):x=N.new('ShaderNodeMapRange');x.interpolation_type='SMOOTHSTEP';[setattr(x.inputs[i],'default_value',q) for i,q in((1,a),(2,b),(3,lo),(4,hi))];L.new(v,x.inputs[0]);return x.outputs[0]
    def mix(a,b,f,mode='MIX'):
        x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=mode;L.new(f,x.inputs[0]) if not isinstance(f,(int,float)) else setattr(x.inputs[0],'default_value',f)
        for i,v in((6,a),(7,b)):
            if isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
            else:L.new(v,x.inputs[i])
        return x.outputs[2]
    rnd=lambda v:(lambda s:(L.new(v['Color'],s.inputs[0]),s.outputs)[1])(N.new('ShaderNodeSeparateColor'))
    bl=[l for l in L if l.to_socket==pb.inputs['Base Color']][0].from_socket;c=bl
    big=noi(55,4)[0];md=noi(210,3)[0];c=mix(c,(1.10,.90,.86),M('MULTIPLY',rg(big,.45,.68),M('MULTIPLY',A['skin'],.55)),'MULTIPLY');c=mix(c,(.93,.94,.86),M('MULTIPLY',rg(md,.50,.70),M('MULTIPLY',A['skin'],.45)),'MULTIPLY')
    fine=noi(620,2)[0];c=mix(c,(.86,.80,.77),M('MULTIPLY',rg(fine,.52,.72),M('MULTIPLY',A['skin'],.38)),'MULTIPLY')
    c=mix(c,(1.10,.77,.72),M('MULTIPLY',A['flush'],M('ADD',rg(md,.35,.65,.25,.65),.0 if man else -.05)),'MULTIPLY')
    pv=vor(820);pd=M('MULTIPLY',rg(pv['Distance'],.30,.10),A['pore']);c=mix(c,(.66,.52,.47),M('MULTIPLY',pd,.55 if man else .36),'MULTIPLY')
    bv=vor(210);bh=M('MULTIPLY',M('MULTIPLY',rg(bv['Distance'],.085,.05),M('GREATER_THAN',rnd(bv)[0],.93 if man else .965)),A['pore']);c=mix(c,(.36,.24,.19),M('MULTIPLY',bh,.75),'MULTIPLY')   # a few blackheads
    fvv=vor(290 if not man else 240);fq=rnd(fvv);fk=M('MULTIPLY',M('MULTIPLY',rg(M('SUBTRACT',fvv['Distance'],M('MULTIPLY',fq[1],.16)),.24,.08),M('GREATER_THAN',fq[0],.62 if not man else .86)),A['freck']);c=mix(c,(.70,.47,.33),M('MULTIPLY',fk,.62 if not man else .40),'MULTIPLY')
    k=N.new('ShaderNodeVectorMath');h=None
    if man:   # shaved beard: a cool shadow under the skin and thousands of short cut hairs that follow the jaw
        c=mix(c,(.70,.70,.72),M('MULTIPLY',A['beard'],rg(big,.30,.65,.50,.80)),'MULTIPLY');hm=0
        for sc,r,t,st in((1500,(.25,.15,.1),.30,.42),(1900,(-.3,.2,-.15),.40,.46),(1250,(.1,-.25,.2),.55,.38)):
            v=vor(sc,mp((1,1,st),r));s=M('MULTIPLY',rg(v['Distance'],.27,.13),M('GREATER_THAN',rnd(v)[0],t));hm=M('MAXIMUM',hm,s)
        h=M('MULTIPLY',hm,rg(A['beard'],.12,.65));c=mix(c,(.085,.052,.036),M('MULTIPLY',h,.60))
    from scipy.spatial import cKDTree
    HP=np.load(f'/root/of/out/{nm}_head2.npz')['P'];KT=cKDTree(HP)
    def spot(p,r,cl,a):   # one mark at a fixed place
        nonlocal c;p=HP[KT.query(p)[1]]
        d=N.new('ShaderNodeVectorMath');d.operation='DISTANCE';L.new(raw,d.inputs[0]);d.inputs[1].default_value=tuple(float(q) for q in p);f=rg(M('ADD',d.outputs['Value'],M('MULTIPLY',M('SUBTRACT',fine,.5),r*.7)),r*1.15,r*.55);c=mix(c,cl,M('MULTIPLY',f,a));return f
    if man:sp=[spot(LT[50]*.62+LT[205]*.38,.00105,(.075,.030,.020),.88),spot(LT[425]*.5+LT[352]*.5,.00055,(.10,.045,.03),.7)]
    else:sp=[spot(LT[206]*.5+LT[207]*.5,.00080,(.10,.042,.026),.85),spot(LT[352]*.6+LT[280]*.4,.00050,(.14,.065,.04),.7)]
    out=mix(mix(bl,c,on),TONE,M('MULTIPLY',at('skin_tone','OBJECT')['Fac'],at('M_tone')['Fac']),'MULTIPLY');L.new(out,pb.inputs['Base Color'])
    # relief
    ce=vor(520,f='DISTANCE_TO_EDGE')['Distance'];ln=M('MULTIPLY',rg(ce,.0,.10),1.);wv=noi(1,3,mp((14,14,520)))[0];cw=noi(1,3,mp((60,60,420)))[0]
    hh=M('ADD',M('MULTIPLY',pd,-1.0),M('MULTIPLY',M('MULTIPLY',ln,A['skin']),.28));hh=M('ADD',hh,M('MULTIPLY',M('MULTIPLY',rg(wv,.34,.47),A['fore']),.24 if man else .18));hh=M('ADD',hh,M('MULTIPLY',M('MULTIPLY',rg(cw,.36,.48),A['crow']),.8 if man else .4));hh=M('ADD',hh,M('MULTIPLY',M('MULTIPLY',md,A['skin']),.30));hh=M('ADD',hh,M('MULTIPLY',sp[0],1.2))
    if h is not None:hh=M('ADD',hh,M('MULTIPLY',h,.9))
    lines=M('MULTIPLY',M('SUBTRACT',1.,rg(wv,.34,.45)),A['fore'])
    bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.00026;L.new(M('MULTIPLY',on,.85),bp.inputs['Strength']);L.new(hh,bp.inputs['Height']);nl=[l for l in L if l.to_socket==pb.inputs['Normal']]
    if nl:L.new(nl[0].from_socket,bp.inputs['Normal'])
    L.new(bp.outputs[0],pb.inputs['Normal'])
    rl=[l for l in L if l.to_socket==pb.inputs['Roughness']];r0=rl[0].from_socket if rl else M('ADD',float(pb.inputs['Roughness'].default_value),0.);L.new(M('ADD',r0,M('MULTIPLY',on,M('MULTIPLY',A['skin'],rg(md,.35,.65,-.01,.10)))),pb.inputs['Roughness'])
