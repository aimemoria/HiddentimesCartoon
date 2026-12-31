#!/usr/bin/env python3
"""The list of originals (approved.json beside this skill): one numbered original for each asset and state. Edits always start from it, never from an edited copy.
  approved.py list
  approved.py check [--root /mnt/project-files/blender-film] [NAME ...]      are the files still exactly the originals?
  approved.py add NAME FILE... --status approved|current --date 2026-12-31 --note "who said what" [--root ...]
'approved' only after the owner has seen it and said yes. 'current' is the newest working version, still waiting for a verdict. add never changes an old entry: it writes the next number, and a changed file needs its own file name. Exit code 1 = a file is missing or changed."""
import argparse,hashlib,json,sys
from pathlib import Path
LIB=Path(__file__).resolve().parents[1]/'approved.json'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while b:=f.read(1<<22):h.update(b)
    return h.hexdigest()
def check(L,root,names=()):
    out=[('FAULT',f'{k} is not in the list') for k in names if k not in L];n=0
    for k,vs in L.items():
        if names and k not in names:continue
        for v in vs:
            for f,s in v['files'].items():
                p=Path(root)/f;n+=1
                if not p.exists():out.append(('FAULT',f"{k} v{v['version']}: {f} is missing"))
                elif sha(p)!=s:out.append(('FAULT',f"{k} v{v['version']}: {f} has changed since it was recorded"))
    return out,n
def add(L,name,root,files,status,date,note):
    if status not in('approved','current'):raise SystemExit('status is approved or current')
    if status=='approved' and not note:raise SystemExit('an approval needs --note: when and how the owner said yes')
    new={f:sha(Path(root)/f) for f in files};old={f:(k,v['version'],s) for k,q in L.items() for v in q for f,s in v['files'].items()}
    for f,s in new.items():
        if f in old and old[f][2]!=s:raise SystemExit(f'{f} is the recorded file of {old[f][0]} v{old[f][1]} and has been changed: put the original back and save the new version under a new file name')
    vs=L.setdefault(name,[]);vs.append(dict(version=len(vs)+1,status=status,date=date,note=note,files=new));return vs[-1]
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('do',choices=['list','check','add']);a.add_argument('names',nargs='*');a.add_argument('--root',default='/mnt/project-files/blender-film');a.add_argument('--status');a.add_argument('--date');a.add_argument('--note',default='');a.add_argument('--lib',default=str(LIB));o=a.parse_args();p=Path(o.lib);L=json.loads(p.read_text()) if p.exists() else {}
    if o.do=='list':
        for k,vs in L.items():v=vs[-1];print(f"{k}  v{v['version']}  {v['status']}  {v['date']}  {v['note']}")
    elif o.do=='add':
        if not(o.date and len(o.names)>1):sys.exit('give a name, its files and --date')
        v=add(L,o.names[0],o.root,o.names[1:],o.status,o.date,o.note);p.write_text(json.dumps(L,indent=1,ensure_ascii=False)+'\n');print('recorded',o.names[0],'version',v['version'])
    else:
        r,n=check(L,o.root,o.names);print('FAULT' if r else 'PASS',n,'files compared')
        for x in r:print(' ',*x)
        sys.exit(bool(r))
