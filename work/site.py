# Build the chapter-wise reader in outputs/gate-bank/dist from:
#   work/classify/questions.json  (chapter index from build.py)
#   work/crops/<pdf>/index.json   (question images from crop.py)
#   dist/pi/data.js               (the hand-made PI collection, kept as is)
# Every paper, PI included, gets data/<CODE>.json; the page template is work/site/.
from pathlib import Path
from PIL import Image
import json,re,shutil
DIST=Path('outputs/gate-bank/dist');TPL=Path('work/site')
papers=json.loads(Path('work/classify/questions.json').read_text())
pdfs=json.loads(Path('work/pdfs/index.json').read_text())
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
crops={}
def crop_index(stem):
 if stem not in crops:
  f=Path('work/crops')/stem/'index.json'
  crops[stem]={(p,n,k):(name,w,h) for p,n,k,name,w,h in json.loads(f.read_text())} if f.exists() else {}
 return crops[stem]
(DIST/'data').mkdir(exist_ok=True);qdir=DIST/'q'
if qdir.exists():shutil.rmtree(qdir)
listing=[];missing=0;used=0
for p in papers:
 if p['code']=='PI':continue  # PI uses the original collection below
 chapters=[]
 for name,qs in p['groups']:
  items=[]
  for i,pg,desc,n,k,*guess in qs:
   label,url,key,_=p['sources'][i];stem=pdfs.get(url,'')[:-4]
   hit=crop_index(stem).get((pg,n,k)) if stem else None
   if hit:
    dest=qdir/stem/hit[0];dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(Path('work/crops')/stem/hit[0],dest)
    img,w,h=f'q/{stem}/{hit[0]}',hit[1],hit[2];used+=1
   else:img,w,h=None,0,0;missing+=1
   items.append([desc,img,w,h,[label[:4]],f'{url}#page={pg}' if url.lower().endswith('.pdf') else url]+([1] if guess else []))  # 1 = best-guess chapter
  items.sort(key=lambda it:it[4][0],reverse=True)  # newest year first
  chapters.append(dict(name=name,slug=slug(name),review=name=='Awaiting chapter review',items=items))
 (DIST/'data'/f"{p['code']}.json").write_text(json.dumps(dict(code=p['code'],name=p['name'],chapters=chapters),ensure_ascii=False,separators=(',',':')))
 listing.append(dict(code=p['code'],name=p['name'],count=p['total'],tagged=p['tagged'],years=sorted({s[0][:4] for s in p['sources'] if s[3]})))
# PI: the hand-made collection, one item per collection page.
pi=json.loads((DIST/'pi/data.js').read_text().removeprefix('const chapters=').removesuffix(';'))
chapters=[]
for c in pi:
 items=[]
 for i,pg in enumerate(c['pages']):
  with Image.open(DIST/'pi'/pg['image']) as im:w,h=im.size
  cap='   /   '.join(f'{y} · {q}' for y,q in pg['questions']) or f"{c['name']} · page {i+1}"
  items.append([cap,'pi/'+pg['image'],w,h,sorted({y for y,_ in pg['questions']}),None])
 chapters.append(dict(name=c['name'],slug=slug(c['name']),review=False,count=c['count'],items=items))
(DIST/'data'/'PI.json').write_text(json.dumps(dict(code='PI',name='Production and Industrial Engineering',collection=True,chapters=chapters),ensure_ascii=False,separators=(',',':')))
listing.append(dict(code='PI',name='Production and Industrial Engineering',count=sum(c['count'] for c in pi),tagged=sum(c['count'] for c in pi),years=sorted({y for c in pi for pg in c['pages'] for y,_ in pg['questions']}),collection=True))
listing.sort(key=lambda p:p['code'])
(DIST/'papers.json').write_text(json.dumps(listing,ensure_ascii=False,separators=(',',':')))
for f in ('index.html','style.css','app.js'):shutil.copyfile(TPL/f,DIST/f)
(DIST/'.nojekyll').write_text('')  # GitHub Pages: serve files as built
for old in ('branches','library.js'):
 t=DIST/old
 if t.is_dir():shutil.rmtree(t)
 elif t.exists():t.unlink()
print('papers',len(listing),'question images',used,'without image',missing)
