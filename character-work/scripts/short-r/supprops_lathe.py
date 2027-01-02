import bpy,math
from outside import mesh
def lathe(n,prof,m,seg=96):   # profile (r,z)
    V=[];F=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg;V+=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof]
    for i in range(seg):
        for j in range(k-1):a=i*k+j;b=((i+1)%seg)*k+j;F.append((a,b,b+1,a+1))
    return mesh(n,V,F,m)
