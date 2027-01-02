"""How far every finger is bent: in the hand's own rest shape, and in the film (degrees between neighbouring bones)"""
import sys;sys.path.insert(0,'/root/s1')
from film import *
def ang(a,b):return np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.linalg.norm(a,axis=-1)/np.linalg.norm(b,axis=-1),-1,1)))
for w in('w2','i3'):
    R=rig(w);d=np.load(f'/root/s1/{w}_perf.npz');D,P=R.fk(d['L'],d['r'])
    for q in('Left','Right'):
        for n in('Index','Middle','Ring','Pinky'):
            j=[R.i[f'{q}Hand{n}{k}'] for k in(1,2,3)];h=R.i[q+'Hand'];H=[R.h[h],*[R.h[x] for x in j],R.tail[j[2]]]
            v=[H[i+1]-H[i] for i in range(4)];rest=[ang(v[i],v[i+1]).round() for i in range(3)]
            bone=[h,*j];V=[np.einsum('fij,j->fi',D[:,bone[i]],v[i]) for i in range(4)];A=np.stack([ang(V[i],V[i+1]) for i in range(3)],1)
            print('FG',w,q,n,'rest',rest,'film median',np.median(A,0).round(),'max',A.max(0).round(),'at 60/130/200/350/620',[int(A[f].sum()) for f in(60,130,200,350,620)])
