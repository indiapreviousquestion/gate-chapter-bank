from pathlib import Path
import urllib.request,concurrent.futures,subprocess,json
p=Path('work/history')
papers={r['branch']:r['name'] for r in reversed(json.loads(Path('work/classify/manifest.json').read_text()))}
papers.update(IT='Information Technology')
starts={'BM':2020,'DA':2024,'ES':2021,'XH':2021,'NM':2022,'GE':2022,'EY':2014,'PE':2016,'ST':2019,'BT':2010}
def get(t):
 code,year=t
 if year<starts.get(code,2007) or (code=='IT' and year>2008):return
 f=p/f'{year}-{code}.txt'
 url=f'https://gate2024.iisc.ac.in/wp-content/uploads/{year}/{code.lower()}_{year}.pdf'
 if f.exists():return dict(year=str(year),branch=code,name=papers[code],code=code,url=url,key='',id=f.stem)
 try:
  with urllib.request.urlopen(url,timeout=16) as response:b=response.read()
  if not b.startswith(b'%PDF'):return
  r=subprocess.run(['pdftotext','-layout','-','-'],input=b,capture_output=True)
  if r.returncode:return
  f.write_bytes(r.stdout)
  return dict(year=str(year),branch=code,name=papers[code],code=code,url=url,key='',id=f.stem)
 except Exception:return
with concurrent.futures.ThreadPoolExecutor(6) as ex:
 rows=[r for r in ex.map(get,[(c,y) for y in range(2020,2006,-1) for c in papers]) if r]
(p/'manifest.json').write_text(json.dumps(rows))
print(len(rows))
