"""Verify local integrity or retrieve only retained camera originals into a new directory."""
from register import *
import sys,time
def verify():
 for line in (D/'snapshot.sha256').read_text().splitlines():
  digest,file=line.split('  ',1)
  assert sha(D/file)==digest,file
 print('Snapshot OK')
def recover(folder):
 import requests
 dest=Path(folder)
 dest.mkdir(exist_ok=False)
 for r in csv.DictReader((D/'intake_manifest.csv').open(encoding='utf-8-sig')):
  if r['license']=='unknown':
   print('not automatically re-downloading unclear rights:',r['id']);continue
  path=dest/Path(r['local_original']).name
  reply=requests.get(r['source_url'],timeout=(20,90))
  reply.raise_for_status()
  assert hashlib.sha256(reply.content).hexdigest()==r['sha256'],r['id']
  path.write_bytes(reply.content)
  time.sleep(1)
if __name__=='__main__':
 if len(sys.argv)==1:verify()
 elif len(sys.argv)==3 and sys.argv[1]=='--download':recover(sys.argv[2])
 else:raise SystemExit('Use no arguments for verification or --download NEW_DIRECTORY for licensed originals.')
