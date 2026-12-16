# OCR scanned question papers (no text layer) with Tesseract, so crop.py and build.py can use them.
# Output: work/ocr/<pdf stem>.json = [[page width pt, page height pt, [[x0,y0,x1,y1,text], ...]], ...]
# (line boxes in PDF points, the same shape crop.py reads from pdftotext -bbox-layout).
# Question labels in the left margin are normalised to "Q.<n>" (OCR often reads Q.7 as O7 or Q.l).
# Usage: python3 work/ocr.py [pdf-stem ...]   (no args = papers listed in work/archive/scanned.json)
from pathlib import Path
import json,re,os,sys,subprocess,tempfile,concurrent.futures as cf
os.environ['OMP_THREAD_LIMIT']='1'  # one thread per tesseract; the pool runs pages in parallel
SRC=Path('work/pdfs');OUT=Path('work/ocr');DPI=int(os.environ.get('OCR_DPI',200));K=72/DPI  # lower OCR_DPI for oversized scans
LABEL=re.compile(r'^[QO0]\s*[.,:·]?\s*([0-9lIO]{1,2})(?![0-9])[.)]?\s*(.*)$')
def page(png):
 tsv=subprocess.run(['tesseract',str(png),'-','--psm','3','tsv'],capture_output=True,text=True).stdout
 lines={};W=H=0
 for row in tsv.splitlines()[1:]:
  f=row.split('\t')
  if len(f)<12:continue
  if f[0]=='1':W,H=int(f[8]),int(f[9]);continue
  if f[0]!='5' or not f[11].strip():continue
  x,y,w,h=map(int,f[6:10]);key=(f[2],f[3],f[4])
  l=lines.setdefault(key,[x,y,x+w,y+h,[]])
  l[0]=min(l[0],x);l[1]=min(l[1],y);l[2]=max(l[2],x+w);l[3]=max(l[3],y+h);l[4].append(f[11])
 out=[]
 for x0,y0,x1,y1,words in lines.values():
  t=' '.join(words);m=LABEL.match(t)
  if m and x0<.2*W:
   n=m[1].translate(str.maketrans('lIO','110'))
   if 1<=int(n)<=99 and not re.search(r'carry|^\s*(?:[-–—]|to)\s',m[2]):t=f'Q.{int(n)} {m[2]}'.strip()
  out.append([round(x0*K,1),round(y0*K,1),round(x1*K,1),round(y1*K,1),t])
 return [round(W*K,1),round(H*K,1),sorted(out,key=lambda l:(round(l[1]),l[0]))]
def ocr(stem):
 dest=OUT/(stem+'.json')
 if dest.exists():return stem,'cached'
 with tempfile.TemporaryDirectory(dir='work') as tmp:
  subprocess.run(['pdftoppm','-r',str(DPI),'-gray','-png',str(SRC/(stem+'.pdf')),tmp+'/p'],check=True,capture_output=True)
  pngs=sorted(Path(tmp).glob('p-*.png'),key=lambda p:int(p.stem.split('-')[-1]))
  pages=[page(p) for p in pngs]
 dest.write_text(json.dumps(pages))
 return stem,sum(len(re.findall(r'^Q\.\d',l[4])) for p in pages for l in p[2])
if __name__=='__main__':
 OUT.mkdir(exist_ok=True)
 stems=sys.argv[1:] or [s for _,s in json.loads(Path('work/archive/scanned.json').read_text())]
 with cf.ProcessPoolExecutor(os.cpu_count()) as ex:
  for stem,r in ex.map(ocr,stems):print(stem,r,flush=True)
