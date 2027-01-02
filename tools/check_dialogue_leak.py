#!/usr/bin/env python3
"""Keeps unpublished dialogue out of this public repository.
usage: python tools/check_dialogue_leak.py [folder] [--fix] [--shared /mnt/project-files]
Looks for quoted text in scripts that also stands in the private script or captions of the shared folder.
--fix replaces it with [line]. Exit 1 if any is left, 2 if the private files cannot be read. It prints places, never the words."""
import argparse, json, pathlib, re, sys
a = argparse.ArgumentParser(); a.add_argument('folder', nargs='?', default='.'); a.add_argument('--fix', action='store_true')
a.add_argument('--shared', default='/mnt/project-files'); a = a.parse_args()
norm = lambda s: ' '.join(re.sub(r"[^a-z ]", '', re.sub(r'[\s\-\u2014]+', ' ', s.lower())).split())
S = pathlib.Path(a.shared)
try:
    caps = json.load(open(S/'blender-film/asset-first/scripts/short/caps_full.json'))['cap']
    private = ' ' + norm((S/'script.md').read_text()) + ' | ' + ' | '.join(norm(c[2]) for c in caps) + ' '
except (OSError, KeyError, ValueError) as e:
    print('cannot read the private script or captions:', type(e).__name__); sys.exit(2)
Q = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'')
left = 0
for p in sorted(pathlib.Path(a.folder).rglob('*')):
    if p.suffix not in ('.py', '.sh', '.json') or '.git' in p.parts: continue
    t = p.read_text(errors='replace')
    def f(m):
        global left
        n = norm(m[0][1:-1])
        if len(n.split()) < 3 or f' {n} ' not in private: return m[0]
        if a.fix: return m[0][0] + '[line]' + m[0][0]
        left += 1; print(f'{p}:{t.count(chr(10), 0, m.start()) + 1}: private line'); return m[0]
    new = Q.sub(f, t)
    if new != t: p.write_text(new); print('cleaned', p)
print('no private dialogue left' if not left else f'{left} private lines'); sys.exit(bool(left))
