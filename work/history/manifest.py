from pathlib import Path
import json
p=Path('work/history')
papers={r['branch']:r['name'] for r in reversed(json.loads(Path('work/classify/manifest.json').read_text()))}
papers['IT']='Information Technology'
rows=[]
for f in sorted(p.glob('20??-*.txt'),reverse=True):
 year,c=f.stem.split('-')
 url=f'https://gate2024.iisc.ac.in/wp-content/uploads/{year}/{c.lower()}_{year}.pdf'
 rows.append(dict(year=year,branch=c,name=papers[c],code=c,url=url,key='',id=f.stem))
(p/'manifest.tmp').write_text(json.dumps(rows))
(p/'manifest.tmp').replace(p/'manifest.json')
print(len(rows),len(set(r['branch'] for r in rows)),sum(bool(f.read_text().strip()) for f in p.glob('20??-*.txt')))
