{
// Routes: "" all papers · "#ME" chapters of a paper · "#ME/thermodynamics" one chapter.
const $=id=>document.getElementById(id);
const el=(tag,text,attrs={})=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;for(const k in attrs)e.setAttribute(k,attrs[k]);return e};
const fmt=n=>n.toLocaleString('en-IN');
const PAGE=30;
let papers=[],cache={},shown=0,current=[],typing=false;

function view(id){for(const s of ['home','paper','reader'])$(s).hidden=s!==id;if(!typing)window.scrollTo(0,0)}
async function paper(code){
 if(!cache[code])cache[code]=fetch('data/'+code+'.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});
 return cache[code];
}
function count(c){return c.count??c.items.length}

function home(){
 view('home');document.title='GATE Chapter Bank';
 const q=$('paper-search').value.trim().toLowerCase();
 const list=papers.filter(p=>!q||p.code.toLowerCase().includes(q)||p.name.toLowerCase().includes(q));
 $('papers').replaceChildren(...list.map(p=>{
  const a=el('a',null,{href:'#'+p.code,class:p.collection?'pi':''});
  a.append(el('b',p.code),p.name,el('small',fmt(p.count)+' questions · '+p.years[0]+'–'+p.years.at(-1)+(p.collection?' · hand-checked collection':'')));
  return a}));
 if(!list.length)$('papers').textContent='No papers match your search.';
}
function chapters(d){
 view('paper');document.title=d.name+' · GATE Chapter Bank';
 $('paper-title').textContent=d.name+' ('+d.code+')';
 const total=d.chapters.reduce((s,c)=>s+count(c),0),review=d.chapters.find(c=>c.review);
 $('paper-meta').textContent=fmt(total)+' questions in '+d.chapters.filter(c=>!c.review).length+' chapters'+(review?' · '+fmt(count(review))+' awaiting chapter review':'')+(d.collection?' · hand-checked PI collection':' · chapters matched automatically');
 const q=$('chapter-search').value.trim().toLowerCase();
 const list=d.chapters.filter(c=>!q||c.name.toLowerCase().includes(q));
 $('chapters').replaceChildren(...list.map(c=>{
  const a=el('a',c.name,{href:'#'+d.code+'/'+c.slug,class:c.review?'review':''});
  a.append(el('small',fmt(count(c))+' questions'));return a}));
 if(!list.length)$('chapters').textContent='No chapters match your search.';
}
function figure(it){
 const [cap,img,w,h,,src,guess]=it,f=el('figure'),fc=el('figcaption');
 fc.append(el('span',cap));
 if(guess)fc.append(el('span','Best-guess chapter',{class:'guess',title:'Placed automatically in the closest chapter; it may belong elsewhere.'}));
 if(src)fc.append(el('a','Official paper page',{href:src,target:'_blank',rel:'noopener'}));
 f.append(fc);
 if(img){const i=el('img',null,{src:img,loading:'lazy',alt:cap,width:w,height:h});f.append(i)}
 else f.append(el('p','The question image is not available yet; open the official paper page above.',{class:'missing'}));
 return f;
}
function more(){
 $('items').append(...current.slice(shown,shown+PAGE).map(figure));shown=Math.min(current.length,shown+PAGE);
 $('more').hidden=shown>=current.length;
 $('more').textContent='Show more questions ('+fmt(current.length-shown)+' left)';
}
function reader(d,c){
 view('reader');document.title=c.name+' · '+d.code+' · GATE Chapter Bank';
 $('reader-back').href='#'+d.code;$('reader-back').textContent='← '+d.code+' chapters';
 $('reader-title').textContent=c.name;$('reader-note').hidden=!c.review;
 const years=[...new Set(c.items.flatMap(it=>it[4]))].sort().reverse();
 $('year').replaceChildren(new Option('All years',''),...years.map(y=>new Option(y,y)));
 const draw=()=>{
  current=c.items.filter(it=>!$('year').value||it[4].includes($('year').value));
  $('reader-count').textContent=fmt(current.length)+(d.collection?(current.length===1?' page':' pages'):(current.length===1?' question':' questions'));
  shown=0;$('items').replaceChildren();more();
 };
 $('year').onchange=draw;draw();
}
async function route(){
 const h=decodeURIComponent(location.hash.slice(1));
 if(h==='pi'||/^chapter-\d+$/.test(h)){location.replace('#PI');return}  // links from the old PI page
 const [code,slug]=h.split('/');
 const p=papers.find(p=>p.code===code);
 if(!p)return home();
 try{
  const d=await paper(p.code);
  const c=slug&&d.chapters.find(c=>c.slug===slug);
  c?reader(d,c):chapters(d);
 }catch{view('home');$('papers').textContent='This paper could not be loaded. Please reload the page.'}
}
$('paper-search').oninput=()=>{typing=true;home();typing=false};
$('chapter-search').oninput=async()=>{typing=true;await route();typing=false};
addEventListener('hashchange',()=>{$('chapter-search').value=''});
$('more').onclick=more;
fetch('papers.json').then(r=>r.json()).then(d=>{papers=d;route();addEventListener('hashchange',route)})
 .catch(()=>{$('papers').textContent='The paper list could not be loaded. Please reload the page.'});
}
