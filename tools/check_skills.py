#!/usr/bin/env python3
"""Checks the skills before a commit: headers, sizes, files they name, status words, private content. Exit code 1 = fix it."""
import re,sys,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1];bad=[];S=sorted((R/'.claude/skills').glob('*/SKILL.md'));say=lambda p,m:bad.append(f'{p}: {m}')
W=('Approved','Measured','Partly proven','Research','Untested','Rejected','Limited','Not approved','Not working yet')
NAMES={p.name for p in R.rglob('*') if p.is_file() and '.git' not in p.parts[len(R.parts):][:1]}
OK={'score.json','lips.json','plan.json','times.txt','report.json','props.npz','skirt.npy','film.blend','script.md','mix.wav','out.wav','stems.npz','shot.json','clip.mp4','set.blend','FACE.npz'}
if len(S)!=8:say('skills',f'{len(S)} found, 8 expected')
for p in S:
    t=p.read_text();n=p.parent.name;m=re.match(r'---\nname: (\S+)\ndescription: (.+)\n---\n',t)
    if not m:say(n,'header must be name and one-line description');continue
    if m[1]!=n:say(n,'name differs from its folder')
    if len(m[2])>1024 or 'Use ' not in m[2] or '<' in m[2]:say(n,'description: under 1024 characters, says when to use it, no angle brackets')
    if t.count('\n')>150:say(n,'over 150 lines')
    if '## Status of each technique' not in t:say(n,'no status table')
    else:
        for r in t.split('## Status of each technique')[1].split('\n## ')[0].splitlines():
            if r.startswith('| ') and not r.startswith(('| Technique','|--')) and not any('**'+w in r for w in W):say(n,'row without a status word: '+r[:70])
    for f in re.findall(r'(?<![\w<>{}*$/.])((?:[\w.\-]+/)*[\w\-]+\.(?:py|sh|json|md))\b',t):
        f=f.split('<repo>/')[-1]
        if '/' in f and not f.startswith(('character-work/','repo/')):
            if not any((b/f).exists() for b in(R,p.parent,R/'pipeline',R/'pipeline/film')):say(n,f'names a missing file: {f}')
        elif Path(f).name not in NAMES|OK and not f.startswith('character-work/'):say(n,f'names a missing file: {f}')
for f in('CLAUDE.md','UPDATING_SKILLS.md','PRODUCTION_STANDARDS.md','CREDITS.md','pipeline/README.md'):
    if not (R/f).exists():say(f,'missing')
for p in S:
    if p.parent.name not in (R/'CLAUDE.md').read_text():say('CLAUDE.md','does not mention '+p.parent.name)
files=subprocess.run(['git','ls-files','-co','--exclude-standard'],cwd=R,capture_output=True,text=True).stdout.split('\n')
for f in filter(None,files):
    q=R/f
    if not q.is_file():continue
    if q.suffix.lower() in('.wav','.mp3','.mp4','.png','.jpg','.jpeg','.pkl','.pdf','.blend','.npz'):say(f,'media or data file: keep it out of the public main branch')
    if q.stat().st_size>1_000_000:say(f,'over 1 MB')
    if f=='tools/check_skills.py':continue
    t=q.read_text(errors='replace')
    for k,x in(('e-mail address',r'[\w.+-]+@(?:gmail|outlook|yahoo|icloud)\.\w+'),('key',r'(?i)\b(?:sk|xi|ghp|github_pat|ak|as)[-_][A-Za-z0-9]{16,}'),('internal id',r'\b(?:cmsg|chan|session|env|user)_01[A-Za-z0-9]{8,}'),('voice id',r'(?i)voice_?id["\']?\s*[:=]\s*["\'][A-Za-z0-9]{16,}')):
        if re.search(x,t):say(f,'contains '+k)
print('\n'.join(bad) or f'PASS: {len(S)} skills');sys.exit(bool(bad))
