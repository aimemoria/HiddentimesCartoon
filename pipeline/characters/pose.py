import bpy,numpy as np,math
from mathutils import Matrix,Quaternion,Vector,Euler
def fk(r):
    for b in r.pose.bones:
        if 'IK_FK' in b:b['IK_FK']=1.0
def rotw(r,name,axis,deg):   # turn a control about a world axis through its own head
    b=r.pose.bones[name];bpy.context.view_layer.update();M=b.matrix.copy();h=M.to_translation();b.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,Vector(axis))@Matrix.Translation(-h)@M;bpy.context.view_layer.update()
def curl(r,side,vals,thumb=(10,12,14),spread=(4,1,-2,-6)):
    for (f,a),sp in zip(zip(('index','middle','ring','pinky'),vals),spread):
        for j,d in enumerate(a):
            b=r.pose.bones[f'f_{f}.0{j+1}.{side}'];b.rotation_mode='XYZ';b.rotation_euler=(math.radians(d),0,math.radians(sp*(1 if side=='L' else -1)) if j==0 else 0)
    for j,d in enumerate(thumb):b=r.pose.bones[f'thumb.0{j+1}.{side}'];b.rotation_mode='XYZ';b.rotation_euler=(math.radians(d),0,0)
RELAX=((14,22,12),(20,28,16),(25,32,18),(28,34,20))
