"""permanent check: a sudden jump between neighbouring pictures inside a cut (light or camera switch). jumps.py framesdir"""
import sys,os,numpy as np;sys.path.insert(0,'/root/short');from PIL import Image;from order import CUTS
bad=0
for c in CUTS:
    L=[f'{sys.argv[1]}/{c[0]}_{k:03d}.png' for k in range(c[3])];m=[k for k,p in enumerate(L) if not os.path.exists(p)]
    if m:miss=globals().get('miss',0)+len(m);continue
    I=[np.asarray(Image.open(p).convert('L').resize((72,128)),float) for p in L];d=np.array([abs(a-b).mean() for a,b in zip(I,I[1:])])
    for i in range(1,len(d)-1):
        n=max(d[i-1],d[i+1])
        if d[i]>1.6*n+1:print('JUMP',c[0],i,d[i].round(1),'beside',n.round(1));bad+=1
print('jumps:',bad,'pictures still missing',globals().get('miss',0))
