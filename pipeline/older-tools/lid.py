# eyelids always lie on the eyeball: a morph moves lids in a straight line, which cuts through the round eye. Push them back out.
import bpy,sys,numpy as np
def lids(say=True):
    for w in('will','ina'):
        E=np.load(f'/root/bl/{w}_face.npz')['eye'];eyes={s:next(o for o in bpy.data.objects if o.name.startswith('%s_eye_%s'%(w,s)) or (o.get('who')==w and 'eye_'+s in o.name)) for s in 'LR'}
        for o in bpy.data.objects:
            if o.type!='MESH' or not o.data.shape_keys or o.get('who')!=w:continue
            co=np.zeros(len(o.data.vertices)*3);o.data.shape_keys.key_blocks[0].data.foreach_get('co',co);co=co.reshape(-1,3);hit=0
            for s,sx in(('L',1),('R',-1)):
                e=eyes[s];R=max(e.dimensions)/2;c=E*[sx,1,1];d=co-c;r=np.linalg.norm(d,axis=1);m=np.where((r<R*1.6)&(d[:,1]<-.15*R))[0]
                if len(m)<4:continue
                g=o.vertex_groups.new(name='lid'+s);g.add([int(i) for i in m],1.,'REPLACE')
                k=o.modifiers.new('lid'+s,'SHRINKWRAP');k.target=e;k.wrap_method='NEAREST_SURFACEPOINT';k.wrap_mode='OUTSIDE';k.offset=.0011 if 'lash' in o.name else .0008;k.vertex_group=g.name
                i=next((i for i,x in enumerate(o.modifiers) if x.type=='SUBSURF'),len(o.modifiers)-1);o.modifiers.move(len(o.modifiers)-1,i);hit+=len(m)
                if say:print(o.name,s,'R',round(R,4),len(m),'inside at rest',int((r[m]<R).sum()),[x.type for x in o.modifiers])
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath='/root/bl/film_r2.blend');lids();bpy.ops.wm.save_as_mainfile(filepath='/root/bl/film_r3.blend',compress=True)
