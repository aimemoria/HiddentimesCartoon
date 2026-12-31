"""Cuts single hits out of CC0 field recordings into a library of named variations, levelled, with tails faded."""
import sys,glob,json,re,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfiltfilt
A='/home/claude/karolpiczak/esc-50/';SR=48000
lic={m[0]:(m[1],m[2],m[3]) for m in re.findall(r'- \[(\S+)\.ogg\]: clip derived from (.*?) \((http\S+)\) by .*? \[(CC0|CC-BY)\]',open(A+'LICENSE').read())}
def load(n):
    assert lic[n][2]=='CC0',n
    r,x=wavfile.read(glob.glob(A+f'audio/{n}-*.wav')[0]);x=x.astype(float)/32768;x=x if x.ndim==1 else x.mean(1);return resample_poly(x,160,147)
def onsets(x,gap=.14,th=.12,hp=150):
    y=np.abs(sosfiltfilt(butter(2,hp,'high',fs=SR,output='sos'),x));h=240;e=y[:len(y)//h*h].reshape(-1,h).max(1);p=np.concatenate([[0]*4,e[:-4]]);r=e-np.minimum.reduce([np.roll(e,k) for k in(1,2,3,4)]);o=[];m=e.max()
    for i in np.where((r>th*m))[0]:
        if not o or (i*h/SR-o[-1])>gap: o.append(i*h/SR)
    return o
SRC={};cat={}
def hit(kind,n,t,d,pre=.008,tail=.12):
    x=load(n);a=max(0,int((t-pre)*SR));y=x[a:a+int(d*SR)].copy();y-=y.mean();f=int(.004*SR);y[:f]*=np.linspace(0,1,f);g=min(len(y)//2,int(tail*SR));y[-g:]*=np.cos(np.linspace(0,np.pi/2,g))**2
    pk=np.abs(y).max();y=y/pk*.8;k=cat.setdefault(kind,0);cat[kind]+=1;fn=f'{kind}-{k+1}.wav';wavfile.write('lib/'+fn,SR,(y*32767).astype(np.int16));SRC[fn]={'from':lic[n][0],'link':lic[n][1],'licence':'CC0','clip':n,'at':round(t,2)}
if __name__=='__main__':
    for n in sys.argv[1:]:
        x=load(n);o=onsets(x);print(n,lic[n][2],[(round(t,2),round(float(np.abs(x[int(t*SR):int((t+.05)*SR)]).max()),2),round(float(np.mean(np.abs(x[int(t*SR):int((t+.05)*SR)])>.985)),3)) for t in o])
