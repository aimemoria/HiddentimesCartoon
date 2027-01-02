# which part of each hand touches the cup, table: worst depth per finger group
from film import *
bpy.ops.wm.open_mainfile(filepath=__import__('os').environ.get('FILM','/root/s1/film.blend'));sc=bpy.context.scene;ob=bpy.data.objects
for o in ob:
    for m in o.modifiers:
        if m.type in('SUBSURF','SOLIDIFY'):m.show_viewport=False
tt=ob['tabletop'];zt=max((tt.matrix_world@Vector(b)).z for b in tt.bound_box);print('H top',round(zt,4))
for w,fs in(('i3',(60,120,140,160,172,182,190)),('w2',(150,300,360,368,374,378,400,430,455,470,476,482,600))):
    p=ob[w+'_body'];gn=[g.name for g in p.vertex_groups];dom=[max(v.groups,key=lambda g:g.weight).group if v.groups else -1 for v in p.data.vertices];dom=np.array([gn[d] if d>=0 else '' for d in dom])
    for f in fs:
        sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();m=p.evaluated_get(dg).to_mesh();c=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',c);c=c.reshape(-1,3)@np.array(p.matrix_world)[:3,:3].T+np.array(p.matrix_world)[:3,3];M=np.linalg.inv(np.array(ob['cup'].evaluated_get(dg).matrix_world));q=c@M[:3,:3].T+M[:3,3];r=np.hypot(q[:,0],q[:,1]);i=(q[:,2]>0)&(q[:,2]<.088)&(r<.040);R=[]
        for g in sorted(set(dom[i])):R.append((g.replace('DEF-',''),round(float((.040-r[i&(dom==g)]).max()*1e3))))
        on=(c[:,0]<.45)&(c[:,0]>-.48)&(c[:,2]<zt)&(c[:,2]>zt-.03)&(np.abs(c[:,1])<.8);T=[(g.replace('DEF-',''),round(float((zt-c[on&(dom==g)][:,2]).max()*1e3))) for g in sorted(set(dom[on]))]
        print('H',w,f,'cup',R,'table',T)
