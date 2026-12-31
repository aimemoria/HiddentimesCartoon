import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='out/w5_full.blend');h=bpy.data.objects['w5_head'];me=h.data;n=len(me.vertices)
P=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3)@np.array(h.matrix_world)[:3,:3].T+np.array(h.matrix_world)[:3,3]
g=lambda k:(lambda a:(me.attributes[k].data.foreach_get('value',a),a)[1])(np.zeros(n,np.float32))
F=np.zeros(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',F);
D=np.load('out/Will_head2.npz');m=len(D['P']);print(n,m,'loops/faces',len(F),len(me.polygons))
k=1.073;LT=D['LT'];A=np.c_[D['P'],np.ones(m)];X=np.linalg.lstsq(A,P[:m],rcond=None)[0];L=np.c_[LT[:,:3],np.ones(len(LT))]@X;print('fit err',abs(A@X-P[:m]).max())
np.savez('/tmp/will_head.npz',P=P,LT=L,tone=g('M_tone'),skin=g('M_skin'),T=D['T'],UV=D['UV'])
for a,i in dict(eyeR=468,eyeL=473,brow=105,foretop=10,chin=152,earR=127,earL=356,nose=1).items():print(a,L[i].round(3))
q=P[:m];hr=(g('M_tone')[:m]<.3);print('hair n',hr.sum(),q[hr].min(0).round(3),q[hr].max(0).round(3),'head top',q[:,2].max())
for z in np.arange(1.80,2.06,.02):
    s=q[(abs(q[:,2]-z)<.004)];s=s[np.hypot(s[:,0],s[:,1]-.08)<.2];t=s[g('M_tone')[:m][(abs(q[:,2]-z)<.004)][:len(s)]<.3] if 0 else s
    if len(s):print(z.round(2),'x',s[:,0].min().round(3),s[:,0].max().round(3),'y',s[:,1].min().round(3),s[:,1].max().round(3))
