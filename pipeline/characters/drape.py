"""Ina's skirt as real cloth: a wide cone of soft wool-linen gathered into the waist, dropped over a light petticoat until it hangs by itself. python3 drape.py i5 n k frames -> out/skirt_i5.npz"""
import sys,time;sys.path.insert(0,'/root/v7');import bpy,numpy as np
who,n,k,NF=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);bpy.ops.wm.open_mainfile(filepath=f'/root/v7/out/{who}_dressed.blend')
import clothes as C;from clothes import *
O=bpy.data.objects;old=O['skirt'];P=pts(old);top=P[P[:,2]>P[:,2].max()-.004];cy=(top[:,1].max()+top[:,1].min())/2;zt=1.177;th=np.linspace(0,2*np.pi,n,endpoint=False)
a0,b0=np.abs(top[:,0]).max(),(top[:,1].max()-top[:,1].min())/2;print('waist',a0,b0,cy,zt)
for o in list(O):
    if o.type=='MESH' and o.name not in('skirt',):O.remove(o)
rng=np.random.default_rng(11);d=lambda q:np.stack([np.cos(q),np.sin(q)],1);rw=1/np.sqrt((np.cos(th)/a0)**2+(np.sin(th)/b0)**2)
# petticoat: hips and a soft A line, fuller behind
def grid_(nm,R,close=True):g=C.grid(nm,R,close) if close else C.grid(nm,R,False);return g
Q=[]
for u in np.linspace(0,1,50):
    f=.040*C.sm(np.array(u/.22))+.125*u;bk=.040*C.sm(np.array(u/.15))*np.clip(np.sin(th),0,1)**.8*(1-.3*u);r=rw-.004+f+bk;Q.append(np.c_[d(th)*r[:,None]+[0,cy],np.full(n,zt*(1-u)+.09*u)])
pet=C.grid('petticoat',np.array(Q));pet.modifiers.new('c','COLLISION');pet.collision.thickness_outer=.004;pet.collision.cloth_friction=6
L=1.150;R=[];w=np.zeros(n)
for _ in range(17):c,s,a=rng.uniform(0,2*np.pi),rng.uniform(.07,.16),rng.uniform(.6,1.3);w+=a*np.exp(-(np.angle(np.exp(1j*(th-c)))/s)**2)
w-=w.mean()
for u in np.linspace(0,1,k):
    s=L*u;out=.56*s*(1+.10*np.clip(np.sin(th),0,1));r=rw+.003+out*1.0;ga=np.sin(th*46+1.7*np.sin(th*5))*.0045*np.exp(-(u/.10)**2)*min(1,u/.01);zz=zt-np.sqrt(max(s*s-(.56*s)**2,0));R.append(np.c_[d(th)*(r+ga+w*.030*min(1,u*3))[:,None]+[0,cy],np.full(n,zz)])
sk=C.grid('skirt2',np.array(R));N=n*k;row=np.repeat(np.arange(k),n);pw=np.maximum(np.where(row<=1,1.,0),.35*np.exp(-(row/(k*.02))**2));C.pin(sk,pw)
C.cloth(sk,.30,.05,9,0,1.2,6,.004);m=sk.modifiers['cloth'];m.settings.compression_stiffness=4;m.settings.shear_stiffness=2.5;m.settings.tension_damping=4;m.collision_settings.use_self_collision=False;m.collision_settings.self_distance_min=.002
O.remove(old);t=time.time();C.simulate(NF);dg=bpy.context.evaluated_depsgraph_get();X=np.array([v.co for v in sk.evaluated_get(dg).data.vertices]);X=X[:N].reshape(k,n,3);print('SIM',round(time.time()-t),'s hem z',X[-1,:,2].min(),X[-1,:,2].mean(),X[-1,:,2].max(),'hem radius',np.hypot(X[-1,:,0],X[-1,:,1]-cy).min(),np.hypot(X[-1,:,0],X[-1,:,1]-cy).max(),flush=True)
np.savez(f'out/skirt_{who}.npz',X=X,R=np.array(R))
