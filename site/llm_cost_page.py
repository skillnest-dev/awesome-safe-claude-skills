"""LLM API cost calculator (/tools/llm-cost-calculator/), used by build.py.
Prices live in data/llm_prices.json. Update "checked" only after comparing every row with the official pages."""
import json
from datetime import date, datetime, timezone
from pathlib import Path

DATA = json.loads((Path(__file__).parent.parent / "data" / "llm_prices.json").read_text())
BASE = "/tools/llm-cost-calculator/"
DEFAULT = {"req": 10000, "inp": 3000, "cache": 0, "out": 500, "batch": False}


def rates(m, inp, today):
    r = m
    if "from" in m and today >= m["from"]["date"]:
        r = m["from"]
    if "long" in m and inp > m["long"]["over"]:
        r = m["long"]
    return r


def cost(m, s, today):
    r = rates(m, s["inp"], today)
    b = 0.5 if s["batch"] else 1
    cb = m.get("batchCache", 0.5) if s["batch"] else 1
    cached = s["inp"] * s["cache"] / 100
    return s["req"] * ((s["inp"] - cached) * r["i"] * b + cached * r["c"] * cb + s["out"] * r["o"] * b) / 1e6


def usd(x):
    if x and x < 0.01:
        return "<$0.01"
    return f"${x:,.2f}"


def p(x):
    s = f"{x:.3f}".rstrip("0")
    return "$" + (s + "0" * (2 - len(s.split(".")[1])) if len(s.split(".")[1]) < 2 else s)


CSS = """
.lc h1{font-size:clamp(30px,4vw,42px);line-height:1.1;letter-spacing:-.02em;margin:28px 0 6px}.lc .lead{color:#a3a9b0;max-width:65ch;margin:0 0 18px}
.lc .box{display:grid;grid-template-columns:minmax(0,320px) minmax(0,1fr);gap:20px 36px;align-items:start}
.lc form{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:18px;display:grid;gap:14px}
.lc label{font-weight:600;font-size:15px;display:block}.lc label small{font-weight:400;color:#a3a9b0;font-size:13px;display:block}
.lc input[type=number]{width:100%;font:16px/1 inherit;font-family:inherit;min-height:44px;margin-top:6px;padding:0 12px;border-radius:9px;border:1px solid #3a3a4c;background:#0a0a0f;color:#fff}
.lc .ck{display:flex;gap:10px;align-items:flex-start}.lc .ck input{width:20px;height:20px;margin:2px 0 0;accent-color:#a78bfa;flex:none}
.lc .pre{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}.lc button{font:600 14px/1 inherit;font-family:inherit;min-height:44px;padding:0 14px;border-radius:10px;border:1px solid var(--border);background:var(--card);color:#e8eaed;cursor:pointer}
.lc button:hover{border-color:#a78bfa}.lc :focus-visible{outline:2px solid #a78bfa;outline-offset:2px}
.lc ol{list-style:none;margin:0;padding:0}.lc ol li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:8px 0}
.lc ol b{font-weight:600}.lc ol i{font-style:normal;color:#a3a9b0;font-size:13px;margin-left:8px}.lc ol span{font-variant-numeric:tabular-nums;font-weight:600}
.lc ol div{grid-column:1/-1;height:8px;border-radius:4px;background:#1e1e2a}.lc ol div u{display:block;height:100%;border-radius:4px;background:#a78bfa;min-width:2px}
.lc ol li:first-child u{background:#34d399}.lc .sum{margin:0 0 8px;color:#c3c7cd}
.lc h2{font-size:26px;margin:48px 0 10px}.lc h3{font-size:18px;margin:22px 0 4px}.lc p{max-width:72ch}.lc .t{overflow-x:auto}.lc table{border-collapse:collapse;width:100%;font-size:15px;display:table}
.lc th,.lc td{border-bottom:1px solid var(--border);padding:9px 12px 9px 0;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.lc th:first-child,.lc td:first-child{text-align:left}
@media(max-width:760px){.lc .box{grid-template-columns:minmax(0,1fr)}.lc table{font-size:13px}.lc th,.lc td{padding-right:8px;white-space:normal}}
"""

JS = r"""
(function(){
var M=__MODELS__,$=function(i){return document.getElementById(i)},F=['req','inp','cache','out'],KEY='skillnest-llm-cost';
var d=new Date(),today=d.getUTCFullYear()+'-'+('0'+(d.getUTCMonth()+1)).slice(-2)+'-'+('0'+d.getUTCDate()).slice(-2);
function rate(m,n){var r=m;if(m.from&&today>=m.from.date)r=m.from;if(m.long&&n>m.long.over)r=m.long;return r}
function usd(x){return x&&x<.01?'<$0.01':'$'+x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})}
function val(i){var n=parseFloat($(i).value);return isFinite(n)&&n>0?n:0}
function run(){
  var s={req:val('req'),inp:val('inp'),cache:Math.min(100,val('cache')),out:val('out'),batch:$('batch').checked};
  var L=M.map(function(m){var r=rate(m,s.inp),b=s.batch?.5:1,cb=s.batch?(m.batchCache||.5):1,c=s.inp*s.cache/100;
    return{m:m,x:s.req*((s.inp-c)*r.i*b+c*r.c*cb+s.out*r.o*b)/1e6,l:r===m.long}}).sort(function(a,b){return a.x-b.x});
  var top=L[L.length-1].x||1,ol=$('res');ol.textContent='';
  L.forEach(function(e){var li=document.createElement('li'),n=document.createElement('p');n.style.margin=0;
    var b=document.createElement('b'),i=document.createElement('i'),v=document.createElement('span'),w=document.createElement('div'),u=document.createElement('u');
    b.textContent=e.m.n;i.textContent=e.m.v+(e.l?', long-prompt rate':'');v.textContent=usd(e.x);u.style.width=(e.x/top*100)+'%';w.append(u);n.append(b,i);li.append(n,v,w);ol.append(li)});
  $('sum').textContent='Monthly cost for '+s.req.toLocaleString('en-US')+' requests, cheapest first';
  try{localStorage.setItem(KEY,JSON.stringify(s))}catch(e){}
}
function put(s){F.forEach(function(i){$(i).value=s[i]});$('batch').checked=!!s.batch;run()}
$('lcf').addEventListener('input',run);$('lcf').addEventListener('submit',function(e){e.preventDefault()});
var P={chat:{req:10000,inp:3000,cache:0,out:500},agent:{req:5000,inp:60000,cache:90,out:1500},docs:{req:2000,inp:20000,cache:0,out:800,batch:true}};
document.querySelectorAll('[data-p]').forEach(function(b){b.addEventListener('click',function(){put(P[b.dataset.p])})});
var o=null;try{o=JSON.parse(localStorage.getItem(KEY))}catch(e){}
o&&F.every(function(i){return typeof o[i]==='number'})?put(o):run();
})();
"""


def render_llm_cost(layout) -> str:
    today = datetime.now(timezone.utc).date().isoformat()
    ms = DATA["models"]
    checked = date.fromisoformat(DATA["checked"])
    nice = f"{checked:%B} {checked.day}, {checked.year}"
    ranked = sorted(((cost(m, DEFAULT, today), m) for m in ms), key=lambda t: t[0])
    top = ranked[-1][0]
    res = "".join(f'<li><p style="margin:0"><b>{m["n"]}</b><i>{m["v"]}</i></p><span>{usd(c)}</span><div><u style="width:{c / top * 100:.2f}%"></u></div></li>' for c, m in ranked)
    rows = ""
    for m in ms:
        r = rates(m, 0, today)
        rows += f'<tr><td>{m["n"]}</td><td>{p(r["i"])}</td><td>{p(r["c"])}</td><td>{p(r["o"])}</td><td>{p(r["i"] / 2)} / {p(r["o"] / 2)}</td></tr>'
    by = {m["n"]: m for m in ms}
    coding = {"req": 5000, "inp": 60000, "cache": 90, "out": 1500, "batch": False}
    nocache = dict(coding, cache=0)
    son = by["Claude Sonnet 5.5"]
    flash = by["Gemini 3.8 Flash"]
    faq = [
        ("How much does Claude Opus 5.5 cost per million tokens?", "Claude Opus 5.5 costs $4 per million input tokens and $20 per million output tokens. Cached input is $0.20, and the Batch API halves the input and output rates."),
        ("How much does GPT-6.3 Astra cost per million tokens?", "GPT-6.3 Astra costs $8 per million input tokens and $40 per million output tokens for prompts up to 272,000 tokens. Above that, the whole request is billed at $16 and $60."),
        ("How much does Gemini 4 Carbon cost per million tokens?", "Gemini 4 Carbon costs $4 per million input tokens and $20 per million output tokens on the paid tier."),
        ("Is Gemini 3.8 Flash getting more expensive?", "Yes. Google lists $0.75 input and $3.75 output through December 31, 2026, then $1.50 and $7.50 from January 1, 2027. This calculator switches on that date."),
        ("How many words is 1,000 tokens?", "About 750 English words is a common rule of thumb. Code and other languages usually need more tokens per word. The same text also gives different counts on different models: Anthropic says its newer tokenizer, used from Claude 4.7 on, produces about 30% more tokens than its previous one."),
    ]
    src = DATA["sources"]
    body = f"""<div class="wrap lc">
<h1>LLM API cost calculator</h1>
<p class="lead">See what Claude, GPT and Gemini would cost per month for the same workload. Prices checked against the official pages on {nice}.</p>
<div class="pre"><button type="button" data-p="chat">Support chatbot</button><button type="button" data-p="agent">Coding agent</button><button type="button" data-p="docs">Document summaries</button></div>
<div class="box">
<form id="lcf">
<label for="req">Requests per month<input id="req" type="number" min="0" step="any" inputmode="numeric" value="{DEFAULT['req']}"></label>
<label for="inp">Input tokens per request<small>Prompt, history and files</small><input id="inp" type="number" min="0" step="any" inputmode="numeric" value="{DEFAULT['inp']}"></label>
<label for="cache">Input read from cache, %<small>Repeated text such as a system prompt</small><input id="cache" type="number" min="0" max="100" step="any" inputmode="numeric" value="{DEFAULT['cache']}"></label>
<label for="out">Output tokens per request<small>Include thinking tokens</small><input id="out" type="number" min="0" step="any" inputmode="numeric" value="{DEFAULT['out']}"></label>
<label class="ck" for="batch"><input id="batch" type="checkbox"><span>Use batch processing<small>Half price, results come back later</small></span></label>
</form>
<div><p class="sum" id="sum" aria-live="polite">Monthly cost for {DEFAULT['req']:,} requests, cheapest first</p><ol id="res">{res}</ol></div>
</div>
<h2>Prices per million tokens</h2>
<div class="t"><table><thead><tr><th>Model</th><th>Input</th><th>Cached input</th><th>Output</th><th>Batch in / out</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>Sources: <a href="{src['Anthropic']}" rel="noopener">Anthropic</a>, <a href="{src['OpenAI']}" rel="noopener">OpenAI</a>, <a href="{src['Google']}" rel="noopener">Google</a>. US dollars, standard speed, text input.</p>
<h2>What changes the bill most</h2>
<h3>Long prompts can cost double</h3>
<p>OpenAI charges a higher rate for the whole request once the input passes 272,000 tokens: twice the input price and 1.5 times the output price. Claude Haiku 5.5 goes from $0.10 to $0.50 per million input tokens when a prompt passes 100,000 tokens. The calculator applies both rules.</p>
<h3>Caching matters most for coding agents</h3>
<p>An agent sends the same files and history again on every step. At 5,000 requests of 60,000 input and 1,500 output tokens, Claude Sonnet 5.5 costs {usd(cost(son, nocache, today))} a month with no caching and {usd(cost(son, coding, today))} when 90% of the input is read from cache.</p>
<h3>What is not included</h3>
<p>Cache writes, cache storage on Gemini, web search and other tool fees, regional surcharges and taxes. Your real bill can be higher, so treat the result as an estimate.</p>
<h2>Questions</h2>
{"".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)}
<h3>How do I spend fewer tokens in Claude Code?</h3><p>Start with the <a href="/best/token-usage/">skills that reduce token usage</a>.</p>
</div><script>{JS.replace("__MODELS__", json.dumps(ms))}</script>"""
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": "LLM API Cost Calculator", "applicationCategory": "DeveloperApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "url": "https://skillnest.dev" + BASE},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    extra = "<style>" + CSS + "</style>" + "".join('<script type="application/ld+json">' + json.dumps(j).replace("</", "<\\/") + "</script>" for j in ld)
    return layout(title="LLM API Cost Calculator: Claude, GPT & Gemini Prices",
                  description="Compare the monthly API cost of Claude Opus 5.5, GPT-6.3 Astra, Gemini 4 Carbon and 11 more models, with caching, batch and long-prompt rates.",
                  body=body, canonical=BASE, extra_head=extra)
