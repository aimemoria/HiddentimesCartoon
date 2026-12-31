#!/usr/bin/env python3
"""Counts a script before anyone animates it: words, speakers, scenes, silent stretches, likely length.
  script_stats.py script.md [--wpm 150] [--pause 1.0] [--action 1.7]
Format: '## 1. Scene name (0:00 to 0:50)', '**NAME (note):** spoken words', '*action in italics*'.
Length = words at --wpm + a pause per speech + --action seconds per action sentence. Defaults were set on one finished soundtrack (13:17), so it is an ESTIMATE; the recorded voices decide."""
import argparse,re
from collections import Counter
def read(t):
    sc=[];cur=None
    for l in t.splitlines():
        l=l.strip();h=re.match(r'##\s+(.*)',l)
        if h:cur=dict(name=h[1],words=Counter(),speeches=0,actions=0,first=None);sc.append(cur);continue
        if not cur or not l:continue
        s=re.match(r"\*\*([A-Z][A-Z' .]+?)\s*(?:\(.*?\))?:\*\*\s*(.*)",l)
        if s:
            cur['words'][s[1].strip()]+=len(re.findall(r"[\w']+",re.sub(r'\*.*?\*|\(.*?\)','',s[2])));cur['speeches']+=1;cur['first']=cur['first'] or 'speech'
        elif l.startswith('*') and not l.startswith('**'):cur['actions']+=max(1,len(re.findall(r'[.!?](?:\s|\*|$)',l)));cur['first']=cur['first'] or 'action'
    return sc
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('script');a.add_argument('--wpm',type=float,default=150);a.add_argument('--pause',type=float,default=1.);a.add_argument('--action',type=float,default=1.7);o=a.parse_args();sc=read(open(o.script).read());T=0;W=Counter();mm=lambda s:f'{int(s//60)}:{int(s%60):02d}'
    for c in sc:
        w=sum(c['words'].values())
        if not w and not c['actions']:continue
        s=w/o.wpm*60+c['speeches']*o.pause+c['actions']*o.action;print(f"{mm(T):>6}  {s:5.0f} s  {w:4d} words  {len(c['words'])} voices  {c['actions']:2d} actions  {c['name'][:50]}");T+=s;W+=c['words']
        if s>150:print('        LOOK: longer than 2.5 minutes. What turns inside this scene?')
        if len(c['words'])>3:print('        LOOK: more than 3 speaking people is costly to animate')
    n=sum(W.values());print('total',mm(T),'estimated,',n,'spoken words,',len(W),'voices:',', '.join(f'{k} {100*v//max(n,1)}%' for k,v in W.most_common()))
    if n and T:print(f'spoken words per finished minute: {n/T*60:.0f}')
