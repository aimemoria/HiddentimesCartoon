# clothed close views: python3 near.py who spp K name... (neck, back, waist, sleeve)
import sys;sys.path.insert(0,'/root/v7');import bpy
who=sys.argv[1];spp=int(sys.argv[2]);K=float(sys.argv[3]);bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{who}_dressed.blend')
from studio import *
for l in[x for x in bpy.data.objects if x.type in('LIGHT','CAMERA')]:bpy.data.objects.remove(l)
c=studio(1.6,spp);light('k2',(-1.2,-2.2,1.9),(0,0,1.2),50,1.,(1,.85,.68));light('b2',(1.2,2.2,1.9),(0,0,1.2),50,1.,(.8,.88,1))
V=dict(neck=((-.5,-1.7,1.62),(0,.05,1.50),85),back=((-.5,1.9,1.7),(0,.05,1.50),80),waist=((.7,-1.9,1.3),(0,.05,1.13),75),waistb=((.8,2.,1.3),(0,.05,1.10),70),sleeve=((1.4,-1.4,1.3),(.25,.05,1.15),85),front=((0,-2.2,1.3),(0,.05,1.25),60))
for n in sys.argv[4:]:p,t,f=V[n];shot(c,p,t,f,(int(640*K),int(560*K)),f'/tmp/nr_{who}_{n}.png')
