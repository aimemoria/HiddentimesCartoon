# head studies: head, hair and a plain cloth collar only
import sys;sys.path.insert(0,'/root/v7');import bpy,time,bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
from human import *;from studio import *;from hair import *;from designs import CFG
who=sys.argv[1];K=float(sys.argv[2]);spp=int(sys.argv[3]);views=sys.argv[4] if len(sys.argv)>4 else '01';t0=time.time();o,S,W=make(who,False);D=CFG[who]
nz=S.neck-.045
b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_center_median().z<nz or abs(f.calc_center_median().x)>.105],context='FACES');b.to_mesh(o.data);b.free()
P=W[(np.abs(W[:,2]-nz-.02)<.012)&(np.abs(W[:,0])<.12)];c0=(P.min(0)+P.max(0))/2;a,bb=(P.max(0)-P.min(0))[:2]/2
th=np.linspace(0,6.2832,97)[:-1];rows=[(1.06,.028),(1.10,.030),(1.22,-.005),(1.75,-.035),(2.35,-.085),(2.5,-.25)];V=[(c0[0]+a*k*np.cos(t),c0[1]+bb*k*np.sin(t)*(1 if k<1.5 else .8),nz+z) for k,z in rows for t in th];me=bpy.data.meshes.new('cape');me.from_pydata(V,[],[(i*96+j,i*96+(j+1)%96,(i+1)*96+(j+1)%96,(i+1)*96+j) for i in range(5) for j in range(96)]);q=bpy.data.objects.new('cape',me);bpy.context.scene.collection.objects.link(q);me.materials.append(mat('cloth',(.05,.055,.07),.9)[0]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));q.modifiers.new('s','SUBSURF').render_levels=2
hm=hairmat('hair',*D['hairc'],rough=.40);bc=tuple(tuple(x*.75 for x in y) for y in D['hairc']) if who[0]=='w' else tuple(tuple(x*.6 for x in y) for y in D['hairc']);bm_=hairmat('brow',*bc,.6,.2)
for i,G in enumerate(groom(W,S,who)):curves(f'hair{i}',G,.00021,.00006,hm)
curves('brows',brows(W,who),.00020,.00005,bm_);curves('lash',lashes(o,W,who),.00016,.00003,hairmat('lash',(.01,.007,.006),(.015,.01,.008),.5,.2));curves('fuzz',fuzz(W,who),.000028,.000010,hairmat('fuzz',(.55,.42,.32),(.75,.6,.48),.5,.3))
if D['beard']>=2:curves('beard',fullbeard(W,S),.00016,.00005,hm)
elif D['beard']:curves('stubble',stubble(W,int(8000*D['beard'])),.00008,.00004,bm_)
z=W[EYE][:,2].mean();c=studio(z,spp);light('catch',(-.35,-1.5,z+.38),(0,0,z),2.2,.16,(1,.93,.84))
s=1 if who[0]=='w' else -1
for v in views:shot(c,{'0':(.50*s,-1.42,z),'1':(0,-1.5,z),'2':(1.45*s,-.35,z),'3':(-.6*s,1.4,z+.05)}[v],(0,.04,z-.045),105,(int(560*K),int(680*K)),f'/tmp/h_{who}_{v}.png')
print('done',who,round(time.time()-t0,1))
