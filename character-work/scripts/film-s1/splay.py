"""fan of the fingers in the performance: angle of each finger's first bone from the middle finger, seen flat on the palm (permanent check)"""
import sys;sys.path[:0]=['/root/s1'];from drive import *
for w in('w2','i3'):
    R=rig(w);d=np.load(f'/root/s1/{w}_perf.npz');D,P=R.fk(d['L'],d['r']);I=R.i
    for s in('Left','Right'):
        o={}
        for f in(20,140,166,190,200,230,300,360,430,500,700):
            H=P[f,I[s+'Hand']];g=lambda n:(lambda v:v/np.linalg.norm(v))(P[f,I[f'{s}Hand{n}2']]-P[f,I[f'{s}Hand{n}1']]);m=g('Middle');ac=P[f,I[s+'HandPinky1']]-P[f,I[s+'HandIndex1']];n=np.cross(m,ac);n/=np.linalg.norm(n);ac=np.cross(n,m)
            o[f]=[int(np.degrees(np.arctan2(g(x)@ac,g(x)@m))) for x in('Index','Ring','Pinky')]
        print(w,s,o)
