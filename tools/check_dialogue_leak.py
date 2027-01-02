#!/usr/bin/env python3
"""Keeps unpublished dialogue out of this public repository.
usage: python tools/check_dialogue_leak.py [folder] [--fix] [--shared /mnt/project-files]
Looks for text in scripts (.py .sh .json) that also stands in the private script or captions of the shared folder:
three or more words from it, a whole short line, or a longer text that contains a line of four or more words.
A single word without . ? ! at its end is NOT found: it could be any name in the code. Read voice scripts by eye.
--fix replaces the text with [line]. Exit 1 if any is left, 2 if something cannot be read. It prints places, never the words."""
import argparse, ast, io, json, pathlib, re, sys, tokenize
a = argparse.ArgumentParser(); a.add_argument('folder', nargs='?', default='.'); a.add_argument('--fix', action='store_true')
a.add_argument('--shared', default='/mnt/project-files'); a = a.parse_args()
norm = lambda s: ' '.join(re.sub(r"[^a-z ]", '', re.sub(r'[\s\-\u2014]+', ' ', s.lower())).split())
S = pathlib.Path(a.shared)
if not pathlib.Path(a.folder).is_dir(): print('no such folder:', a.folder); sys.exit(2)
try:
    caps = [c[2] for c in json.load(open(S/'blender-film/asset-first/scripts/short/caps_full.json'))['cap']]
    script = (S/'script.md').read_text()
except (OSError, KeyError, ValueError) as e:
    print('cannot read the private script or captions:', type(e).__name__); sys.exit(2)
private = ' ' + norm(script) + ' | ' + ' | '.join(map(norm, caps)) + ' '
whole = {norm(x) for x in caps + re.split(r'[.?!:"\u201c\u201d*\n]+', script)} - {''}
long = [f' {x} ' for x in map(norm, caps) if len(x.split()) >= 4]
Q = re.compile(rb'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'')

def secret(s):
    n = norm(s); k = len(n.split())
    if k >= 3 and f' {n} ' in private: return True
    if n in whole and (k >= 2 or s.rstrip()[-1:] in tuple('.?!')): return True
    return any(x in f' {n} ' for x in long)

def texts(p, b):
    """(start, end, decoded text, can be replaced) for every text in the file"""
    at = [0]
    for l in b.splitlines(True): at.append(at[-1] + len(l))
    if p.suffix == '.py':
        t = ast.parse(b)
        inside = {id(c) for f in ast.walk(t) if isinstance(f, ast.JoinedStr) for c in ast.walk(f)}   # parts of an f-string: report only
        for x in ast.walk(t):
            if isinstance(x, ast.Constant) and isinstance(x.value, str):
                yield at[x.lineno-1] + x.col_offset, at[x.end_lineno-1] + x.end_col_offset, x.value, id(x) not in inside
        for k in tokenize.tokenize(io.BytesIO(b).readline):
            if k.type == tokenize.COMMENT:
                s = at[k.start[0]-1] + len(k.line[:k.start[1]].encode()); c = k.string.encode(); hit = False
                for m in Q.finditer(c):
                    v = m[0][1:-1].decode(errors='replace')
                    if secret(v): hit = True; yield s + m.start(), s + m.end(), v, True
                if not hit: yield s, s + len(c), k.string, False
        return
    for m in Q.finditer(b):
        v = m[0][1:-1].decode(errors='replace')
        if p.suffix == '.json':
            try: v = json.loads(m[0])
            except ValueError: pass
        yield m.start(), m.end(), v, True

left = 0; unread = 0
for p in sorted(pathlib.Path(a.folder).rglob('*')):
    if p.suffix not in ('.py', '.sh', '.json') or '.git' in p.parts or not p.is_file(): continue
    try: b = p.read_bytes(); bad = [x for x in texts(p, b) if secret(x[2])]
    except (OSError, SyntaxError, ValueError, tokenize.TokenError) as e: unread += 1; print(f'{p}: cannot be checked ({type(e).__name__})'); continue
    new = b
    for s, e, v, ok in sorted(bad, reverse=True):
        if a.fix and ok: new = new[:s] + (b'"[line]"' if b[s:s+1] == b'"' else b"'[line]'") + new[e:]
        else: left += 1; print(f'{p}:{b.count(chr(10).encode(), 0, s) + 1}: private line')
    if new != b: p.write_bytes(new); print('cleaned', p)
print('no private dialogue left' if not left + unread else f'{left} private lines, {unread} files not checked'); sys.exit(2 if unread else bool(left))
