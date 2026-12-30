"""our movable base with a man's / woman's neutral shape: face picture for landmark matching"""
import sys;sys.argv=['x','none']+sys.argv[1:];exec(open('/root/af/wrapA.py').read().split("if sys.argv[1]=='src'")[0])
from human import *
L2=dict(Will={'Race_Whiteman':.6,'Jaw_Mandible_GonialAngle':.4,'Cheeks_BoneDefiniton':.2},Ina={'Body_FemaleNew':1.,'Cheeks_Zygomatic_Bone':.4})
def basev(w):
    V=BASE.copy()
    for k,v in L2[w].items():V+=morph('L2/'+k)*v
    return V
if __name__=='__main__':
    w=sys.argv[2];bpy.ops.wm.read_factory_settings(use_empty=True);V=basev(w);keep=[i for i,m in enumerate(MI) if SL[m] in('Face','Sclera_Cornea','Iris','Pupil','Mouth')]
    me=bpy.data.meshes.new('b');me.from_pydata([tuple(v) for v in V],[],[F[i] for i in keep]);u=me.uv_layers.new(name='UVMap');ls=np.r_[0,np.cumsum([len(f) for f in F])];uu=UV.reshape(-1,2);u.data.foreach_set('uv',np.concatenate([uu[ls[i]:ls[i+1]] for i in keep]).ravel())
    def tm(p,rough=.5):
        m,n,l,b=mat('t'+p);t=tex(n,p);l.new(t.outputs[0],b.inputs['Base Color']);return m
    ms={'Face':tm('4K/LightSkin_Face_BaseColor.jpg'),'Iris':tm('4K/Iris_BaseColor_Edit.jpg'),'Pupil':mat('p',(0,0,0))[0],'Mouth':mat('m',(.2,.05,.05))[0]}
    m,n,l,b=mat('s',(.85,.85,.85));op=tex(n,'4K/EyeSclera_Cornea_Opacity.jpg',True);l.new(op.outputs[0],b.inputs['Alpha']);ms['Sclera_Cornea']=m
    for k in ms:me.materials.append(ms[k])
    me.polygons.foreach_set('material_index',[list(ms).index(SL[MI[i]]) for i in keep]);me.polygons.foreach_set('use_smooth',[True]*len(keep));o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o);f=V[vs('Face')];e=V[EYE].mean(0);print('X eye',e,'face',f.min(0),f.max(0),'teeth',V[vs('Teeth')].mean(0));hz=e[2]-.03;cam(hz,.36);shoot(f'/root/af/{w}_b.png');np.savez(f'/root/af/{w}_base.npz',V=V,hz=hz)
