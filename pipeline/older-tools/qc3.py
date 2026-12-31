# physical check of the finished scene. qc.py [start step] -> prints the worst overlap (mm) of either person with every solid, plus grip distances
from film2 import *;import sys,json
bpy.ops.wm.open_mainfile(filepath='/root/bl/film3.blend');sc=bpy.context.scene;ob=bpy.data.objects
a,st=(int(x) for x in sys.argv[1:3]);SK=('tabletop','leg','apron','ledger_cover','page','plate_','mug_','salt','loaf','candle','inkpot','post','fleg','rung','rail','slat','seat','rungf','hs','lintel','mantel','hbase','wall','jamb','plank','ledge','clockcase','floor')
sol=[o for o in ob if o.get('set') and o.type=='MESH' and any(o.name.split('.')[0].startswith(s) for s in SK)]
for o in ob:
    for m in o.modifiers:
        if m.type in('SUBSURF','DISPLACE'):m.show_viewport=False
from mathutils.bvhtree import BVHTree
parts=[o for o in ob if o.type=='MESH' and o.name.split('_',1)[0] in('will','ina') and any(k in o.name for k in('body','shirt','trousers','waistcoat','boots','bodice','skirt'))]
W={};G={'pen':[], 'ring':[], 'hold':[]};inv=[(o,np.array([v.co for v in o.data.vertices])) for o in sol];feet={}
def island_boxes(o,V):   # stones are many boxes in one mesh
    if len(V)>8 and len(V)%8==0 and o.name.split('.')[0] in('hs','floor','chimney'):return [(V[i:i+8].min(0),V[i:i+8].max(0)) for i in range(0,len(V),8)]
    return [(V.min(0),V.max(0))]
BX={o.name:island_boxes(o,V) for o,V in inv};PR=np.load('/root/bl/props.npz')
for f in range(a,min(sc.frame_end+1,int(os.environ.get('QE','9999'))),st):
    sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    for p in [q for q in parts if os.environ.get('QP','') in q.name]:
        if os.environ.get('QP') and 'will' not in p.name:continue
        e=p.evaluated_get(dg);me=e.to_mesh();n=len(me.vertices);c=np.zeros(n*3);me.vertices.foreach_get('co',c);c=c.reshape(-1,3)@np.array(p.matrix_world)[:3,:3].T+np.array(p.matrix_world)[:3,3];e.to_mesh_clear()
        if p.name.startswith('will_body') and (f<156 or 374<=f<=434):
            if f<156:t=PR['tip'][f];q=PR['pd'][f];s=np.clip((c-t)@q,0,.2);d=np.linalg.norm(c-t-s[:,None]*q,axis=1).min();G['pen'].append(round(d*1000,1))
            else:R=np.array(ob['ring'].matrix_world);l=(c-R[:3,3])@R[:3,:3];d=np.hypot(np.hypot(l[:,0],l[:,1])-.055,l[:,2]);G['ring'].append(round((d.min()-.0085)*1000,1))
        lo,hi=c.min(0),c.max(0)
        if os.environ.get('QP'):
            for sx,b in((1,'Left'),(-1,'Right')):
                pass
            open('/tmp/boots.txt','a').write(f'{f} {c[:,2].min():.4f}\n')
        for o,V in inv:
            Mi=np.linalg.inv(np.array(o.matrix_world));l=None
            w=np.array(o.matrix_world)[:3,3];
            if o.name.split('.')[0] not in('hs','floor','chimney') and np.linalg.norm(w-(lo+hi)/2)>2.2+np.abs(V).max():continue
            l=c@Mi[:3,:3].T+Mi[:3,3]
            for b0,b1 in BX[o.name]:
                m=((l>b0)&(l<b1)).all(1)
                if m.any():
                    d=float(np.minimum(l[m]-b0,b1-l[m]).min(1).max()*1000);k=(p.name,o.name.split('.')[0])
                    if d>W.get(k,(0,))[0]:W[k]=(round(d,1),f,[round(float(x),2) for x in c[m].mean(0)])
json.dump(dict(over=[[*k,*v] for k,v in W.items()],grip=G),open(f'/tmp/qc{a}.json','w'))
