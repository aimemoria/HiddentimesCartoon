import sys;sys.path[:0]=['/root/s3'];from drive import *
z=np.load('/root/s3/props.npz');print({k:z[k].shape for k in z.files})
R=rig('i3');d=np.load('/root/s3/i3_perf.npz');D,P=R.fk(d['L'],d['r']);I=R.i;f=100
k=[x for x in z.files];M=z[k[0]];print(k,M[f] if M.ndim>1 else '')
