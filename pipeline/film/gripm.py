# joints and tips of the gripping hand in the cup's own frame (mm): h = out along the handle, d = forward, u = up; zero = middle of the handle bar
import sys,json,numpy as np
import perf as p
def show(R,L,r,f,who):
    D,P=R.fk(L,r);I=R.i;M=p.MM[f];c=p.hc[f];print(who,'frame',f,'wrist',((P[f,I['RightHand']]-c)@M*1e3).round())
    for n in('Thumb','Index','Middle','Ring','Pinky'):
        q=[P[f,I[f'RightHand{n}{k}']] for k in(1,2,3)];q.append(q[2]+D[f,I[f'RightHand{n}3']]@((R.h[I[f'RightHand{n}3']]-R.h[I[f'RightHand{n}2']])*.9));print(f'  {n:7}',[((x-c)@M*1e3).round().astype(int).tolist() for x in q])
show(p.W,p.L,p.r,425,'Will');show(p.A,p.Li,p.ri,150,'Ina');print('HR',p.HR,'MR',p.MR,'MH',p.MH)
