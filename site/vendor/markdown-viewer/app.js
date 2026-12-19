// Markdown viewer (/tools/markdown-viewer/). Everything runs in the browser.
{
// The preview sits in a shadow root so ad, analytics and affiliate scripts on the page
// cannot rewrite the visitor's document. Exports are built fresh, not read from the page.
const $=i=>document.getElementById(i),src=$('src'),out=$('out'),ASSETS=new URL('.',document.currentScript.src).href;
const root=out.attachShadow({mode:'open'}),sheet=document.createElement('style'),md=document.createElement('div');
md.className='md';sheet.textContent=`
*{box-sizing:border-box}
.md{color:#1d1d26;padding:24px clamp(18px,3vw,36px);font-size:16px;overflow-wrap:break-word}
.md>:first-child{margin-top:0}.md h1,.md h2,.md h3,.md h4{margin:1.4em 0 .5em;color:#0f0f17}
.md h1{font-size:30px}.md h2{font-size:23px;padding-bottom:6px;border-bottom:1px solid #e3e3ea}.md h3{font-size:19px}.md h4{font-size:16px}
.md>.tw:first-child+*{margin-top:0}
.md p,.md ul,.md ol,.md pre,.md blockquote,.md .tw{margin:0 0 1em}.md ul,.md ol{padding-left:1.6em}.md li>p{margin:.3em 0}
.md a{color:#5b35c9}.md img{max-width:100%}.md hr{border:0;border-top:1px solid #d8d8e2;margin:1.6em 0}
.md blockquote{border:0;margin-inline:0;padding:10px 18px;background:#f4f1fd;border-radius:8px}.md blockquote>:last-child{margin:0}
.md code{font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#f0f0f5;padding:.15em .35em;border-radius:5px}
.md pre{background:#f5f5f9;border-radius:10px;padding:14px 16px;overflow-x:auto}.md pre code{background:none;padding:0;white-space:pre}
.md .tw{overflow-x:auto}.md table{border-collapse:collapse;font-size:15px}.md th,.md td{border:1px solid #d8d8e2;padding:7px 12px;text-align:left}.md th{background:#f5f5f9}
.md [align=right]{text-align:right}.md [align=center]{text-align:center}
.md li:has(>input),.md li:has(>p>input){list-style:none;margin-left:-1.4em}.md input{margin-right:.5em;accent-color:#5b35c9}
.md .fm{width:100%;margin-bottom:1.4em}.md .fm th{width:1%;white-space:nowrap;vertical-align:top}
.hljs-keyword,.hljs-built_in,.hljs-type{color:#7a2fc0}.hljs-string,.hljs-attr{color:#0b6e4f}.hljs-comment{color:#6b6b7b}.hljs-number,.hljs-literal{color:#b4420c}.hljs-title{color:#1c4fb8}
`;root.append(sheet,md);
const KEY='skillnest-md-draft';
const EXAMPLE=`---
name: release-notes
description: "Write release notes from merged pull requests. Use when the user asks for a changelog."
---

# Release notes

Turn a list of merged pull requests into notes that **customers** can read. This is an example document: edit it, or open your own file.

## Steps

1. Collect the pull requests since the last tag.
2. Group them into *New*, *Fixed* and *Changed*.
3. Rewrite each title in plain words.

## Files

\`\`\`
release-notes/
├── SKILL.md
└── scripts/
    └── collect.py
\`\`\`

## Collect the changes

\`\`\`python
import subprocess

def merged_since(tag):
    """Return one line per merge commit."""
    cmd = ["git", "log", f"{tag}..HEAD", "--merges", "--oneline"]
    return subprocess.check_output(cmd, text=True).splitlines()
\`\`\`

## Which section to use

| Label | Section | Shown to customers |
|:--|:--|:-:|
| \`feature\` | New | Yes |
| \`bug\` | Fixed | Yes |
| \`chore\` | – | No |

## Before publishing

- [x] Remove internal ticket numbers
- [ ] Check every link
- [ ] Ask support to read it

> Keep each note to one sentence. Link to the docs for the rest.

More on the format: [Markdown Guide](https://www.markdownguide.org/).
`;
let name='',timer,msgT;
const say=(t,undo)=>{clearTimeout(msgT);$('msg').textContent=t;if(undo){const b=document.createElement('button');b.type='button';b.textContent='Undo';b.onclick=()=>{undo();say('Restored.')};$('msg').append(b)}msgT=setTimeout(()=>$('msg').textContent='',undo?12000:7000)};

/* ---- render ---- */
function frontmatter(t){
  const m=t.match(/^\uFEFF?---[ \t]*\r?\n([\s\S]*?)\r?\n---[ \t]*(?:\r?\n|$)/);if(!m)return null;
  const rows=[];
  for(const l of m[1].split(/\r?\n/)){const k=l.match(/^([\w-]+):\s*(.*)$/);
    if(k)rows.push([k[1],/^[>|][+-]?$/.test(k[2])?'':k[2].replace(/^(["'])(.*)\1$/,'$2')]);
    else if(rows.length&&l.trim()&&!/^\s*#/.test(l))rows[rows.length-1][1]+=(rows[rows.length-1][1]?'\n':'')+l.trim();}
  return rows.length?{rows,rest:t.slice(m[0].length)}:null;
}
function build(){
  const t=src.value,f=frontmatter(t),d=document.createElement('div');
  const box=DOMPurify.sanitize(marked.parse(f?f.rest:t,{gfm:true}),{RETURN_DOM:true,FORBID_TAGS:['style','form','textarea','select','button','option'],FORBID_ATTR:['style','id','name','color','bgcolor']});
  const used={};
  box.querySelectorAll('h1,h2,h3,h4,h5,h6').forEach(h=>{let s=h.textContent.toLowerCase().trim().replace(/[^\p{L}\p{N}\s_-]/gu,'').replace(/\s/g,'-');const n=used[s]=(used[s]??-1)+1;h.id='md-'+s+(n?'-'+n:'')});
  box.querySelectorAll('a[href]').forEach(a=>{if(/^https?:/i.test(a.getAttribute('href'))){a.target='_blank';a.rel='noopener noreferrer'}});
  box.querySelectorAll('input').forEach(i=>{i.type==='checkbox'?i.disabled=true:i.remove()});
  box.querySelectorAll('table').forEach(e=>{const w=document.createElement('div');w.className='tw';e.replaceWith(w);w.append(e)});
  if(window.hljs)box.querySelectorAll('pre code[class*=language-]').forEach(c=>{const l=c.className.match(/language-([\w+#-]+)/)?.[1];if(l&&hljs.getLanguage(l))c.innerHTML=hljs.highlight(c.textContent,{language:l}).value});
  d.append(...box.childNodes);
  if(f){const tb=document.createElement('table');tb.className='fm';for(const[k,v]of f.rows){const r=tb.insertRow(),h=document.createElement('th');h.textContent=k;r.append(h);r.insertCell().textContent=v}const w=document.createElement('div');w.className='tw';w.append(tb);d.prepend(w)}
  return d;
}
function render(){
  const t=src.value;
  if(!window.marked||!window.DOMPurify){md.textContent=t;md.style.whiteSpace='pre-wrap';say('The formatter did not load. Check your connection and reload.');return}
  md.replaceChildren(...build().childNodes);
  const n=(t.match(/[\p{L}\p{N}]+(?:['’-][\p{L}\p{N}]+)*/gu)||[]).length;
  $('count').textContent=n.toLocaleString('en')+(n===1?' word':' words')+', '+t.length.toLocaleString('en')+' characters';
}
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify({t:src.value,name}))}catch{}};
const set=(t,n='')=>{src.value=t;name=n;src.scrollTop=out.scrollTop=0;render();keep()};
src.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(()=>{render();keep()},src.value.length>60000?400:80)});

/* ---- linked scrolling ---- */
let lead=null;
for(const[a,b]of[[src,out],[out,src]]){for(const e of['pointerenter','touchstart','focusin'])a.addEventListener(e,()=>lead=a,{passive:true});
  a.addEventListener('scroll',()=>{if(lead!==a)return;const m=a.scrollHeight-a.clientHeight;if(m>0)b.scrollTop=a.scrollTop/m*(b.scrollHeight-b.clientHeight)},{passive:true})}
md.addEventListener('click',e=>{const h=e.target.closest('a')?.getAttribute('href');if(h&&!/^(https?:|mailto:)/i.test(h)){e.preventDefault();if(h[0]==='#'){let id=h.slice(1);try{id=decodeURIComponent(id)}catch{}root.getElementById('md-'+id)?.scrollIntoView()}else say('That link points to a file beside this document.')}});

/* ---- open, example, clear ---- */
async function load(f){if(!f)return;if(f.size>2e6)return say('That file is over 2 MB. Open a smaller one.');
  const t=await f.text();if(t.includes('\0'))return say('That does not look like a text file.');
  const p=src.value,pn=name;set(t,f.name.replace(/\.[^.]+$/,''));say('Opened '+f.name+'.',p.trim()?()=>set(p,pn):null)}
$('open').onclick=()=>$('file').click();
$('file').onchange=e=>{load(e.target.files[0]);e.target.value=''};
const panes=$('panes');
addEventListener('dragover',e=>{if([...e.dataTransfer.types].includes('Files')){e.preventDefault();panes.classList.add('drag')}});
addEventListener('dragleave',e=>{if(!e.relatedTarget)panes.classList.remove('drag')});
addEventListener('drop',e=>{panes.classList.remove('drag');if(e.dataTransfer.files.length){e.preventDefault();load(e.dataTransfer.files[0])}});
const swap=(t,m)=>{const p=src.value,n=name;set(t);say(m,p.trim()&&p!==t?()=>set(p,n):null)};
$('example').onclick=()=>swap(EXAMPLE,'Example loaded.');
$('clear').onclick=()=>{swap('','Cleared.');view('write');src.focus()};
const view=v=>{panes.dataset.v=v;$('tw').setAttribute('aria-pressed',v==='write');$('tr').setAttribute('aria-pressed',v==='read')};
$('tw').onclick=()=>view('write');$('tr').onclick=()=>view('read');

/* ---- save ---- */
const title=()=>name||md.querySelector('h1,h2')?.textContent.trim()||'document';
const fname=x=>(title().replace(/[^\p{L}\p{N} ._-]/gu,'').trim().slice(0,60)||'document')+x;
async function save(filename,blob){
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),9e3)}
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const clean=()=>{const c=build();c.querySelectorAll('[id]').forEach(e=>e.id=e.id.slice(3));return c.innerHTML.trim()};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(clean());say('HTML copied.')}catch{say('The browser blocked copying. Use Save HTML.')}};
$('html').onclick=async()=>{if(!src.value.trim())return say('Nothing to save yet.');
  const page=`<!DOCTYPE html>\n<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title())}</title><style>body{max-width:760px;margin:40px auto;padding:0 20px;font:16px/1.6 system-ui,sans-serif;color:#1d1d26}pre{background:#f5f5f9;padding:14px;border-radius:8px;overflow-x:auto}code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9em}table{border-collapse:collapse}th,td{border:1px solid #d8d8e2;padding:7px 12px;text-align:left}blockquote{margin:0;padding:8px 18px;background:#f4f1fd}img{max-width:100%}</style></head><body>\n${clean()}\n</body></html>`;
  try{await save(fname('.html'),new Blob([page],{type:'text/html'}));say('HTML saved.')}catch(e){say(e?.message||'The file was not saved.')}};

/* ---- PDF: walk the preview and describe it to pdfmake ---- */
const script=s=>new Promise((ok,no)=>{const e=document.createElement('script');e.src=s;e.onload=ok;e.onerror=()=>{e.remove();no(Error('The PDF maker did not load. Check your connection and try again.'))};document.head.append(e)});
let ready;
const engine=()=>ready??=(async()=>{await script(ASSETS+'pdfmake.js');await Promise.all([script(ASSETS+'vfs_fonts.js'),script(ASSETS+'pdf-font.js')]);
  pdfMake.addVirtualFileSystem({...window.vfs,'mono.ttf':PDF_FONT.mono});
  pdfMake.fonts={Roboto:{normal:'Roboto-Regular.ttf',bold:'Roboto-Medium.ttf',italics:'Roboto-Italic.ttf',bolditalics:'Roboto-MediumItalic.ttf'},Mono:{normal:'mono.ttf',bold:'mono.ttf',italics:'mono.ttf',bolditalics:'mono.ttf'}}})().catch(e=>{ready=null;throw e});
const has=(r,c)=>{let a=0,b=r.length-1;while(a<=b){const m=a+b>>1;if(c<r[m][0])b=m-1;else if(c>r[m][1])a=m+1;else return true}return false};
function toPdf(doc,size){
  let missing=0;const W=size==='A4'?499:516;
  const runs=(t,s)=>{const o=[];let cur='',cf=null;const push=()=>{if(cur)o.push({...s,text:cur,...(cf==='Mono'?{font:'Mono'}:{})})};
    for(const ch of t){const c=ch.codePointAt(0);if(c===0xFE0F||c===0x200D)continue;
      let f=s.font==='Mono'?'Mono':'R',x=ch;
      if(c>31){if(f==='R'&&!has(PDF_FONT.robotoRanges,c))f='Mono';if(f==='Mono'&&!has(PDF_FONT.monoRanges,c)){missing++;x='?'}}
      if(f!==cf){push();cur='';cf=f}cur+=x}
    push();return o};
  const inl=(n,s={})=>{const o=[];for(const c of n.childNodes){
    if(c.nodeType===3){o.push(...runs(s.font==='Mono'&&s.pre?c.data:c.data.replace(/\s+/g,' '),s));continue}
    if(c.nodeType!==1)continue;const g=c.tagName;
    if(g==='BR')o.push({text:'\n'});
    else if(g==='INPUT')o.push({text:c.checked||c.hasAttribute('checked')?'☑ ':'☐ ',font:'Mono'});
    else if(g==='IMG'){const u=c.getAttribute('src')||'';o.push(...runs('[Image: '+(c.alt||'no description')+']',{...s,italics:true,...(/^https?:/.test(u)?{link:u,color:'#5b35c9'}:{})}))}
    else{const x={...s};if(/^(STRONG|B|TH)$/.test(g))x.bold=true;if(/^(EM|I)$/.test(g))x.italics=true;if(/^(DEL|S)$/.test(g))x.decoration='lineThrough';
      if(/^(CODE|KBD|SAMP)$/.test(g)){x.font='Mono';x.fontSize=(s.fontSize||10.5)*.86;x.background='#f0f0f5'}
      if(g==='A'){x.color='#5b35c9';const u=c.getAttribute('href')||'';if(/^(https?:|mailto:)/i.test(u))x.link=u}
      if(g==='SUP'||g==='SUB')x[g.toLowerCase()]=true;o.push(...inl(c,x))}}return o};
  const BL=/^(P|H[1-6]|UL|OL|PRE|BLOCKQUOTE|TABLE|HR|DIV|DETAILS|SECTION|DL|FIGURE|CENTER|ARTICLE)$/;
  const grid={hLineWidth:()=>.6,vLineWidth:()=>.6,hLineColor:()=>'#d8d8e2',vLineColor:()=>'#d8d8e2',paddingLeft:()=>7,paddingRight:()=>7,paddingTop:()=>4,paddingBottom:()=>4};
  const fill={hLineWidth:()=>0,vLineWidth:()=>0,paddingLeft:()=>12,paddingRight:()=>12,paddingTop:()=>8,paddingBottom:()=>8};
  const trim=a=>{if(a[0]?.text&&!a[0].font)a[0].text=a[0].text.replace(/^ +/,'');return a};
  const kids=(n,w)=>{const o=[];let buf=[];const flush=()=>{const p=document.createElement('p');p.append(...buf.map(x=>x.cloneNode(true)));buf=[];if(p.textContent.trim()||p.querySelector('img,input'))o.push({text:trim(inl(p)),margin:[0,0,0,w?3:8]})};
    for(const c of n.childNodes){if(c.nodeType===1&&BL.test(c.tagName)){flush();const b=block(c);if(b)o.push(b)}else buf.push(c)}flush();return o};
  const block=e=>{const g=e.tagName;
    if(/^H[1-6]$/.test(g)){const l=+g[1],z=[22,16.5,13.5,12,11,10.5][l-1];return{text:trim(inl(e,{fontSize:z,bold:true})),margin:[0,l===1?4:10,0,6],color:'#0f0f17',lineHeight:1.15,headlineLevel:l}}
    if(g==='P')return{text:trim(inl(e)),margin:[0,0,0,8]};
    if(g==='HR')return{canvas:[{type:'line',x1:0,y1:0,x2:W,y2:0,lineWidth:.8,lineColor:'#d8d8e2'}],margin:[0,8,0,12]};
    if(g==='PRE')return{table:{widths:['*'],body:[[{text:runs(e.textContent.replace(/\n$/,'').replace(/\t/g,'    '),{font:'Mono',fontSize:8.6}),preserveLeadingSpaces:true,fillColor:'#f5f5f9',lineHeight:1.25}]]},layout:fill,margin:[0,0,0,10]};
    if(g==='BLOCKQUOTE')return{table:{widths:['*'],body:[[{stack:kids(e,1),fillColor:'#f4f1fd'}]]},layout:fill,margin:[0,0,0,10]};
    if(g==='UL'||g==='OL'){const it=[...e.children].filter(x=>x.tagName==='LI').map(x=>{const s={stack:kids(x,1)};if(x.querySelector(':scope>input,:scope>p>input'))s.listType='none';return s});
      return it.length?{[g.toLowerCase()]:it,...(g==='OL'&&e.start>1?{start:e.start}:{}),margin:[0,0,0,6]}:null}
    if(g==='TABLE'){const rows=[...e.rows],n=Math.max(0,...rows.map(r=>r.cells.length));if(!n)return null;
      const body=rows.map(r=>{const o=[...r.cells].map(c=>{const h=c.tagName==='TH';return{text:trim(inl(c,{fontSize:9.5,...(h?{bold:true}:{})})),alignment:c.getAttribute('align')||'left',...(h?{fillColor:'#f5f5f9'}:{})}});while(o.length<n)o.push('');return o});
      const fm=e.className==='fm';return{table:{headerRows:e.tHead?1:0,widths:fm?['auto','*']:Array(n).fill('auto'),body},layout:grid,margin:[0,0,0,12]}}
    return{stack:kids(e)}};
  return{missing:()=>missing,def:{content:kids(doc),pageSize:size,pageMargins:[48,48,48,54],info:{title:title()},defaultStyle:{font:'Roboto',fontSize:10.5,lineHeight:1.3,color:'#1d1d26'},
    pageBreakBefore:(n,after)=>!!n.headlineLevel&&n.startPosition.verticalRatio>.9,
    footer:(p,t)=>({text:p+' / '+t,alignment:'center',fontSize:8.5,color:'#6b6b7b',margin:[0,16,0,0]})}}}
$('pdf').onclick=async()=>{if(!src.value.trim())return say('Nothing to save yet.');
  const b=$('pdf');b.disabled=true;b.textContent='Making PDF…';
  try{await engine();const r=toPdf(build(),$('size').value);
    const blob=await new Promise((ok,no)=>{const t=setTimeout(()=>no(Error('The PDF took too long. Try a shorter document.')),60000);try{pdfMake.createPdf(r.def).getBlob(x=>{clearTimeout(t);ok(x)})}catch(e){clearTimeout(t);no(e)}});
    await save(fname('.pdf'),blob);
    const m=r.missing();say(m?`PDF saved. ${m} unsupported character${m>1?'s were':' was'} replaced with “?”.`:'PDF saved.')}
  catch(e){say(e?.message||'The PDF was not saved.')}finally{b.disabled=false;b.textContent='Save PDF'}};

/* ---- start ---- */
try{$('size').value=localStorage.getItem('skillnest-md-size')||(/^en-(US|CA)/.test(navigator.language)?'LETTER':'A4')}catch{}
$('size').onchange=e=>{try{localStorage.setItem('skillnest-md-size',e.target.value)}catch{}};
let d=null;try{d=JSON.parse(localStorage.getItem(KEY))}catch{}
d?.t?.trim()?set(d.t,d.name||''):set(EXAMPLE);
}
