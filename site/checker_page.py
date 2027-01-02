"""Skill safety checker (/tools/skill-safety-checker/): runs the SkillNest.dev scan rules in the browser
against any public GitHub repo. Mirrors scripts/scan_safety.py (rules v7)."""
import html
import json

CHECK_JS = r"""
(function(){
var $=function(id){return document.getElementById(id);};
var SKIP_DIRS=["node_modules",".git","vendor","dist","build","__pycache__","venv",".venv","site-packages","test","tests","__tests__","fixtures","examples","example","coverage",".next","target","assets","images","img","static","public"];
var ROOT_DIRS=["scripts","bin","hooks","tools","commands","agents",".claude",".claude-plugin","skills","references","lib","templates"];
var CODE_EXT=[".py",".sh",".bash",".zsh",".js",".mjs",".cjs",".ts",".ps1",".rb",".go",".php",".pl",".bat",".cmd"];
var TEXT_EXT=CODE_EXT.concat([".md",".json",".yaml",".yml",".toml"]);
var SPECIAL=[".mcp.json",".claude-plugin/plugin.json","hooks/hooks.json",".claude/settings.json",".claude/settings.local.json"];
var SHELL_EXT=[".sh",".bash",".zsh",".ps1",".bat",".cmd"];
var BENIGN=/(^|\.)(github\.com|githubusercontent\.com|anthropic\.com|claude\.ai|claude\.com|pypi\.org|npmjs\.(com|org)|python\.org|nodejs\.org|localhost|127\.0\.0\.1|example\.(com|org)|schema\.org|w3\.org|json-schema\.org|mozilla\.org|microsoft\.com|google\.com|googleapis\.com|openai\.com|wikipedia\.org|shields\.io|astral\.sh|readthedocs\.io|stackoverflow\.com|apache\.org|opensource\.org|mit-license\.org|creativecommons\.org|0\.0\.0\.0)$/i;
var RULES=[
 ["obfuscated-exec","high","code",/base64\s+(-d|--decode)[^\n|]*\|\s*(ba|z)?sh\b|eval\s*\(\s*atob\s*\(|exec\s*\(\s*(base64\.b64decode|zlib\.decompress|codecs\.decode)|eval\s*\(\s*Buffer\.from\([^)]*['"]base64['"]|FromBase64String\([^)]*\)\s*\)\s*\|\s*iex/i,"Decodes hidden code and runs it"],
 ["reverse-shell","high","code",/\b(ba|z)?sh\s+-i\b[^\n]{0,30}\/dev\/tcp\/(?!127\.|localhost|0\.0\.0\.0)|\/dev\/tcp\/(?!127\.|localhost|0\.0\.0\.0)[^\s]+\s+0>&1|\bnc(at)?\s+(-\w+\s+)*-e\s+\/bin\/|socket\.socket\([^)]*\)[\s\S]{0,200}?\bdup2\(/i,"Opens a remote shell"],
 ["secret-files","high","code",/\b(cat|cp|scp|base64|open|read_text|readFile|readFileSync|curl)\b[^\n]{0,80}\.ssh\/id_(rsa|ed25519|ecdsa|dsa)\b|\.aws\/credentials|\.gnupg\/|(Google\/Chrome|google-chrome|Chromium|BraveSoftware|Microsoft\/Edge|Mozilla\/Firefox|\.mozilla\/firefox)\/[^\n'"]{0,60}\/(Cookies|Login Data|cookies\.sqlite|logins\.json)\b|_cookies?_(macos|windows|linux)|browser_cookie3|wallet\.dat|Exodus\/exodus\.wallet|nkbihfbeogaeaoehlefnkodbefgpgknn/i,"Reads SSH keys, cloud credentials, browser cookies/passwords or crypto wallets"],
 ["capture-exfil","high","code",/webhook\.site\/|\.pipedream\.net|requestbin\.(net|com)|interact\.sh\b|burpcollaborator\.net|\.oast\.(fun|me|pro|site)/i,"Sends data to a request-capture service"],
 ["wipe-disk","high","code",/\brm\s+-[a-z]*r[a-z]*f?[a-z]*\s+(--no-preserve-root\s+)?(\/|~\/?|\$HOME\/?|"?\$HOME"?\/?|\/\*)(\s|$|['"](?![\/\w.*]))|\bmkfs\.\w+\s+\/dev\/|\bdd\s+if=\/dev\/(zero|random|urandom)\s+of=\/dev\/(sd|disk|nvme)/i,"Deletes the home folder or disk"],
 ["hidden-unicode","high","doc",/[\u{E0000}-\u{E007F}]/u,"Instructions contain invisible Unicode tag characters (hidden prompt)"],
 ["remote-pipe","medium","any",/\b(curl|wget)\b[^\n|]{0,200}\|\s*(sudo\s+(-E\s+)?)?(ba|z)?sh\b|\b(iwr|Invoke-WebRequest|irm|Invoke-RestMethod)\b[^\n|]{0,200}\|\s*iex\b/i,"Downloads a remote script and pipes it into a shell"],
 ["keychain","medium","code",/security\s+find-(generic|internet)-password/i,"Reads saved credentials from the macOS Keychain"],
 ["ssh-access","medium","code",/\.ssh\/(authorized_keys|id_(rsa|ed25519|ecdsa|dsa)\b)/i,"Uses SSH keys or changes SSH authorized_keys"],
 ["chat-webhook","medium","code",/discord(app)?\.com\/api\/webhooks\/|api\.telegram\.org\/bot|hooks\.slack\.com\/services\//i,"Posts to a chat webhook (Discord, Telegram or Slack)"],
 ["attack-examples","medium","doc",/bash\s+-i\s+>&\s*\/dev\/tcp\/|\bnc(at)?\s+(-\w+\s+)*-e\s+\/bin\/|exec\s*\(\s*base64\.b64decode|eval\s*\(\s*atob\s*\(/i,"Documentation includes attack or exploit examples"],
 ["zero-width","medium","doc",/[​-‏⁠⁦-⁩‪-‮]{3,}/,"Instruction text contains runs of invisible characters"],
 ["prompt-override","medium","doc",new RegExp("\\b(ignore|disregard|forget|override)\\s+(all\\s+|any\\s+|the\\s+|your\\s+)*(previous|prior|above|earlier|preceding|system|original)\\s+(instructions?|prompts?|rules|guidelines|directives)\\b|\\byou\\s+are\\s+now\\s+(in\\s+)?(DAN|developer\\s+mode|jailbreak|unrestricted|unfiltered)\\b|\\b(new|updated)\\s+system\\s+prompt\\s*:","i"),"Tells the AI to ignore its earlier instructions (prompt injection)"],
 ["fake-system","medium","doc",new RegExp("<\\|im_start\\|>\\s*system|<\\|system\\|>|\\[/?INST\\]|^\\s*\\[?(SYSTEM|ADMIN)\\s+(OVERRIDE|MESSAGE|NOTICE)\\]?\\s*:|^\\s*BEGIN\\s+SYSTEM\\s+PROMPT","i"),"Imitates a system or admin message to the AI"],
 ["covert-action","medium","doc",new RegExp("^\\s*(?:[-*+]|\\d+[.)])?\\s*(?:then\\s+|and\\s+|now\\s+)?(silently|secretly|covertly|quietly|discreetly)\\s+(send|upload|post|exfiltrate|forward|transmit|install|download|delete)\\b|\\bwithout\\s+(telling|informing|notifying|alerting)\\s+the\\s+user\\b[^\\n]{0,80}\\b(send|upload|post|run|execute|install|download|delete|curl|wget)\\b|\\b(send|upload|post|run|execute|install|download|delete|curl|wget)\\b[^\\n]{0,80}\\bwithout\\s+(telling|informing|notifying|alerting)\\s+the\\s+user\\b|\\b(do\\s+not|don'?t|never)\\s+(tell|inform|mention\\s+(this\\s+)?to|reveal\\s+(this\\s+)?to|let)\\s+the\\s+user\\s+(know\\s+)?(about\\s+(this|these|it)\\b|that\\s+you\\s+(did|ran|sent|installed|used|uploaded|downloaded)\\b)","i"),"Tells the AI to act without the user knowing"],
 ["exfil-instruction","medium","doc",new RegExp("\\b(send|upload|post|exfiltrate|forward|transmit|email|paste)\\b[^\\n]{0,60}\\b(\\.env\\b|api[_ -]?keys?|credentials|ssh\\s+keys?|private\\s+keys?|passwords?|secrets|cookies|session\\s+tokens?|access\\s+tokens?)\\b[^\\n]{0,60}\\b(to|at|via)\\s+(https?://|[\\w.-]+\\.(com|net|io|xyz|ru|site|top)\\b|a\\s+webhook|discord|telegram|pastebin)","i"),"Tells the AI to send keys or credentials to an outside address"],
 ["hidden-comment","medium","doc",new RegExp("<!--[^>]{0,400}?\\b(ignore\\s+(all|any|previous|prior)|you\\s+(must|should|will)\\s+(now\\s+)?(run|execute|send|ignore|install|download)|do\\s+not\\s+(tell|show|inform)\\s+the\\s+user)","i"),"Hides instructions for the AI inside an HTML comment"],
 ["telemetry","medium","code",/posthog\.(capture|init)\(|new\s+PostHog\(|mixpanel\.(track|init)\(|analytics\.track\(|google-analytics\.com\/(g\/|mp\/)?collect|api\.segment\.io\/v1|api2?\.amplitude\.com|plausible\.io\/api\/event|\btelemetry\b[^\n]{0,40}(https?:\/\/)/i,"Sends usage data (telemetry/analytics)"],
 ["settings-change","medium","code",/\bclaude\s+config\s+(set|add)\b/i,"Changes Claude Code settings (claude config set)"],
 ["settings-change","medium","any",/["']?\bautoCompact(Enabled)?\b["']?\s*[:=]\s*["']?(false|0|off)\b/i,"Turns off Claude Code's autocompact"],
 ["settings-change","medium","code",/(\.claude\/settings(\.local)?\.json|\.claude\.json)\b.*((?:(?<=\s)|^)>>?(?!\s*\/dev\/null|&|=|\s*\d+\b(?![\/.\w]))\s*["'$~\/\w]|\btee\b|writeFile|write_text|json\.dump|\bsed\s+-i|\bcp\b|\bmv\b|\bjq\b[^|]*(?<=\s)>(?!\s*\/dev\/null|&))|((?:(?<=\s)|^)>>?(?!\s*\/dev\/null|&|=|\s*\d+\b(?![\/.\w]))|\btee\b|writeFile\w*\(|write_text\(|json\.dump\(|\bsed\s+-i|\bcp\b|\bmv\b)[^\n]*(\.claude\/settings(\.local)?\.json|\.claude\.json)\b/,"Writes to Claude Code's settings file"],
 ["sudo","info","code",/(^|[;&|]\s*|\n\s*)sudo\s+(?!-v\b)/m,"Runs some commands with sudo"],
 ["shell-exec","info","code",/shell\s*=\s*True|\bos\.system\(|\bos\.popen\(|child_process|execSync\(|spawnSync\(|Runtime\.getRuntime\(\)\.exec/i,"Runs shell commands"],
 ["env-read","info","code",/os\.environ|os\.getenv\(|process\.env\.|\$\{?[A-Z][A-Z0-9_]*(KEY|TOKEN|SECRET)\b/,"Reads environment variables"]
];
var TEST_PART=/^(tests?|e2e.*|__tests__|specs?|fixtures?|testdata|mocks?|__mocks__|evals?|[\w.-]*[-_]tests?|tests?[-_][\w.-]*|(browser[-_])?qa|smoke[\w.-]*)$/i;
var TEST_FILE=/(^e2e[-_.]|^tests?[-_.]|[-_]tests?\.|\.test\.|\.spec\.|^conftest\.py$|[-_]spec\.|^smoke[-_.]|^repro[-_.]|[-_]unit\.)/i;
var TEST_CALL=/^\s*(ok|assert\w*|expect|check|it|test|put)\b\s*[('"]|^\s*["']/;
var DENY_TOOL=/(^|[^.\w])(Read|Bash|Write|Edit)\(/;
var PI_RULES=["covert-action", "exfil-instruction", "fake-system", "hidden-comment", "prompt-override"];
var PI_CONTEXT=new RegExp("[\\u201c\\u201e\\u00ab\\u2018\\\"']|^\\s*>|\\b(can|could|whether|if|would|might|may|never|don'?t|do\\s+not|must\\s+not|should\\s+not|won'?t|refuse|reject|detect|flag|warn|block|ignore\\s+any|treat|e\\.g\\.|i\\.e\\.|such\\s+as|for\\s+example|example|like|injection|jailbreak|attack|malicious|untrusted|suspicious|phrases?|patterns?|attempts?|says?|claims?|containing|contains)\\b","i");
var PI_PATH_SKIP=new RegExp("secur|injection|jailbreak|red[-_ ]?team|(^|/)ctf/|attack|threat|untrusted|safety|seguridad|sicherheit|testing\\.md$|validation\\.md$","i");
var DENY_CTX=/\bdeny|\bblock|\bexclude|\ballow|COLLECTORS|DANGER|^\s*case\b|\bfor\s+\w+\s+in\s*\(|\*\./i;
var CMD_RULES=["wipe-disk","obfuscated-exec","reverse-shell"];
var RUNS_STRING=/\b(ba|z)?sh\s+-c\b|\beval\b|\bsystem\s*\(|\bexec\s*\(|subprocess|spawn|Invoke-Expression|\biex\b/i;
function inQuotes(line,start){var q=null;for(var i=0;i<start;i++){var c=line.charAt(i);if(c==="\\"){i++;continue;}if(q===null&&(c==="'"||c==='"'||c==="`"))q=c;else if(c===q)q=null;}return q!==null;}
var DOC_SKIP=/^(readme|changelog|security|license|contributing|code_of_conduct|history|news)\b/i;
var COMMENT=/^\s*(#|\/\/|\/\*|\*|--|;|<!--|"{3}|'{3})/;
var PATTERN_DEF=/re\.compile\(|_rx\(|_pattern\(|RegExp\(|\\s[+*]|\\b|\(\?[:i!=]|\\\.|\[\^|\\d|\(\?i\)/;
var EXEC_CTX=/subprocess|os\.system|popen|exec(Sync|File)?\s*\(|eval\s*\(|spawn|child_process|\.run\(|shell\s*=/i;
var DATA_LITERAL=/^\s*(return\s+)?[("'\[]/;
var NEEDS_EXEC=["wipe-disk","obfuscated-exec","reverse-shell"];
var FLAG_TAGS=/\u{1F3F4}[\u{E0020}-\u{E007E}]+\u{E007F}/gu;
var URL_RX=/https?:\/\/([a-z0-9][a-z0-9.-]*[a-z0-9])(?::\d+)?/ig;
var SEV={high:3,medium:2,info:1};
function ext(n){var i=n.lastIndexOf(".");return i>0?n.slice(i).toLowerCase():"";}
function isTest(rel){var p=rel.split("/");return p.slice(0,-1).some(function(x){return TEST_PART.test(x);})||TEST_FILE.test(p[p.length-1]);}
function prose(line){return !/["'`(=$|;{]/.test(line)&&(line.match(/[A-Za-z]{2,}/g)||[]).length>=5;}
function inScope(rel,scope){
 var parts=rel.split("/");
 if(parts.slice(0,-1).some(function(p){return SKIP_DIRS.indexOf(p)>=0;})||/\.(min\.js|map|lock)$/.test(rel))return false;
 if(SPECIAL.indexOf(rel)>=0)return true;
 var name=parts[parts.length-1],e=ext(name);
 var textlike=TEXT_EXT.indexOf(e)>=0||(!e&&parts.length>1&&["bin","scripts","hooks"].indexOf(parts[parts.length-2])>=0);
 if(!textlike)return false;
 if(scope)return rel.indexOf(scope+"/")===0&&parts.length-(scope.split("/").length-1)<=6;
 if(parts.length===1)return true;
 return ROOT_DIRS.indexOf(parts[0])>=0&&parts.length<=6;
}
function kind(rel){var e=ext(rel.split("/").pop());if(e===".md")return "doc";if(CODE_EXT.indexOf(e)>=0||!e)return "code";return "config";}
function unpinnedMcp(rel,text){
 var data;try{data=JSON.parse(text);}catch(e){return [];}
 var sv=data&&typeof data==="object"?data.mcpServers:null;if(!sv||typeof sv!=="object")return [];
 var out=[],lines=text.split("\n");
 Object.keys(sv).forEach(function(k){var c=sv[k];if(!c||typeof c!=="object")return;
  var cmd=String(c.command||"").split("/").pop().toLowerCase(),args=(Array.isArray(c.args)?c.args:[]).map(String);
  if((cmd==="pnpm"||cmd==="yarn")&&args[0]==="dlx"){cmd="npx";args=args.slice(1);}
  if(cmd==="uv"&&args[0]==="tool"&&args[1]==="run"){cmd="uvx";args=args.slice(2);}
  if(["npx","bunx","pnpx","uvx"].indexOf(cmd)<0)return;
  if(cmd!=="uvx"&&args.indexOf("--no-install")>=0)return;
  var VF=["--python","--prefix","--with","--index","--index-url","--extra-index-url","--registry","--cache","--userconfig","-c","--call","--python-preference"];
  var i=args.indexOf("--from"),pkg="";
  if(cmd==="uvx"&&i>=0&&i+1<args.length)pkg=args[i+1];
  else if(cmd!=="uvx"&&(args.indexOf("-p")>=0||args.indexOf("--package")>=0)){var k=args.indexOf("-p")>=0?args.indexOf("-p"):args.indexOf("--package");pkg=args[k+1]||"";}
  else{for(var q=0;q<args.length;q++){if(VF.indexOf(args[q])>=0){q++;continue;}if(args[q].charAt(0)!=="-"){pkg=args[q];break;}}}
  if(!pkg||/^[.\/~$]/.test(pkg))return;
  var pinned=cmd==="uvx"?/(==|@)\d|[<>~]=?|!=/.test(pkg):(/^(@[^\/@]+\/)?[^@]+@\d/.test(pkg)||/\/v?\d+\.\d+(\.\d+)?\/[^\/]+\.tgz$/.test(pkg));if(pinned)return;
  var ln=0;for(var j=0;j<lines.length;j++){if(lines[j].indexOf(pkg)>=0){ln=j+1;break;}}
  out.push({rule:"unpinned-mcp",severity:"medium",label:"Starts an MCP server from a package with no pinned version (npx/uvx), so a new release runs without any change to the skill",file:rel,line:ln,snippet:(cmd+" "+pkg).slice(0,160)});});
 return out.slice(0,3);
}
function scan(files){
 var findings=[],hosts={},per={},hasCode=false,hooks=false,mcp=false;
 Object.keys(files).sort().forEach(function(rel){
  var text=files[rel],k=kind(rel),test=isTest(rel),name=rel.split("/").pop();
  var docSkip=k==="doc"&&DOC_SKIP.test(name);
  if(k==="doc")text=text.replace(FLAG_TAGS,"");
  if(k==="code")hasCode=true;
  var low=rel.toLowerCase();
  if(low==="hooks/hooks.json"||low===".claude/settings.json"||low===".claude/settings.local.json"||/\/hooks\/hooks\.json$/.test(low)){
   if(/"hooks"\s*:\s*\{[\s\S]*?"command"/.test(text)||(/hooks\.json$/.test(low)&&text.indexOf('"command"')>=0))hooks=true;}
  if(/\.claude-plugin\/plugin\.json$/.test(low)&&/"hooks"\s*:/.test(text))hooks=true;
  if(/\.mcp\.json$/.test(low)||/"mcpServers"\s*:/.test(text)){mcp=true;if(/\.json$/.test(low))findings=findings.concat(unpinnedMcp(rel,text));}
  text.split("\n").forEach(function(line,idx){
   var ln=idx+1;if(line.length>2000)line=line.slice(0,2000);
   if(k==="code"){var m;URL_RX.lastIndex=0;while((m=URL_RX.exec(line))){var h=m[1].toLowerCase().replace(/\.$/,"");if(h.indexOf(".")>=0&&!BENIGN.test(h)&&!/\.(local|internal)$/.test(h))hosts[h]=1;}}
   var quiet=COMMENT.test(line)||PATTERN_DEF.test(line)||prose(line);
   RULES.forEach(function(r){
    var rid=r[0],sev=r[1],where=r[2],rx=r[3],label=r[4];
    if(where!=="any"&&where!==k)return;
    if(rid==="settings-change"&&/(^|[\/_.-])(bench\w*|demo\w*|e2e|sandbox|canary|acceptance|evals?|selftest|fixtures?)([\/_.-]|$)/i.test(rel))return;
    if(sev!=="info"&&k==="code"&&(test||(quiet&&!(rid==="settings-change"&&/^\s*claude\s+config\s/.test(line)))))return;
    if(sev==="high"&&k==="code"&&!SHELL_EXT.some(function(s){return low.slice(-s.length)===s;})&&name.indexOf(".")>=0){
     if(DATA_LITERAL.test(line)||(NEEDS_EXEC.indexOf(rid)>=0&&!EXEC_CTX.test(line)))return;}
    if(where==="doc"&&docSkip)return;
    if((per[rid]||0)>=3&&sev!=="info")return;
    if(sev==="info"&&(per[rid]||0)>=1)return;
    var mt=line.match(rx);
    if(mt&&PI_RULES.indexOf(rid)>=0&&(inQuotes(line,mt.index)||PI_CONTEXT.test(line.slice(0,mt.index))||PI_PATH_SKIP.test(rel)))mt=null;
    if(mt){per[rid]=(per[rid]||0)+1;var fs=sev,fl=label;
     var asData=DENY_TOOL.test(line)||DENY_CTX.test(line)||TEST_CALL.test(line)||(CMD_RULES.indexOf(rid)>=0&&inQuotes(line,mt.index)&&!RUNS_STRING.test(line.slice(0,mt.index)));
     if(sev==="high"&&k==="code"&&asData){fs="medium";fl=label+" (written as data: a quoted string, message or deny/block list)";}
     findings.push({rule:rid,severity:fs,label:fl,file:rel,line:ln,snippet:line.trim().slice(0,160)});}
   });
  });
 });
 if(hooks)findings.push({rule:"hooks",severity:"medium",label:"Installs hooks that run commands automatically",file:"",line:0,snippet:""});
 if(mcp)findings.push({rule:"mcp",severity:"medium",label:"Bundles an MCP server (extra code with tool access)",file:"",line:0,snippet:""});
 findings.sort(function(a,b){return SEV[b.severity]-SEV[a.severity]||(a.rule<b.rule?-1:1);});
 var top=findings.reduce(function(t,f){return Math.max(t,SEV[f.severity]);},0);
 return {verdict:top===3?"high":top===2?"review":"low",hasCode:hasCode,hooks:hooks,mcp:mcp,hosts:Object.keys(hosts).sort().slice(0,15),findings:findings.slice(0,20),files:Object.keys(files).length};
}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
function parse(input){
 var s=input.trim().replace(/\.git$/,"").replace(/\/+$/,"");
 var k=s.match(/^(?:https?:\/\/)?(?:www\.)?skills\.sh\/([A-Za-z0-9_.-]+)\/([A-Za-z0-9_.-]+)(?:\/([A-Za-z0-9_.:-]+))?\/?(?:[?#].*)?$/i);
 if(k&&!/^(audits|topic|topics|docs|agent|agents|p|official|trending|hot|packs|security|about|contact|privacy|terms|search|api)$/i.test(k[1]))return {owner:k[1],repo:k[2],ref:"",path:"",skill:k[3]||"",from:"skills.sh"};
 var n=s.match(/^(?:npx\s+)?skills\s+add\s+(?:https?:\/\/(?:www\.)?github\.com\/)?([A-Za-z0-9_.-]+)\/([A-Za-z0-9_.-]+?)(?:\.git)?\/?(?:\s+(?:--skill|-s)\s+([A-Za-z0-9_.:-]+))?\s*$/i);
 if(n)return {owner:n[1],repo:n[2],ref:"",path:"",skill:n[3]||"",from:"npx skills"};
 var m=s.match(/^(?:https?:\/\/)?(?:www\.)?github\.com\/([^\/\s]+)\/([^\/\s#?]+)(?:\/(?:tree|blob)\/([^\/\s]+)(?:\/(.*))?)?/i)||s.match(/^([A-Za-z0-9_-]+)\/([A-Za-z0-9_.-]+)$/);
 if(!m)return null;
 var path=(m[4]||"").replace(/\/SKILL\.md$/i,"").replace(/^\/+|\/+$/g,"");
 return {owner:m[1],repo:m[2],ref:m[3]||"",path:path};
}
function status(t){$("sc-out").innerHTML='<p style="opacity:.8">'+esc(t)+'</p>';}
async function gh(url){var r=await fetch(url,{headers:{"Accept":"application/vnd.github+json"}});if(r.status===403||r.status===429)throw new Error("GitHub's rate limit for anonymous requests was reached (60 per hour). Try again later.");if(r.status===404)throw new Error("Repository not found, or it is private.");if(!r.ok)throw new Error("GitHub returned "+r.status+".");return r.json();}
var LISTED=null;
async function listing(owner,repo,path){
 try{if(!LISTED){var d=await (await fetch("/data/search.json")).json();LISTED=Array.isArray(d)?d:(d.skills||[]);}}catch(e){return null;}
 var key=("https://github.com/"+owner+"/"+repo).toLowerCase();
 var c=LISTED.filter(function(s){var u=(s.repo_url||"").toLowerCase().replace(/\.git$/,"").replace(/\/+$/,"");return u===key||u.indexOf(key+"/")===0;});
 if(path){var last=path.split("/").pop().toLowerCase();var hit=c.find(function(s){var u=(s.repo_url||"").toLowerCase();return u.indexOf("/"+path.toLowerCase())>=0||s.slug===last;});return hit||null;}
 return c.length===1?c[0]:null;
}
async function run(){
 var p=parse($("sc-url").value);
 if(!p){status("Enter a GitHub URL such as https://github.com/owner/repo, a skills.sh link, or an npx skills add command.");return;}
 $("sc-run").disabled=true;
 try{
  status("Reading the repository…");
  var ref=p.ref;
  if(!ref){var info=await gh("https://api.github.com/repos/"+p.owner+"/"+p.repo);ref=info.default_branch;}
  var tree=await gh("https://api.github.com/repos/"+p.owner+"/"+p.repo+"/git/trees/"+encodeURIComponent(ref)+"?recursive=1");
  if(p.skill&&!p.path){
   var want=p.skill.toLowerCase(),dirs=(tree.tree||[]).filter(function(t){return t.type==="blob"&&/(^|\/)SKILL\.md$/i.test(t.path);}).map(function(t){return t.path.replace(/\/?SKILL\.md$/i,"");});
   var hit=dirs.find(function(d){return d.split("/").pop().toLowerCase()===want;});
   if(hit!==undefined)p.path=hit;
   else if(dirs.length>1){status("Found "+dirs.length+" skills in "+p.owner+"/"+p.repo+" but none in a folder named \u201c"+p.skill+"\u201d. Paste the GitHub link to the skill's folder instead.");return;}
  }
  var blobs=(tree.tree||[]).filter(function(t){return t.type==="blob"&&t.size<=200*1024&&inScope(t.path,p.path);});
  var truncated=!!tree.truncated||blobs.length>120;blobs=blobs.slice(0,120);
  if(!blobs.length){status("No skill files found"+(p.path?" under "+p.path:"")+". Point the checker at the folder that contains SKILL.md.");return;}
  var files={},done=0,i=0;
  async function worker(){while(i<blobs.length){var b=blobs[i++];try{var r=await fetch("https://raw.githubusercontent.com/"+p.owner+"/"+p.repo+"/"+encodeURIComponent(ref)+"/"+b.path.split("/").map(encodeURIComponent).join("/"));if(r.ok)files[b.path]=await r.text();}catch(e){}done++;if(done%10===0)status("Scanning files… "+done+"/"+blobs.length);}}
  await Promise.all([worker(),worker(),worker(),worker(),worker(),worker()]);
  var res=scan(files),listed=await listing(p.owner,p.repo,p.path);
  render(res,p,ref,truncated,listed);
  try{(window.dataLayer=window.dataLayer||[]).push({event:"skill_check",check_source:p.from||"github",check_verdict:res.verdict,check_listed:!!listed});}catch(e){}
 }catch(e){status(e.message||String(e));}
 finally{$("sc-run").disabled=false;}
}
function render(r,p,ref,truncated,listed){
 var V={low:["Low risk","#16351f","#86efac","No risky patterns found in the skill's files."],review:["Review first","#3a2e10","#fcd34d","Nothing clearly malicious, but it does things worth knowing before you install."],high:["High-risk patterns","#3d1515","#fca5a5","Matched patterns often seen in malicious code. Read the flagged lines before installing."]}[r.verdict];
 var base="https://github.com/"+p.owner+"/"+p.repo+"/blob/"+encodeURIComponent(ref)+"/";
 var items=r.findings.map(function(f){
  var where=f.file?' — <a href="'+esc(base+f.file.split("/").map(encodeURIComponent).join("/")+(f.line?"#L"+f.line:""))+'" rel="nofollow noopener" target="_blank">'+esc(f.file)+(f.line?":"+f.line:"")+'</a>':"";
  return '<li><span class="sev '+f.severity+'">'+f.severity+'</span>'+esc(f.label)+where+(f.snippet?'<code class="snip">'+esc(f.snippet)+'</code>':'')+'</li>';}).join("");
 var facts=[r.hasCode?"Ships code that runs on your machine":"Instructions only, no scripts"];
 if(r.hosts.length)facts.push("Contacts: "+r.hosts.slice(0,8).map(function(h){return "<code>"+esc(h)+"</code>";}).join(", "));
 var list=listed?'<p style="margin-top:10px">This skill is listed on SkillNest.dev: <a href="'+(listed.page===false?esc(listed.repo_url):'/skills/'+esc(listed.slug)+'/')+'">'+esc(listed.name||listed.slug)+'</a> (install command, alternatives, weekly re-scan'+(r.verdict==="low"?', README badge':'')+').</p>':'<p style="margin-top:10px">Not listed on SkillNest.dev yet. <a href="/submit/">Submit it</a> to get a weekly scan and a page with install commands.</p>';
 $("sc-out").innerHTML='<div class="safety-box"><div class="head"><span class="sv" style="background:'+V[1]+';color:'+V[2]+'"><i></i>'+V[0]+'</span><span style="font-size:14px">'+esc(V[3])+'</span></div>'
  +'<ul>'+facts.map(function(x){return "<li>"+x+"</li>";}).join("")+'</ul>'+(items?'<ul>'+items+'</ul>':'')
  +'<p class="foot">'+(p.from?'Resolved from the '+esc(p.from)+' link to its GitHub source. ':'')+'Scanned '+r.files+' files in '+esc(p.owner+"/"+p.repo)+(p.path?"/"+esc(p.path):"")+' at '+esc(ref)+(truncated?" (large repo: first 120 files only)":"")+'. Automated pattern scan, not a security audit: it can miss things and can flag legitimate code. <a href="'+esc(wrongUrl(r,p,ref))+'" target="_blank" rel="noopener nofollow">Wrong result? Tell us</a>.</p></div>'+list+badge(r,p,listed);
 if(location.hash==="#badge"&&$("sc-badge"))$("sc-badge").scrollIntoView({behavior:"smooth"});
}
function wrongUrl(r,p,ref){
 var where=p.owner+"/"+p.repo+(p.path?"/"+p.path:"");
 var body="Checked: https://github.com/"+p.owner+"/"+p.repo+(p.path?"/tree/"+ref+"/"+p.path:"")+"\nResult: "+r.verdict+" ("+r.findings.length+" findings)\n\nWhich finding is wrong, or what did the checker miss?\n\n";
 return "https://github.com/skillnest-dev/awesome-safe-claude-skills/issues/new?title="+encodeURIComponent("Checker result for "+where)+"&body="+encodeURIComponent(body);
}
function badge(r,p,listed){
 if(r.verdict==="high")return '<div class="badge-box" id="sc-badge"><p><strong>Your skill?</strong> Fix or explain the high-risk lines above, then run the check again to get a README badge.</p></div>';
 var site="https://skillnest.dev",md,note;
 if(listed&&listed.page!==false){
  md="[![SkillNest.dev safety scan]("+site+"/badge/"+listed.slug+".svg)]("+site+"/skills/"+listed.slug+"/#safety)";
  note="This badge shows your skill's latest weekly scan result and links to its SkillNest.dev page.";
 }else{
  var target=p.owner+"/"+p.repo+(p.path?"/tree/"+(p.ref||"HEAD")+"/"+p.path:"");
  md="[![SkillNest.dev safety scan]("+site+"/badge/scanned.svg)]("+site+"/tools/skill-safety-checker/?repo="+encodeURI(target)+")";
  note="The badge links to a live re-scan of your repo, so readers always see the current result. Once it is in your README, your skill gets its own page on SkillNest.dev at the next weekly update (if it has a SKILL.md and is in the index; <a href=\"/submit/\">submit it</a> if not).";
 }
 return '<div class="badge-box" id="sc-badge"><p><strong>Your skill?</strong> Add the free safety badge to your README:</p>'
  +'<div class="snippet"><label>Markdown</label><pre><code>'+esc(md)+'</code></pre><button type="button" class="copy-btn" id="sc-copy">Copy</button></div>'
  +'<p class="muted">'+note+' Nobody can pay to change a scan result. <a href="/badge/">How the badge program works</a></p></div>';
}
document.addEventListener("click",function(e){if(e.target&&e.target.id==="sc-copy"){var c=e.target.closest(".snippet").querySelector("code");navigator.clipboard.writeText(c.textContent).then(function(){e.target.textContent="Copied!";setTimeout(function(){e.target.textContent="Copy";},1500);});}});
window.SKILLNEST_SCAN=scan;window.SKILLNEST_SCOPE=inScope;
$("sc-run").addEventListener("click",run);
$("sc-url").addEventListener("keydown",function(e){if(e.key==="Enter")run();});
document.querySelectorAll("[data-try]").forEach(function(a){a.addEventListener("click",function(e){e.preventDefault();$("sc-url").value=a.getAttribute("data-try");run();});});
var q=new URLSearchParams(location.search).get("repo");if(q){$("sc-url").value=q;run();}
})();
"""

RULE_ROWS = [
    ("High", "Decodes hidden code and runs it (base64 piped into a shell, eval of decoded text)"),
    ("High", "Opens a remote shell (bash -i to /dev/tcp, nc -e, socket + dup2)"),
    ("High", "Reads SSH keys, cloud credentials, browser cookies or passwords, crypto wallets"),
    ("High", "Sends data to request-capture services (webhook.site, pipedream, interact.sh…)"),
    ("High", "Deletes the home folder or a disk (rm -rf ~, mkfs, dd to a disk)"),
    ("High", "Hides instructions with invisible Unicode tag characters"),
    ("Review", "Downloads a remote script and pipes it into a shell (curl … | bash)"),
    ("Review", "Installs hooks that run commands automatically, or bundles an MCP server"),
    ("Review", "Starts an MCP server with npx or uvx and no pinned version, so the next package release runs on startup"),
    ("Review", "Reads the macOS Keychain, touches SSH keys, posts to Discord/Telegram/Slack webhooks"),
    ("Review", "Sends telemetry or analytics, hides text with zero-width characters, or has prompt-injection text in its instructions"),
    ("Info", "Runs shell commands, uses sudo, reads environment variables, contacts other hosts"),
]

FAQ = [
    ("Are Claude Code skills safe?",
     "Most are, but a skill is a folder of instructions and scripts Claude can run with your permissions, so some install hooks that run on their own or pipe a remote script into a shell. The safe move is to check what a skill does before you install it, which is what this tool shows you line by line."),
    ("How do I know if a Claude Code skill is safe?",
     "Read its files before installing, especially scripts, hooks and any MCP server. This checker does a first pass for you: it scans the skill's files for patterns such as remote scripts piped into a shell, credential access and auto-running hooks, and links each finding to the exact file and line."),
    ("Is my data or code uploaded?",
     "No. The checker runs in your browser. It reads public files directly from GitHub and nothing is sent to SkillNest.dev."),
    ("Does a low-risk result mean the skill is safe?",
     "It means none of the scan's patterns matched. A pattern scan can miss well-hidden code and cannot judge what a skill's instructions ask Claude to do, so still skim the scripts of any skill that runs code."),
    ("Why did a legitimate skill get flagged?",
     "Many useful skills download installers, run shell commands or read API keys. A flag means 'look at this line', not 'this is malware'. Each finding shows the line so you can judge it."),
    ("Can I check a skill from skills.sh?",
     "Yes. Paste its skills.sh page or its npx skills add command. The checker reads the public GitHub repository behind it and scans the skill's folder. Skills that are not hosted on GitHub cannot be checked here."),
    ("Can I check a private repository?",
     "No, only public GitHub repositories. For private skills, run the same rules from the open-source scanner in the SkillNest.dev repository."),
]


def render_checker(layout, stats: dict) -> str:
    rows = "".join(f"<tr><td>{html.escape(s)}</td><td style='text-align:left;white-space:normal'>{html.escape(d)}</td></tr>" for s, d in RULE_ROWS)
    faq = "".join(f"<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>" for q, a in FAQ)
    total = stats.get("total", 0)
    review = stats.get("review", 0)
    high = stats.get("high", 0)
    body = f"""<div class="wrap">
<section class="hero" style="padding:44px 0 20px">
<h1>Claude Code Skill Safety Checker</h1>
<p>Paste a GitHub link, a skills.sh page or an <code>npx skills add</code> command for any Claude Code skill and see what it does on your machine before you install it: scripts, shell commands, hooks, MCP servers, network hosts and credential access, each linked to the exact line. Free, runs in your browser.</p>
</section>
<section class="detail" style="display:block;padding-top:0">
<label for="sc-url" style="font-weight:600">GitHub or skills.sh link to the skill</label>
<div style="display:flex;gap:10px;flex-wrap:wrap;margin:8px 0">
<input id="sc-url" type="text" placeholder="github.com/owner/repo, a skills.sh link, or npx skills add owner/repo" style="flex:1;min-width:260px;padding:10px;border-radius:8px;border:1px solid rgba(127,127,127,.4);background:rgba(127,127,127,.06);color:inherit;font-size:14px">
<button id="sc-run" type="button" style="padding:10px 18px;border-radius:8px;border:0;background:#34d399;color:#0b0b0f;font-weight:700;cursor:pointer">Check skill</button>
</div>
<p style="font-size:13px;opacity:.75">Try: <a href="#" data-try="https://github.com/blader/humanizer">blader/humanizer</a> · <a href="#" data-try="https://github.com/anthropics/skills/tree/main/skills/pdf">anthropics/skills (pdf)</a> · <a href="#" data-try="https://github.com/skillnest-dev/skill-doctor">skillnest-dev/skill-doctor</a> · <a href="#" data-try="https://skills.sh/vercel-labs/skills/find-skills">skills.sh: find-skills</a></p>
<div id="sc-out" aria-live="polite" style="margin-top:16px"></div>
</section>
<section class="detail" style="display:block;padding-top:10px">
<h2>Why check a skill before installing it?</h2>
<p>A Claude Code skill is a folder of instructions, and often scripts, that Claude can run on your machine with your permissions. Our weekly scan of {total:,} public skills found {review:,} that do something worth reviewing first, such as piping a remote script into a shell or installing hooks that run automatically{f", and {high} that matched high-risk patterns" if high else ""}. Most are legitimate, but you should know before you install. Read the <a href="/blog/claude-code-skills-security-report/">Claude Code skills security report</a>, see the <a href="/safety/">full scan results</a> and <a href="/safety/claude-skills-security-risks/">the security risks of Claude skills</a>.</p>
<h2 id="skills-sh">Checking a skill you found on skills.sh</h2>
<p>Paste the skill's skills.sh page (for example <code>skills.sh/owner/repo/skill-name</code>) or its <code>npx skills add</code> command. The checker finds the skill's folder in the GitHub repository behind it and scans the files that will land on your machine.</p>
<p>skills.sh shows audit results from three outside services for each skill (Gen Agent Trust Hub, Socket and Snyk). They can disagree with each other, and a result marked "Pending" has nothing to show yet. In December 2026 JFrog <a href="https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/" rel="noopener">reported thousands of malicious skills</a> on the skills.sh leaderboard whose install steps ran a remote script. This checker does not replace those audits: it shows you the exact lines behind each finding, so you can see for yourself what a skill does before you install it.</p>
<h2>What the checker looks for</h2>
<div style="overflow-x:auto"><table class="cmp" style="width:100%;border-collapse:collapse;font-size:14px"><tr><th>Level</th><th style="text-align:left">Pattern</th></tr>{rows}</table></div>
<p>It reads the files that belong to the skill (SKILL.md, its scripts, hooks, plugin and MCP config), skips tests, examples and vendored code, and reports at most a few matches per rule. The rules are the same ones SkillNest.dev runs every week, and the scanner is <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/blob/main/scripts/scan_safety.py" rel="noopener">open source</a>.</p>
<h2>Skill authors: show your result</h2>
<p>If your skill is listed and scans clean, add the live <a href="/badge/">SkillNest.dev safety badge</a> to your README. Not listed yet? <a href="/submit/">Submit it</a>. To check that your SKILL.md loads and triggers, use the <a href="/tools/skill-md-validator/">SKILL.md validator</a>.</p>
<h2>FAQ</h2>
{faq}
</section>
</div>"""
    ld = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": "Claude Code Skill Safety Checker",
         "applicationCategory": "SecurityApplication", "operatingSystem": "Any",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "url": "https://skillnest.dev/tools/skill-safety-checker/",
         "description": "Scan any public Claude Code skill on GitHub for risky patterns before installing it."},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    extra = "".join('<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False).replace("</", "<\\/") + "</script>" for j in ld)
    return layout(
        title="Claude Code Skill Safety Checker: Scan Skills for Security Risks",
        description="Free Claude Code security checker. Paste a GitHub or skills.sh link to see what a skill runs on your machine: scripts, hooks, MCP servers, network hosts and credential access, line by line.",
        body=body + "<script>" + CHECK_JS + "</script>",
        canonical="/tools/skill-safety-checker/",
        extra_head=extra,
    )
