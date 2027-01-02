"""Story props that belong to the people and the set (reusable): Ina's wedding ring on her RIGHT ring finger (until shot 8p, then left) and the painted word on the salt jar."""
import bpy,math,numpy as np
from mathutils import Vector as V,Matrix as M
def mat(n,c,met,ro):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=ro;return m
def wedding_ring(who='i3',side='R',at=.019):
    """the band follows the real outline of the finger, found by rays from the bone outwards, so it lies on the skin all round"""
    from mathutils.bvhtree import BVHTree
    b=bpy.data.objects[who+'_body'];a=[m.object for m in b.modifiers if m.type=='ARMATURE'][0];sub=[m for m in b.modifiers if m.type=='SUBSURF'];old=[m.levels for m in sub]
    dep=bpy.context.evaluated_depsgraph_get
    for m in sub:m.levels=0
    bpy.context.view_layer.update();e=b.evaluated_get(dep());me=e.to_mesh();Q=np.array([e.matrix_world@v.co for v in me.vertices]);e.to_mesh_clear()
    gi={j:b.vertex_groups[f'DEF-f_ring.0{j}.{side}'].index for j in(1,2)};wt={j:np.zeros(len(Q)) for j in gi}
    for v in b.data.vertices:
        for g in v.groups:
            for j in gi:
                if g.group==gi[j]:wt[j][v.index]=g.weight
    joint=Q[(wt[1]>.25)&(wt[2]>.25)].mean(0);root=Q[wt[1]>.75];k=np.linalg.norm(root-joint,axis=1);x=joint-root[k<.030].mean(0);x/=np.linalg.norm(x)     # finger line from its own skin (the bones of this rig lie beside it)
    for m in sub:m.levels=2
    bpy.context.view_layer.update();e=b.evaluated_get(dep());me=e.to_mesh();W=e.matrix_world.copy();T=BVHTree.FromPolygons([W@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);e.to_mesh_clear()
    p=a.pose.bones[f'DEF-f_ring.01.{side}'];x=V(x).normalized();c=V(joint)-x*at;u=x.orthogonal().normalized();v=x.cross(u);n=72
    for _ in range(2):      # twice: the second time from the middle of the finger
        r=[]
        for i in range(n):
            d=u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n);q=T.ray_cast(c,d,.03);r.append(q[3] if q[3] else np.nan)
        r=np.array(r,float);r0=r.copy();r[np.isnan(r)|(r>.0135)]=np.nanmedian(r);off=sum(((u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n))*float(r[i]) for i in range(n)),V())/n;c=c+off if _==0 else c
    f=np.fft.rfft(r);f[6:]=0;r=np.maximum(np.fft.irfft(f,n),np.minimum(r,np.fft.irfft(f,n)+.0012))+.0002;print('RING rays hit',int(np.isfinite(r0).sum()),'radius mm',(r.min()*1e3).round(1),(r.max()*1e3).round(1))
    P=[];F=[];m=12;hw,th=.0026,.0011
    for i in range(n):
        d=u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n)
        for j in range(m):w=2*math.pi*j/m;P.append(c+d*float(r[i]+th*.35+th*math.cos(w))+x*(hw*math.sin(w)))
    for i in range(n):
        for j in range(m):F.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
    k=bpy.data.meshes.new('wed');k.from_pydata([q-c for q in P],[],F);k.materials.append(mat('wedding_gold',(.95,.64,.24),1,.16))
    for q in k.polygons:q.use_smooth=True
    o=bpy.data.objects.new(who+'_wedding',k);bpy.context.scene.collection.objects.link(o);o.parent=a;o.parent_type='BONE';o.parent_bone=p.name;bpy.context.view_layer.update();o.matrix_world=M.Translation(c)
    for m_,l in zip(sub,old):m_.levels=l
    return o
def salt_label(face=(.30,-.24),z=.787):
    s=bpy.data.objects['salt'];b=[s.matrix_world@V(c) for c in s.bound_box];c=sum(b,V())/8;R=(max(v.x for v in b)-min(v.x for v in b))/2
    bpy.ops.object.text_add();o=bpy.context.object;o.data.body='SALT';o.data.font=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf');o.data.size=.030;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.space_character=1.12;o.data.resolution_u=8;bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.name='salt_word'
    import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.003],cuts=3,use_grid_fill=True);bm.to_mesh(o.data)
    a0=math.atan2(face[1],face[0])
    for v in o.data.vertices:an=a0+v.co.x/R;h=v.co.y;v.co=(c.x+math.cos(an)*(R+.004),c.y+math.sin(an)*(R+.004),z+h)
    o.data.update();w=o.modifiers.new('w','SHRINKWRAP');w.target=s;w.wrap_method='PROJECT' if 0 else 'NEAREST_SURFACEPOINT';w.wrap_mode='ABOVE_SURFACE';w.offset=.0006;o.data.materials.append(mat('salt_paint',(.035,.022,.016),0,.6));return o
