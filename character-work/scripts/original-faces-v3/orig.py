# the untouched Grab3D head (its own mesh, normals, textures, material), placed on our dressed body by one uniform scale and shift
import bpy,numpy as np,sys
sys.path.insert(0,'/root/v6')
FR={'w5':('Will',1.073,0.,.052),'i5':('Ina',1.130,-.0065,.055)}
SRC='/home/claude/aimemoria/hiddentimescartoon/plan-a-assets/characters/source/'
def load(who,cut=True):
    nm,k,dx,dy=FR[who];b0=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=SRC+nm+'_approved_source.glb');new=[o for o in bpy.data.objects if o not in b0];o=[x for x in new if x.name.startswith('char1')][0];A=o.parent
    for x in new:x.animation_data_clear()
    A.data.pose_position='REST';bpy.context.view_layer.update();M=np.array(o.matrix_world);P=np.zeros(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3)
    # loop normals of the original are kept
    N=np.zeros(len(o.data.loops)*3);o.data.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3)@np.linalg.inv(M[:3,:3]);N/=np.linalg.norm(N,axis=1)[:,None]
    z=np.load(f'/root/af/{nm}_fit.npz');sh=z['W'][0].astype(float)*0
    from human import EYE
    sh=z['W'][EYE[0]].astype(float)-z['X'][EYE[0]];W=P@M[:3,:3].T+M[:3,3];Y=(W+sh)*k+[dx,dy,0]
    for m in list(o.modifiers):o.modifiers.remove(m)
    o.parent=None;o.matrix_world=__import__('mathutils').Matrix.Identity(4);o.data.vertices.foreach_set('co',Y.ravel());o.data.update();o.data.normals_split_custom_set([tuple(v) for v in N]);o.name='orig'
    for x in new:
        if x is not o:bpy.data.objects.remove(x)
    return o,W,Y
