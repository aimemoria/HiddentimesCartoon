import sys;sys.path.insert(0,'/root/v5')
from human import *
from rig import table
import numpy as np
print('X N',N,'face',len(vs('Face')),'arms',len(vs('Arms')))
J={k[6:]:0 for k in table('joints/rigify.npz')};print('X',sorted(J)[:400])
print('X w',sorted(table('weights/rigify.npz'))[:300])
for w in('Will','Ina'):
    V=np.load(f'/root/af/{w}_base.npz')['V'];T=table('joints/rigify.npz');P={k[6:]:(V[i]*q[:,None]).sum(0)/q.sum() for k,(i,q) in T.items()}
    S=np.load(f'/root/af/{w}_src.npz',allow_pickle=True);Js=S['J'].item()
    for k in('spine_head','spine.004_tail','spine.006_tail','thigh.L_head','shin.L_head','foot.L_head','foot.L_tail','toe.L_tail','shoulder.L_head','upper_arm.L_head','forearm.L_head','hand.L_head','f_middle.01.L_head','f_middle.03.L_tail'):print('X',w,k,P[k].round(3) if k in P else None)
    print('X',{k:v.round(3).tolist() for k,v in Js.items() if 'Right' not in k});print('X',V.min(0),V.max(0))
