"""where a hand cuts into the cup or the table, frame by frame. FILM=.. python3 cupcheck.py start stop step who"""
from film import *
a,b,st,who=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];bpy.ops.wm.open_mainfile(filepath=os.environ['FILM']);sc=bpy.context.scene;ob=bpy.data.objects
for o in ob:
    for m in o.modifiers:
        if m.type in('SUBSURF','SOLIDIFY'):m.show_viewport=False
B=ob[who+'_body'];gn=[g.name for g in B.vertex_groups];G=np.array([gn[max(v.groups,key=lambda g:g.weight).group] if v.groups else '' for v in B.data.vertices]);lo=ob['loaf'];print('LOAF',lo.location[:],lo.dimensions[:],[(o.name,[round(x,2) for x in o.matrix_world.translation],[round(x,2) for x in o.dimensions]) for o in ob if o.name.startswith(('plate','salt','mug_a','cup'))])
tt=ob['tabletop'];top=max((tt.matrix_world@v.co).z for v in tt.data.vertices);GG=[g for g in sorted(set(G)) if 'f_' in g or 'thumb' in g or 'palm' in g]
for f in range(a,b,st):
    sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();e=B.evaluated_get(dg).to_mesh();c=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('co',c);W=np.array(B.matrix_world);c=c.reshape(-1,3)@W[:3,:3].T+W[:3,3];M=np.linalg.inv(np.array(ob['cup'].evaluated_get(dg).matrix_world));q=c@M[:3,:3].T+M[:3,3];r=np.hypot(q[:,0],q[:,1]);m=(q[:,2]>0)&(q[:,2]<.088)&(r<.0385)
    H=np.array(['hand' in g or 'f_' in g or 'thumb' in g or 'palm' in g for g in G]);t=H&(c[:,2]<top)&(c[:,2]>top-.05)&(abs(c[:,1])<.86)&(abs(c[:,0])<.45);o_=[(g.replace('DEF-',''),round(float((.0385-r[m&(G==g)]).max()*1e3),1)) for g in sorted(set(G[m]))];o2=[(g.replace('DEF-',''),round(float((top-c[t&(G==g),2]).max()*1e3),1)) for g in sorted(set(G[t]))]
    tg=np.hypot(np.hypot(q[:,0]-.049,q[:,2]-.050)-.026,q[:,1]);hd=np.array([(tg[G==g].min()*1e3-6.2) for g in GG]);o3=[(g.replace('DEF-',''),round(float(-x),1)) for g,x in zip(GG,hd) if x<-.5]
    if o_ or o2 or o3:print('F',f,'handle',o3,'cup',o_,'table',o2)
