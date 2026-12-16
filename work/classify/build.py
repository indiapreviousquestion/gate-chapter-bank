from pathlib import Path
import re, json, math, html
from collections import defaultdict,Counter
from urllib.parse import urlparse
from functools import lru_cache
p=Path('work/classify'); out=p  # chapter index for work/site.py
rows=[r for r in json.loads((p/'manifest.json').read_text()) if 'answerkey' not in r['url'].lower()]
hist=Path('work/history/manifest.json')
if hist.exists():rows.extend(json.loads(hist.read_text()))
arc=Path('work/archive/manifest.json')  # 2007-2018 etc. from the official bulk archive (work/archive.py)
if arc.exists():rows.extend(json.loads(arc.read_text()))
BAD=set('where which values value following given consider correct only figure shown choose statements answer marks using with each method methods from both their also first second third total each when question equal will suppose then based these among more than most about different following best following choose respectively such option options true false select system systems general various some this that under over number numbers properties introduction basic concepts importance applications classification types including such definition effects principle principles subject core topics part same different used following calculated obtain assume assuming select nearest integer decimal places nearest round rounded data carry following marks part page gate madras indian guwahati institute organizing engineering'.split())
def tokens(s):
 words=re.findall(r'[a-z]{3,}',s.lower())
 return [(w[:-3]+'y' if w.endswith('ies') and len(w)>5 else w[:-1] if w.endswith('s') and not w.endswith(('ss','us','is')) and len(w)>4 else w) for w in words if w not in BAD]
def features(t):
 w=tokens(t); return set(w)|set(a+' '+b for a,b in zip(w,w[1:]))
syll={}
for f in (p/'syllabi').glob('*.txt'):
 groups=defaultdict(list); parent='';sub='';blank=True
 for raw in f.read_text().splitlines():
  line=raw.strip()
  if not line:blank=True;continue
  if 'Organizing Institute' in line:continue
  header=re.match(r'(?:Section|Part)\s+[A-Za-z0-9.]+\s*[:–-]?\s+(.+)$',line,re.I)
  subtitle=re.match(r'^([A-Z][^:;.]{2,62}):\s*(.*)$',line)
  if header:
   parent=' '.join(header[1].split()).rstrip(':.');sub=parent
  elif subtitle and (blank or sub==parent) and len(subtitle[1].split())<=8 and subtitle[1] not in ['Core Topics','Special Topics'] and not re.match(r'^(Important Note|Section|Part|Note|GATE|XE\d|XL\d|XH\d)',subtitle[1]):
   sub=' '.join(subtitle[1].split())
   if sub=='Applications':sub='Power Cycles, Refrigeration and Turbomachinery' if f.stem=='ME' else parent+' Applications'
   groups[sub].append(subtitle[2])
  elif sub and not re.search('Core Topics|Special Topics',line): groups[sub].append(line)
  blank=False
 syll[f.stem]={k:features(k+' '+' '.join(v)) for k,v in groups.items() if len(features(' '.join(v)))>2}
# Main papers whose GATE 2027 syllabus sections are the subjects students study: one chapter per
# section, except Engineering Mathematics, which keeps its topics (Linear Algebra, Calculus, ...).
SECTION_MODE={'CS','EE','EC','IN','CH'}
def by_section(f):
 groups=defaultdict(list);parent=None;sub=None
 for raw in f.read_text().splitlines():
  line=raw.strip()
  if not line or 'Organizing Institute' in line:continue
  h=re.match(r'Section\s+\d+\s*:?\s+(.+)$',line)
  if h:parent=' '.join(h[1].split()).rstrip(':.');parent=parent[0].upper()+parent[1:];sub=None;continue
  if not parent:continue
  if 'Mathematics' in parent:
   m=re.match(r'^([A-Z][^:;.]{2,62}):\s*(.*)$',line)
   if m and len(m[1].split())<=6:sub=' '.join(m[1].split());groups[sub].append(m[1]+' '+m[2]);continue
   groups[sub or parent].append(line)
  else:groups[parent].append(line)
 return {k:features(k+' '+' '.join(v)) for k,v in groups.items() if len(features(' '.join(v)))>2}
for code in SECTION_MODE:syll[code]=by_section(p/'syllabi'/(code+'.txt'))
syll['TF']=syll['XE9']
syll['IT']=syll['CS']
for chapters in syll.values():
 chapters.pop('Common Section',None)
 chapters.pop('Important Note for Candidates',None)
header=re.compile(r'^[ \t]*(?:Question\s+Number\s*:\s*|Q\s*\.\s*No\s*\.?\s*|Q\s*\.\s*|Q(?=\d))(\d{1,3})(?!\d)[.)]?\s*(.*)$')
number_only=re.compile(r'^\s*(\d{1,2})\.\s{2,}(.*)$')
def extract(r):
 historic=int(r['year'])<2021
 f=Path(r['txt']) if r.get('txt') else (Path('work/history') if historic else p)/(r['id']+'.txt')
 if not f.exists():return []
 qs=[];session='';section='';last=None;ga=not historic or int(r['year'])>=2014  # GA is Q.1-10 from 2014
 for page,txt in enumerate(f.read_text(errors='replace').split('\f'),1):
  lines=txt.splitlines()
  prefix=' '.join(l.strip() for l in lines[:5])
  som=re.search(r'\bSESSION\s*[-:]?\s*(\d+)\b',prefix,re.I)
  if som:session='Session '+som[1]
  match=re.search(r'\b(XE|XL)\s*[-–]\s*([A-U])\b|\b(XH)\s*[-–]\s*(C[1-6]|B1)\b',prefix)
  if match:section=match[0]
  if re.search(r'General Aptitude',prefix,re.I):ga=True
  elif historic and int(r['year'])<2014:ga=False
  if r['year']=='2021' and 'General Aptitude' not in prefix and last and last[0]==10:ga=False
  for line in lines:
   m=header.match(line)
   if not m and r['id']=='82' and r['year']=='2024':m=number_only.match(line)
   if m and not re.match(r'^\s*(?:[-–—]|to\s+Q|&\s*Q)',m[2],re.I):
    n=int(m[1])
    if not 1<=n<=350:continue
    if n>10:ga=False
    last=[n,page,[m[2]],session,section,ga]
    qs.append(last)
   elif last and not m and not re.search(r'Organizing Institute|Page\s+\d+|GATE\s+20\d\d',line):last[2].append(line)
 if r.get('txt'):qs=qs[next((j for j,q in enumerate(qs) if q[0]==1),0):]  # skip instruction pages (archive papers)
 return qs
@lru_cache(maxsize=None)
def model(codes):
 docs={}
 for code in codes:
  for title,feats in syll.get(code,{}).items():docs.setdefault(title,set()).update(feats)
 inverted=defaultdict(list)
 for k,v in docs.items():
  for feat in v:inverted[feat].append(k)
 return docs,inverted
def chapter(r,item):
 n,page,lines,session,sect,ga=item
 if ga and n<=10:return 'General Aptitude'
 if (2010<=int(r['year'])<=2013 or r['year']=='2017') and 56<=n<=65:return 'General Aptitude'  # GA was Q.56-65 in 2010-2013 and in the 2017 response sheets
 branch=r['branch']; codes=[branch]
 if branch in ('XH','XE','XL'):
  if branch=='XH' and re.search(r'C([1-6])',r['code']):codes=['XH0','XH'+re.search(r'C([1-6])',r['code'])[1]]
  elif branch in ('XE','XL') and sect:
   char=re.sub('[^A-Z]','',sect)[-1]; offset=ord(char)-ord('A' if branch=='XE' else 'P');codes=[branch+str(offset)]
  else:codes=[c for c in syll if c.startswith(branch) and len(c)>2]
 docs,inv=model(tuple(codes)); points=Counter(); evidence=Counter()
 for ft in sorted(features(' '.join(lines))):
  keys=inv.get(ft,[])
  if not keys:continue
  weight=math.log((len(docs)+1)/(len(keys)+.3))*(2.5 if ' ' in ft else 1)
  for k in keys:
   points[k]+=weight;evidence[k]+=1
 if points:
  best=points.most_common(2); k,s=best[0]; other=best[1][1] if len(best)>1 else 0
  if evidence[k]>=2 and s>=4 and s>other*1.22:return k
 return 'Awaiting chapter review'
esc=html.escape
MAIN={'ME','CE','CS','EC','EE','IN','CH'}  # papers with hand-picked key phrases (keywords.json)
ALL=True  # second pass and closest-chapter fallback for every paper
# Hand-picked key phrases per GATE 2027 syllabus chapter (work/classify/keywords.json); "_math" is shared.
KW=json.loads((p/'keywords.json').read_text())
MANUAL=json.loads((p/'manual.json').read_text()) if (p/'manual.json').exists() else {}
@lru_cache(maxsize=None)
def kw_patterns(branch):
 chapters=set(syll.get(branch,{}))
 table={k:v for k,v in KW['_math'].items() if k in chapters}
 table.update(KW.get(branch,{}))
 return {k:[re.compile(r'(?<![a-z0-9])'+re.escape(ph.strip()) + (r'(?![a-z])' if ph.endswith(' ') else '')) for ph in v] for k,v in table.items()}
def keyword_label(branch,text):
 t=' '.join(text.lower().split())
 hits=sorted(((sum(1 for rx in rxs if rx.search(t)),k) for k,rxs in kw_patterns(branch).items()),reverse=True)
 if not hits:return None
 (h1,k1),(h2,_)=hits[0],(hits[1] if len(hits)>1 else (0,''))
 if h1>=2 and h1>=2*h2:return k1
 if h1==1 and h2==0 and len(t)>40:return k1
 return None  # niche papers keep the first pass only, for now
REVIEW='Awaiting chapter review'
def second_pass(entries,branch):
 # TF-IDF profile per chapter from its confidently sorted questions plus its syllabus text;
 # an unsorted question joins the closest chapter when it is clearly closer than the runner-up.
 df=Counter(f for e in entries for f in e[1]);N=len(entries)
 idf=lambda f:math.log((N+1)/(df[f]+1))
 prof=defaultdict(Counter)
 for label,fs,*_ in entries:
  if label!=REVIEW:
   for f in fs:prof[label][f]+=1
 for title,fs in syll.get(branch,{}).items():
  for f in fs:prof[title][f]+=2
 norm={k:math.sqrt(sum((v*idf(f))**2 for f,v in c.items())) or 1 for k,c in prof.items()}
 def best(fs,skip=None):
  sc=sorted(((sum(prof[k][f]*idf(f)**2 for f in fs if f in prof[k])/norm[k],k) for k in prof if k!='General Aptitude'),reverse=True)  # GA is set by position
  return sc[0],(sc[1] if len(sc)>1 else (0,''))
 agree=total=moved=0
 for e in entries:
  label,fs=e[0],e[1]
  if not fs:continue
  (s1,k1),(s2,_)=best(fs)
  ok=s1>=MIN_SCORE and s1>=s2*MARGIN
  if label==REVIEW:
   if ok:e[0]=k1;moved+=1;MOVED.append((branch,k1,e[2]))
   elif s1>0 and len(fs)>=6:e[0]=k1;e[3].append(1);FORCED.append((branch,k1,e[2]))  # closest chapter, lower confidence: flagged as a best guess
  elif ok:total+=1;agree+=k1==label
 STATS.append((branch,moved,agree,total))
MIN_SCORE=float(__import__('os').environ.get('MIN_SCORE',0.8));MARGIN=float(__import__('os').environ.get('MARGIN',1.8));STATS=[];MOVED=[];KWLOG=[];FORCED=[]
PDFS=json.loads(Path('work/pdfs/index.json').read_text())
@lru_cache(maxsize=None)
def image_text(url):
 # work/ocr-crops.py output, for papers whose question text is an image (2015, 2017, 2020)
 f=Path('work/ocr-crops')/(PDFS.get(url,'')[:-4]+'.json')
 return json.loads(f.read_text()) if url in PDFS and f.exists() else {}
by=defaultdict(list)
for r in rows:by[r['branch']].append(r)
papers=[];stats=[]
for branch,rs in sorted(by.items()):
 groups=defaultdict(list);sources=[];name=rs[0]['name']
 if branch=='XH':name='Humanities and Social Sciences'
 if branch=='GG':name='Geology and Geophysics'
 seen=Counter();entries=[]
 for i,r in enumerate(rs):
  qs=extract(r)
  src=r['year']+' · '+r['code']
  sources.append([src,r['url'],r['key'],len(qs)])
  for q in qs:
   n,page,_,session,sect,_=q
   k=seen[(i,page,n)];seen[(i,page,n)]+=1
   extra=image_text(r['url']).get(f'{page}-{n}-{k}.webp')  # question text read from its image
   if extra:q[2]=q[2]+[extra]
   label=chapter(r,q)
   if (branch in MAIN or ALL) and label!='General Aptitude':
    kw=keyword_label(branch,' '.join(q[2]))
    if kw and kw!=label:KWLOG.append((branch,label,kw,' '.join(' '.join(q[2]).split())[:120]))
    label=kw or label
   label=MANUAL.get(branch,{}).get(f"{' · '.join(s for s in (src,session,sect,'Q'+str(n)) if s)}|p{page}|k{k}",label)  # hand-checked
   entries.append([label,features(' '.join(q[2])),' '.join(' '.join(q[2]).split())[:150],[i,page,' · '.join(s for s in (src,session,sect,'Q'+str(n)) if s),n,k]])
 if branch in MAIN or ALL:second_pass(entries,branch)
 for label,_,_,item in entries:groups[label].append(item)
 if __import__('os').environ.get('DUMP_REVIEW')==branch:(out/'review-sample.txt').write_text('\n'.join(f"{e[3][2]}|p{e[3][1]}|k{e[3][4]} :: {e[2]}" for e in entries if e[0]==REVIEW))
 tagged=sum(len(v) for k,v in groups.items() if k!='Awaiting chapter review');total=sum(map(len,groups.values()))
 stats.append((branch,len(rs),total,tagged))
 papers.append(dict(code=branch,name=name,files=len(rs),total=total,tagged=tagged,sources=sources,
  groups=[[k,groups[k]] for k in sorted(groups,key=lambda k:(k=='Awaiting chapter review',k))]))
# Chapter index consumed by work/site.py, which builds the reader and copies question crops.
(out/'questions.json').write_text(json.dumps(papers,ensure_ascii=False,separators=(',',':')))
(out/'keyword-sample.txt').write_text('\n'.join(f'{b} | {old} -> {new} | {t}' for b,old,new,t in __import__('random').Random(2).sample(KWLOG,min(70,len(KWLOG)))))
(out/'forced-sample.txt').write_text('\n'.join(f'{b} | {k} | {t}' for b,k,t in __import__('random').Random(5).sample(FORCED,min(80,len(FORCED)))))
print('closest-chapter fallback:',len(FORCED))
(out/'second-pass-sample.txt').write_text('\n'.join(f'{b} | {k} | {t}' for b,k,t in __import__('random').Random(1).sample(MOVED,min(60,len(MOVED)))))
print('second pass (paper, moved from review, agree, checked):',STATS)
print(stats);print('TOTAL',*[sum(s[i] for s in stats) for i in (1,2,3)])
