from pathlib import Path
from PIL import Image,ImageOps,ImageChops
import subprocess,re,json,concurrent.futures,tempfile
src=Path('~/Desktop/GATE Subject wise PYQs').expanduser()
out=Path('outputs/gate-bank/dist/pi')
def chapter(f):
    pages=subprocess.check_output(['pdftotext',str(f),'-']).decode().rstrip('\f').split('\f')
    cid=f.name[:2]
    name=f.stem[3:].replace('_',' ')
    refs=[]
    with tempfile.TemporaryDirectory(dir='work') as tmp:
        subprocess.run(['pdftoppm','-scale-to','1560','-gray','-png',str(f),tmp+'/pg'],check=True,stdout=subprocess.DEVNULL)
        images=sorted(Path(tmp).glob('pg-*.png'),key=lambda p:int(p.stem.split('-')[-1]))
        assert len(pages)==len(images),(f,len(pages),len(images))
        for i,(page,img) in enumerate(zip(pages,images),1):
            qs=re.findall(r'\b(20\d\d)\s*/\s*Q\s*\.?\s*(\d+)',page)
            dest=f'{cid}-{i}.webp'
            with Image.open(img) as im:
                im.save(out/dest,'WEBP',quality=86,method=4)
            refs.append(dict(image=dest,questions=qs))
    return dict(id=cid,name=name,pages=refs)
with concurrent.futures.ThreadPoolExecutor(4) as ex: chapters=list(ex.map(chapter,sorted(src.glob('[0-9][0-9]_*.pdf'))))
(out/'data.js').write_text('const chapters='+json.dumps(chapters)+';')
print(len(chapters),sum(len(p['questions']) for c in chapters for p in c['pages']),sum(len(c['pages']) for c in chapters))
