"""Free developer tools, used by build.py:
  /tools/json-to-yaml/   JSON <-> YAML converter (vendor/json-yaml: js-yaml, MIT)
  /tools/csv-to-json/    CSV <-> JSON converter (vendor/csv-json: Papa Parse, MIT)
  /tools/token-counter/  OpenAI tokenizer counts (vendor/token-counter: gpt-tokenizer, MIT)
Everything runs in the visitor's browser; nothing is uploaded."""
import hashlib
import json
from pathlib import Path

VENDOR = Path(__file__).parent / "vendor"

# Shared look: same palette and controls as the Markdown viewer.
CSS = r"""
.dt{max-width:1320px}.dt h1{font-size:clamp(30px,4vw,42px);line-height:1.1;letter-spacing:-.02em;margin:24px 0 6px}
.dt .lead{color:#a3a9b0;max-width:68ch;margin:0 0 14px}
.dt button,.dt select{font:600 14px/1 inherit;font-family:inherit;min-height:44px;padding:0 14px;border-radius:10px;border:1px solid var(--border,#2a2a38);background:var(--card,#14141c);color:#e8eaed;cursor:pointer;display:inline-flex;align-items:center}
.dt button:hover,.dt select:hover{border-color:#a78bfa}.dt :focus-visible{outline:2px solid #a78bfa;outline-offset:2px}
.dt .main{background:#a78bfa;border-color:#a78bfa;color:#14101f}
.dt .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.dt .bar .sp{flex:1}
.dt .ck{display:inline-flex;gap:8px;align-items:center;font-size:14px;color:#c3c7cd;min-height:44px}.dt .ck input{width:18px;height:18px;accent-color:#a78bfa}
.dt .panes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0;height:max(380px,min(66vh,760px));margin-top:12px;border:1px solid var(--border,#2a2a38);border-radius:14px;overflow:hidden}
.dt .panes.drag{border-color:#a78bfa;box-shadow:0 0 0 3px #a78bfa55}
.dt textarea{width:100%;height:100%;border:0;resize:none;background:var(--card,#14141c);color:#e8eaed;padding:18px;font:15px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;outline-offset:-3px;tab-size:2}
.dt textarea[readonly]{background:#0e0e15;border-left:1px solid var(--border,#2a2a38)}
.dt .foot{display:flex;flex-wrap:wrap;gap:4px 16px;justify-content:space-between;color:#a3a9b0;font-size:14px;padding:10px 2px 0;min-height:34px}
.dt .err{color:#fca5a5}.dt .ok{color:#86efac}
@media(max-width:700px){.dt .panes{grid-template-columns:minmax(0,1fr);height:auto}.dt textarea{height:44vh}.dt textarea[readonly]{border-left:0;border-top:1px solid var(--border,#2a2a38)}.dt .bar .sp{display:none}}
.dt .stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:14px 0 0}
.dt .stats div{background:var(--card,#14141c);border:1px solid var(--border,#2a2a38);border-radius:12px;padding:12px 14px}
.dt .stats b{display:block;font-size:28px;font-variant-numeric:tabular-nums;color:#fff}.dt .stats span{color:#a3a9b0;font-size:13px}
.dt .stats div:first-child{border-color:#a78bfa}
@media(max-width:700px){.dt .stats{grid-template-columns:repeat(2,minmax(0,1fr))}}
.dt .one{height:max(260px,min(42vh,480px));margin-top:12px;border:1px solid var(--border,#2a2a38);border-radius:14px;overflow:hidden}
.dt .viz{margin-top:14px;border:1px solid var(--border,#2a2a38);border-radius:14px;padding:14px;background:#0e0e15;font:14px/1.9 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre-wrap;word-break:break-word;max-height:360px;overflow:auto}
.dt .viz span{border-radius:3px;padding:1px 0}.dt .viz .t0{background:#4c1d95aa}.dt .viz .t1{background:#065f46aa}.dt .viz .t2{background:#7c2d12aa}.dt .viz .t3{background:#1e3a8aaa}.dt .viz .t4{background:#831843aa}
.dt pre.code{background:#0e0e15;border:1px solid var(--border,#2a2a38);border-radius:12px;padding:14px;overflow-x:auto;font-size:13px;color:#e8eaed}
.dtinfo{border-top:1px solid var(--border,#2a2a38);margin-top:40px;padding-block:44px 64px}
.dtinfo .g{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:32px 48px}
.dtinfo h2{font-size:28px;margin:0 0 20px}.dtinfo h2:not(:first-child){margin-top:52px}.dtinfo h3{font-size:18px;margin:0 0 6px}
.dtinfo p{margin:0;color:#c3c7cd}.dtinfo code{color:#fff;font-size:.92em}.dtinfo .g>div{min-width:0}
"""

# Shared helpers for every tool: copy, download, open file, drag & drop, saved draft.
COMMON_JS = r"""
window.DT={
 $:function(i){return document.getElementById(i)},
 copy:function(text,msg){if(!text)return;(navigator.clipboard?navigator.clipboard.writeText(text):Promise.reject()).then(function(){DT.say(msg,'Copied','ok')},function(){var t=document.createElement('textarea');t.value=text;document.body.appendChild(t);t.select();try{document.execCommand('copy');DT.say(msg,'Copied','ok')}catch(e){}t.remove()})},
 save:function(text,name,type){if(!text)return;var b=new Blob([text],{type:type||'text/plain'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500)},
 say:function(el,text,cls){if(!el)return;el.textContent=text||'';el.className=cls||''},
 file:function(input,box,cb){input.addEventListener('change',function(){if(input.files[0])DT.read(input.files[0],cb);input.value=''});
  ['dragover','dragenter'].forEach(function(e){box.addEventListener(e,function(ev){ev.preventDefault();box.classList.add('drag')})});
  ['dragleave','drop'].forEach(function(e){box.addEventListener(e,function(){box.classList.remove('drag')})});
  box.addEventListener('drop',function(ev){ev.preventDefault();var f=ev.dataTransfer.files[0];if(f)DT.read(f,cb)})},
 read:function(f,cb){if(f.size>20e6){alert('That file is over 20 MB. Please use a smaller file.');return}var r=new FileReader();r.onload=function(){cb(String(r.result),f.name)};r.readAsText(f)},
 store:function(key,v){try{if(v===undefined)return localStorage.getItem(key)||'';localStorage.setItem(key,v)}catch(e){return ''}},
 debounce:function(fn,ms){var t;return function(){clearTimeout(t);t=setTimeout(fn,ms)}}
};
"""

# ---------------------------------------------------------------- JSON <-> YAML
JY_HTML = r"""<h1>JSON to YAML Converter</h1>
<p class="lead">Convert JSON to YAML or YAML to JSON as you type. Errors show the line where the input breaks. Your data stays in your browser.</p>
<div class="bar">
<select id="mode" aria-label="Conversion direction"><option value="j2y">JSON → YAML</option><option value="y2j">YAML → JSON</option></select>
<button id="swap" type="button" title="Use the output as the new input">⇄ Swap</button>
<select id="ind" aria-label="Indentation"><option value="2">2 spaces</option><option value="4">4 spaces</option></select>
<button id="open" type="button">Open file</button><button id="example" type="button">Example</button><button id="clear" type="button">Clear</button>
<span class="sp"></span>
<button id="copy" type="button">Copy</button><button id="dl" type="button" class="main">Download</button>
<input id="file" type="file" accept=".json,.yaml,.yml,.txt,application/json,text/yaml,text/plain" hidden>
</div>
<div class="panes" id="panes">
<textarea id="src" spellcheck="false" aria-label="Input" placeholder="Paste JSON here, or drop a .json / .yaml file"></textarea>
<textarea id="out" spellcheck="false" readonly aria-label="Output" placeholder="The converted result appears here"></textarea>
</div>
<div class="foot"><span id="msg" role="status"></span><span id="count"></span></div>"""

JY_JS = r"""
(function(){
var $=DT.$,src=$('src'),out=$('out'),mode=$('mode'),ind=$('ind'),msg=$('msg'),KEY='skillnest-json-yaml';
var EX={j2y:'{\n  "name": "release-notes",\n  "description": "Writes release notes from merged pull requests",\n  "version": 2,\n  "private": false,\n  "tags": ["git", "changelog"],\n  "owner": { "team": "docs", "email": null }\n}',
 y2j:'name: release-notes\ndescription: Writes release notes from merged pull requests\nversion: 2\nprivate: false\ntags:\n  - git\n  - changelog\nowner:\n  team: docs\n  email: null\n'};
function line(text,pos){return text.slice(0,pos).split('\n').length}
function run(){
 var t=src.value,n=+ind.value;DT.store(KEY,JSON.stringify({m:mode.value,t:t}));
 if(!t.trim()){out.value='';DT.say(msg,'');return}
 try{
  if(mode.value==='j2y'){
   var v=JSON.parse(t);out.value=jsyaml.dump(v,{indent:n,lineWidth:-1,noRefs:true,sortKeys:false});
  }else{
   var docs=jsyaml.loadAll(t);var v2=docs.length===1?docs[0]:docs;
   out.value=JSON.stringify(v2===undefined?null:v2,null,n)+'\n';
   if(docs.length>1){DT.say(msg,'Converted '+docs.length+' YAML documents into a JSON array','ok');return}
  }
  DT.say(msg,'Valid '+(mode.value==='j2y'?'JSON':'YAML'),'ok');
 }catch(e){
  out.value='';var where='';
  if(e.mark&&e.mark.line!=null)where=' (line '+(e.mark.line+1)+')';
  else{var m=/position (\d+)/.exec(e.message);if(m)where=' (line '+line(t,+m[1])+')';else{var l=/line (\d+)/.exec(e.message);if(l)where=' (line '+l[1]+')'}}
  DT.say(msg,(mode.value==='j2y'?'Invalid JSON':'Invalid YAML')+where+': '+String(e.reason||e.message).split('\n')[0],'err');
 }
}
var later=DT.debounce(run,150);
src.addEventListener('input',later);ind.addEventListener('change',run);
mode.addEventListener('change',function(){src.placeholder=mode.value==='j2y'?'Paste JSON here, or drop a .json / .yaml file':'Paste YAML here, or drop a .yaml / .json file';run()});
$('swap').addEventListener('click',function(){if(!out.value)return;src.value=out.value;mode.value=mode.value==='j2y'?'y2j':'j2y';mode.dispatchEvent(new Event('change'))});
$('example').addEventListener('click',function(){src.value=EX[mode.value];run()});
$('clear').addEventListener('click',function(){src.value='';run();src.focus()});
$('copy').addEventListener('click',function(){DT.copy(out.value,msg)});
$('dl').addEventListener('click',function(){if(mode.value==='j2y')DT.save(out.value,'converted.yaml','text/yaml');else DT.save(out.value,'converted.json','application/json')});
$('open').addEventListener('click',function(){$('file').click()});
DT.file($('file'),$('panes'),function(text,name){if(/\.ya?ml$/i.test(name))mode.value='y2j';else if(/\.json$/i.test(name))mode.value='j2y';src.value=text;mode.dispatchEvent(new Event('change'))});
try{var s=JSON.parse(DT.store(KEY)||'null');if(s&&s.t){mode.value=s.m||'j2y';src.value=s.t}}catch(e){}
if(!src.value)src.value=EX.j2y;
mode.dispatchEvent(new Event('change'));
})();
"""

JY_INFO = r"""<h2>Example</h2>
<div class="g">
<div><h3>JSON in</h3><pre><code>{
  "name": "pdf-tools",
  "version": 2,
  "tags": ["pdf", "forms"],
  "beta": false
}</code></pre></div>
<div><h3>YAML out</h3><pre><code>name: pdf-tools
version: 2
tags:
  - pdf
  - forms
beta: false</code></pre></div>
</div>
<h2>Where this comes up with Claude Code</h2>
<div class="g">
<div><h3>SKILL.md frontmatter</h3><p>The block at the top of a SKILL.md file is YAML. If you keep skill metadata in JSON, convert it here and paste it between the <code>---</code> lines. Then check the file with the <a href="/tools/skill-md-validator/">SKILL.md validator</a>.</p></div>
<div><h3>Settings and MCP config</h3><p>Claude Code reads <code>settings.json</code> and <code>.mcp.json</code> as JSON. If you drafted a config in YAML, convert it to JSON first, because a YAML file in those places is not read.</p></div>
<div><h3>CI and Docker files</h3><p>GitHub Actions workflows and Docker Compose files are YAML. Converting to JSON is a quick way to see exactly how a tool will read nested lists and maps.</p></div>
</div>
<h2>How the converter works</h2>
<div class="g">
<div><h3>Both directions</h3><p>Pick <b>JSON → YAML</b> or <b>YAML → JSON</b>. Press <b>Swap</b> to send the result back as input and convert it the other way.</p></div>
<div><h3>Key order is kept</h3><p>Keys come out in the same order you wrote them. Strings that look like numbers or booleans are quoted in YAML so they stay strings.</p></div>
<div><h3>Several YAML documents</h3><p>A YAML file with more than one document (split by <code>---</code>) becomes a JSON array, one item per document.</p></div>
</div>
<h2>Questions</h2>
<div class="g">
<div><h3>Is my data uploaded?</h3><p>No. The conversion runs in your browser with the open-source js-yaml library. Your last input is kept in this browser until you press Clear.</p></div>
<div><h3>Why does my JSON fail?</h3><p>JSON does not allow comments, trailing commas or single quotes, and every key needs double quotes. The message under the editor names the line where parsing stopped.</p></div>
<div><h3>Are YAML comments kept?</h3><p>No. JSON has no comments, so comments in YAML are dropped when you convert to JSON.</p></div>
<div><h3>Why does my YAML fail?</h3><p>YAML uses indentation for structure and does not allow tab characters for it. Mixed indentation inside one list is the most common cause. The message names the line.</p></div>
<div><h3>Is valid JSON also valid YAML?</h3><p>Under YAML 1.2, almost always: JSON was made a subset of YAML. That is why you can paste JSON into many YAML files, though converting gives cleaner, easier to read YAML.</p></div>
</div>"""

JY_FAQ = [
    ("Is my data uploaded?", "No. The conversion runs in your browser with the open-source js-yaml library. Your last input is kept in this browser until you press Clear."),
    ("Why does my JSON fail?", "JSON does not allow comments, trailing commas or single quotes, and every key needs double quotes. The message under the editor names the line where parsing stopped."),
    ("Are YAML comments kept?", "No. JSON has no comments, so comments in YAML are dropped when you convert to JSON."),
    ("Why does my YAML fail?", "YAML uses indentation for structure and does not allow tab characters for it. Mixed indentation inside one list is the most common cause. The message names the line."),
    ("Is valid JSON also valid YAML?", "Under YAML 1.2, almost always: JSON was made a subset of YAML. That is why you can paste JSON into many YAML files, though converting gives cleaner, easier to read YAML."),
]

# ---------------------------------------------------------------- CSV <-> JSON
CJ_HTML = r"""<h1>CSV to JSON Converter</h1>
<p class="lead">Turn CSV into a JSON array, or JSON back into CSV. Quoted fields, commas inside cells and other delimiters are handled. Nothing is uploaded.</p>
<div class="bar">
<select id="mode" aria-label="Conversion direction"><option value="c2j">CSV → JSON</option><option value="j2c">JSON → CSV</option></select>
<button id="swap" type="button" title="Use the output as the new input">⇄ Swap</button>
<select id="delim" aria-label="Delimiter"><option value="">Delimiter: auto</option><option value=",">Comma ,</option><option value=";">Semicolon ;</option><option value="&#9;">Tab</option><option value="|">Pipe |</option></select>
<label class="ck"><input id="head" type="checkbox" checked> First row is headers</label>
<label class="ck"><input id="types" type="checkbox" checked> Numbers &amp; true/false</label>
<span class="sp"></span>
<button id="open" type="button">Open file</button><button id="example" type="button">Example</button><button id="clear" type="button">Clear</button>
<button id="copy" type="button">Copy</button><button id="dl" type="button" class="main">Download</button>
<input id="file" type="file" accept=".csv,.tsv,.json,.txt,text/csv,application/json,text/plain" hidden>
</div>
<div class="panes" id="panes">
<textarea id="src" spellcheck="false" aria-label="Input" placeholder="Paste CSV here, or drop a .csv file"></textarea>
<textarea id="out" spellcheck="false" readonly aria-label="Output" placeholder="The converted result appears here"></textarea>
</div>
<div class="foot"><span id="msg" role="status"></span><span id="count"></span></div>"""

CJ_JS = r"""
(function(){
var $=DT.$,src=$('src'),out=$('out'),mode=$('mode'),delim=$('delim'),head=$('head'),types=$('types'),msg=$('msg'),count=$('count'),KEY='skillnest-csv-json';
var EX={c2j:'name,city,age,member\nAva Johnson,"Portland, OR",34,true\nLiam Chen,Austin,28,false\nNoah Patel,"New York, NY",41,true\n',
 j2c:'[\n  {"name": "Ava Johnson", "city": "Portland, OR", "age": 34, "member": true},\n  {"name": "Liam Chen", "city": "Austin", "age": 28, "member": false},\n  {"name": "Noah Patel", "city": "New York, NY", "age": 41, "member": true}\n]'};
function flat(v){return (v!==null&&typeof v==='object')?JSON.stringify(v):v}
function run(){
 var t=src.value;DT.store(KEY,JSON.stringify({m:mode.value,t:t}));
 head.disabled=types.disabled=mode.value==='j2c';
 if(!t.trim()){out.value='';DT.say(msg,'');count.textContent='';return}
 try{
  if(mode.value==='c2j'){
   var r=Papa.parse(t,{header:head.checked,dynamicTyping:types.checked,skipEmptyLines:'greedy',delimiter:delim.value});
   out.value=JSON.stringify(r.data,null,2)+'\n';
   var rows=r.data.length,cols=head.checked?(r.meta.fields||[]).length:(r.data[0]||[]).length;
   count.textContent=rows+' rows · '+cols+' columns · delimiter "'+(r.meta.delimiter==='\t'?'tab':r.meta.delimiter)+'"';
   var bad=r.errors.filter(function(e){return e.code!=='UndetectableDelimiter'});
   if(bad.length)DT.say(msg,bad.length+' warning'+(bad.length>1?'s':'')+': '+bad[0].message+(bad[0].row!=null?' (row '+(bad[0].row+2)+')':''),'err');
   else DT.say(msg,'Converted','ok');
  }else{
   var v=JSON.parse(t);
   if(!Array.isArray(v)){if(v&&typeof v==='object'){var k=Object.keys(v).find(function(k){return Array.isArray(v[k])});v=k?v[k]:[v]}else throw new Error('Expected a JSON array of objects')}
   var data=v.map(function(row){if(row&&typeof row==='object'&&!Array.isArray(row)){var o={};Object.keys(row).forEach(function(k){o[k]=flat(row[k])});return o}return Array.isArray(row)?row.map(flat):[flat(row)]});
   out.value=Papa.unparse(data,{delimiter:delim.value||',',newline:'\n'})+'\n';
   count.textContent=data.length+' rows';DT.say(msg,'Converted (nested values are written as JSON text)','ok');
  }
 }catch(e){out.value='';count.textContent='';DT.say(msg,(mode.value==='c2j'?'Could not read CSV: ':'Invalid JSON: ')+e.message,'err')}
}
var later=DT.debounce(run,150);
src.addEventListener('input',later);[delim,head,types].forEach(function(el){el.addEventListener('change',run)});
mode.addEventListener('change',function(){src.placeholder=mode.value==='c2j'?'Paste CSV here, or drop a .csv file':'Paste a JSON array here, or drop a .json file';run()});
$('swap').addEventListener('click',function(){if(!out.value)return;src.value=out.value;mode.value=mode.value==='c2j'?'j2c':'c2j';mode.dispatchEvent(new Event('change'))});
$('example').addEventListener('click',function(){src.value=EX[mode.value];run()});
$('clear').addEventListener('click',function(){src.value='';run();src.focus()});
$('copy').addEventListener('click',function(){DT.copy(out.value,msg)});
$('dl').addEventListener('click',function(){if(mode.value==='c2j')DT.save(out.value,'converted.json','application/json');else DT.save(out.value,'converted.csv','text/csv')});
$('open').addEventListener('click',function(){$('file').click()});
DT.file($('file'),$('panes'),function(text,name){if(/\.json$/i.test(name))mode.value='j2c';else mode.value='c2j';if(/\.tsv$/i.test(name))delim.value='\t';src.value=text;mode.dispatchEvent(new Event('change'))});
try{var s=JSON.parse(DT.store(KEY)||'null');if(s&&s.t){mode.value=s.m||'c2j';src.value=s.t}}catch(e){}
if(!src.value)src.value=EX.c2j;
mode.dispatchEvent(new Event('change'));
})();
"""

CJ_INFO = r"""<h2>Example</h2>
<div class="g">
<div><h3>CSV in</h3><pre><code>name,stars,tags
pdf-tools,120,"pdf, forms"
git-helper,85,git</code></pre></div>
<div><h3>JSON out</h3><pre><code>[
  {"name": "pdf-tools", "stars": 120, "tags": "pdf, forms"},
  {"name": "git-helper", "stars": 85, "tags": "git"}
]</code></pre></div>
</div>
<p>The quotes around <code>"pdf, forms"</code> keep the comma inside one cell. With <b>Numbers &amp; true/false</b> on, <code>120</code> becomes a number.</p>
<h2>Common uses</h2>
<div class="g">
<div><h3>Feeding data to an AI tool</h3><p>Models and scripts usually handle a JSON array of objects more reliably than raw CSV, because each value carries its column name. Convert a spreadsheet export before you paste it into a prompt or a test fixture.</p></div>
<div><h3>API results to a spreadsheet</h3><p>Paste a JSON array from an API response, download the CSV, and open it in Excel or Google Sheets to sort and filter.</p></div>
<div><h3>Keeping IDs as text</h3><p>With <b>Numbers &amp; true/false</b> on, <code>007</code> becomes the number <code>7</code>. Turn it off for ZIP codes, phone numbers or IDs with leading zeros, so they stay exactly as written.</p></div>
</div>
<h2>How the converter works</h2>
<div class="g">
<div><h3>Real CSV rules</h3><p>Quoted fields, commas and line breaks inside quotes, and escaped quotes (<code>""</code>) are read correctly. The delimiter is detected for you, or pick comma, semicolon, tab or pipe.</p></div>
<div><h3>Headers and types</h3><p>With <b>First row is headers</b> on, each row becomes an object. With <b>Numbers &amp; true/false</b> on, <code>34</code> becomes a number and <code>true</code> a boolean instead of text.</p></div>
<div><h3>JSON back to CSV</h3><p>Paste an array of objects. The columns come from the keys. Nested objects and arrays are written into a cell as JSON text so no data is lost.</p></div>
</div>
<h2>Questions</h2>
<div class="g">
<div><h3>Is my file uploaded?</h3><p>No. Parsing runs in your browser with the open-source Papa Parse library. Your last input is kept in this browser until you press Clear.</p></div>
<div><h3>How do I open the CSV in Excel?</h3><p>Download the CSV and open it in Excel or Google Sheets. If your Excel uses semicolons as the list separator, choose Semicolon before you download.</p></div>
<div><h3>Why do I get a row warning?</h3><p>A row has more or fewer cells than the header row, often because of a missing quote around a cell that contains a comma. The warning names the row.</p></div>
<div><h3>Are dates converted?</h3><p>Plain dates such as <code>2026-12-22</code> stay as written. With <b>Numbers &amp; true/false</b> on, a full timestamp with a time zone, such as <code>2026-12-22T10:00:00+07:00</code>, is rewritten in UTC (<code>2026-12-22T03:00:00.000Z</code>). Turn the option off to keep timestamps exactly as written.</p></div>
<div><h3>Can I convert a file without a header row?</h3><p>Yes. Turn <b>First row is headers</b> off and each row becomes an array of values instead of an object.</p></div>
</div>"""

CJ_FAQ = [
    ("Is my file uploaded?", "No. Parsing runs in your browser with the open-source Papa Parse library. Your last input is kept in this browser until you press Clear."),
    ("How do I open the CSV in Excel?", "Download the CSV and open it in Excel or Google Sheets. If your Excel uses semicolons as the list separator, choose Semicolon before you download."),
    ("Why do I get a row warning?", "A row has more or fewer cells than the header row, often because of a missing quote around a cell that contains a comma. The warning names the row."),
    ("Are dates converted?", "Plain dates such as 2026-12-22 stay as written. With Numbers & true/false on, a full timestamp with a time zone is rewritten in UTC. Turn the option off to keep timestamps exactly as written."),
    ("Can I convert a file without a header row?", "Yes. Turn First row is headers off and each row becomes an array of values instead of an object."),
]

# ---------------------------------------------------------------- Token counter
TC_HTML = r"""<h1>Token Counter</h1>
<p class="lead">Paste a prompt or document to count its tokens with OpenAI's tokenizers, see how the text is split, and get Claude's exact count with one API call. Your text stays in your browser.</p>
<div class="bar">
<select id="enc" aria-label="Tokenizer"><option value="o200k_base">o200k_base · GPT-4o, GPT-4.1, o-series</option><option value="cl100k_base">cl100k_base · GPT-4, GPT-3.5, embeddings</option></select>
<button id="open" type="button">Open file</button><button id="example" type="button">Example</button><button id="clear" type="button">Clear</button>
<span class="sp"></span>
<label class="ck"><input id="show" type="checkbox" checked> Show tokens</label>
<input id="file" type="file" accept=".txt,.md,.json,.csv,.yaml,.yml,.html,.py,.js,.ts,text/plain" hidden>
</div>
<div class="one" id="panes"><textarea id="src" spellcheck="false" aria-label="Text to count" placeholder="Paste text here, or drop a text file"></textarea></div>
<div class="stats" aria-live="polite">
<div><b id="nt">0</b><span>tokens</span></div><div><b id="nc">0</b><span>characters</span></div><div><b id="nw">0</b><span>words</span></div><div><b id="nl">0</b><span>lines</span></div>
</div>
<div class="foot"><span id="msg" role="status"></span><span id="ratio"></span></div>
<div class="viz" id="viz" aria-label="Text split into tokens"></div>"""

TC_JS = r"""
(function(){
var $=DT.$,src=$('src'),enc=$('enc'),viz=$('viz'),show=$('show'),msg=$('msg'),KEY='skillnest-token-counter',LIB={o200k_base:'GPTTokenizer_o200k_base',cl100k_base:'GPTTokenizer_cl100k_base'},MAX=3000;
var EX='You are a careful code reviewer. Read the diff below and list every bug you find, with the file name, the line and a one-sentence fix. If the diff is fine, say "No issues found."\n\nFunctions should stay under 40 lines. Prefer clear names over comments.';
function nf(n){return n.toLocaleString('en-US')}
function load(name,cb){if(window[LIB[name]])return cb();DT.say(msg,'Loading tokenizer…');var s=document.createElement('script');s.src=window.TC_SRC[name];s.onload=cb;s.onerror=function(){DT.say(msg,'Could not load the tokenizer. Check your connection and reload.','err')};document.head.appendChild(s)}
function esc(s){return s.replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}
function run(){
 var t=src.value;DT.store(KEY,JSON.stringify({e:enc.value,t:t}));
 $('nc').textContent=nf(Array.from(t).length);$('nw').textContent=nf((t.match(/\S+/g)||[]).length);$('nl').textContent=nf(t?t.split('\n').length:0);
 load(enc.value,function(){
  var g=window[LIB[enc.value]],ids=[];
  try{ids=g.encode(t,{disallowedSpecial:new Set()})}catch(e){ids=g.encode(t,{allowedSpecial:'all'})}
  $('nt').textContent=nf(ids.length);
  $('ratio').textContent=ids.length?('≈ '+(Array.from(t).length/ids.length).toFixed(1)+' characters per token'):'';
  DT.say(msg,'Counted with '+enc.value,'ok');
  if(!show.checked){viz.hidden=true;return}
  viz.hidden=false;var html='',n=Math.min(ids.length,MAX);
  for(var i=0;i<n;i++){var p=g.decode([ids[i]]);html+='<span class="t'+(i%5)+'" title="token '+ids[i]+'">'+esc(p)+'</span>'}
  if(ids.length>MAX)html+='\n… showing the first '+nf(MAX)+' of '+nf(ids.length)+' tokens';
  viz.innerHTML=html||'<span style="color:#a3a9b0">Tokens appear here.</span>';
 });
}
var later=DT.debounce(run,200);
src.addEventListener('input',later);enc.addEventListener('change',run);show.addEventListener('change',run);
$('example').addEventListener('click',function(){src.value=EX;run()});
$('clear').addEventListener('click',function(){src.value='';run();src.focus()});
$('open').addEventListener('click',function(){$('file').click()});
DT.file($('file'),$('panes'),function(text){src.value=text;run()});
try{var s=JSON.parse(DT.store(KEY)||'null');if(s&&s.t){enc.value=s.e||'o200k_base';src.value=s.t}}catch(e){}
if(!src.value)src.value=EX;
run();
})();
"""

TC_INFO = r"""<h2>Which count do I need?</h2>
<div class="g">
<div><h3>OpenAI models</h3><p><b>o200k_base</b> is the tokenizer for GPT-4o, GPT-4.1 and the o-series. <b>cl100k_base</b> is for GPT-4, GPT-3.5 Turbo and the text-embedding-3 models. The count on this page is exact for the text alone; a chat request adds a few tokens for message formatting.</p></div>
<div><h3>Claude</h3><p>Anthropic has not published Claude's tokenizer, so no website can count Claude tokens exactly offline. Treat the numbers above as a rough guide, and get the exact figure from Anthropic's free token counting endpoint (below).</p></div>
<div><h3>Gemini and others</h3><p>Every model family has its own tokenizer, so the same text gives a different count. Use the count from that provider's API when the exact number matters.</p></div>
</div>
<h2>Exact Claude count with the API</h2>
<p>Send your text to <code>/v1/messages/count_tokens</code>. It needs an API key but creates no message, and it accepts the same system prompt, tools and files as a normal request.</p>
<pre class="code">curl https://api.anthropic.com/v1/messages/count_tokens \
  --header "x-api-key: $ANTHROPIC_API_KEY" \
  --header "anthropic-version: 2023-06-01" \
  --header "content-type: application/json" \
  --data '{"model": "claude-sonnet-5-5", "messages": [{"role": "user", "content": "Hello, Claude"}]}'</pre>
<p>Then plug the count into the <a href="/tools/llm-cost-calculator/">LLM cost calculator</a> to see what a request costs.</p>
<h2>Questions</h2>
<div class="g">
<div><h3>What is a token?</h3><p>A chunk of text the model reads as one unit: often a word, part of a word, a space plus a word, or a punctuation mark. In English, one token is roughly four characters, but code, numbers and other languages usually take more tokens.</p></div>
<div><h3>Is my text uploaded?</h3><p>No. The open-source gpt-tokenizer library counts tokens in your browser. Your last text is kept in this browser until you press Clear.</p></div>
<div><h3>Why does the count matter?</h3><p>Models charge per token and have a maximum context length in tokens. Counting first tells you whether a prompt fits and roughly what it costs.</p></div>
</div>"""

TC_FAQ = [
    ("What is a token?", "A chunk of text the model reads as one unit: often a word, part of a word, a space plus a word, or a punctuation mark. In English, one token is roughly four characters, but code, numbers and other languages usually take more tokens."),
    ("Can this page count Claude tokens?", "Not exactly. Anthropic has not published Claude's tokenizer, so the exact count comes from Anthropic's free token counting endpoint, /v1/messages/count_tokens. The OpenAI counts on this page are a rough guide for Claude."),
    ("Is my text uploaded?", "No. The open-source gpt-tokenizer library counts tokens in your browser. Your last text is kept in this browser until you press Clear."),
]


def _jsonld(name, url, desc, faq):
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": name,
           "applicationCategory": "DeveloperApplication", "operatingSystem": "Any",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
           "url": "https://skillnest.dev" + url, "description": desc}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    return "".join('<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False).replace("</", "<\\/") + "</script>" for j in (app, fq))


def _vtag(base, folder, name):
    v = hashlib.sha256((VENDOR / folder / name).read_bytes()).hexdigest()[:10]
    return f"{base}{name}?v={v}"


def _page(layout, *, title, description, url, html, info, js, faq, name, libs_head, extra_js=""):
    body = '<div class="wrap dt">' + html + '</div><div class="dtinfo"><div class="wrap">' + info + "</div></div>"
    extra = ("<style>" + CSS + "</style>" + libs_head
             + "<script>" + COMMON_JS + extra_js + "document.addEventListener('DOMContentLoaded',function(){" + js + "});</script>"
             + _jsonld(name, url, description, faq))
    return layout(title=title, description=description, body=body, canonical=url, extra_head=extra)


def render_json_yaml(layout):
    url = "/tools/json-to-yaml/"
    return _page(layout, url=url, name="JSON to YAML Converter",
                 title="JSON to YAML Converter (and YAML to JSON) | SkillNest.dev",
                 description="Free JSON to YAML and YAML to JSON converter. Paste or open a file, see the result as you type, and copy or download it. Nothing is uploaded.",
                 html=JY_HTML, info=JY_INFO, js=JY_JS, faq=JY_FAQ,
                 libs_head=f'<script defer src="{_vtag(url, "json-yaml", "js-yaml.min.js")}"></script>')


def render_csv_json(layout):
    url = "/tools/csv-to-json/"
    return _page(layout, url=url, name="CSV to JSON Converter",
                 title="CSV to JSON Converter (and JSON to CSV) | SkillNest.dev",
                 description="Free CSV to JSON and JSON to CSV converter. Handles quoted fields and any delimiter, with headers and number types. Runs in your browser.",
                 html=CJ_HTML, info=CJ_INFO, js=CJ_JS, faq=CJ_FAQ,
                 libs_head=f'<script defer src="{_vtag(url, "csv-json", "papaparse.min.js")}"></script>')


def render_token_counter(layout):
    url = "/tools/token-counter/"
    srcs = {k: _vtag(url, "token-counter", f"{k}.js") for k in ("o200k_base", "cl100k_base")}
    return _page(layout, url=url, name="Token Counter",
                 title="Token Counter for GPT and Claude Prompts | SkillNest.dev",
                 description="Count tokens in any text with OpenAI's o200k and cl100k tokenizers, see how the text splits, and get Claude's exact count via the API. Free.",
                 html=TC_HTML, info=TC_INFO, js=TC_JS, faq=TC_FAQ,
                 libs_head=f'<script defer src="{srcs["o200k_base"]}"></script>',
                 extra_js="window.TC_SRC=" + json.dumps(srcs) + ";")


# (route, vendor folder, render function) for build.py
PAGES = [
    ("tools/json-to-yaml", "json-yaml", render_json_yaml),
    ("tools/csv-to-json", "csv-json", render_csv_json),
    ("tools/token-counter", "token-counter", render_token_counter),
]
