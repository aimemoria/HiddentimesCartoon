from mot import *
for w in('ina','will'):
    W=Rig(w+'_rig.npz');d=np.load(w+'_perf.npz');D,P=W.fk(d['L'],d['r'])
    for b in('Head','Spine2','Hips'):s=D[:,W.i[b]]@np.array([1.,0,0]);print(w,b,'roll',np.degrees(np.arcsin(s[[100,300,440,470,500,520,540,560,580,620,680],2])).round().astype(int).tolist())
    print(W.M[W.i['Head']][:3,:3].round(2).tolist())
