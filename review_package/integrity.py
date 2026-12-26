"""Verify the unmodified, extracted review package before rebuilding."""
import hashlib,sys
from pathlib import Path
root=Path(__file__).resolve().parent
idx=(root/'SHA256SUMS').read_text().splitlines()
for line in idx:
    h,name=line.split('  ',1)
    path=(root/name).resolve()
    if root not in path.parents or hashlib.sha256(path.read_bytes()).hexdigest()!=h:
        sys.exit('Checksum mismatch: '+name)
print(len(idx),'package digests matched')
