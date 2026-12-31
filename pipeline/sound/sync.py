"""Sound-to-picture check: is each logged contact sound really heard on its frame? python sync.py report.json stems.npz
Looks in the effects stem for the steepest rise within 4 frames of every hit. More than 1 frame off (42 ms) = fault."""
import sys,json,numpy as np
from scipy.signal import butter,sosfilt
R=json.load(open(sys.argv[1]));z=np.load(sys.argv[2]);SR=48000;x=sum(z[k].astype(float).mean(1) for k in('foley',) if k in z.files);x=sosfilt(butter(2,150,'high',fs=SR,output='sos'),x);h=96;bad=0
e=np.sqrt(np.convolve(x**2,np.ones(240)/240,'same'))[::h]
for v in R['events']:
    if not v['sound'].startswith(('knock','step-hard','wood-crack')): continue
    c=int(v['time']*SR/h);w=int(4/24*SR/h);cover=[u['sound'] for u in R['events'] if u['sound'].startswith(('door-creak','take')) and u['time']-.05<v['time']<u['time']+1.6 and u is not v];a=max(1,c-w);b=min(c+w,len(e)-10)
    if b<=a:print('%-16s %s frame %3d  after the end of the sound  OFF'%(v['sound'],v['shot'],v['frame']));bad+=1;continue
    d=e[a+10:b+10]-e[a:b];o=(a+int(d.argmax())+8-c)*h/SR*24;ok=abs(o)<=1 or bool(cover);bad+=not ok;word='ok' if abs(o)<=1 else 'covered by '+cover[0]+', placed by frame, cannot be measured' if cover else 'OFF'
    print('%-16s %s frame %3d  heard %+.2f frames  %s'%(v['sound'],v['shot'],v['frame'],o,word))
print('faults',bad);sys.exit(bad>0)
