"""Inspector Pryce: the coat, hands and skeleton of our tall body with another man's head (our own Will C design, aged and greyed). -> p4p_actor.blend, rig p4p_rig.npz"""
import bpy,numpy as np,shutil,sys
from mathutils import Matrix,Vector
bpy.ops.wm.open_mainfile(filepath='/root/s2/w2h_actor.blend');sc=bpy.context.scene;ob=bpy.data.objects
Z=np.load('w2h_rig.npz');EY=Z['dr'][[list(Z['dn']).index(k) for k in('eye.L','eye.R')]][:,:3,3];print('eyes',EY.round(3))
def co(o,key='co'):
    d=(o.data.shape_keys.key_blocks[0].data if o.data.shape_keys else o.data.vertices);q=np.zeros(len(d)*3);d.foreach_get('co',q);return q.reshape(-1,3)
b=ob['w2_body'];q=co(b);used=np.zeros(len(q),bool);used[[i for p in b.data.polygons for i in p.vertices]]=True;mi=[m.name for m in b.data.materials];print('body faces above 1.7',sum(q[list(p.vertices)][:,2].mean()>1.70 for p in b.data.polygons),'top used',q[used][:,2].max())
for n in('orig_head','will_hair','will_hairline','will_undercoat','collider','laybody'):
    if n in ob:bpy.data.objects.remove(ob[n])
have=set(ob)
with bpy.data.libraries.load('/tmp/w3_packed.blend') as(a,c):c.objects=['w3_body','beard','brows','hair0','lash']
new=[o for o in ob if o not in have]
for o in new:
    if o.name.startswith(('w3_body','beard','brows','hair0','lash')):sc.collection.objects.link(o)
h=ob['w3_body'];P=co(h);M=np.array(h.matrix_world);print('matrix',M.round(3).tolist())
me=h.data;ef=[p for p in me.polygons if 'iris' in me.materials[p.material_index].name];ip=np.array(sorted({i for p in ef for i in p.vertices}));E=P[ip];eL,eR=E[E[:,0]>0].mean(0),E[E[:,0]<0].mean(0);print('w3 irises',eL.round(3),eR.round(3),'span',eL[0]-eR[0])
s=float(sys.argv[1]) if len(sys.argv)>1 else 1.075;c3=(eL+eR)/2;c2=EY.mean(0)+np.array([0,-.005,-.006]);f=lambda q:(q-c3)*s+c2
# keep the head and neck only
import bmesh
zc=1.52;bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();kill=[v for v in bm.verts if P[v.index][2]<zc or abs(P[v.index][0])>.16];bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(me);bm.free()
for k in me.shape_keys.key_blocks:
    a=np.zeros(len(k.data)*3);k.data.foreach_get('co',a);k.data.foreach_set('co',f(a.reshape(-1,3)).ravel())
P=co(h);me.vertices.foreach_set('co',P.ravel());me.update();h.matrix_world=Matrix.Identity(4);h.parent=None
for m in list(h.modifiers):
    if m.type=='ARMATURE':h.modifiers.remove(m)
A=ob['w2_actor'];h.vertex_groups.clear();hz=Z['dr'][list(Z['dn']).index('DEF-spine.006')][2,3];u=np.clip((P[:,2]-(hz-.065))/.06,0,1);u=u*u*(3-2*u)
for g,w in(('DEF-spine.006',u),('DEF-spine.005',1-u)):
    v=h.vertex_groups.new(name=g)
    for i in np.nonzero(w>.003)[0]:v.add([int(i)],float(w[i]),'REPLACE')
m=h.modifiers.new('actor','ARMATURE');m.object=A;m.use_deform_preserve_volume=True;h.modifiers.move(len(h.modifiers)-1,0)
for m in h.modifiers:
    if m.type=='SUBSURF':m.levels=0;m.render_levels=2;m.show_render=True
h.name='orig_head';h['gazeL']=[0.,0.,0.];h['gazeR']=[0.,0.,0.]
for n in('beard','brows','hair0','lash'):
    o=ob[n];q=np.zeros(len(o.data.points)*3,np.float32);o.data.position_data.foreach_get('vector',q);W=np.array(o.matrix_world);q=q.reshape(-1,3)@W[:3,:3].T+W[:3,3];o.parent=None;o.matrix_world=Matrix.Identity(4);o.data.position_data.foreach_set('vector',f(q).astype(np.float32).ravel());r=o.data.attributes.get('radius')
    if r:
        a=np.zeros(len(r.data),np.float32);r.data.foreach_get('value',a);r.data.foreach_set('value',a*s)
    o.name=dict(beard='pbeard',brows='pbrow',hair0='phair',lash='plash')[n]
# the body's own head goes
Q=co(b);bm=bmesh.new();bm.from_mesh(b.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v in bm.verts if Q[v.index][2]>1.715 and abs(Q[v.index][0])<.2],context='VERTS');bm.to_mesh(b.data);bm.free()
# --- his clothes: charcoal, black, grey; nothing of Will's blue
def tint(names,val,sat,hue=.5,col=None):
    for m in bpy.data.materials:
        if m.name.split('.')[0] in names and m.use_nodes:
            t=m.node_tree
            for p in [x for x in t.nodes if x.type=='BSDF_PRINCIPLED']:
                i=p.inputs['Base Color']
                if col:
                    for l in list(i.links):t.links.remove(l)
                    i.default_value=(*col,1);continue
                if i.links:
                    s_=i.links[0].from_socket;x=t.nodes.new('ShaderNodeHueSaturation');x.inputs['Hue'].default_value=hue;x.inputs['Saturation'].default_value=sat;x.inputs['Value'].default_value=val;t.links.new(s_,x.inputs['Color']);t.links.new(x.outputs[0],i)
                else:i.default_value=(*[c*val for c in i.default_value[:3]],1)
tint(('navywool7',),1.25,.12);tint(('burgundy7',),.35,.10);tint(('tweedvest',),.75,.25);tint(('suiting7',),.8,.3);tint(('oldbrass',),.25,.2)
def hairmat(name,src,rough=.42):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeHairInfo');r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*src[0],1);r.color_ramp.elements[1].color=(*src[1],1);e=r.color_ramp.elements.new(.55);e.color=(*src[2],1);t.links.new(i.outputs['Random'],r.inputs[0]);t.links.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.3;return m
G=hairmat('grey_hair',((.055,.050,.046),(.52,.50,.47),(.19,.18,.17)));B=hairmat('grey_beard',((.07,.060,.052),(.62,.60,.57),(.27,.25,.235)));W_=hairmat('grey_brow',((.05,.045,.04),(.30,.29,.27),(.11,.10,.095)))
for n,m in(('phair',G),('pbeard',B),('pbrow',W_)):c=ob[n].data;c.materials.clear();c.materials.append(m)
for m in bpy.data.materials:
    if m.name.startswith('w3_Face') and m.use_nodes:print('face material ok',m.name)
for o in list(ob):
    if o.name.startswith('w2_'):o.name='p4_'+o.name[3:]
for D_ in(bpy.data.materials,):
    for m in D_:
        if m.name.startswith('w2_'):m.name='p4_'+m.name[3:]
shutil.copy('w2h_rig.npz','p4p_rig.npz');bpy.data.orphans_purge(do_recursive=True)
try:bpy.ops.file.pack_all()
except Exception as e:print('pack',e)
bpy.ops.wm.save_as_mainfile(filepath='/root/s2/p4p_actor.blend')
# a look at him, dressed
for x in bpy.data.lights:pass
def area(p,t,e,s,c):d=bpy.data.lights.new('a','AREA');d.size=s;d.energy=e;d.color=c;o=bpy.data.objects.new('a',d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for o in list(ob):
    if o.type in('LIGHT','CAMERA'):bpy.data.objects.remove(o)
hc=Vector(c2);area(hc+Vector((.9,-1.0,.5)),hc,28,.6,(1,.85,.7));area(hc+Vector((-1.,-.6,.2)),hc,10,.8,(.6,.75,1));area(hc+Vector((-.5,1.1,.6)),hc,22,.5,(.7,.85,1))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.03,.035,.045,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=70;cam.data.sensor_width=36
sys.path[:0]=['/root/s2'];import film;film.settings(sc,560,700,12,False);sc.render.threads_mode='FIXED';sc.render.threads=3
for k,(d,z) in enumerate((((.25,-1.9,.0),-.07),((1.5,-1.3,.02),-.07))):
    p=hc+Vector(d);cam.location=p;cam.rotation_euler=(hc+Vector((0,.03,z))-p).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'/tmp/pr{k}.png';bpy.ops.render.render(write_still=True)
