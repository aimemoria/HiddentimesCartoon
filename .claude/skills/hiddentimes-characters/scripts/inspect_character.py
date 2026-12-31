#!/usr/bin/env python3
"""Opens a finished character (.blend) and says whether it is complete: height, bones, fingers, face shapes, packed pictures, clothes.
  inspect_character.py will_final.blend [other.blend ...]      needs bpy. Reads only, never saves or draws. Exit code 1 = FAULT."""
import sys,bpy
worst=0
for p in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=p);D=bpy.data;bad=[];print(p.split('/')[-1])
    if not any(o.type=='ARMATURE' for o in D.objects):bad.append('no skeleton')
    for a in(o for o in D.objects if o.type=='ARMATURE'):
        n=[b.name for b in a.data.bones];f=sum('f_' in x or 'thumb' in x or ('Hand' in x and x[-1].isdigit()) for x in n);print('  skeleton',a.name,len(n),'bones,',f,'finger bones')
        if f<30:bad.append('fingers missing in the skeleton')
    zs=[(o.matrix_world@v.co).z for o in D.objects if o.type=='MESH' and not o.hide_render for v in o.data.vertices];print(f'  height {max(zs)-min(zs):.2f} m, {len([o for o in D.objects if o.type=="MESH"])} meshes: '+', '.join(sorted(o.name for o in D.objects if o.type=='MESH'))[:300]) if zs else bad.append('no visible mesh')
    k=max(D.shape_keys,key=lambda s:len(s.key_blocks),default=None);print('  face shapes',len(k.key_blocks)-1 if k else 0)
    if not k or len(k.key_blocks)<45:bad.append('fewer than 45 face shapes: the face cannot act')
    m=[i.name for i in D.images if i.source=='FILE' and not i.packed_file];print('  pictures',len(D.images),'not packed',m[:5])
    if m:bad.append(f'{len(m)} pictures are not inside the file')
    print('  FAULT '+'; '.join(bad) if bad else '  PASS');worst|=bool(bad)
sys.exit(worst)
