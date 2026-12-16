# Download every official question paper referenced in branches/data.json into work/pdfs/.
# Files are named by a hash of the URL; work/pdfs/index.json maps URL -> file.
from pathlib import Path
import json,hashlib,urllib.request,concurrent.futures as cf
out=Path('work/pdfs');out.mkdir(exist_ok=True)
d=json.loads(Path('outputs/gate-bank/dist/branches/data.json').read_text())
urls=sorted({s[1] for p in d for s in p['sources'] if s[3]})
def name(u):return hashlib.sha1(u.encode()).hexdigest()[:16]+'.pdf'
def get(u):
 f=out/name(u)
 if f.exists() and f.stat().st_size>1000:return u,'cached'
 try:
  with urllib.request.urlopen(u,timeout=60) as r:b=r.read()
  if not b.startswith(b'%PDF'):return u,'not a pdf'
  f.write_bytes(b);return u,'ok'
 except Exception as e:return u,'error '+str(e)[:80]
with cf.ThreadPoolExecutor(4) as ex:res=list(ex.map(get,urls))
(out/'index.json').write_text(json.dumps({u:name(u) for u,s in res if s in('ok','cached')},indent=0))
bad=[r for r in res if r[1] not in('ok','cached')]
print(len(urls),'papers',len(res)-len(bad),'saved');[print(*b) for b in bad]
