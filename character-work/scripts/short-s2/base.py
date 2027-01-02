from mot import *
from scipy.ndimage import gaussian_filter1d as gf
import os
SC={'p4':1/1.073,'w2':1/1.073,'i3':1/1.130}   # back from the tailoring size to the approved real heights
def rig(who):
    R=Rig(f'/root/s2/{who}_rig.npz');k=SC[who];R.h=R.h*k;R.M=R.M.copy();R.M[:,:3,3]*=k;R.tail=R.tail*k;R.who=who;R.k=k
    R.SW=[R.i[k.replace('Left','@').replace('Right','Left').replace('@','Right')] for k in R.n];return R
def raw(R,n,a=0,b=None,mir=False):
    os.makedirs('/root/s2/db',exist_ok=True);p=f'/root/s2/db/{R.who}_{n}.npz'
    if not os.path.exists(p):L,r=R.clip(n);np.savez(p,L=L,r=r)
    d=np.load(p);L,r=d['L'][a:b].astype(float),d['r'][a:b].astype(float).copy()
    if mir:M=np.diag([-1.,1,1]);L=(M@L@M)[:,R.SW];r[:,0]*=-1
    return L,r
def stretch(c,t):
    L,r=c;t=np.clip(np.asarray(t,float),0,len(L)-1.001);i=t.astype(int);w=t-i;return slerp(L[i],L[i+1],w[:,None]),r[i]*(1-w[:,None])+r[i+1]*w[:,None]
def best(R,A,B,a0,a1,b0,b1):c=cost(R,A,B)[a0:a1,b0:b1];i,j=np.unravel_index(c.argmin(),c.shape);return i+a0,j+b0,c.min()
def follow(A,B,i,j,n):h=n//2;Bp=place(B[0][j-h:],B[1][j-h:],A[1][i][:2],yaw(A[0])[i],h);return join((A[0][:i+h],A[1][:i+h]),Bp,n)
