from pathlib import Path
from urllib import request,parse
import concurrent.futures as cf, re,html,json,subprocess
base=Path('work/classify')
src=Path('work/archive.html').read_text()
anchors=[(html.unescape(url),html.unescape(' '.join(re.sub('<[^>]+>','',s).split()))) for url,s in re.findall(r'<a\s+[^>]*href="([^"]+)"[^>]*>(.*?)</a>',src,re.S|re.I)]
rows=[]
for i,(url,name) in enumerate(anchors[:-1]):
 m=re.match(r'static/doc/download/(202[1-6])/(?:QPs/)?[^/]+\.pdf$',url,re.I)
 if not m:continue
 key,code=anchors[i+1]
 branch=re.match(r'[A-Z]{2}',code.upper())
 if not branch:continue
 rows.append(dict(year=m[1],name=name,code=code,branch=branch[0],url=parse.urljoin('https://gate2027.iitm.ac.in/',parse.quote(url)),key=parse.urljoin('https://gate2027.iitm.ac.in/',parse.quote(key)),id=str(len(rows))))
(base/'manifest.json').write_text(json.dumps(rows))
def fetch(r):
 f=base/(r['id']+'.txt')
 if f.exists():return
 try:
  with request.urlopen(r['url'],timeout=25) as res: data=res.read()
  p=subprocess.run(['pdftotext','-layout','-','-'],input=data,capture_output=True)
  if p.returncode==0 and p.stdout.strip():f.write_bytes(p.stdout)
 except Exception as e:print(r['id'],str(e),flush=True)
with cf.ThreadPoolExecutor(8) as pool:list(pool.map(fetch,rows))
print(len(rows),'sources',len(list(base.glob('*.txt'))),'extracted')
