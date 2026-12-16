from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from PIL import Image
import json,re,sys
dist=Path('outputs/gate-bank/dist').resolve()
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for name,val in attrs:
   if name in ('src','href') and val and not urlsplit(val).scheme:
    target=(f.parent/unquote(urlsplit(val).path)).resolve() if urlsplit(val).path else f
    assert target.exists(),(f.name,val)
for f in dist.rglob('*.html'):
 Links().feed(f.read_text())
d=json.loads((dist/'pi/data.js').read_text().removeprefix('const chapters=').removesuffix(';'))
for c in d:
 assert c['count']==sum(len(p['questions']) for p in c['pages'])
 for p in c['pages']:
  with Image.open(dist/'pi'/p['image']) as im:
   im.load()
assert len(d)==34 and sum(c['count'] for c in d)==1270
print(len(list(dist.rglob('*.html'))),'HTML pages verified;',sum(len(c['pages']) for c in d),'PI images verified')
# Chapter reader: every paper listed has a data file, and every question image it names opens.
papers=json.loads((dist/'papers.json').read_text());images=0;without=0
for p in papers:
 data=json.loads((dist/'data'/(p['code']+'.json')).read_text())
 assert sum(c.get('count',len(c['items'])) for c in data['chapters'])==p['count'],p['code']
 for c in data['chapters']:
  for cap,img,w,h,years,src,*flags in c["items"]:
   if not img:without+=1;continue
   with Image.open(dist/img) as im:assert im.size==(w,h),img
   images+=1
assert next(p for p in papers if p['code']=='PI')['count']==1270
print(len(papers),'papers verified;',images,'question images open;',without,'questions without an image')
