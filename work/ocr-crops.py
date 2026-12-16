# Read the text of question images for papers whose question text is itself an image
# (2015 and 2017 response sheets, 2020 papers), so build.py can sort them into chapters.
# Output: work/ocr-crops/<pdf stem>.json = {"<crop file name>": "<text>"}
# Usage: python3 work/ocr-crops.py   (from the project root; needs tesseract-ocr)
from pathlib import Path
import json,os,subprocess,concurrent.futures as cf
os.environ['OMP_THREAD_LIMIT']='1'  # one thread per tesseract; the pool runs images in parallel
YEARS={'2015','2017','2020'}
OUT=Path('work/ocr-crops');OUT.mkdir(exist_ok=True)
pdfs=json.loads(Path('work/pdfs/index.json').read_text())
rows=[r for f in ('work/classify/manifest.json','work/history/manifest.json','work/archive/manifest.json') for r in json.loads(Path(f).read_text())]
stems=sorted({pdfs[r['url']][:-4] for r in rows if r['year'] in YEARS and r['url'] in pdfs})
def read(img):
 return img.name,' '.join(subprocess.run(['tesseract',str(img),'-','--psm','6'],capture_output=True,text=True).stdout.split())
if __name__=='__main__':
 with cf.ProcessPoolExecutor(os.cpu_count()) as ex:
  for stem in stems:
   dest=OUT/(stem+'.json');src=Path('work/crops')/stem
   if dest.exists() or not (src/'index.json').exists():continue
   dest.write_text(json.dumps(dict(ex.map(read,sorted(src.glob('*.webp'))))))
   print(stem,flush=True)
