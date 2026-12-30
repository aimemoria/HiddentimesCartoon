"""puts the untouched original head, with its movement, on a dressed character. use: h=head.attach(who)"""
import sys;sys.path[:0]=['/root/of','/root/v6'];import bpy,numpy as np,bmesh
from orig import FR,SRC
def attach(who):
    nm,k,dx,dy=FR[who];D=np.load(f'/root/of/out/{nm}_head.npz');P,UV,NO,T,side=[D[x] for x in('P','UV','NO','T','side')]
    from human import EYE,SL
    z=np.load(f'/root/af/{nm}_fit.npz');sh=z['W'][EYE[0]].astype(float)-z['X'][EYE[0]];Y=lambda q:(q+sh)*k+[dx,dy,0]
    b0=set(bpy.data.objects);m0=set(bpy.data.materials);bpy.ops.import_scene.gltf(filepath=SRC+nm+'_approved_source.glb');mt=[m for m in bpy.data.materials if m not in m0 and m.use_nodes and any(n.type=='BSDF_PRINCIPLED' for n in m.node_tree.nodes) and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes)][0];mt.name=nm+'_original';mt.use_fake_user=True
    for x in[x for x in bpy.data.objects if x not in b0]:bpy.data.objects.remove(x)
    n=len(P);R=[D['ext0'],D['ext1']];ef=D['extf'];AP=np.r_[P,R[0],R[1]];FS=[tuple(int(a) for a in q) for q in T]+[tuple(int(a)+n+i*len(R[0]) for a in q) for i in(0,1) for q in ef]
    me=bpy.data.meshes.new('head');me.from_pydata([tuple(v) for v in Y(AP)],[],FS);h=bpy.data.objects.new(who+'_head',me);bpy.context.scene.collection.objects.link(h)
    lv=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);u=np.r_[UV,np.zeros((len(AP)-n,2))][lv];l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',u.ravel().astype(np.float32));me.polygons.foreach_set('use_smooth',[True]*len(FS))
    a=me.attributes.new('raw','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',AP.ravel().astype(np.float32));e=np.r_[np.zeros(n),np.ones(len(AP)-n)];a=me.attributes.new('ext','FLOAT','POINT');a.data.foreach_set('value',e.astype(np.float32))
    sd=np.r_[side,[1]*len(R[0]),[2]*len(R[1])];fs=np.array([sd[f[0]] for f in FS]);me.materials.append(mt)
    for i,s in enumerate('RL'):me.materials.append(eyemat(mt,nm,s,D['eyes'][i]))
    me.polygons.foreach_set('material_index',np.where(fs==1,1,np.where(fs==2,2,0)));me.update()
    en=np.tile([0,-1.,0],(len(AP)-n,1));me.normals_split_custom_set([tuple(v) for v in np.r_[NO,en][lv]])
    h.shape_key_add(name='Basis')
    for q in D.files:
        if q.startswith('S_'):kb=h.shape_key_add(name=q[2:],from_mix=False);kb.slider_max=2;kb.value=0;d=np.zeros((len(AP),3));d[:n]=D[q];
        else:continue
        if 'eyeBlink' in q:i=1 if q.endswith('Left') else 0;d[n+i*len(R[0]):n+(i+1)*len(R[0]),1]+=.0009
        kb.data.foreach_set('co',(Y(AP)+d*k).ravel())
    h['gazeR']=[0.,0.,0.];h['gazeL']=[0.,0.,0.]
    b=bpy.data.objects[who+'_body'];names=[m.name if m else '' for m in b.data.materials];drop=[i for i,s in enumerate(SL) if s=='Face' or 'ye' in s or 'Iris' in s or 'Sclera' in s or 'Cornea' in s or 'Pupil' in s or 'lash' in s.lower()];print('SL',SL,'dropped',[SL[i] for i in drop])
    bm=bmesh.new();bm.from_mesh(b.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in drop],context='FACES_ONLY');bm.to_mesh(b.data);bm.free()
    for x in('hair_shell','hair0','brows','lash','fuzz','stubble','beard'):
        if x in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[x])
    return h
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
