"""world: one scene of the unpublished Short (story notes removed from the public copy)"""
import bpy,math,numpy as np
from mathutils import Vector,Matrix
from drive import fcu
from outside import mat,bump,mesh,slab
from shore import SEG,NF,ROPE,sand
SEA=-.03
def em(n,c,s):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=s;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(e.outputs[0],o.inputs[0]);return m
def glow(n,c,s,pw=2.2):   # soft disc of light lying in the water: strong in the middle, nothing at the edge
    m=em(n,c,s);t=m.node_tree;e=[x for x in t.nodes if x.type=='EMISSION'][0];o=[x for x in t.nodes if x.type=='OUTPUT_MATERIAL'][0];tc=t.nodes.new('ShaderNodeTexCoord');le=t.nodes.new('ShaderNodeVectorMath');le.operation='LENGTH';t.links.new(tc.outputs['Object'],le.inputs[0]);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=1.;mr.inputs[2].default_value=0.;t.links.new(le.outputs['Value'],mr.inputs[0]);p=t.nodes.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=pw;t.links.new(mr.outputs[0],p.inputs[0])
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=7;nz.noise_dimensions='4D';g=t.nodes.new('ShaderNodeNewGeometry');t.links.new(g.outputs['Position'],nz.inputs['Vector']);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.65;r.inputs[3].default_value=.35;r.inputs[4].default_value=1.;t.links.new(nz.outputs[0],r.inputs[0]);q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(p.outputs[0],q.inputs[0]);t.links.new(r.outputs[0],q.inputs[1])
    tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');t.links.new(q.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);fcu(t,f'nodes["{nz.name}"].inputs[1].default_value',0,np.arange(NF)*.03);return m
def twist(m):   # laid rope: three strands running round it
    t=m.node_tree;N=t.nodes;L=t.links;c=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');a=N.new('ShaderNodeMath');a.operation='ARCTAN2';L.new(c.outputs['Object'],s.inputs[0]);L.new(s.outputs[1],a.inputs[0]);L.new(s.outputs[0],a.inputs[1]);z=N.new('ShaderNodeMath');z.operation='MULTIPLY_ADD';z.inputs[1].default_value=150.;L.new(s.outputs[2],z.inputs[0]);b=N.new('ShaderNodeMath');b.operation='MULTIPLY';b.inputs[1].default_value=3.;L.new(a.outputs[0],b.inputs[0]);L.new(b.outputs[0],z.inputs[2]);q=N.new('ShaderNodeMath');q.operation='SINE';L.new(z.outputs[0],q.inputs[0]);h=N.new('ShaderNodeBump');h.inputs['Strength'].default_value=1.;h.inputs['Distance'].default_value=.004;L.new(q.outputs[0],h.inputs['Height']);p=N['Principled BSDF'];L.new(h.outputs[0],p.inputs['Normal'])
    r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.045,.028,.014,1);r.color_ramp.elements[1].color=(.24,.165,.09,1);k=N.new('ShaderNodeMath');k.operation='MULTIPLY_ADD';k.inputs[1].default_value=.5;k.inputs[2].default_value=.5;L.new(q.outputs[0],k.inputs[0]);L.new(k.outputs[0],r.inputs[0]);L.new(r.outputs[0],p.inputs['Base Color'])
def inseg(*s):f=np.arange(NF);return np.any([(f>=SEG[k][0])&(f<SEG[k][1]) for k in s],0)
def show(o,*s):fcu(o,'hide_render',0,1.-inseg(*s),interp='CONSTANT')
def light(kind,n,p,t,e,c,size=.5,segs=None,en=None):
    d=bpy.data.lights.new(n,kind);d.energy=e;d.color=c
    if kind=='AREA':d.size=size
    else:d.shadow_soft_size=size
    o=bpy.data.objects.new(n,d);bpy.context.scene.collection.objects.link(o);o.location=p;o.visible_camera=False
    if t:o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if en is not None:fcu(d,'energy',0,en)
    elif segs:fcu(d,'energy',0,e*inseg(*segs).astype(float),interp='CONSTANT')
    return o
def travellers(sc):
    """far figures in fog: Will's tailored coat walking in four phases, a broad hat, a lantern; shared meshes, so eleven cost almost nothing"""
    ob=bpy.data.objects;B0=SEG['B'][0];parts=[o for o in ob if o.name.startswith('w2_') and o.type=='MESH' and not o.hide_render and not any(k in o.name for k in('petticoat','collider'))];P=np.load('/root/r/w2_perf.npz');V=[];F=None
    for k in range(8):
        sc.frame_set(B0+8+k*4);dg=bpy.context.evaluated_depsgraph_get();vs=[];fs=[];n=0;r=P['r'][B0+8+k*4]
        for o in parts:
            e=o.evaluated_get(dg);me=e.to_mesh();a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);a=a.reshape(-1,3);M=np.array(e.matrix_world);a=a@M[:3,:3].T+M[:3,3]
            if F is None:
                for p in me.polygons:fs.append([v+n for v in p.vertices])
            vs.append(a);n+=len(a);e.to_mesh_clear()
        a=np.concatenate(vs)-np.array([r[0],r[1],0]);a[:,2]-=float(sand(r[1]));V.append(a.astype(np.float32));F=F or fs
    print('traveller verts',len(V[0]));cl=mat('trav',(.018,.018,.022),.9);return V,F,cl
def build(sc):
    ob=bpy.data.objects
    wet=mat('shore_sand',(.060,.052,.045),.34);bump(wet,11,.55,.03,(1,1.8,1));n=60;X=np.linspace(-60,60,n);Yy=np.r_[np.linspace(30,2,20),np.linspace(1.5,-8,40),[-40]];VV=[(x,y,float(sand(y))) for y in Yy for x in X];FF=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(Yy)-1) for j in range(n-1)];mesh('r_sand',VV,FF,wet)
    sea=mat('r_sea',(.006,.012,.016),.07);nt=sea.node_tree;nz=bump(sea,2.6,.6,.09,(.5,1.5,1));nz.noise_dimensions='4D';fcu(nt,f'nodes["{nz.name}"].inputs[1].default_value',0,np.arange(NF)*.016);so=mesh('r_sea',[(-80,-.19+.0,SEA),(80,-.19,SEA),(80,-120,SEA),(-80,-120,SEA)],[(0,1,2,3)],sea)
    foam=mat('r_foam',(.45,.50,.54),.8)
    for q,(y,wd) in enumerate(((-.17,.035),(-1.5,.022),(-3.4,.02))):
        x=np.linspace(-14,14,500);V=[];F=[]
        for a in x:yy=y+.10*math.sin(a*.8+q)+.05*math.sin(a*2.7+q*2)+.02*math.sin(a*9);ww=wd*(.2+.8*abs(math.sin(a*1.3+q*1.7)))*(1 if (math.sin(a*.9+q*2)>-.4 or q==0) else .05);V+=[(a,yy-ww,SEA+.006),(a,yy+ww,SEA+.006)]
        for i in range(len(x)-1):F.append((2*i,2*i+2,2*i+3,2*i+1))
        o=mesh('r_foam',V,F,foam);o.hide_render=True;fcu(o,'location',1,.10*np.sin(np.arange(NF)*.045+q))
    # bell post: two timbers, a beam, a ship's bell, the rope
    wd=mat('r_wood',(.050,.036,.026),.8);bump(wd,14,.8,.01,(4,4,.4));x0,y0=ROPE
    slab('r_post',(x0+.34,y0-.09,-.3),(x0+.52,y0+.09,3.0),wd);slab('r_beam',(x0-.35,y0-.07,2.86),(x0+.70,y0+.07,3.0),wd)
    from supprops_lathe import lathe
    bz=mat('r_bell',(.50,.31,.12),.32,Metallic=1.);e=bpy.data.objects.new('r_bellpivot',None);sc.collection.objects.link(e);e.location=(x0-.12,y0,2.84);b=lathe('r_bellbody',[(0,-.02),(.05,-.02),(.085,-.07),(.10,-.16),(.115,-.24),(.155,-.30),(.15,-.31),(.10,-.24),(.085,-.15),(0,-.05)],bz);b.parent=e
    pull=np.load('/root/r/pull.npy');fcu(e,'rotation_euler',1,.55*(np.interp(np.arange(NF)-4,np.arange(NF),pull)-.5))
    rp=mat('r_rope',(.17,.115,.060),.95);twist(rp);bpy.ops.mesh.primitive_cylinder_add(radius=.0105,depth=2.05,location=(x0,y0,0),vertices=20);o=bpy.context.object;o.name='r_rope';o.data.materials.append(rp);fcu(o,'location',2,1.86-.21*pull)
    # lantern on the post: Pryce's light
    lamp=em('r_flame',(1,.50,.16),38);ir=mat('r_iron',(.03,.03,.03),.5,Metallic=.8)
    def lantern(nm,p):
        e=bpy.data.objects.new(nm,None);sc.collection.objects.link(e);e.location=p
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.030,segments=16,ring_count=10);f=bpy.context.object;f.scale=(.8,.8,1.5);f.data.materials.append(lamp);f.parent=e;f.name=nm+'_f'
        for z,r,h in((-.09,.06,.02),(.09,.06,.02),(.12,.035,.05)):bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(0,0,z),vertices=20);c=bpy.context.object;c.data.materials.append(ir);c.parent=e;c.name=nm+'_i'
        for a in range(4):bpy.ops.mesh.primitive_cylinder_add(radius=.004,depth=.18,location=(.052*math.cos(a*math.pi/2+.8),.052*math.sin(a*math.pi/2+.8),0),vertices=6);c=bpy.context.object;c.data.materials.append(ir);c.parent=e;c.name=nm+'_i'
        return e
    lantern('r_lampP',(x0+.30,y0-.12,1.78))
    fl=1+.05*np.sin(np.arange(NF)*.9)+.04*np.sin(np.arange(NF)*2.1)
    light('POINT','R_lampP',(x0+.28,y0-.16,1.78),None,1,(1,.60,.28),.06,en=26*fl*inseg('C')+5*inseg('F'))
    # travellers
    V,F,cl=travellers(sc);nh=Matrix.Identity(4);rng=np.random.default_rng(8);D0,D1=SEG['D'];E0,E1=SEG['E'];f=np.arange(NF);hat=lathe('r_hat',[(0,.16),(.08,.155),(.095,.08),(.10,.035),(.19,.02),(.19,.012),(.09,.012),(0,.02)],cl);hat.hide_render=True
    metas=[]
    for v in range(2):
        me=bpy.data.meshes.new(f'trav{v}');me.from_pydata(V[0].tolist(),[],F);me.materials.append(cl);o=bpy.data.objects.new(f'r_travsrc{v}',me);sc.collection.objects.link(o);o.shape_key_add(name='b')
        for k in range(8):kb=o.shape_key_add(name=f'k{k}');kb.data.foreach_set('co',V[k].ravel())
        for k in range(8):
            x=((f*1.0+v*4*4)/4.)%8;d=np.minimum(np.abs(x-k),8-np.abs(x-k));fcu(me.shape_keys,f'key_blocks["k{k}"].value',0,np.clip(1-d,0,1))
        metas.append(o)
    for i in range(11):
        v=i%2;o=metas[v] if i<2 else bpy.data.objects.new(f'r_trav{i}',metas[v].data)
        if i>1:sc.collection.objects.link(o)
        s=[.96,1.02,.90,.98,.86,1.0,.93,.97,.88,1.01,.74][i]                 # the last and smallest is Bess
        # D: they walk toward the water and one after another they turn round; E: they come home up the sand
        x0_=-5.0+i*.95+rng.normal()*.12;y0_=-9.5-1.5*math.sin(i*.9);tn=D0+6+i*4.2;u=np.clip((f-tn)/16,0,1);u=u*u*(3-2*u);sp=.030
        yD=np.cumsum(np.where(f>=D0,-sp*np.cos(np.pi*u),0))+y0_;hd=np.pi*u
        xE=-4.3+.50*i+rng.normal()*.15;yE=-7.2+1.1*math.sin(i*1.7)-(2.2 if i==10 else 0)+np.cumsum(np.where(f>=E0,sp*.95,0));E=f>=E0
        x=np.where(E,xE,x0_);y=np.where(E,yE,yD);h=np.where(E,np.pi+.10*math.sin(i),hd);zz=np.maximum(SEA-.16,sand(y)*.16)-.0
        zz=np.where(E,np.maximum(sand(y),-.30),-.16);o.scale=(s,)*3
        for a,c in enumerate((x,y,zz)):fcu(o,'location',a,c)
        fcu(o,'rotation_euler',2,h);show(o,'D','E')
        hh=bpy.data.objects.new(f'r_hat{i}',hat.data);sc.collection.objects.link(hh);hh.parent=o;hh.location=(.0,-.045,1.745);show(hh,'D','E')
        l=lantern(f'r_lan{i}',(0,0,0));side=-1 if i%3 else 1;sw=.05*np.sin(f*.2+i)
        fcu(l,'location',0,x+(np.cos(h)*(-.30*side)+np.sin(h)*.30)*s);fcu(l,'location',1,y+(np.sin(h)*(-.30*side)-np.cos(h)*.30)*s);fcu(l,'location',2,zz+.92*s+sw*.3)
        for c in l.children:show(c,'D','E')
        L=light('POINT',f'R_lan{i}',(0,0,0),None,1,(1,.56,.24),.05,en=16*fl*inseg('D','E'));L.parent=l;L.location=(0,0,.0)
    # the two of them, once the water has them: two amber lights
    for j in(0,1):
        m=glow(f'r_glow{j}',(1,.40,.07),3.2);V2=[(math.cos(t),math.sin(t)*1.,0) for t in np.linspace(0,2*np.pi,48,endpoint=False)];o=mesh(f'r_light{j}',V2,[tuple(range(48))],m,);f0=D0
        xD=-4.6+j*1.0+(f-D0)*.085;yD=-6.3+.35*np.sin((f-D0)*.05+j*2)-j*.6;xE=1.9+j*.85+.15*np.sin(f*.03+j);yE=-6.6-np.cumsum(np.where(f>=E0,.012,0))-j*.5
        xB=-.34+j*.68+0*f;yB=-4.2-j*.3-np.cumsum(np.where(f>=SEG['B'][0],.02,0));x=np.where(inseg('B'),xB,np.where(inseg('D'),xD,xE));y=np.where(inseg('B'),yB,np.where(inseg('D'),yD,yE))
        k=np.where(inseg('B'),np.clip((f-SEG['B'][0]-34)/40,0,1),np.where(inseg('E'),1-np.clip((f-E0-70)/62,0,1)*.9,1.))*(1+.08*np.sin(f*.17+j));fcu(o,'location',0,x);fcu(o,'location',1,y);fcu(o,'location',2,0*f+SEA+.02)
        for a in(0,1):fcu(o,'scale',a,np.maximum(k,.001)*(.60 if a==0 else .85))
        show(o,'B','D','E');light('POINT',f'R_glow{j}',(0,0,0),None,1,(1,.52,.18),.25,en=22*k*inseg('B','D','E')).parent=o;bpy.data.objects[f'R_glow{j}'].location=(0,0,.35)
    # light of the night, and of the morning
    light('AREA','R_moon',(-3,-7,6),(0,0,1),1,(.45,.62,1.),3.,en=260*inseg('A')+220*inseg('B')+150*inseg('C'));light('AREA','R_back',(1.5,6,3.5),(0,0,1.2),1,(.50,.66,1.),2.,en=170*inseg('A')+0*inseg('B'));light('AREA','R_rimB',(-2.2,1.6,2.6),(0,-1.4,1.),1,(.50,.66,1.),1.2,en=60*inseg('B'))
    light('AREA','R_faceA',(-.7,-1.5,1.9),(0,.4,1.5),1,(1,.72,.46),.7,en=17.*inseg('A'));light('AREA','R_faceB',(.2,-5.5,1.4),(0,-1,1.0),1,(.50,.68,1.),2.,en=140*inseg('B'));light('AREA','R_keyC',(x0-.9,y0-1.3,2.1),(x0,y0+.4,1.6),1,(1,.66,.38),.5,en=15*inseg('C'));light('AREA','R_rimC',(x0+1.3,y0+2.,2.6),(x0,y0+.4,1.6),1,(.48,.66,1.),.8,en=75*inseg('C'))
    light('AREA','R_fogD',(0,-16,7),(0,-9,0),1,(.45,.62,1.),6.,en=620*inseg('D')+420*inseg('E'));light('AREA','R_dawn',(2,-24,5),(4,0,1),1,(1,.60,.42),9.,en=2600*inseg('F'));bpy.data.objects['R_dawn'].visible_glossy=False;bpy.data.objects['R_faceB'].visible_glossy=False;light('AREA','R_dawnfill',(4,9,7),(4,0,1),1,(.55,.68,1.),8.,en=420*inseg('F'))
    # sky: fog at night, a low band of light at dawn
    w=bpy.data.worlds.new('r');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],sp.inputs[0]);rs=[]
    for cs in(((0,(.050,.072,.098)),(.10,(.040,.060,.086)),(.5,(.010,.016,.028))),((0,(1.15,.50,.24)),(.07,(.85,.40,.28)),(.22,(.34,.30,.42)),(.6,(.09,.14,.27)))):
        r=t.nodes.new('ShaderNodeValToRGB')
        for q,(po,c) in enumerate(cs):x=r.color_ramp.elements[q] if q<2 else r.color_ramp.elements.new(po);x.position=po;x.color=(*c,1)
        t.links.new(sp.outputs[2],r.inputs[0]);rs.append(r)
    mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';t.links.new(rs[0].outputs[0],mx.inputs[6]);t.links.new(rs[1].outputs[0],mx.inputs[7]);t.links.new(mx.outputs[2],bg.inputs[0]);fcu(t,f'nodes["{mx.name}"].inputs[0].default_value',0,inseg('F').astype(float),interp='CONSTANT');bg.inputs[1].default_value=1.
    # who is there when
    for o in ob:
        if o.name.startswith('w2_') or o.name.startswith('i3_'):
            if not o.hide_render:show(o,'A','B')
        elif o.name.startswith('p4_') and not o.hide_render:show(o,'C','F')
        elif o.name.startswith(('r_post','r_beam','r_bell','r_rope','r_lampP')) and o.type=='MESH':show(o,'C','F')
def fog(sc):
    """depth fog laid over the finished picture (cheap, no volume), and a soft halo round every flame"""
    f=np.arange(NF);sc.view_layers[0].use_pass_mist=True;m=sc.world.mist_settings;m.falloff='LINEAR';m.start=1.5;m.depth=26.
    g=bpy.data.node_groups.new('fog','CompositorNodeTree');g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');N=g.nodes;L=g.links;rl=N.new('CompositorNodeRLayers');out=N.new('NodeGroupOutput')
    mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(rl.outputs['Mist'],mu.inputs[0]);cap=np.where(inseg('F'),.26,np.where(inseg('A','B'),.80,np.where(inseg('C'),.72,.86)));fcu(g,f'nodes["{mu.name}"].inputs[1].default_value',0,cap,interp='CONSTANT')
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(mu.outputs[0],mx.inputs[0]);L.new(rl.outputs['Image'],mx.inputs[6])
    for i in range(3):fcu(g,f'nodes["{mx.name}"].inputs[7].default_value',i,np.where(inseg('F'),(.72,.40,.28)[i],(.045,.064,.088)[i]),interp='CONSTANT')
    gl=N.new('CompositorNodeGlare')
    for k,v in(('Type','Fog Glow'),('Threshold',1.2),('Strength',.45),('Size',.45),('Quality','Medium')):
        try:gl.inputs[k].default_value=v
        except Exception as e:print('glare',k,e)
    L.new(mx.outputs[2],gl.inputs[0]);L.new(gl.outputs[0],out.inputs[0]);sc.compositing_node_group=g;sc.render.use_compositing=True
