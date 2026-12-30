"""Rebuild the two finished-character Blender files from their parts, and check them. Run: python3 restore_files.py"""
import hashlib, json
from pathlib import Path

root = Path(__file__).resolve().parent
for name, info in json.loads((root / 'file-parts/manifest.json').read_text()).items():
    target = root / name
    if target.exists():
        if hashlib.sha256(target.read_bytes()).hexdigest() != info['sha256']:
            raise SystemExit(f'A different file is already there, nothing overwritten: {target}')
        print('Already there and verified:', name)
        continue
    data = b''.join((root / 'file-parts' / p).read_bytes() for p in info['parts'])
    if len(data) != info['size'] or hashlib.sha256(data).hexdigest() != info['sha256']:
        raise SystemExit(f'Check failed, download the parts again: {name}')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print('Restored and verified:', name)
