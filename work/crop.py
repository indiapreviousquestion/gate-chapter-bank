# Crop every question of the official GATE papers in work/pdfs/ into its own image.
# A question runs from its "Q.n" header to the next header (or a section break),
# continuing onto the next page when needed. Running headers/footers are trimmed.
# Output: work/crops/<pdf stem>/<page>-<n>-<k>.webp plus work/crops/<pdf stem>/index.json
# (k counts repeats of the same number on one page, matching build.py's extraction order).
# Usage: python3 work/crop.py [pdf-stem ...]   (no args = all papers)
from pathlib import Path
from collections import Counter
from PIL import Image
import re,sys,json,html,subprocess,tempfile,concurrent.futures as cf
SRC=Path('work/pdfs');OUT=Path('work/crops');DPI=120;S=DPI/72
HEADER=re.compile(r'^(?:Question\s+Number\s*:\s*|Q\s*\.\s*No\s*\.?\s*|Q\s*\.\s*|Q(?=\d))(\d{1,3})(?!\d)[.)]?\s*(.*)$')
NUMONLY=re.compile(r'^(\d{1,2})\.\s+(.*)$')
STOP=re.compile(r'^(Options\s*:\s*$|2SWLRQV|Correct Answer|&RUUHFW|END OF|Q\s*\.?\s*\d+\s*(?:[-–—]|to)\s*Q|.*carry\s+(?:ONE|TWO)\s+marks?|General Aptitude|Common Data|Linked Answer|Statement for Linked|.*Instructions)',re.I)
LINE=re.compile(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>',re.S)
def pages_of(pdf):
 ocr=Path('work/ocr')/(pdf.stem+'.json')  # scanned papers: line boxes from work/ocr.py
 if ocr.exists():return [(W,H,[tuple(l) for l in ls]) for W,H,ls in json.loads(ocr.read_text())]
 x=subprocess.run(['pdftotext','-bbox-layout',str(pdf),'-'],capture_output=True,text=True).stdout
 out=[]
 for pg in re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>',x,re.S):
  W,H=float(pg[0]),float(pg[1]);lines=[]
  for m in LINE.finditer(pg[2]):
   t=html.unescape(' '.join(re.findall(r'>([^<]*)</word>',m[5]))).strip()
   if t:lines.append((float(m[1]),float(m[2]),float(m[3]),float(m[4]),t))
  out.append((W,H,sorted(lines,key=lambda l:(round(l[1]),l[0]))))
 return out
def chrome(pages):
 # Lines repeated (digits ignored) on many pages near the top or bottom edge are running headers/footers.
 key=lambda t:re.sub(r'\d+','#',t)
 edge=lambda l,H:(l[1]<.15*H or l[3]>.85*H) and len(l[4])>=8 and not HEADER.match(l[4]) and not re.match(r'^\(?[A-Da-d]\)',l[4])
 c=Counter(k for W,H,ls in pages for k in {key(l[4]) for l in ls if edge(l,H)})
 rep={k for k,v in c.items() if v>=max(3,.4*len(pages))}
 bounds=[]
 for W,H,ls in pages:
  isc=lambda l:edge(l,H) and key(l[4]) in rep
  top=[l[3] for l in ls if isc(l) and l[1]<.15*H];bot=[l[1] for l in ls if isc(l) and l[3]>.85*H]
  body=[l for l in ls if not isc(l)]
  x0=min([l[0] for l in body],default=.06*W);x1=max([l[2] for l in body],default=.94*W)
  bounds.append((max(top,default=18)+3,min(bot,default=H-18)-3,max(0,x0-10),min(W,x1+10),body))
 return bounds
def trim(im,pad=10):
 # Trim to the dark pixels (text, lines, figures); light watermarks stay out of the bounding box.
 box=im.point(lambda v:255 if v<150 else 0).getbbox()
 if not box:return None
 x0,y0,x1,y1=box
 return im.crop((max(0,x0-pad),max(0,y0-pad),min(im.width,x1+pad),min(im.height,y1+pad)))
def crop(stem):
 pdf=SRC/(stem+'.pdf');dest=OUT/stem
 if (dest/'index.json').exists():return stem,'cached'
 pages=pages_of(pdf)
 if not pages:return stem,'no text'
 bounds=chrome(pages);numonly=any('MA24S4' in u for u,f in json.loads((SRC/'index.json').read_text()).items() if f==stem+'.pdf')
 marks=[]  # (page index, y, kind, n)
 for i,(top,bot,x0,x1,body) in enumerate(bounds):
  for l in body:
   if not top<=l[1]<=bot:continue
   m=HEADER.match(l[4]) or (numonly and NUMONLY.match(l[4]))
   if m and not re.match(r'^\s*(?:[-–—]|to\s+Q|&\s*Q)',m[2],re.I) and 1<=int(m[1])<=350:
    # The question text beside the label can start a little above it.
    y0=min([l[1]]+[o[1] for o in body if o[0]>l[0]+5 and l[1]-16<=o[1]<=l[1]])
    marks.append((i,y0,'q',int(m[1])))
   elif STOP.match(l[4]):marks.append((i,l[1],'stop',0))
 marks.sort()
 if (Path('work/ocr')/(stem+'.json')).exists():
  # Scanned papers: question numbers quoted on the instruction pages come before the first Q.1.
  first=next((j for j,m in enumerate(marks) if m[2]=='q' and m[3]==1),0);marks=marks[first:]
 dest.mkdir(parents=True,exist_ok=True);index=[];seen=Counter()
 with tempfile.TemporaryDirectory(dir='work') as tmp:
  subprocess.run(['pdftoppm','-r',str(DPI),'-gray','-png',str(pdf),tmp+'/p'],check=True)
  imgs=sorted(Path(tmp).glob('p-*.png'),key=lambda p:int(p.stem.split('-')[-1]))
  for j,(pi,y,kind,n) in enumerate(marks):
   if kind!='q':continue
   nxt=next(((p2,y2) for p2,y2,_,_ in marks[j+1:]),None)
   end_pi,end_y=nxt if nxt and nxt[0]<=pi+1 else (pi,bounds[pi][1])
   slices=[(pi,y-4,end_y-4 if end_pi==pi else bounds[pi][1])]
   # Continue onto the next page when it has question text before the next header,
   # or when this page holds only the header (the body is an image on the next page).
   def tall(sp,a,b):
    with Image.open(imgs[sp]) as im:t=trim(im.crop((0,int(a*S),im.width,int(max(b,a+1)*S))))
    return t.height if t else 0
   if end_pi==pi+1 and (any(bounds[pi+1][0]<=l[1]<end_y-2 for l in bounds[pi+1][4]) or tall(*slices[0])<60):slices.append((pi+1,bounds[pi+1][0],end_y-4))
   parts=[]
   for sp,a,b in slices:
    if b-a<6:continue
    with Image.open(imgs[sp]) as im:
     part=trim(im.crop((0,int(a*S),im.width,int(b*S))))
    if part:parts.append(part)
   if not parts:continue
   w=max(p.width for p in parts);h=sum(p.height for p in parts)+12*(len(parts)-1)
   out=Image.new('L',(w,h),255);yy=0
   for p in parts:out.paste(p,(0,yy));yy+=p.height+12
   k=seen[(pi+1,n)];seen[(pi+1,n)]+=1
   name=f'{pi+1}-{n}-{k}.webp';out.save(dest/name,'WEBP',quality=62,method=6)
   index.append([pi+1,n,k,name,w,h])
 (dest/'index.json').write_text(json.dumps(index))
 return stem,len(index)
if __name__=='__main__':
 stems=sys.argv[1:] or sorted(p.stem for p in SRC.glob('*.pdf'))
 with cf.ProcessPoolExecutor(4) as ex:
  for stem,r in ex.map(crop,stems):print(stem,r,flush=True)
