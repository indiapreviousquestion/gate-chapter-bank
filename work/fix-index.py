from pathlib import Path
import re,subprocess,json
out=Path('outputs/gate-bank/dist/pi/data.js'); data=json.loads(out.read_text()[15:-1])
for c,f in zip(data,sorted(Path('~/Desktop/GATE Subject wise PYQs').expanduser().glob('*.pdf')),strict=True):
 t=subprocess.check_output(['pdftotext','-raw',str(f),'-']).decode().rstrip()
 for p,s in zip(c['pages'],t.split('\f'),strict=True):
  p['questions']=[[y,q] for y,q in re.findall(r'(20\d\d) / (.{0,30}?) (?:Booklet . / )?Source pages? \d+',s)]
 c['count']=sum(len(p['questions']) for p in c['pages'])
 assert c['count']==int(re.search(r'(\d+) questions?',t)[1])
out.write_text('const chapters='+json.dumps(data)+';')
