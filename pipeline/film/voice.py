# lip timing for this scene's recorded lines (free PocketSphinx aligner) -> lips.json ; mouth.npz: where the lips are
import pickle,json,numpy as np
from scipy.signal import resample_poly
from pocketsphinx import Decoder
d=pickle.load(open('/mnt/project-files/low-water-film/source-audio/lines.pkl','rb'));print({k:round(len(v)/48000,2) for k,v in d.items() if k in('i2','i3','w4','w5','w6','w7')})
T={'i2':'what','w4':'nothing','i3':'good','w5':'just how you make it'};o={}
for k,t in T.items():
    x=np.asarray(d[k],float);x=x if x.ndim==1 else x.mean(1);y=resample_poly(x,1,3);y=y/np.abs(y).max()*.8;b=(np.concatenate([np.zeros(3200),y,np.zeros(3200)])*32767).astype(np.int16).tobytes()
    D=Decoder(samprate=16000,bestpath=False,beam=1e-80,pbeam=1e-80,wbeam=1e-60);D.set_align_text(t);D.start_utt();D.process_raw(b,full_utt=True);D.end_utt();D.set_alignment();D.start_utt();D.process_raw(b,full_utt=True);D.end_utt()
    L=[(p.name.split('_')[0],round(p.start/100-.2,3),round((p.start+p.duration)/100-.2,3)) for w in D.get_alignment() for p in w]
    n=int(16000/24);e=[float(np.sqrt((y[i*n:(i+1)*n]**2).mean())) for i in range(len(y)//n)];o[k]=dict(ph=L,env=e,dur=len(x)/48000);print(k,L)
json.dump(o,open('lips.json','w'))
