# numpy BVH reader: returns names,parents,offsets, world rot (F,J,3,3), world pos (metres), fps. y up
import numpy as np
from scipy.spatial.transform import Rotation as Ro
def load(fn,step=None,scale=None):
    L=open(fn,errors='ignore').read().replace('\r','').split('\n')
    names=[];par=[];off=[];ch=[];st=[];i=0;end=False
    while True:
        s=L[i].split();i+=1
        if not s:continue
        if s[0] in('ROOT','JOINT'):names.append(s[1]);par.append(st[-1] if st else -1);st_new=len(names)-1
        elif s[0]=='End':end=True
        elif s[0]=='{':
            if not end:st.append(st_new)
            else:st.append(-9)
        elif s[0]=='}':
            if st.pop()==-9:end=False
        elif s[0]=='OFFSET' and not end:off.append([float(x) for x in s[1:4]])
        elif s[0]=='CHANNELS':ch.append(s[2:])
        elif s[0]=='MOTION':break
    n=int(L[i].split()[1]);dt=float(L[i+1].split()[2]);D=np.array([[float(x) for x in l.split()] for l in L[i+2:i+2+n] if l.strip()])
    fps=1/dt;step=step or 1;T=D[:1];D=np.concatenate([T,D[1::step]])
    F=len(D);J=len(names);RW=np.zeros((F,J,3,3));PW=np.zeros((F,J,3));k=0;off=np.array(off)
    for j in range(J):
        c=ch[j];p=np.tile(off[j],(F,1)).astype(float);order='';ang=[]
        for q in c:
            v=D[:,k];k+=1
            if 'position' in q:p[:,'XYZ'.index(q[0])]=v
            else:order+=q[0];ang.append(v)
        R=Ro.from_euler(order,np.array(ang).T,degrees=True).as_matrix()
        if par[j]<0:RW[:,j]=R;PW[:,j]=p
        else:RW[:,j]=RW[:,par[j]]@R;PW[:,j]=PW[:,par[j]]+np.einsum('fij,fj->fi',RW[:,par[j]],p)
    s=scale or .0254/.45  # CMU units -> metres
    return dict(n=names,par=par,R=RW,P=PW*s,fps=fps/step)
