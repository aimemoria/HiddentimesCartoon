import sys;sys.path.insert(0,'/root/v7');import bpy,stole,clothes as C
from wardrobe import OUT
bpy.ops.wm.open_mainfile(filepath='/root/v7/out/i5_dressed.blend');O=bpy.data.objects;m=O['shawl'].data.materials[0]
for n in list(O):
    if n.name.startswith(('shawl','fringe','embroidery')):O.remove(n)
print([ (o.name,[x.type for x in o.modifiers]) for o in(O['bodice'],O['skirt'])])
g,P0=stole.drape(O['bodice'],O['skirt'],frames=int(sys.argv[1]));C.finish(g,m,.0030);g.data.attributes['cl'].data.foreach_set('vector',P0.ravel())
bpy.ops.wm.save_as_mainfile(filepath='/root/v7/out/t5_dressed.blend')
