"""Face pictures of source (approved) and our movable base, facial landmarks on both, matched to 3D points."""
import sys,os;sys.path.insert(0,'/root/v5')
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def cam(hz,w,res=900):
    S=bpy.context.scene;c=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',c);S.collection.objects.link(C);S.camera=C;c.type='ORTHO';c.ortho_scale=w;C.location=(0,-3,hz);C.rotation_euler=(math.pi/2,0,0);S.render.resolution_x=S.render.resolution_y=res
    S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.8,1);W.node_tree.nodes['Background'].inputs[1].default_value=.7
    l=bpy.data.lights.new('k','AREA');l.energy=25;l.size=1;k=bpy.data.objects.new('k',l);S.collection.objects.link(k);k.location=(-.6,-1.6,hz+.6);k.rotation_euler=(Vector((0,0,hz))-k.location).to_track_quat('-Z','Y').to_euler()
def shoot(p):bpy.context.scene.render.filepath=p;bpy.ops.render.render(write_still=True)
if sys.argv[1]=='src':
    w=sys.argv[2];bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f'/mnt/project-files/blender-film/asset-first/handoff/characters/source/{w}_approved_source.glb')
    bpy.data.objects.remove(bpy.data.objects['Icosphere']);o=bpy.data.objects['char1'];A=o.parent;A.animation_data_clear();A.data.pose_position='REST';bpy.context.view_layer.update()
    me=o.data;n=len(me.vertices);V=np.zeros(n*3);me.vertices.foreach_get('co',V);M=np.array(o.matrix_world);V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles();T=np.array([t.vertices for t in me.loop_triangles]);TL=np.array([t.loops for t in me.loop_triangles]);U=np.zeros(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,2)
    im=bpy.data.images['rig_basecolor'];px=np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],-1)[...,:3]
    J={b.name:np.array(A.matrix_world@b.head_local) for b in A.data.bones}
    hz=J['Head'][2]+.10;cam(hz,.36);shoot(f'/root/af/{w}_f.png');np.savez(f'/root/af/{w}_src.npz',V=V,T=T,TUV=U[TL],px=px,hz=hz,J=J)
    for i in bpy.data.images:
        if 'normal' in i.name or 'metal' in i.name:i.filepath_raw=f'/root/af/{w}_{i.name}.png';i.file_format='PNG';i.save()
