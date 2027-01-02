"""The outside of the cottage: whitewashed front, thatch, chimney, path, marker poles, sea, bare wet footprints coming up from the water. One permanent world for every scene that goes outdoors."""
import bpy,math,numpy as np
from mathutils import Vector
from drive import fcu
M=lambda n:bpy.data.materials[n]
def mat(n,c,r=.6,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
    for a,b in k.items():p.inputs[a.replace('_',' ')].default_value=b
    return m
def bump(m,scale,st,dist=.02,stretch=(1,1,1)):
    t=m.node_tree;N=t.nodes;c=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=6;b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=dist;L=t.links;L.new(c.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],n.inputs['Vector']);L.new(n.outputs[0],b.inputs['Height']);L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal']);return n
def mesh(n,v,f,m):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,x)) for x in v],[],f);me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o
def slab(n,a,b,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(x+y)/2 for x,y in zip(a,b)],scale=[y-x for x,y in zip(a,b)]);o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
def disc(cx,cy,rx,ry,n=20,a=0.):
    t=np.linspace(0,2*np.pi,n,endpoint=False);x,y=rx*np.cos(t),ry*np.sin(t);return np.c_[cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a)]
def footprint(side):   # bare left/right foot about 23 cm long, toes toward +y
    s=1 if side=='Left' else -1;P=[disc(0,.03,.030,.036),disc(-.014*s,.10,.020,.060),disc(.0,.165,.043,.036,a=-.25*s)]
    for i,(x,y,r) in enumerate(((.030,.222,.0145),(.010,.229,.0105),(-.009,.224,.0095),(-.025,.214,.0088),(-.038,.200,.0080))):P.append(disc(x*s,y,r,r*1.25,12))
    return P
def build(sc,NF,SHOTS):
    def shown(o,names):fcu(o,'hide_render',0,[0. if next((s[0] for s in SHOTS if s[1]<=f<s[2]),SHOTS[-1][0]) in names else 1. for f in range(NF)],interp='CONSTANT')
    pl=M('plaster');th=mat('thatch',(.16,.115,.06),.95);bump(th,16,1.,.10,(5,.6,.6));sl=M('flag')
    for a,b in(((-4.6,2.40,-.12),(-2.6,2.64,2.6)),((2.6,2.40,-.12),(4.4,2.64,2.6)),((-2.6,2.41,-.13),(-.03,2.64,-.04)),((1.25,2.41,-.13),(2.6,2.64,-.04))):slab('ext_wall',a,b,pl)
    r0,r1=(3.02,2.50),(-.45,4.75);n=56;V=[];F=[];rng=np.random.default_rng(3)
    for k,(dz) in enumerate((0,.24)):
        for j in range(9):
            for i in range(n+1):u=j/8;V.append((-4.9+9.6*i/n,r0[0]*(1-u)+r1[0]*u,r0[1]*(1-u)+r1[1]*u+dz*(1 if 0<j else .8)+rng.normal()*.012*(k)))
    w=n+1
    for k in(0,1):
        for j in range(8):
            for i in range(n):q=k*9*w+j*w+i;F.append((q,q+1,q+w+1,q+w))
    for i in range(n):F.append((i,i+1,9*w+i+1,9*w+i))
    o=mesh('ext_thatch',V,F,th)
    slab('ext_chimney',(-2.75,-.35,2.6),(-2.05,.35,5.55),sl);slab('ext_pot',(-2.56,-.14,5.55),(-2.26,.14,5.95),mat('pot',(.22,.09,.05),.8))
    for x0,x1 in((-1.80,-1.70),(-.80,-.70)):slab('ext_frame',(x0,2.62,.88),(x1,2.68,1.84),M('oakZ'))
    slab('ext_frame',(-1.8,2.62,1.80),(-.7,2.68,1.88),M('oakX'));slab('ext_cross',(-1.265,2.52,.95),(-1.235,2.56,1.80),M('oakZ'));slab('ext_cross',(-1.68,2.52,1.35),(-.82,2.56,1.38),M('oakX'))
    # path of trodden sand and stones that leads straight down to the water; the road leaves to the right
    sand=mat('sand',(.10,.082,.060),.42);bump(sand,9,.9,.03);V=[];F=[]
    for i in range(41):
        y=3.15+i*.45;c=.55-.012*(y-3)**1.5;h=.55+.10*math.sin(i*1.3)
        for k in(-1,1):V.append((c+k*h,y,-.112))
    for i in range(40):F.append((2*i,2*i+1,2*i+3,2*i+2))
    mesh('ext_path',V,F,sand)
    big=mat('shore',(.055,.050,.045),.55);bump(big,5,.8,.05);mesh('ext_shore',[(-90,2.7,-.122),(90,2.7,-.122),(90,34,-.122),(-90,34,-.122)],[(0,1,2,3)],big)
    sea=mat('sea',(.010,.022,.034),.10);bump(sea,3.2,.55,.10,(.35,1.6,1));so=mesh('ext_sea',[(-120,13.2,-.105),(120,13.2,-.105),(120,110,-.105),(-120,110,-.105)],[(0,1,2,3)],sea)
    foam=mat('foam',(.55,.62,.68),.7);V=[];F=[];x=np.linspace(-22,22,221)
    for q,(y,wd) in enumerate(((13.15,.16),(14.6,.07),(16.9,.06))):
        for i,a in enumerate(x):yy=y+.22*math.sin(a*.55+q)+.09*math.sin(a*1.9+q*2)+.03*math.sin(a*5.1);ww=wd*(.35+.65*abs(math.sin(a*.8+q*1.7)));V+=[(a,yy-ww,-.098),(a,yy+ww,-.098)]
        for i in range(len(x)-1):b=q*2*len(x)+2*i;F.append((b,b+2,b+3,b+1))
    mesh('ext_foam',V,F,foam)
    for i,(x_,y) in enumerate(((-2.4,8.2),(-2.9,12.6),(-3.6,18.5),(-4.4,27.),(-5.,38.))):
        bpy.ops.mesh.primitive_cylinder_add(radius=.035,depth=2.3,location=(x_,y,1.0),rotation=(.03*math.sin(i*2),.05*math.cos(i*3),0),vertices=10);bpy.context.object.data.materials.append(M('log'));bpy.context.object.name='ext_pole'
    # night sky with a paler band of mist over the water
    sk=bpy.data.materials.new('sky_far');sk.use_nodes=True;t=sk.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');g=t.nodes.new('ShaderNodeValToRGB');c=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=45;nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.05;ad=t.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.20;L=t.links
    L.new(c.outputs['Object'],sp.inputs[0]);L.new(sp.outputs[2],mr.inputs[0]);L.new(c.outputs['Object'],nz.inputs['Vector']);L.new(nz.outputs[0],ad.inputs[0]);L.new(mr.outputs[0],ad.inputs[2]);L.new(ad.outputs[0],g.inputs[0]);L.new(g.outputs[0],e.inputs[0]);L.new(e.outputs[0],out.inputs[0]);r=g.color_ramp;r.elements[0].position=.08;r.elements[0].color=(.085,.12,.16,1);r.elements[1].position=.75;r.elements[1].color=(.008,.013,.026,1);e.inputs[1].default_value=1.
    sky=mesh('ext_sky',[(-160,108,-2),(160,108,-2),(160,108,70),(-160,108,70)],[(0,1,2,3)],sk)
    old=bpy.data.objects['sky'];shown(old,[s[0] for s in SHOTS if s[0]!='prints'])
    # bare wet footprints, from the water to the door
    wet=mat('wetprint',(.012,.013,.015),.04,Specular_IOR_Level=.8);V=[];F=[];y=12.9;i=0
    while y>2.45:
        s='Right' if i%2 else 'Left';c=.55-.012*max(y-3,0)**1.5 if y>3 else .57;a=math.pi+.10*(1 if s=='Left' else -1)*-1+math.atan(-.018*max(y-3,0)**.5);z=.003 if y<3.2 else -.108
        for P in footprint(s):
            P=P*1.04;x_=c+(.085 if s=='Left' else -.085)+P[:,0]*math.cos(a)-P[:,1]*math.sin(a);y_=y+P[:,0]*math.sin(a)+P[:,1]*math.cos(a);b=len(V);V+=[(p,q,z) for p,q in zip(x_,y_)];F.append(tuple(range(b,b+len(P))))
        y-=.44;i+=1
    po=mesh('ext_prints',V,F,wet);shown(po,('prints',))
    ink(NF)
    for x in bpy.data.objects:      # nobody stands at the door until the knock
        if x.name.startswith('i3_') and not x.hide_render:shown(x,[s[0] for s in SHOTS if s[0] not in('outside','ledger','write','knock','prints')])
    # more rain in front of the camera outside
    rn=bpy.data.objects['rain']
    o=rn.copy();o.animation_data_clear();sc.collection.objects.link(o);o.location=(rn.location.x-1.8,rn.location.y+2.2,0);fcu(o,'location',2,-(np.arange(NF)*.31%3.),interp='CONSTANT');shown(o,('outside',))
def soak(pre):   # rain-soaked: cloth darker and glossier, wet sheen on skin and hair; materials are copied, the dry ones stay as they were
    done={}
    for o in bpy.data.objects:
        if not o.name.startswith(pre) or not getattr(o.data,'materials',None):continue
        for i,m in enumerate(o.data.materials):
            if not m or not m.use_nodes:continue
            if m.name in done:o.data.materials[i]=done[m.name];continue
            c=m.copy();c.name='wet_'+m.name;done[m.name]=c;t=c.node_tree;skin=any(k in (o.name+m.name).lower() for k in('body','head','skin'));hair=o.type=='CURVES' or 'hair' in o.name.lower()
            for p in [x for x in t.nodes if x.type=='BSDF_PRINCIPLED']:
                b=p.inputs['Base Color']
                if not skin:
                    k=.62 if not hair else .55
                    if b.links:
                        s=b.links[0].from_socket;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=k;h.inputs['Saturation'].default_value=1.08;t.links.new(s,h.inputs['Color']);t.links.new(h.outputs[0],b)
                    else:b.default_value=(*[x*k for x in b.default_value[:3]],1)
                p.inputs['Coat Weight'].default_value=.30 if skin else (.12 if not hair else .30);p.inputs['Coat Roughness'].default_value=.28 if skin else .42
            o.data.materials[i]=c
    print('SOAK',list(done))
def ink(NF):   # the words he writes appear under the nib and stay
    p=np.load('/root/s1/props.npz');on,x,y=p['on'],p['wx'],p['wy'];m=M('ink')
    for f in range(0,NF-2,2):
        if on[f] and on[f+2]:
            a=[(x[g],y[g]) for g in(f,f+1,f+2)];V=[];w=.00045
            for q in a:V+=[(q[0]-w,q[1],.7912),(q[0]+w,q[1],.7912)]
            o=mesh('ink_new',V,[(0,1,3,2),(2,3,5,4)],m);fcu(o,'hide_render',0,(np.arange(NF)<f+2).astype(float),interp='CONSTANT')
def doorlight(area,fcu,on,door,NF):
    op=np.clip(door/door.max(),0,1)
    area('L_door',(.9,4.6,2.9),(.45,1.6,.7),1,1.3,1.6,(.33,.54,1.));area('L_rim',(-.9,4.3,2.3),(.7,3.05,1.35),1,.6,.8,(.45,.65,1.));area('L_facecool',(.95,2.95,2.05),(-.28,1.85,1.5),1,.7,.7,(.55,.72,1.));area('L_facewarm',(-1.25,.75,1.95),(-.28,1.85,1.52),1,.5,.5,(1,.62,.34));area('L_inawarm',(.05,1.75,1.90),(.70,3.05,1.42),1,.5,.5,(1,.70,.44));area('L_comefill',(-.35,-.9,2.0),(.55,1.6,1.3),1,.9,.9,(1,.76,.54));area('L_ringkey',(.95,1.15,1.95),(.22,2.32,1.05),1,.5,.5,(1,.72,.45));area('L_moon',(-5,12.5,7.5),(-.4,2.6,1.2),1,3.,3.,(.36,.52,1.));area('L_winglow',(-1.25,2.44,1.38),(-1.25,6,.4),1,.8,.8,(1,.60,.28));area('L_seaglow',(-1.5,30,7.),(.3,5,0),1,14.,3.,(.42,.58,1.));area('L_doorspill',(.62,2.3,1.95),(.55,6.,-.1),1,.7,.4,(1,.62,.32))
    E=dict(L_door=on(dict(open=110,ina_door=90,will_door=60,comes_in=110,cross=0,ring=60))*np.maximum(op,.25),L_rim=on(dict(open=45,ina_door=42,comes_in=35)),L_facecool=on(dict(will_door=13)),L_facewarm=on(dict(will_door=9)),L_inawarm=on(dict(open=5,ina_door=7.5)),L_comefill=on(dict(comes_in=13)),L_moon=on(dict(outside=420,prints=150)),L_ringkey=on(dict(ring=7,open=5)),L_winglow=on(dict(outside=34)),L_seaglow=on(dict(prints=900)),L_doorspill=on(dict(prints=16)))
    for n,e in E.items():fcu(bpy.data.objects[n].data,'energy',0,e,interp='CONSTANT' if n!='L_door' else 'LINEAR')
