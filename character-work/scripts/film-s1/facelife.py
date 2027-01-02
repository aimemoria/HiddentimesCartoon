"""Check: does any face hold still? largest quiet stretch where the sum of all muscle changes stays under a limit"""
import sys;sys.path.insert(0,'/root/s1');import faces,numpy as np,importlib
import faces_v1
for w in('w2','i3'):
    for nm,m in(('old',faces_v1),('new',faces)):
        o=m.curves(w)[0];V=np.array([o[k] for k in o if not k.startswith(('eyeBlink','eyeLook'))]);v=np.abs(np.diff(V,axis=1)).sum(0);q=np.convolve(v,np.ones(12)/12,'same');run=best=0;at=0
        for f,x in enumerate(q):
            run=run+1 if x<.035 else 0
            if run>best:best,at=run,f
        print('LIFE',w,nm,'mean change/frame',v.mean().round(3),'longest still stretch',best,'frames, ends',at,'max jump',v.max().round(2),v.argmax())
