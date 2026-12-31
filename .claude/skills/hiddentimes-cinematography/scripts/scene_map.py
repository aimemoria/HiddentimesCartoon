#!/usr/bin/env python3
"""Draws a scene from above: walls, furniture, where people walk and face, every camera and what it sees. Needs matplotlib.
  scene_map.py film.py OUT.png --frames 708 --person Will=w2h_rig.npz,w2_perf.npz,0.93197 --person Ina=i3f_rig.npz,i3_perf.npz,0.88496 [--object mug=props.npz] [--room film.blend] [--aspect 1.7778]
--room needs bpy and reads the furniture from the scene file. Warns when a camera stands outside the room or inside furniture, or when nobody is in the picture. Look at the map before animating: who faces what, and is there room to walk? Exit code 1 = FAULT."""
import argparse,sys
import numpy as np
from pathlib import Path
H=Path(__file__).resolve();sys.path[:0]=[str(H.parent),str(H.parents[2]/'hiddentimes-quality-control'/'scripts')]
from check_cuts import load
SKIP=('ceiling','floor','ground','rain','joist','mainbeam','line','fire','firewind','glass','still_fill')
def room(p):
    import bpy;from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=p);bpy.context.view_layer.update();B=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or 'who' in o or o.name.startswith(('w2_','i3_')):continue
        c=np.array([o.matrix_world@Vector(q) for q in o.bound_box]);B.append((o.name,*c.min(0),*c.max(0)))
    f=next((b for b in B if b[0]=='floor'),None);A=(f[4]-f[1])*(f[5]-f[2]) if f else 1e9;return f,[b for b in B if (b[4]-b[1])*(b[5]-b[2])<.6*A and not b[0].startswith(SKIP) and b[3]<1.7 and (b[4]-b[1])*(b[5]-b[2])>.004]
def person(rig,perf,k):
    from check_body import fk
    R,d=np.load(rig),np.load(perf);n=[str(x) for x in R['n']];h=R['M'][:,:3,3]*float(k);D,P=fk(d['L'].astype(float),d['r'].astype(float),h,R['par']);i=n.index('Head');return P[:,i]+[0,0,.08],np.einsum('fij,j->fi',D[:,0],np.array([0,-1.,0]))
def sees(e,t,fov,asp,X,near=.1):
    z=t-e;z=z/np.linalg.norm(z);x=np.cross(z,[0,0,1.] if abs(z[2])<.999 else [0,1.,0]);x/=np.linalg.norm(x);y=np.cross(x,z);q=X-e;d=q@z;u=np.tan(np.radians(fov/2));return d>near and abs(q@x)<d*u*asp and abs(q@y)<d*u
def check(S,people,floor=None,boxes=(),asp=16/9):
    out=[];seen={}
    for s in S:
        n,a,b=s[:3];m=(a+b)//2
        for w,e in(('starts',s[3]),('ends',s[4])):
            if floor and not(floor[1]<e[0]<floor[4] and floor[2]<e[1]<floor[5]):out.append(('LOOK',f'{n}: the camera {w} outside the room'))
            for q in boxes:
                if all(q[1+i]<e[i]<q[4+i] for i in range(3)):out.append(('FAULT',f'{n}: the camera {w} inside {q[0]}'));break
        e,t=(np.array(s[3],float)+s[4])/2,(np.array(s[5],float)+s[6])/2;seen[n]=[p for p,(X,_) in people.items() if sees(e,t,s[7],asp,X[min(m,len(X)-1)])]
        if not seen[n]:out.append(('LOOK',f'{n}: no face is in the picture at its middle: a detail shot, or aimed wrong?'))
    return out,seen
def draw(p,S,people,objs,floor,boxes,seen,asp):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;from matplotlib.patches import Rectangle,Polygon
    N=len(S);c=3;r=-(-N//c)+0;fig,ax=plt.subplots(r,c,figsize=(5.1*c,5.1*r),squeeze=False);col=['#1f5fbf','#c0392b','#2e8b57','#8e44ad']
    X=np.array([list(s[3])[:2] for s in S]+[list(s[4])[:2] for s in S]+[x[:2] for q,_ in people.values() for x in q[::12]]);lo,hi=X.min(0)-.4,X.max(0)+.4
    if floor:lo,hi=np.minimum(lo,floor[1:3])-.1,np.maximum(hi,floor[4:6])+.1
    for a in ax.flat[N:]:a.axis('off')
    for s,a in zip(S,ax.flat):
        if floor:a.add_patch(Rectangle(floor[1:3],floor[4]-floor[1],floor[5]-floor[2],fc='#faf7f0',ec='#444',lw=2))
        for q in boxes:a.add_patch(Rectangle(q[1:3],q[4]-q[1],q[5]-q[2],fc='#d9cdb8',ec='#a89880',lw=.5,alpha=.7))
        m=(s[1]+s[2])//2;e,t=(np.array(s[3],float)+s[4])/2,(np.array(s[5],float)+s[6])/2;d=(t-e)[:2];L=max(np.linalg.norm(d)*1.25,.5);g=np.arctan2(d[1],d[0]);w=np.arctan(np.tan(np.radians(s[7]/2))*asp);k=[e[:2]+L*np.array([np.cos(g+x),np.sin(g+x)]) for x in(-w,w)];a.add_patch(Polygon([e[:2],*k],fc='#f0b429',ec='#b7791f',alpha=.3));a.plot(*e[:2],'s',c='#b7791f',ms=8)
        if np.linalg.norm(np.subtract(s[4],s[3])[:2])>.05:a.annotate('',s[4][:2],s[3][:2],arrowprops=dict(arrowstyle='->',color='#b7791f',lw=2))
        for (p_,(X,F)),cc in zip(people.items(),col):
            i,j,mm=(min(x,len(X)-1) for x in(s[1],s[2],m));a.plot(X[:,0],X[:,1],c=cc,lw=.6,alpha=.35);a.plot(X[i:j+1,0],X[i:j+1,1],c=cc,lw=2.5);f=F[mm][:2]/np.linalg.norm(F[mm][:2]);a.plot(*X[mm,:2],'o',c=cc,ms=11);a.annotate('',X[mm,:2]+.38*f,X[mm,:2],arrowprops=dict(arrowstyle='->',color=cc,lw=2));a.text(*(X[mm,:2]+[.1,.12]),p_,color=cc,fontsize=10,weight='bold')
        for o_,Y in objs.items():a.plot(*Y[min(m,len(Y)-1),:2],'*',c='k',ms=9)
        a.set(xlim=(lo[0],hi[0]),ylim=(lo[1],hi[1]),aspect='equal');a.set_title(f"{s[0]}  ({(s[2]-s[1])/24:.1f} s)  sees: {', '.join(seen[s[0]]) or 'detail'}",fontsize=11);a.tick_params(labelsize=7)
    fig.tight_layout();fig.savefig(p,dpi=75);plt.close(fig)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('film');a.add_argument('out');a.add_argument('--frames',type=int,required=True);a.add_argument('--person',action='append',default=[]);a.add_argument('--object',action='append',default=[]);a.add_argument('--room');a.add_argument('--aspect',type=float,default=16/9);o=a.parse_args()
    S=load(o.film,o.frames);people={n:person(*v.split(',')) for n,v in(x.split('=') for x in o.person)};objs={n:np.load(p)[n] for n,p in(x.split('=') for x in o.object)};floor,boxes=room(o.room) if o.room else (None,[]);r,seen=check(S,people,floor,boxes,o.aspect);draw(o.out,S,people,objs,floor,boxes,seen,o.aspect);bad=any(x[0]=='FAULT' for x in r);print('FAULT' if bad else 'LOOK' if r else 'PASS',seen)
    for x in r:print(' ',*x)
    sys.exit(bad)
