
import sys;sys.path.insert(0,'/root/v7');import bpy,numpy as np
w=sys.argv[1];bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{w}_dressed.blend');import clothes as C
if w=='i3':
    o=bpy.data.objects['skirt'];X=C.pts(o);print(len(X));o.data.vertices.foreach_set('co',C.hemfix(X).ravel());o.data.update()
for m in bpy.data.materials:
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type=='TEX_NOISE' and round(n.inputs['Scale'].default_value) in(260,330):
                n.inputs['Scale'].default_value=780+(160 if n.inputs['Scale'].default_value>300 else 0)
                for l in n.outputs[0].links:
                    l.to_node.inputs[1].default_value=.655
                    for q in l.to_node.outputs[0].links:q.to_node.inputs[1].default_value=.38
bpy.ops.wm.save_mainfile()
