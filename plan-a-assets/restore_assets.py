"""Restore the three large binary assets from lossless Git file chunks."""
import hashlib, json
from pathlib import Path
root = Path(__file__).resolve().parent
manifest = json.loads((root / 'asset-parts/manifest.json').read_text())
for name, info in manifest.items():
    target = root / name
    if target.exists():
        if hashlib.sha256(target.read_bytes()).hexdigest() != info['sha256']:
            raise RuntimeError(f'Existing file differs; will not overwrite: {target}')
        print(f'Already verified: {name}')
        continue
    data = b''.join((root / part).read_bytes() for part in info['parts'])
    if len(data) != info['size'] or hashlib.sha256(data).hexdigest() != info['sha256']:
        raise RuntimeError(f'Asset checksum mismatch: {name}')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(f'Restored and verified: {name}')
