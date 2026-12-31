#!/usr/bin/env python3
"""The grip library: one saved, tested grip for each handled object (grips.json beside this skill).
  grip.py save  OBJECT NAME RIG PERF PROPS --hand Right --scale K --frames 382-465     measures a finished hold and stores it
  grip.py check OBJECT NAME RIG PERF PROPS --hand Right --scale K --frames 382-465     compares a hold in a new scene with the stored one
  grip.py fit   OBJECT NAME RIG --scale K [--hand Right]                               would the stored grip fit this hand? (after a body change, or for a new character)
  grip.py list
PROPS.npz holds the object: OBJECT (frames x 3, middle of its underside) and MM (frames x 3 x 3, its axes: handle, forward, up).
In a scene script:  hand_rotation, wrist, fingers = grip.place('mug','will-drink',rig_h,joint_index,origin,axes)   # then arm() and wrap.py as usual
Exit code 1 = FAULT."""
import argparse,json,sys
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'hiddentimes-quality-control'/'scripts'))
from check_body import fk
LIB=Path(__file__).resolve().parents[1]/'grips.json';FN=('Thumb','Index','Middle','Ring','Pinky');PAD=.0095
def joints(h):return [f'{h}Hand{f}{k}' for f in FN for k in(1,2,3)]
def frame(h,I,s):
    H=s+'Hand';d=h[I[H+'Middle1']]-h[I[H]];a=h[I[H+'Index1']]-h[I[H+'Pinky1']];d=d/np.linalg.norm(d);a=a-a@d*d;a=a/np.linalg.norm(a);return np.stack([d,a,np.cross(d,a)*(1 if s=='Left' else -1)],1)   # along the fingers, to the index, out of the palm
def setup(R,k):n=[str(x) for x in R['n']];return n,{q:i for i,q in enumerate(n)},R['M'][:,:3,3]*k,R['tail']*k
def measure(R,d,p,obj,s,k,a,b):
    n,I,h,T=setup(R,k);D,P=fk(d['L'][a:b+1].astype(float),d['r'][a:b+1].astype(float),h,R['par']);O,M=p[obj][a:b+1],p['MM'][a:b+1];H=I[s+'Hand'];B=frame(h,I,s)
    into=lambda X:np.einsum('fji,fj->fi',M,X-O);J=[I[q] for q in joints(s)];rot=np.einsum('fji,fjk->fik',M,D[:,H]@B);w=into(P[:,H]);pts=np.stack([into(P[:,j]) for j in J]+[into(P[:,I[f'{s}Hand{f}3']]+np.einsum('fij,j->fi',D[:,I[f'{s}Hand{f}3']],T[I[f'{s}Hand{f}3']]-h[I[f'{s}Hand{f}3']])) for f in FN],1)
    return rot,w,d['L'][a:b+1][:,J].astype(float),pts
def gaps(pts,shape):   # how deep any finger centre line sits inside the solid part of the object, mm; negative = clear of it
    r,z=shape['radius'],shape['height'];S=[]
    for f in range(5):
        c=[3*f,3*f+1,3*f+2,15+f]
        for i in range(3):
            for t in(0,.35,.7,1.):S.append(pts[:,c[i]]*(1-t)+pts[:,c[i+1]]*t)
    S=np.stack(S,1);q=np.hypot(S[...,0],S[...,1])-r;q=np.where((S[...,2]>0)&(S[...,2]<z),q,1.)
    if shape.get('handle'):x,z0,z1,r_=shape['handle'];q=np.minimum(q,np.linalg.norm(S-np.stack([np.full(S.shape[:2],x),0*S[...,1],np.clip(S[...,2],z0,z1)],-1),axis=-1)-r_)   # the upright bar of a handle
    return q*1e3
def med(R):U,_,V=np.linalg.svd(R.mean(0));return U@V
def ang(A,B):return np.degrees(np.linalg.norm(Ro.from_matrix(np.swapaxes(A,-1,-2)@B).as_rotvec().reshape(-1,3),axis=1))
def judge(rot,w,L,pts,shape,G=None):
    out=[];r0,w0=(np.array(G['hand_rotation']),np.array(G['wrist'])) if G else (med(rot),np.median(w,0));L0=Ro.from_rotvec(np.array(list(G['fingers'].values()))).as_matrix() if G else np.stack([med(L[:,j]) for j in range(15)])
    m=dict(slip_mm=round(float(np.linalg.norm(w-np.median(w,0),axis=1).max()*1e3),1),turn_deg=round(float(ang(np.repeat(med(rot)[None],len(rot),0),rot).max()),1),deepest_mm=round(float(gaps(pts,shape).min()),1))
    if G:m['from_saved_mm']=round(float(np.linalg.norm(np.median(w,0)-w0)*1e3),1);m['from_saved_deg']=round(float(ang(r0[None],med(rot)[None])[0]),1);m['fingers_from_saved_deg']=round(float(max(np.median(ang(np.repeat(L0[j][None],len(L),0),L[:,j])) for j in range(15))),1)
    if m['slip_mm']>8:out.append(('FAULT',f"the hand slides {m['slip_mm']} mm over the object while holding it"))
    elif m['slip_mm']>4:out.append(('LOOK',f"the hand shifts {m['slip_mm']} mm on the object"))
    if m['deepest_mm']<3:out.append(('FAULT',f"a finger goes into the object: its centre line is {m['deepest_mm']} mm from the wall, a finger needs about {PAD*1e3:.0f}"))
    if G and(m['from_saved_mm']>15 or m['from_saved_deg']>20 or m['fingers_from_saved_deg']>25):out.append(('LOOK','this hold differs from the saved grip: check it by eye, then save it under its own name or use the saved one'))
    return out,m,r0,w0,L0
def place(obj,name,h,I,origin,axes,lib=LIB,hand=None):
    G=json.loads(Path(lib).read_text())[obj]['grips'][name];s=hand or G['hand']
    if s!=G['hand']:raise SystemExit(f"{name} is a {G['hand']} hand grip; the other hand needs its own")
    B=frame(h,I,s);k=np.linalg.norm(h[I[s+'HandMiddle1']]-h[I[s+'Hand']])/G['palm_length'];W=np.array(G['wrist'])
    pp=np.array(G['palm_point']);Rm=np.array(G['hand_rotation']);w=pp-Rm@np.array(G['palm_in_hand'])*k     # the palm point stays on the object, whatever the size of the hand
    return axes@Rm@B.T,origin+axes@w,{q:Ro.from_rotvec(v).as_matrix() for q,v in G['fingers'].items()}
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('do',choices=['save','check','fit','list']);a.add_argument('object',nargs='?');a.add_argument('name',nargs='?');a.add_argument('files',nargs='*');a.add_argument('--hand',default='Right');a.add_argument('--scale',type=float,default=1.);a.add_argument('--frames');a.add_argument('--radius',type=float);a.add_argument('--height',type=float);a.add_argument('--handle',help='upright bar: distance from the axis, bottom, top, thickness radius');a.add_argument('--lib',default=str(LIB));a.add_argument('--date',default='');o=a.parse_args()
    p=Path(o.lib);lib=json.loads(p.read_text()) if p.exists() else {}
    if o.do=='list':
        for k,v in lib.items():
            for g,x in v['grips'].items():print(k,g,x['hand'],x['tested'])
        return 0
    if o.do=='save' and o.object not in lib:
        if not(o.radius and o.height):sys.exit('a new object needs --radius and --height of its round body, in metres')
        lib[o.object]=dict(origin='middle of the underside; axes: handle, forward, up; metres',shape=dict(radius=o.radius,height=o.height,handle=[float(x) for x in o.handle.split(',')] if o.handle else None),grips={})
    if o.object not in lib or o.do!='save' and o.name not in lib[o.object]['grips']:print(f'FAULT no saved grip {o.object} {o.name}: see grip.py list');return 1
    ob=lib[o.object];R=np.load(o.files[0])
    if o.do=='check' and o.hand!=ob['grips'][o.name]['hand']:print(f"FAULT {o.name} is a {ob['grips'][o.name]['hand']} hand grip");return 1
    if o.do=='fit':
        G=ob['grips'][o.name];n,I,h,T=setup(R,o.scale);Rm,w,F=place(o.object,o.name,h,I,np.zeros(3),np.eye(3),o.lib,o.hand);L=np.tile(np.eye(3),(1,len(n),1,1));L[0,I[o.hand+'Hand']]=Rm
        D,P=fk(L,np.zeros((1,3)),h,R['par'])
        for q,v in F.items():L[0,I[q]]=v
        L[0,I[o.hand+'Hand']]=D[0,R['par'][I[o.hand+'Hand']]].T@Rm;D,P=fk(L,np.zeros((1,3)),h,R['par']);r=w-P[0,I[o.hand+'Hand']];d=dict(L=L,r=r[None]);props={o.object:np.zeros((1,3)),'MM':np.eye(3)[None]};rot,w_,Lf,pts=measure(R,d,props,o.object,o.hand,o.scale,0,0);out,m,*_=judge(rot,w_,Lf,pts,ob['shape'])
        g=gaps(pts,ob['shape']);m['fingertips_from_wall_mm']=[round(float(x),1) for x in (np.hypot(pts[0,15:,0],pts[0,15:,1])-ob['shape']['radius'])*1e3];m['saved_fingertips_from_wall_mm']=G['tested']['fingertips_from_wall_mm']
        if max(abs(x-y) for x,y in zip(m['fingertips_from_wall_mm'][1:],m['saved_fingertips_from_wall_mm'][1:]))>6:out.append(('LOOK','fingertips land over 6 mm away from the saved ones: close them again with wrap.py and save this hand its own grip'))
    else:
        d,props=np.load(o.files[1]),np.load(o.files[2]);A,B=map(int,o.frames.split('-'));rot,w,L,pts=measure(R,d,props,o.object,o.hand,o.scale,A,B);out,m,r0,w0,L0=judge(rot,w,L,pts,ob['shape'],ob['grips'].get(o.name) if o.do=='check' else None)
        m['fingertips_from_wall_mm']=[round(float(x),1) for x in np.median(np.hypot(pts[:,15:,0],pts[:,15:,1]),0)*1e3-ob['shape']['radius']*1e3]
        if o.do=='save':
            if o.name in ob['grips']:sys.exit(f'{o.name} is already saved: give the new one its own name, the old one stays')
            if any(x[0]=='FAULT' for x in out):
                print('NOT SAVED');[print(' ',*x) for x in out];print('  measured',m);return 1
            n,I,h,T=setup(R,o.scale);pl=float(np.linalg.norm(h[I[o.hand+'HandMiddle1']]-h[I[o.hand+'Hand']]));pin=np.array([pl*.95,0,.02]);ob['grips'][o.name]=dict(hand=o.hand,palm_length=round(pl,5),hand_rotation=r0.round(5).tolist(),wrist=w0.round(5).tolist(),palm_in_hand=pin.round(5).tolist(),palm_point=(w0+r0@pin).round(5).tolist(),fingers={q:Ro.from_matrix(L0[j]).as_rotvec().round(4).tolist() for j,q in enumerate(joints(o.hand))},tested=dict(m,date=o.date,frames=B-A+1));p.write_text(json.dumps(lib,indent=1)+'\n')
    bad=any(x[0]=='FAULT' for x in out);print('FAULT' if bad else 'LOOK' if out else 'PASS',m)
    for x in out:print(' ',*x)
    return bad
if __name__=='__main__':sys.exit(main())
