import bpy,sys,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from math import pi,sin,cos
root=Path(__file__).resolve().parents[1]; kind=sys.argv[-1]; female=kind=='grabwoman'; out=root/'generated_drafts'; out.mkdir(exist_ok=True); random.seed(33)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(root/'characters'/'source'/('Ina_approved_source.glb' if female else 'Will_approved_source.glb')))
scene=bpy.context.scene; rig=next(o for o in scene.objects if o.type=='ARMATURE');body=next(o for o in scene.objects if o.type=='MESH' and len(o.data.vertices)>10000)
rig.animation_data_clear();rig.data.pose_position='REST';bpy.context.view_layer.update()
# Source mesh uses centimeters. New clothes use world meters, retain original weights.
coords=[body.matrix_world@v.co for v in body.data.vertices];kd=KDTree(len(coords));groups=[g.name for g in body.vertex_groups]
weights=[]
for v,c in zip(body.data.vertices,coords):
 kd.insert(c,v.index);weights.append([(groups[g.group],g.weight) for g in v.groups if g.weight>0.0001])
kd.balance()
B={b.name:rig.matrix_world@b.head_local for b in rig.data.bones}; h=max(c.z for c in coords); cx=B['Hips'].x; cy=B['Hips'].y
# Reversible source, independent display parts.
body.name='Source full body | original textured mesh'; body.hide_render=True;body.hide_set(True)
for o in list(scene.objects):
 if o.type=='MESH' and o!=body:o.hide_render=True;o.hide_set(True)
col=bpy.data.collections.new('1851 tailored wardrobe');scene.collection.children.link(col)
def mat(n,c,rough=.72,cloth=True,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=N.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if cloth:
  p.inputs['Sheen Weight'].default_value=.28;tc=N.new('ShaderNodeTexCoord');noi=N.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=180;noi.inputs['Detail'].default_value=3;L.new(tc.outputs['Generated'],noi.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*(x*.65 for x in c),1);r.color_ramp.elements[1].color=(*(x*1.30 for x in c),1);L.new(noi.outputs['Fac'],r.inputs['Fac']);L.new(r.outputs['Color'],p.inputs['Base Color']);b=N.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.005;L.new(noi.outputs['Fac'],b.inputs['Height']);L.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
navy=mat('Ink blue wool',(.023,.032,.051));vest=mat('Brown herringbone tweed',(.135,.074,.040));teal=mat('Deep juniper wool',(.024,.105,.101));ivory=mat('Cream linen',(.56,.43,.30));wine=mat('Oxblood silk',(.14,.028,.024),.53);brown=mat('Cinnamon shawl',(.24,.105,.047));edge=mat('Shawl woven edge',(.30,.16,.08));dark=mat('Charcoal wool trousers',(.046,.042,.039));leather=mat('Brown polished leather',(.047,.028,.019),.52,False);brass=mat('Antique brass',(.42,.21,.064),.34,False,.8)
def newmesh(n,vs,fs,ma,sub=1,thick=.003,weightmode='near'):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(ma)
 for p in me.polygons:p.use_smooth=True
 gg={}
 for v in me.vertices:
  if weightmode=='skirt':
   # skirt rig prototype hips and upper legs, independent cloth sim can replace this.
   w={'Hips':1.0} if v.co.z>.8*h*.65 else {'Hips':.45,'LeftUpLeg':.275,'RightUpLeg':.275}
  else:
   w={}
   for _,i,d in kd.find_n(v.co,4):
    f=1/(d+.006)**2
    for n,a in weights[i]:w[n]=w.get(n,0)+f*a
  su=sum(w.values())
  for n,a in w.items():
   if a/su<.008:continue
   if n not in gg:gg[n]=o.vertex_groups.new(name=n)
   gg[n].add([v.index],a/su,'REPLACE')
 a=o.modifiers.new('Original humanoid skeleton','ARMATURE');a.object=rig;a.use_deform_preserve_volume=True
 if sub:
  s=o.modifiers.new('Fabric smoothing','SUBSURF');s.levels=sub;s.render_levels=sub
 if thick:
  s=o.modifiers.new('Fabric thickness','SOLIDIFY');s.thickness=thick
 return o
def rings(n,rr,ma,gap=0,pleat=0,N=80,mode='near'):
 vs=[];fs=[]
 for j,(z,x,y,rx,ry) in enumerate(rr):
  for i in range(N):
   a=-pi/2+gap+(2*pi-2*gap)*i/(N-1 if gap else N);k=1+pleat*(.24+.76*j/(len(rr)-1))*cos(18*a)+pleat*.26*sin(9*a)
   vs.append((cx+x+rx*cos(a)*k,cy+y+ry*sin(a)*k,z))
 for j in range(len(rr)-1):
  for i in range(N-1 if gap else N):
   a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 return newmesh(n,vs,fs,ma,2,.004,mode)
def tube(n,rr,ma,N=36,sub=2):
 vs=[]; fs=[]
 for j,(p,rx,ry) in enumerate(rr):
  p=Vector(p);v=(Vector(rr[min(j+1,len(rr)-1)][0])-Vector(rr[max(0,j-1)][0])).normalized();a=Vector((0,1,0));a=(a-v*a.dot(v)).normalized();b=v.cross(a).normalized()
  for i in range(N):
   t=2*pi*i/N;sc=1+.025*cos(t*5+j*.8);vs.append(p+a*cos(t)*ry*sc+b*sin(t)*rx*sc)
 for j in range(len(rr)-1):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 return newmesh(n,vs,fs,ma,sub,.003)
def panel(n,pts,ma):return newmesh(n,pts,[tuple(range(len(pts)))],ma,0,.004)
def button(n,loc,r=.008):
 p=Vector(loc);vs=[];faces=[];N=16
 for z,rad in [(-.003,r*.85),(0,r),(.004,r*.78)]:
  for i in range(N):
   a=2*pi*i/N;vs.append(p+Vector((rad*cos(a),z,rad*sin(a))))
 for j in range(2):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;faces.append((a,b,b+N,a+N))
 faces.append(tuple(range(2*N,3*N)));return newmesh(n,vs,faces,brass,1,0)
# Keep actual head and hands via a non-destructive visibility mask (source preserved).
import bmesh
visible=body.copy();visible.data=body.data.copy();scene.collection.objects.link(visible);visible.name='Visible head neck and hands | original UVs';visible.hide_render=False;visible.hide_set(False)
cut_z=1.373 if female else 1.468
handdata=[]
for s in ('Left','Right'):
 w=B[s+'Hand'];el=B[s+'ForeArm'];d=(w-el).normalized();handdata.append((w,d))
def keep(c):
 if c.z>cut_z and (abs(c.x-cx)<.085 or c.z>cut_z+.04):return True
 for w,d in handdata:
  if (c-w).dot(d)>-.014 and (c-w).length<.23:return True
 return False
bm=bmesh.new();bm.from_mesh(visible.data);bm.verts.ensure_lookup_table();rem=[v for v in bm.verts if not (keep(visible.matrix_world@v.co) or (((visible.matrix_world@v.co).z>(1.21 if female else 1.30) and abs((visible.matrix_world@v.co).x-cx)>(.105 if female else .09)) or (abs((visible.matrix_world@v.co).x-cx)>(.17 if female else .19) and (visible.matrix_world@v.co).z>(.86 if female else .93)) or (not female and .54<(visible.matrix_world@v.co).z<.99)))];bmesh.ops.delete(bm,geom=rem,context='VERTS');bm.to_mesh(visible.data);bm.free();visible.data.update()
visible.name='Original upper body with fitted fabric underlayer'
visible.data.materials.append(teal if female else navy);visible.data.materials.append(dark)
for poly in visible.data.polygons:
 c=visible.matrix_world@poly.center
 if not keep(c):poly.material_index=2 if (not female and c.z<.99 and abs(c.x-cx)<.30) else 1
# Torso measurements were taken from each original in rest pose.
if female:
 rings('Fitted button-front dress bodice',[(.91,0,0,.164,.132),(1.00,0,0,.138,.100),(1.075,0,0,.142,.108),(1.17,0,-.006,.177,.159),(1.25,0,.002,.195,.144),(1.31,0,.006,.165,.105),(1.365,0,0,.071,.063),(1.38,0,0,.067,.061)],teal)
 rings('Full-length pleated wool skirt',[(1.01,0,0,.146,.108),(.96,0,0,.164,.129),(.85,0,0,.205,.161),(.67,0,.008,.237,.181),(.44,0,.01,.29,.217),(.20,0,.008,.324,.248),(.049,0,.007,.346,.261)],teal,pleat=.08,mode='skirt')
 # collar edge and button placket
 for s in (-1,1):
  panel('Cream collar '+str(s),[(cx+s*.013,cy-.068,1.384),(cx+s*.065,cy-.050,1.379),(cx+s*.096,cy-.095,1.342),(cx+s*.056,cy-.124,1.307),(cx+s*.012,cy-.111,1.34)],ivory)
 for z,y in [(1.29,-.120),(1.245,-.142),(1.20,-.15),(1.155,-.146),(1.11,-.129),(1.065,-.118),(1.02,-.113)]:button('Dress front button',(cx,cy+y-.005,z),.0055)
 # Open wrap drapes around shoulders and down either front side.
 rr=[(1.30,0,0,.187,.128),(1.268,0,.005,.220,.161),(1.18,0,.013,.226,.172),(1.08,0,.022,.229,.16)]
 # shawl: open front, lower edge falls on back and side, higher near arms.
 vs=[];fs=[];N=80;rows=9
 for j in range(rows):
  t=j/(rows-1)
  for i in range(N):
   a=-pi/2+.46+(2*pi-.92)*i/(N-1); f=1+.035*cos(13*a+t*3); drop=.20+.085*(sin(a)+1)/2+.05*abs(cos(a)); z=1.373-t*drop;rx=(.077+.182*sin(t*pi*.72))*f;ry=(.068+.105*sin(t*pi*.77))*f;vs.append((cx+rx*cos(a),cy+.007+ry*sin(a),z))
 for j in range(rows-1):
  for i in range(N-1):a=j*N+i;fs.append((a,a+1,a+1+N,a+N))
 shawl=newmesh('Woven cinnamon shoulder shawl',vs,fs,brown,2,.005)
 # fringe modeled as little tapered strands at draped outer edge
 for i in range(0,N,2):
  p=Vector(vs[(rows-1)*N+i]);q=p+Vector((.004*cos(i),.004*sin(i),-.035-.008*sin(i*3)));tube('Shawl fringe',[(p,.002,.002),(q,.0009,.0009)],edge,6,0)
else:
 rings('Tailored cream shirt',[(.94,0,0,.177,.124),(1.06,0,0,.173,.126),(1.18,0,0,.17,.126),(1.30,0,0,.193,.143),(1.39,0,.007,.215,.138),(1.454,0,0,.082,.074),(1.477,0,0,.079,.071)],ivory)
 rings('Chestnut fitted waistcoat',[(.90,0,0,.187,.151),(.95,0,0,.184,.152),(1.02,0,0,.181,.152),(1.16,0,0,.187,.156),(1.30,0,0,.211,.16),(1.40,0,.005,.213,.141)],vest,gap=.06)
 # front opening extended collar; skirt ends at mid thigh
 rings('Long navy frock coat',[(.58,0,.015,.29,.205),(.75,0,.009,.255,.193),(.91,0,.001,.215,.167),(1.045,0,0,.200,.165),(1.18,0,.001,.213,.175),(1.31,0,.004,.243,.178),(1.398,0,.008,.248,.150),(1.455,0,.002,.092,.084)],navy,gap=.43,pleat=.012)
 for s in (-1,1):
  panel('Broad turned lapel '+str(s),[(cx+s*.077,cy-.082,1.454),(cx+s*.151,cy-.125,1.401),(cx+s*.134,cy-.16,1.346),(cx+s*.181,cy-.166,1.30),(cx+s*.085,cy-.176,1.12),(cx+s*.056,cy-.163,1.308)],navy)
  panel('Linen stand collar '+str(s),[(cx,cy-.071,1.478),(cx+s*.08,cy-.045,1.473),(cx+s*.084,cy-.097,1.437),(cx+s*.021,cy-.122,1.42)],ivory)
  panel('Folded cravat '+str(s),[(cx,cy-.113,1.45),(cx+s*.040,cy-.103,1.44),(cx+s*.034,cy-.146,1.396),(cx+s*.025,cy-.170,1.333),(cx,cy-.168,1.365)],wine)
 for z,y in [(1.30,-.164),(1.24,-.158),(1.18,-.148),(1.12,-.14),(1.06,-.136),(1.00,-.136)]:button('Vest button',(cx,cy+y,z),.006)
 for s in (-1,1):
  for z,y,x in [(1.15,-.155,.115),(1.066,-.15,.111),(.98,-.151,.119)]:button('Coat brass button',(cx+s*x,cy+y,z),.009)
 # Trousers: shaped around hips, knee and ankle, full separate legs.
 for s in ('Left','Right'):
  hip=B[s+'UpLeg'];k=B[s+'Leg'];ank=B[s+'Foot'];a=hip+Vector((0,0,.025));rr=[(a,.089,.090),(hip,.104,.117),(hip.lerp(k,.46),.096,.108),(k,.076,.083),(k.lerp(ank,.44),.074,.075),(ank+Vector((0,0,.057)),.068,.067),(ank+Vector((0,0,.028)),.071,.070)];tube('Tailored wool trouser '+s,rr,dark)
 # trousers overlap behind coat; waist y shape continuous
 # original fitted seat preserved under coat
# sleeves: matched to original skeleton, tapered cuffs and subtle creases.
for s in ('Left','Right'):
 a=B[s+'Arm'];e=B[s+'ForeArm'];w=B[s+'Hand'];ax=(e-a).normalized();fx=(w-e).normalized();outer=teal if female else navy
 r=[.045,.066,.060,.053,.049,.043,.039] if female else [.060,.088,.079,.067,.063,.054,.050]
 pts=[a+ax*.016,a+ax*.090,a.lerp(e,.56),e,e.lerp(w,.37),e.lerp(w,.78),w-fx*.006]
 tube('Fitted long sleeve '+s,[(p,rad,rad*.97) for p,rad in zip(pts,r)],outer)
 tube('Cream folded cuff '+s,[(w-fx*.040,r[-1]+.004,r[-1]+.004),(w-fx*.012,r[-1]+.002,r[-1]+.002),(w+fx*.004,r[-1]+.001,r[-1]+.001)],ivory)
 # ankle boot mapped to skeleton with short sole and toe
 ank=B[s+'Foot']; toe=B[s+'ToeBase']; dx=toe.x-ank.x
 # modest heel; toe and vamp oval contours by height
 vs=[];fs=[];N=36
 for j,(z,off,rx,ry) in enumerate([(.014,-.046,.064,.123),(.028,-.047,.066,.125),(.055,-.041,.065,.116),(.09,-.026,.061,.09),(.13,0,.055,.062),(.17,0,.055,.063)]):
  if female:rx*=.82;ry*=.9
  for i in range(N):
   t=2*pi*i/N;vs.append((ank.x+dx*.25+rx*cos(t),ank.y+off+ry*sin(t),z))
 for j in range(5):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 fs.append(tuple(reversed(range(N))));newmesh('Leather ankle boot '+s,vs,fs,leather,2,.002)
# correct neutral pose for review; original skeleton's current rest pose preserved.
rig.data.pose_position='REST';bpy.context.view_layer.update()
# actual original skin/hair material unchanged, studio light for visual check.
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Casting camera',bpy.data.cameras.new('Casting camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO'
def light(n,loc,power,color,size):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=color;d.size=size;o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);o.location=loc;aim(o,(0,0,h*.78))
light('Warm key',(-2,-3,3),135,(1,.83,.68),2.0);light('Soft fill',(2,-2,2),76,(.79,.87,1),2.2);light('Hair edge',(1.4,1.8,2.75),170,(1,.74,.48),1.45)
world=bpy.data.worlds.new('Studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.075,.09,.11,1);world.node_tree.nodes['Background'].inputs[1].default_value=.30;scene.world=world
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.15;scene.render.image_settings.file_format='PNG'
def frame(label,z,scale,w,hh):
 cam.location=(.85,-4,z+.13);aim(cam,(0,.03,z));cam.data.ortho_scale=scale;scene.render.resolution_x=w;scene.render.resolution_y=hh;scene.render.filepath=str(out/f'{kind}_{label}.png');bpy.ops.render.render(write_still=True)
scene['Asset provenance']='Grab3D man/woman base (CC0 as advertised); wardrobe original procedural prototype; animation rig original 24 joints; not motion-tested. Source body preserved hidden. No face or finger rig.'
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
frame('portrait',h*.80,h*.53,680,720);frame('full',h*.50,h*1.12,640,850)
bpy.ops.wm.save_as_mainfile(filepath=str(out/f'{kind}_1851.blend'),compress=True)
