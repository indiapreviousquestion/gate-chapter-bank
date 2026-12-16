from pathlib import Path
from urllib import request
from concurrent.futures import ThreadPoolExecutor
import re,subprocess
p=Path('work/classify')
(p/'syllabi').mkdir(exist_ok=True)
def get(url):
 name=url.split('/')[-1].split('_')[0]
 target=p/'syllabi'/(name+'.txt')
 if target.exists():return
 with request.urlopen('https://gate2027.iitm.ac.in/'+url,timeout=30) as r: data=r.read()
 proc=subprocess.run(['pdftotext','-layout','-','-'],input=data,capture_output=True)
 if proc.returncode==0:target.write_bytes(proc.stdout)
with ThreadPoolExecutor(6) as ex:
 for f in [ex.submit(get,u) for u in sorted(set(re.findall(r'href="(static/doc/GATE2027_Syllabus/[^"]+\.pdf)"',(p/'syllabus.html').read_text())))]:
  try:f.result()
  except Exception as e:print(e)
