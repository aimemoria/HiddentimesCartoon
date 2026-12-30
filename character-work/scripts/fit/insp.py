import bpy,sys,numpy as np
for w in('Will','Ina'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f'/mnt/project-files/blender-film/asset-first/handoff/characters/source/{w}_approved_source.glb')
    for o in bpy.data.objects:
        print('X',w,o.name,o.type,[round(x,2) for x in o.dimensions],o.parent and o.parent.name)
        if o.type=='MESH':
            m=o.data;b=np.array([o.matrix_world@v.co for v in m.vertices]);print('X  v',len(m.vertices),'f',len(m.polygons),'min',b.min(0).round(3),'max',b.max(0).round(3),'uv',len(m.uv_layers),'mats',[x.name for x in m.materials],'vg',len(o.vertex_groups),'sk',bool(m.shape_keys))
        if o.type=='ARMATURE':print('X',[(b.name,[round(x,2) for x in o.matrix_world@b.head_local]) for b in o.data.bones])
    print('X imgs',[(i.name,tuple(i.size)) for i in bpy.data.images],'acts',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
