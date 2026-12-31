# physical check: qc.py start step -> worst overlap (mm) of each person with every solid object, boots against the floor, cup inside the hand
from film import *
a,st=int(sys.argv[1]),int(sys.argv[2]);bpy.ops.wm.open_mainfile(filepath=__import__('os').environ.get('FILM','/root/d7/film.blend'));sc=bpy.context.scene;ob=bpy.data.objects;bpy.context.view_layer.update()
SK=('tabletop','leg','apron','ledger_cover','page','plate_','mug_a','salt','loaf','candle','inkpot','post','rung','rail','slat','seat','rungf','hs','lintel','mantel','hbase','wall','jamb','dr_')
for o in ob:
    for m in o.modifiers:
        if m.type in('SUBSURF','SOLIDIFY'):m.show_viewport=False
sol=[o for o in ob if (o.get('set') or o.name.startswith('dr_')) and o.type=='MESH' and any(o.name.split('.')[0].startswith(s) for s in SK)];inv=[(o,np.array([v.co for v in o.data.vertices])) for o in sol]
bx=lambda o,V:[(V[i:i+8].min(0),V[i:i+8].max(0)) for i in range(0,len(V),8)] if len(V)>8 and len(V)%8==0 and o.name.split('.')[0] in('hs','floor','chimney') else [(V.min(0),V.max(0))]
BX={o.name:bx(o,V) for o,V in inv};parts=[o for o in ob if o.type=='MESH' and o.get('who') and any(k in o.name for k in('body','jacket','trousers','boots','bodice','soles','shawl','cuff','tails','hair_shell'))];h=live(sc);h.A={k:dict(v,obs=[]) for k,v in h.A.items()};W={};fl={};cupd=[]
for f in range(a,NF,st):
    sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();cupM=np.linalg.inv(np.array(ob['cup'].evaluated_get(dg).matrix_world))
    L=[(p,(lambda e:(lambda m:(lambda c:(m.vertices.foreach_get('co',c),c.reshape(-1,3)@np.array(p.matrix_world)[:3,:3].T+np.array(p.matrix_world)[:3,3])[1])(np.zeros(len(m.vertices)*3)))(e.to_mesh()))(p.evaluated_get(dg))) for p in parts];L.append((ob['i3_skirt'],h.sk and np.array([v.co for v in h.sk.data.vertices])))
    for p,c in L:
        if 'soles' in p.name or 'boots' in p.name:k=p['who'];fl.setdefault(k,[]).append((round(float(c[:,2].min()*1000),1),f))
        if 'body' in p.name:
            q=c@cupM[:3,:3].T+cupM[:3,3];r=np.hypot(q[:,0],q[:,1]);m=(q[:,2]>0)&(q[:,2]<.088)&(r<.040);cupd.append((f,p['who'],round(float((.040-r[m]).max()*1000),1) if m.any() else 0))
        lo,hi=c.min(0),c.max(0)
        for o,V in inv:
            Mw=np.array(o.matrix_world);l=c@np.linalg.inv(Mw)[:3,:3].T+np.linalg.inv(Mw)[:3,3];sc_=np.linalg.norm(Mw[:3,:3],axis=0)
            for b0,b1 in BX[o.name]:
                m=((l>b0)&(l<b1)).all(1)
                if m.any():
                    d=float((np.minimum(l[m]-b0,b1-l[m])*sc_).min(1).max()*1000);k=(p.name,o.name.split('.')[0])
                    if d>W.get(k,(0,))[0]:W[k]=(round(d,1),f,[round(float(x),2) for x in c[m].mean(0)])
json.dump(dict(over=[[*k,*v] for k,v in W.items()],floor={k:[min(v),max(v)] for k,v in fl.items()},cup=max(cupd,key=lambda x:x[2]),cupi3=max([x for x in cupd if x[1]=='i3'],key=lambda x:x[2])),open(f'/tmp/dq{a}.json','w'))
