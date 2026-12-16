# Add papers from the official bulk archive ("Bulk Download of Question Papers (2007 to 2026)",
# linked from gate2027.iitm.ac.in/download) for every paper-year the site does not have yet,
# or has only as a scanned PDF without text.
# Input:  work/qp-zips/<CODE>.zip   (one ZIP per paper, downloaded from that Google Drive folder)
# Output: work/pdfs/<hash>.pdf + work/pdfs/index.json entries (for crop.py),
#         work/archive/<id>.txt (pdftotext -layout, for build.py), work/archive/manifest.json
# Usage:  python3 work/archive.py   then   python3 work/crop.py <new stems>  (printed at the end)
from pathlib import Path
import json,re,zipfile,hashlib,subprocess
SKIP={'2009-XL'}  # left out on request (oversized scan)
FOLDER='https://drive.google.com/drive/folders/1xUn7rGTzKlfvJDoo4SzCRi8jRlBD63ud'
Z=Path('work/qp-zips');OUT=Path('work/archive');PDFS=Path('work/pdfs');OUT.mkdir(exist_ok=True)
HEADER=re.compile(r'^[ \t]*(?:Question\s+Number\s*:\s*|Q\s*\.\s*No\s*\.?\s*|Q\s*\.\s*|Q(?=\d))(\d{1,3})(?!\d)',re.M)
def text_of(r):
 f=Path('work/history' if int(r['year'])<2021 else 'work/classify')/(r['id']+'.txt')
 return f.read_text(errors='replace') if f.exists() else ''
rows=[r for f in ('work/classify/manifest.json','work/history/manifest.json') for r in json.loads(Path(f).read_text()) if 'answerkey' not in r['url'].lower()]
names={r['branch']:r['name'] for r in rows}
names.update(XH='Humanities and Social Sciences',GG='Geology and Geophysics')
have={(r['branch'],r['year']) for r in rows if len(HEADER.findall(text_of(r)))>=10}
index=json.loads((PDFS/'index.json').read_text())
manifest=[];new=[];skipped=[];scanned=[]
for z in sorted(Z.glob('*.zip')):
 code=z.stem;branch=code.split('-')[0]
 with zipfile.ZipFile(z) as zf:
  for m in zf.namelist():
   base=m.rsplit('/',1)[-1]
   if not base.lower().endswith('.pdf') or re.search('key',base,re.I):continue
   y=re.search(r'(20\d\d)',base)
   if not y:continue
   year=y[1];rest=base[:-4].replace(code,'').replace(branch,'').replace(year,'')
   s=re.sub(r'\D','',rest)  # session number, if the year had more than one
   if (branch,year) in have:continue
   rid=f'{year}-{code}'+(f'-{s}' if s else '')
   if rid in SKIP:continue
   url=f'{FOLDER}?paper={rid}'
   stem=hashlib.sha1(url.encode()).hexdigest()[:16]
   pdf=PDFS/(stem+'.pdf')
   if not pdf.exists():
    b=zf.read(m)
    if not b.startswith(b'%PDF'):skipped.append((base,'not a pdf'));continue
    pdf.write_bytes(b)
   txt=OUT/(rid+'.txt')
   if not txt.exists():txt.write_text(subprocess.run(['pdftotext','-layout',str(pdf),'-'],capture_output=True,text=True).stdout)
   ocr=Path('work/ocr')/(stem+'.json')  # scanned paper read by work/ocr.py
   if ocr.exists():txt.write_text('\f'.join('\n'.join(l[4] for l in pg[2]) for pg in json.loads(ocr.read_text())))
   if len(HEADER.findall(txt.read_text(errors='replace')))<10:
    scanned.append((rid,stem));skipped.append((base,'scanned, no text' if not ocr.exists() else 'no questions found by OCR'));continue
   index[url]=stem+'.pdf';new.append(stem)
   manifest.append(dict(year=year,branch=branch,name=names.get(branch,branch),code=code+(f' Session {s}' if s else ''),url=url,key='',id=rid,txt=str(txt)))
(PDFS/'index.json').write_text(json.dumps(index,indent=0))
(OUT/'manifest.json').write_text(json.dumps(sorted(manifest,key=lambda r:(r['year'],r['code']),reverse=True)))
print(len(manifest),'papers added;',len(skipped),'skipped')
for b,why in skipped:print(' skipped',b,why)
(OUT/'new-stems.txt').write_text('\n'.join(new))
(OUT/'scanned.json').write_text(json.dumps(scanned))  # input for work/ocr.py
