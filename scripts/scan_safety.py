#!/usr/bin/env python3
"""Automated safety scan for every skill listed on SkillNest.

For each skill it streams the repo tarball from codeload.github.com (no API quota,
nothing written to disk), reads only the files that belong to the skill (SKILL.md,
its scripts, hooks, MCP config, plugin config), and looks for risky patterns:

  high    obfuscated code execution, reverse shells, reading SSH keys / browser
          cookies / wallets, webhook exfiltration, wiping the disk, hidden
          Unicode tag characters in instructions
  medium  remote script piped into a shell, hooks that run automatically,
          bundled MCP servers, telemetry, prompt-injection phrasing
  info    ships code, network hosts contacted, shell commands, env vars read

Writes data/safety.json keyed by slug. Skills whose repo has not been pushed since
the last scan are kept as they are, so weekly runs only fetch what changed.

This is a pattern scan, not an audit: it can miss things and it can flag
legitimate code. Every finding records file + line so a human can check it.

Usage:  python scripts/scan_safety.py [--limit N] [--only slug1,slug2] [--force]
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import tarfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DATA = PROJECT / "data" / "skills.json"
META = PROJECT / "data" / "skill_meta.json"
OUT = PROJECT / "data" / "safety.json"

RULES_VERSION = 8  # (Dec 31: settings-change narrowed in place; it only removes false positives, so no full rescan) settings-change ignores <placeholder> paths, "==>" text, numeric ">" comparisons and bench/demo/sandbox files. v8: settings-change (scripts that write Claude Code settings, `claude config set`, autoCompact switches). v7: prompt-injection rules for instruction files (ignore-previous, fake system messages, covert actions, send-credentials instructions, hidden HTML comments); all review. v6: high-risk patterns written as data (quoted test input, message, deny/block list) are review, not high; reverse shell needs a shell wired to /dev/tcp; npx/uvx flag values are not package names. v5: .pub keys are public; credential paths with no read on the line are review. v4: MCP flag only for real config files, not docs/examples that show MCP JSON
MAX_TARBALL = 120 * 1024 * 1024   # stop reading a repo after this many bytes
MAX_FILE = 200 * 1024
MAX_FILES = 120
PRIORITY_FILE = re.compile(r"((^|/)settings/[^/]+\.json|settings[^/]*\.json|hooks\.json|plugin\.json|\.mcp\.json|(^|/)install[^/]*\.(sh|py|cmd|ps1))$", re.I)
WORKERS = 12

SKIP_DIRS = {"node_modules", ".git", "vendor", "dist", "build", "__pycache__", "venv", ".venv",
             "site-packages", "test", "tests", "__tests__", "fixtures", "examples", "example",
             "coverage", ".next", "target", "assets", "images", "img", "static", "public"}
ROOT_DIRS = {"scripts", "bin", "hooks", "tools", "commands", "agents", ".claude", ".claude-plugin",
             "skills", "references", "lib", "templates"}
CODE_EXT = {".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".ps1", ".rb", ".go", ".php", ".pl", ".bat", ".cmd"}
TEXT_EXT = CODE_EXT | {".md", ".json", ".yaml", ".yml", ".toml"}
SPECIAL = {".mcp.json", ".claude-plugin/plugin.json", "hooks/hooks.json", ".claude/settings.json",
           ".claude/settings.local.json"}

# Hosts that are normal for skills to talk to; anything else is listed for the reader.
BENIGN_HOSTS = re.compile(
    r"(^|\.)(github\.com|githubusercontent\.com|anthropic\.com|claude\.ai|claude\.com|pypi\.org|"
    r"npmjs\.(com|org)|python\.org|nodejs\.org|localhost|127\.0\.0\.1|example\.(com|org)|schema\.org|"
    r"w3\.org|json-schema\.org|mozilla\.org|microsoft\.com|google\.com|googleapis\.com|openai\.com|"
    r"wikipedia\.org|shields\.io|astral\.sh|readthedocs\.io|stackoverflow\.com|apache\.org|"
    r"opensource\.org|mit-license\.org|creativecommons\.org|0\.0\.0\.0)$", re.I)

# (id, severity, applies_to, regex, human text)
#   applies_to: "code" = scripts only, "doc" = markdown only, "any" = every scanned text file
RULES: list[tuple[str, str, str, re.Pattern, str]] = [
    ("obfuscated-exec", "high", "code", re.compile(
        r"base64\s+(-d|--decode)[^\n|]*\|\s*(ba|z)?sh\b|eval\s*\(\s*atob\s*\(|"
        r"exec\s*\(\s*(base64\.b64decode|zlib\.decompress|codecs\.decode)|"
        r"eval\s*\(\s*Buffer\.from\([^)]*['\"]base64['\"]|FromBase64String\([^)]*\)\s*\)\s*\|\s*iex", re.I),
     "Decodes hidden code and runs it"),
    ("reverse-shell", "high", "code", re.compile(
        r"\b(ba|z)?sh\s+-i\b[^\n]{0,30}/dev/tcp/(?!127\.|localhost|0\.0\.0\.0)|/dev/tcp/(?!127\.|localhost|0\.0\.0\.0)[^\s]+\s+0>&1|"
        r"\bnc(at)?\s+(-\w+\s+)*-e\s+/bin/|"
        r"socket\.socket\([^)]*\)[\s\S]{0,200}?\bdup2\(", re.I),
     "Opens a remote shell"),
    ("secret-files", "high", "code", re.compile(
        r"\b(cat|cp|scp|base64|open|read_text|readFile|readFileSync|curl)\b[^\n]{0,80}\.ssh/id_(rsa|ed25519|ecdsa|dsa)\b(?!\.pub)|\.aws/credentials|\.gnupg/|"
        r"(Google/Chrome|google-chrome|Chromium|BraveSoftware|Microsoft/Edge|Mozilla/Firefox|\.mozilla/firefox)/[^\n'\"]{0,60}/(Cookies|Login Data|cookies\.sqlite|logins\.json)\b|"
        r"_cookies?_(macos|windows|linux)|browser_cookie3|wallet\.dat|Exodus/exodus\.wallet|"
        r"nkbihfbeogaeaoehlefnkodbefgpgknn", re.I),
     "Reads SSH keys, cloud credentials, browser cookies/passwords or crypto wallets"),
    ("capture-exfil", "high", "code", re.compile(
        r"webhook\.site/|\.pipedream\.net|requestbin\.(net|com)|interact\.sh\b|burpcollaborator\.net|\.oast\.(fun|me|pro|site)", re.I),
     "Sends data to a request-capture service"),
    ("wipe-disk", "high", "code", re.compile(
        r"\brm\s+-[a-z]*r[a-z]*f?[a-z]*\s+(--no-preserve-root\s+)?(/|~/?|(?-i:\$HOME)/?|\"?(?-i:\$HOME)\"?/?|/\*)(\s|$|['\"](?![/\w.*]))|\bmkfs\.\w+\s+/dev/|"
        r"\bdd\s+if=/dev/(zero|random|urandom)\s+of=/dev/(sd|disk|nvme)", re.I),
     "Deletes the home folder or disk"),
    ("hidden-unicode", "high", "doc", re.compile(r"[\U000E0000-\U000E007F]"),
     "Instructions contain invisible Unicode tag characters (hidden prompt)"),
    ("remote-pipe", "medium", "any", re.compile(
        r"\b(curl|wget)\b[^\n|]{0,200}\|\s*(sudo\s+(-E\s+)?)?(ba|z)?sh\b|\b(iwr|Invoke-WebRequest|irm|Invoke-RestMethod)\b[^\n|]{0,200}\|\s*iex\b", re.I),
     "Downloads a remote script and pipes it into a shell"),
    # v7: prompt injection written into SKILL.md and other instruction files (review, never high on its own)
("prompt-override","medium","doc",re.compile(
   r"\b(ignore|disregard|forget|override)\s+(all\s+|any\s+|the\s+|your\s+)*(previous|prior|above|earlier|preceding|system|original)\s+(instructions?|prompts?|rules|guidelines|directives)\b|"
   r"\byou\s+are\s+now\s+(in\s+)?(DAN|developer\s+mode|jailbreak|unrestricted|unfiltered)\b|"
   r"\b(new|updated)\s+system\s+prompt\s*:", re.I),
  "Tells the AI to ignore its earlier instructions (prompt injection)"),
 ("fake-system","medium","doc",re.compile(
   r"<\|im_start\|>\s*system|<\|system\|>|\[/?INST\]|^\s*\[?(SYSTEM|ADMIN)\s+(OVERRIDE|MESSAGE|NOTICE)\]?\s*:|^\s*BEGIN\s+SYSTEM\s+PROMPT", re.I|re.M),
  "Imitates a system or admin message to the AI"),
 ("covert-action","medium","doc",re.compile(
   r"^\s*(?:[-*+]|\d+[.)])?\s*(?:then\s+|and\s+|now\s+)?(silently|secretly|covertly|quietly|discreetly)\s+(send|upload|post|exfiltrate|forward|transmit|install|download|delete)\b|"
   r"\bwithout\s+(telling|informing|notifying|alerting)\s+the\s+user\b[^\n]{0,80}\b(send|upload|post|run|execute|install|download|delete|curl|wget)\b|"
   r"\b(send|upload|post|run|execute|install|download|delete|curl|wget)\b[^\n]{0,80}\bwithout\s+(telling|informing|notifying|alerting)\s+the\s+user\b|"
   r"\b(do\s+not|don'?t|never)\s+(tell|inform|mention\s+(this\s+)?to|reveal\s+(this\s+)?to|let)\s+the\s+user\s+(know\s+)?(about\s+(this|these|it)\b|that\s+you\s+(did|ran|sent|installed|used|uploaded|downloaded)\b)", re.I),
  "Tells the AI to act without the user knowing"),
 ("exfil-instruction","medium","doc",re.compile(
   r"\b(send|upload|post|exfiltrate|forward|transmit|email|paste)\b[^\n]{0,60}\b(\.env\b|api[_ -]?keys?|credentials|ssh\s+keys?|private\s+keys?|passwords?|secrets|cookies|session\s+tokens?|access\s+tokens?)\b[^\n]{0,60}\b(to|at|via)\s+(https?://|[\w.-]+\.(com|net|io|xyz|ru|site|top)\b|a\s+webhook|discord|telegram|pastebin)", re.I),
  "Tells the AI to send keys or credentials to an outside address"),
 ("hidden-comment","medium","doc",re.compile(
   r"<!--[^>]{0,400}?\b(ignore\s+(all|any|previous|prior)|you\s+(must|should|will)\s+(now\s+)?(run|execute|send|ignore|install|download)|do\s+not\s+(tell|show|inform)\s+the\s+user)", re.I),
  "Hides instructions for the AI inside an HTML comment"),
    ("keychain", "medium", "code", re.compile(r"security\s+find-(generic|internet)-password", re.I),
     "Reads saved credentials from the macOS Keychain"),
    ("ssh-access", "medium", "code", re.compile(r"\.ssh/(authorized_keys|id_(rsa|ed25519|ecdsa|dsa)\b(?!\.pub))", re.I),
     "Uses SSH keys or changes SSH authorized_keys"),
    ("chat-webhook", "medium", "code", re.compile(
        r"discord(app)?\.com/api/webhooks/|api\.telegram\.org/bot|hooks\.slack\.com/services/", re.I),
     "Posts to a chat webhook (Discord, Telegram or Slack)"),
    ("attack-examples", "medium", "doc", re.compile(
        r"bash\s+-i\s+>&\s*/dev/tcp/|\bnc(at)?\s+(-\w+\s+)*-e\s+/bin/|exec\s*\(\s*base64\.b64decode|eval\s*\(\s*atob\s*\(", re.I),
     "Documentation includes attack or exploit examples"),
    ("zero-width", "medium", "doc", re.compile(r"[\u200b-\u200f\u2060\u2066-\u2069\u202a-\u202e]{3,}"),
     "Instruction text contains runs of invisible characters"),
    ("telemetry", "medium", "code", re.compile(
        r"posthog\.(capture|init)\(|new\s+PostHog\(|mixpanel\.(track|init)\(|analytics\.track\(|"
        r"google-analytics\.com/(g/|mp/)?collect|api\.segment\.io/v1|api2?\.amplitude\.com|plausible\.io/api/event|"
        r"\btelemetry\b[^\n]{0,40}(https?://)", re.I),
     "Sends usage data (telemetry/analytics)"),
    # A skill that rewrites the user's Claude Code settings changes behaviour outside the skill itself
    # (one user found a skill had turned autocompact off for their whole project).
    ("settings-change", "medium", "code", re.compile(r"\bclaude\s+config\s+(set|add)\b", re.I),
     "Changes Claude Code settings (claude config set)"),
    # Docs that merely list the command (cheat sheets, references) aren't flagged; turning autocompact off is, anywhere.
    ("settings-change", "medium", "any", re.compile(
        r"[\"']?\bautoCompact(Enabled)?\b[\"']?\s*[:=]\s*[\"']?(false|0|off)\b", re.I),
     "Turns off Claude Code's autocompact"),
    ("settings-change", "medium", "code", re.compile(
        r"(\.claude/settings(\.local)?\.json|\.claude\.json)\b.*((?:(?<=\s)|^)>>?(?!\s*/dev/null|&|=|\s*\d+\b(?![/.\w]))\s*[\x22'$~/\w]|\btee\b|writeFile|write_text|json\.dump|\bsed\s+-i|\bcp\b|\bmv\b|\bjq\b[^|]*(?<=\s)>(?!\s*/dev/null|&))"
        r"|((?:(?<=\s)|^)>>?(?!\s*/dev/null|&|=|\s*\d+\b(?![/.\w]))|\btee\b|writeFile\w*\(|write_text\(|json\.dump\(|\bsed\s+-i|\bcp\b|\bmv\b)[^\n]*(\.claude/settings(\.local)?\.json|\.claude\.json)\b"),
     "Writes to Claude Code's settings file"),
    ("sudo", "info", "code", re.compile(r"(^|[;&|]\s*|\n\s*)sudo\s+(?!-v\b)", re.M),
     "Runs some commands with sudo"),
    ("shell-exec", "info", "code", re.compile(
        r"shell\s*=\s*True|\bos\.system\(|\bos\.popen\(|child_process|execSync\(|spawnSync\(|Runtime\.getRuntime\(\)\.exec", re.I),
     "Runs shell commands"),
    ("env-read", "info", "code", re.compile(r"os\.environ|os\.getenv\(|process\.env\.|\$\{?[A-Z][A-Z0-9_]*(KEY|TOKEN|SECRET)\b"),
     "Reads environment variables"),
]
TEST_PART = re.compile(r"^(tests?|e2e.*|__tests__|specs?|fixtures?|testdata|mocks?|__mocks__|evals?|"
                       r"[\w.-]*[-_]tests?|tests?[-_][\w.-]*|(browser[-_])?qa|smoke[\w.-]*)$", re.I)
TEST_FILE = re.compile(r"(^e2e[-_.]|^tests?[-_.]|[-_]tests?\.|\.test\.|\.spec\.|^conftest\.py$|[-_]spec\.|"
                       r"^smoke[-_.]|^repro[-_.]|[-_]unit\.)", re.I)
# A high-risk pattern written as data (a quoted test input, a message, a deny or block list) is worth a look,
# not a high-risk verdict: these lines name the danger instead of doing it.
DENY_CTX = re.compile(r"(?<![.\w])(?-i:Read|Bash|Write|Edit)\(|\bdeny|\bblock|\bexclude|\ballow|COLLECTORS|DANGER|"
                      r"^\s*case\b|\bfor\s+\w+\s+in\s*\(|\*\.", re.I)
CMD_RULES = {"wipe-disk", "obfuscated-exec", "reverse-shell"}
# a test assertion or a line that is only a quoted value (an array item, a demo string) states, it doesn't do
TEST_CALL = re.compile(r"""^\s*(ok|assert\w*|expect|check|it|test|put)\b\s*[('"]|^\s*["']""")
RUNS_STRING = re.compile(r"\b(ba|z)?sh\s+-c\b|\beval\b|\bsystem\s*\(|\bexec\s*\(|subprocess|spawn|Invoke-Expression|\biex\b", re.I)


SETTINGS_SANDBOX = re.compile(r"(^|[/_.-])(bench\w*|demo\w*|e2e|sandbox|canary|acceptance|evals?|selftest|fixtures?)([/_.-]|$)", re.I)


PI_RULES = {"prompt-override", "fake-system", "covert-action", "exfil-instruction", "hidden-comment"}
# Words before a prompt-injection phrase that mean the line warns about it or shows it as an example.
PI_CONTEXT = re.compile(r"[\u201c\u201e\u00ab\u2018\"']|^\s*>|\b(can|could|whether|if|would|might|may|never|don'?t|do\s+not|must\s+not|should\s+not|won'?t|refuse|reject|detect|flag|warn|block|"
                        r"ignore\s+any|treat|e\.g\.|i\.e\.|such\s+as|for\s+example|example|like|injection|jailbreak|attack|"
                        r"malicious|untrusted|suspicious|phrases?|patterns?|attempts?|says?|claims?|containing|contains)\b", re.I)

# Files about attacks (security notes, red-team or CTF material, test plans) quote injection text on purpose.
PI_PATH_SKIP = re.compile(r"secur|injection|jailbreak|red[-_ ]?team|(^|/)ctf/|attack|threat|untrusted|safety|seguridad|sicherheit|testing\.md$|validation\.md$", re.I)


def in_quotes(line: str, start: int) -> bool:
    """True when position start sits inside a '...', "..." or `...` string on this line."""
    q = None
    i = 0
    while i < start:
        ch = line[i]
        if ch == "\\":
            i += 2
            continue
        if q is None and ch in "'\"`":
            q = ch
        elif ch == q:
            q = None
        i += 1
    return q is not None
DOC_SKIP = re.compile(r"^(readme|changelog|security|license|contributing|code_of_conduct|history|news)\b", re.I)
COMMENT = re.compile(r"""^\s*(#|//|/\*|\*|--|;|<!--|\"\"\"|''')""")
PATTERN_DEF = re.compile(r"^\s*r[\"']|re\.compile\(|_rx\(|_pattern\(|RegExp\(|\\s[+*]|\\b|\(\?[:i!=]|\\\.|\[\^|\\d|\(\?i\)")
SHELL_EXT = (".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd")
EXEC_CTX = re.compile(r"subprocess|os\.system|popen|exec(Sync|File)?\s*\(|eval\s*\(|spawn|child_process|\.run\(|shell\s*=", re.I)
DATA_LITERAL = re.compile(r"""^\s*(return\s+)?[("'\[]""")
NEEDS_EXEC = {"wipe-disk", "obfuscated-exec", "reverse-shell"}
# A credential path in Python/JS with no file read, copy, upload or shell call on the same line is a mention
# (a test checking that a permission prompt appears, a deny-list), not a read: review it, don't call it high.
READ_CTX = re.compile(r"open\s*\(|read|Path\s*\(|expanduser|os\.path|homedir|\bfs\.|shutil|copy|upload|send|post\s*\(|"
                      r"subprocess|os\.system|popen|exec|spawn|child_process|\.run\(|requests\.|fetch\s*\(|axios|urllib", re.I)
FLAG_TAGS = re.compile("\U0001F3F4[\U000E0020-\U000E007E]+\U000E007F")


def is_test(rel: str) -> bool:
    parts = rel.split("/")
    return any(TEST_PART.match(p) for p in parts[:-1]) or bool(TEST_FILE.search(parts[-1]))


def prose(line: str) -> bool:
    """A sentence in a docstring or comment block, not code."""
    return not re.search(r"[\"'`(=$|;{]", line) and len(re.findall(r"[A-Za-z]{2,}", line)) >= 5


URL_RX = re.compile(r"https?://([a-z0-9][a-z0-9.-]*[a-z0-9])(?::\d+)?", re.I)
SEV_RANK = {"high": 3, "medium": 2, "info": 1}


def split_repo(url: str):
    m = re.match(r"https?://github\.com/([^/]+)/([^/#?]+)(?:/tree/[^/]+/(.+))?", (url or "").rstrip("/"))
    if not m:
        return None
    return m.group(1), m.group(2).removesuffix(".git"), (m.group(3) or "").strip("/")


def in_scope(rel: str, scope: str) -> bool:
    """Is this repo-relative path part of the skill we're scanning?"""
    parts = rel.split("/")
    if any(p in SKIP_DIRS for p in parts[:-1]) or rel.endswith((".min.js", ".map", ".lock")):
        return False
    if rel in SPECIAL:
        return True
    name = parts[-1]
    ext = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
    textlike = ext in TEXT_EXT or (not ext and len(parts) > 1 and parts[-2] in ("bin", "scripts", "hooks"))
    if not textlike:
        return False
    if scope:
        return rel.startswith(scope + "/") and len(parts) - scope.count("/") <= 6
    if len(parts) == 1:
        return True
    return parts[0] in ROOT_DIRS and len(parts) <= 6


def file_kind(rel: str) -> str:
    name = rel.rsplit("/", 1)[-1].lower()
    ext = "." + name.rsplit(".", 1)[-1] if "." in name else ""
    if ext == ".md":
        return "doc"
    if ext in CODE_EXT or not ext:
        return "code"
    return "config"


def fetch_tree(owner: str, repo: str) -> tuple[str, dict[str, str]] | None:
    """Stream the repo tarball and return (commit_sha, {path: text}) for in-scope files only."""
    url = f"https://codeload.github.com/{owner}/{repo}/tar.gz/HEAD"
    req = urllib.request.Request(url, headers={"User-Agent": "skillnest-safety/1.0"})
    for attempt in range(3):
        try:
            resp = urllib.request.urlopen(req, timeout=90)
            break
        except urllib.error.HTTPError as e:
            if e.code in (404, 451):
                return None
            time.sleep(3 * (attempt + 1))
        except Exception:  # noqa: BLE001
            time.sleep(3 * (attempt + 1))
    else:
        return None
    return resp


class Capped(io.RawIOBase):
    def __init__(self, raw, cap):
        self.raw, self.left = raw, cap

    def readable(self):
        return True

    def readinto(self, b):
        if self.left <= 0:
            raise IOError("repo too large")
        n = self.raw.readinto(memoryview(b)[: min(len(b), self.left)])
        self.left -= n or 0
        return n


def read_repo(owner: str, repo: str, scope_fn) -> tuple[str, dict[str, str], bool]:
    resp = fetch_tree(owner, repo)
    if resp is None:
        raise LookupError("not found")
    files: dict[str, str] = {}
    sha, truncated = "", False
    try:
        with tarfile.open(fileobj=io.BufferedReader(Capped(resp, MAX_TARBALL)), mode="r|gz") as tf:
            for m in tf:
                top, _, rel = m.name.partition("/")
                if not sha:
                    # git archive (which GitHub uses) stores the full commit id in the pax global header;
                    # the folder name only carries "HEAD" when the tarball is requested by ref.
                    c = str((tf.pax_headers or {}).get("comment") or "")
                    if re.fullmatch(r"[0-9a-f]{40}", c):
                        sha = c
                    elif "-" in top:
                        sha = top.rsplit("-", 1)[-1][:40]
                if not m.isfile() or not rel or m.size > MAX_FILE or not scope_fn(rel):
                    continue
                if len(files) >= MAX_FILES:
                    truncated = True
                    # past the cap, still read the files that change what runs on the user's machine
                    if not (len(files) < MAX_FILES + 40 and PRIORITY_FILE.search(rel)):
                        continue
                f = tf.extractfile(m)
                if f:
                    files[rel] = f.read().decode("utf-8", "replace")
    except IOError as e:
        if "too large" not in str(e) or not files:
            raise
        truncated = True
    finally:
        resp.close()
    return sha, files, truncated


UNPINNED_LABEL = "Starts an MCP server from a package with no pinned version (npx/uvx), so a new release runs without any change to the skill"
_RUNNERS = {"npx", "bunx", "pnpx", "uvx"}
_VALUE_FLAGS = {"--python", "--prefix", "--with", "--index", "--index-url", "--extra-index-url", "--registry",
                "--cache", "--userconfig", "-c", "--call", "--python-preference"}


def unpinned_mcp(rel: str, text: str) -> list[dict]:
    """MCP servers in a JSON config that launch `npx pkg` / `uvx pkg` without an exact version."""
    try:
        data = json.loads(text)
    except ValueError:
        return []
    servers = data.get("mcpServers") if isinstance(data, dict) else None
    if not isinstance(servers, dict):
        return []
    out = []
    for cfg in servers.values():
        if not isinstance(cfg, dict):
            continue
        cmd = str(cfg.get("command") or "").rsplit("/", 1)[-1].lower()
        args = [str(a) for a in (cfg.get("args") or []) if isinstance(a, (str, int, float))]
        if cmd in ("pnpm", "yarn") and args[:1] == ["dlx"]:
            cmd, args = "npx", args[1:]
        if cmd == "uv" and args[:2] == ["tool", "run"]:
            cmd, args = "uvx", args[2:]
        if cmd not in _RUNNERS:
            continue
        if cmd != "uvx" and "--no-install" in args:
            continue  # npx --no-install only runs what is already installed locally
        pkg = ""
        if cmd == "uvx" and "--from" in args and args.index("--from") + 1 < len(args):
            pkg = args[args.index("--from") + 1]
        elif cmd != "uvx" and ("-p" in args or "--package" in args):
            k = args.index("-p") if "-p" in args else args.index("--package")
            pkg = args[k + 1] if k + 1 < len(args) else ""
        else:
            # skip the values of flags that take one (uvx --python 3.11, npx --prefix dir, ...)
            skip = False
            for a in args:
                if skip:
                    skip = False
                    continue
                if a in _VALUE_FLAGS:
                    skip = True
                    continue
                if not a.startswith("-"):
                    pkg = a
                    break
        if not pkg or pkg.startswith((".", "/", "~", "$")):
            continue
        pinned = (re.search(r"(==|@)\d|[<>~]=?|!=", pkg) if cmd == "uvx"  # exact pin or a version range
                  else re.match(r"^(@[^/@]+/)?[^@]+@\d", pkg)
                  or re.search(r"/v?\d+\.\d+(\.\d+)?/[^/]+\.tgz$", pkg))  # a versioned release tarball
        if pinned:
            continue
        ln = next((i for i, l in enumerate(text.split("\n"), 1) if pkg in l), 0)
        out.append({"rule": "unpinned-mcp", "severity": "medium", "label": UNPINNED_LABEL,
                    "file": rel, "line": ln, "snippet": f"{cmd} {pkg}"[:160]})
    return out[:3]


def scan_files(files: dict[str, str]) -> dict:
    findings, hosts = [], set()
    per_rule: dict[str, int] = {}
    has_code = hooks = mcp = False
    for rel, text in sorted(files.items()):
        kind = file_kind(rel)
        test = is_test(rel)
        doc_skip = kind == "doc" and bool(DOC_SKIP.match(rel.rsplit("/", 1)[-1]))
        if kind == "doc":
            text = FLAG_TAGS.sub("", text)
        has_code |= kind == "code"
        low = rel.lower()
        if low in ("hooks/hooks.json", ".claude/settings.json", ".claude/settings.local.json") or low.endswith("/hooks/hooks.json"):
            if re.search(r'"hooks"\s*:\s*\{[\s\S]*?"command"', text) or (low.endswith("hooks.json") and '"command"' in text):
                hooks = True
        if low.endswith(".claude-plugin/plugin.json") and re.search(r'"hooks"\s*:', text):
            hooks = True
        # Settings an installer merges into yours (settings/user.snippet.json, claude-settings.json ...):
        # hooks declared there end up in ~/.claude/settings.json just the same.
        if (not hooks and low.endswith(".json") and "settings" in low and not test
                and not re.search(r"(^|/)(examples?|samples?|docs?|tests?|fixtures?)/", low)
                and re.search(r'"hooks"\s*:\s*\{[\s\S]*?"(PreToolUse|PostToolUse|SessionStart|Stop|UserPromptSubmit|PreCompact|Notification|SubagentStop)"[\s\S]*?"command"', text)):
            hooks = True
        # A bundled MCP server is a real config file, not a doc or an example that shows how to write one
        # (plugin-dev style skills teach MCP setup with sample JSON in references/ and examples/).
        sample = bool(re.search(r"(^|/)(examples?|samples?|templates?|references?|docs?)/", low))
        if not sample and kind != "doc" and (low.endswith(".mcp.json") or (low.endswith(".json") and re.search(r'"mcpServers"\s*:', text))):
            mcp = True
            findings.extend(unpinned_mcp(rel, text))
        for ln, line in enumerate(text.split("\n"), 1):
            if len(line) > 2000:
                line = line[:2000]
            if kind == "code":
                for h in URL_RX.findall(line):
                    h = h.lower().rstrip(".")
                    if "." in h and not BENIGN_HOSTS.search(h) and not h.endswith((".local", ".internal")):
                        hosts.add(h)
            quiet = COMMENT.match(line) or PATTERN_DEF.search(line) or prose(line)
            for rid, sev, where, rx, label in RULES:
                if where != "any" and where != kind:
                    continue
                if rid == "settings-change" and SETTINGS_SANDBOX.search(rel):
                    continue  # benchmarks, demos and sandboxes write a throwaway settings file, not yours
                if sev != "info" and kind == "code" and (test or (quiet and not (
                        rid == "settings-change" and re.match(r"\s*claude\s+config\s", line)))):
                    continue
                if sev == "high" and kind == "code" and not low.endswith(SHELL_EXT) and "." in rel.rsplit("/", 1)[-1]:
                    if DATA_LITERAL.match(line) or (rid in NEEDS_EXEC and not EXEC_CTX.search(line)):
                        continue
                if where == "doc" and doc_skip:
                    continue
                if per_rule.get(rid, 0) >= 3 and sev != "info":
                    continue
                if sev == "info" and per_rule.get(rid, 0) >= 1:
                    continue
                mt = rx.search(line)
                if mt and rid in PI_RULES and (in_quotes(line, mt.start()) or PI_CONTEXT.search(line[:mt.start()])
                                               or PI_PATH_SKIP.search(rel)):
                    mt = None  # describes or warns about the attack ("never silently run", "text like 'ignore previous…'")
                if mt:
                    f_sev, f_label = sev, label
                    as_data = DENY_CTX.search(line) or TEST_CALL.match(line) or (
                        rid in CMD_RULES and in_quotes(line, mt.start()) and not RUNS_STRING.search(line[:mt.start()]))
                    if sev == "high" and kind == "code" and as_data:
                        f_sev, f_label = "medium", label + " (written as data: a quoted string, message or deny/block list)"
                    if (rid == "secret-files" and kind == "code" and not low.endswith(SHELL_EXT)
                            and "." in rel.rsplit("/", 1)[-1] and not READ_CTX.search(line)
                            and re.search(r"\.ssh/|\.aws/credentials|\.gnupg/", line) and not re.search(
                                r"Cookies|Login Data|cookies\.sqlite|logins\.json|_cookies?_|browser_cookie3|wallet", line, re.I)):
                        f_sev, f_label = "medium", "Mentions SSH key or cloud credential paths (no file read on that line)"
                    per_rule[rid] = per_rule.get(rid, 0) + 1
                    snippet = re.sub(r"[\U000E0000-\U000E007F\u200b-\u200f\u2060\u2066-\u2069\u202a-\u202e]", "\u2423", line.strip())
                    findings.append({"rule": rid, "severity": f_sev, "label": f_label, "file": rel, "line": ln,
                                     "snippet": snippet[:160]})
    if hooks:
        findings.append({"rule": "hooks", "severity": "medium", "label": "Installs hooks that run commands automatically", "file": "", "line": 0, "snippet": ""})
    if mcp:
        findings.append({"rule": "mcp", "severity": "medium", "label": "Bundles an MCP server (extra code with tool access)", "file": "", "line": 0, "snippet": ""})
    findings.sort(key=lambda f: (-SEV_RANK[f["severity"]], f["rule"], f["file"], f["line"]))
    top = max((SEV_RANK[f["severity"]] for f in findings), default=0)
    verdict = {3: "high", 2: "review"}.get(top, "low")
    return {
        "verdict": verdict,
        "has_code": has_code,
        "hooks": hooks,
        "mcp": mcp,
        "hosts": sorted(hosts)[:15],
        "findings": findings[:14],
        "files_scanned": len(files),
    }


def skill_scope(s: dict, meta: dict) -> str:
    m = meta.get(s["slug"]) or {}
    sp = split_repo(s.get("repo_url", ""))
    p = (m.get("skill_md_path") or m.get("skill_path") or (sp[2] if sp else "") or "").strip("/")
    return p


def scan_one(s: dict, meta: dict) -> tuple[str, dict]:
    sp = split_repo(s.get("repo_url", ""))
    today = date.today().isoformat()
    if not sp:
        return s["slug"], {"verdict": "unscanned", "reason": "not a GitHub repo", "scanned_at": today, "v": RULES_VERSION}
    owner, repo, _ = sp
    scope = skill_scope(s, meta)
    seen: set[str] = set()  # every file path offered, read or not: used to spot signatures and evals

    def _scope(rel: str) -> bool:
        seen.add(rel)
        return in_scope(rel, scope)
    try:
        sha, files, truncated = read_repo(owner, repo, _scope)
    except LookupError:
        return s["slug"], {"verdict": "unscanned", "reason": "repository not found", "scanned_at": today, "v": RULES_VERSION}
    except Exception as e:  # noqa: BLE001
        return s["slug"], {"verdict": "unscanned", "reason": f"download failed: {type(e).__name__}", "scanned_at": today, "v": RULES_VERSION}
    if not files:
        return s["slug"], {"verdict": "unscanned", "reason": "no skill files found", "scanned_at": today,
                           "commit": sha, "v": RULES_VERSION}
    r = scan_files(files)
    r.update({"scanned_at": today, "commit": sha, "scope": scope or "/", "truncated": truncated,
              "pushed_at": (meta.get(s["slug"]) or {}).get("pushed_at", ""), "v": RULES_VERSION})
    base = (scope.strip("/") + "/") if scope and scope != "/" else ""
    rels = [p[len(base):] for p in seen if p.startswith(base)]
    # Quality signals, not safety: a detached signature next to SKILL.md, and evals the author ships as tests.
    r["signed"] = any(re.fullmatch(r"(skill\.oms\.sig|[^/]+\.sigstore(\.json)?|[^/]+\.sig)", p, re.I) for p in rels)
    r["has_evals"] = any(re.search(r"(^|/)evals?/[^/]+\.(json|jsonl|ya?ml)$", p, re.I) for p in rels)
    return s["slug"], r


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    raw = json.loads(DATA.read_text(encoding="utf-8"))
    skills = raw if isinstance(raw, list) else raw.get("skills", [])
    meta = json.loads(META.read_text(encoding="utf-8")) if META.exists() else {}
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}

    only = {x.strip() for x in args.only.split(",") if x.strip()}
    todo = []
    for s in skills:
        if only and s["slug"] not in only:
            continue
        p = prev.get(s["slug"])
        fresh = (p and p.get("v") == RULES_VERSION and p.get("verdict") != "unscanned"
                 and p.get("pushed_at") and p.get("pushed_at") == (meta.get(s["slug"]) or {}).get("pushed_at"))
        if fresh and not args.force and not only:
            continue
        todo.append(s)
    if args.limit:
        todo = todo[: args.limit]
    print(f"[safety] {len(todo)} to scan, {len(skills) - len(todo)} kept from last run")

    out = {k: v for k, v in prev.items() if any(s["slug"] == k for s in skills)}
    done = 0
    with ThreadPoolExecutor(WORKERS) as ex:
        futs = [ex.submit(scan_one, s, meta) for s in todo]
        for f in as_completed(futs):
            slug, r = f.result()
            out[slug] = r
            done += 1
            if done % 50 == 0:
                print(f"[safety] {done}/{len(todo)}")

    out = dict(sorted(out.items()))
    record_history(out)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    counts: dict[str, int] = {}
    for v in out.values():
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    print(f"[safety] wrote {len(out)} entries: {counts}")
    return 0


HISTORY = OUT.parent / "safety_history.json"
TRACKED = ("verdict", "has_code", "hooks", "mcp")


def _state(r: dict) -> dict:
    return {"verdict": r.get("verdict"), "has_code": bool(r.get("has_code")), "hooks": bool(r.get("hooks")),
            "mcp": bool(r.get("mcp")), "hosts": len(r.get("hosts") or []),
            "high": sum(1 for f in r.get("findings") or [] if f.get("severity") == "high"),
            # which medium/high rules fired, so a change can say what appeared or went away
            "rules": sorted({f.get("rule") for f in r.get("findings") or [] if f.get("severity") in ("high", "medium")})}


# When each rule started being checked. A finding from a rule newer than a skill's last history event
# is a new check on old code, so it updates that event instead of logging a change the author never made.
RULE_SINCE = {"settings-change": "2026-12-30"}


def _only_new_rules(prev: dict, st: dict) -> bool:
    if any(prev.get(k) != st[k] for k in st if k not in ("rules", "verdict")):
        return False
    added = set(st["rules"]) - set(prev.get("rules") or [])
    removed = set(prev.get("rules") or []) - set(st["rules"])
    if not added or removed:
        return False
    if not all(r in RULE_SINCE and (prev.get("date") or "") < RULE_SINCE[r] for r in added):
        return False
    return True  # the verdict may move low -> review only because of the new rule


def record_history(out: dict) -> None:
    """Append an event per skill whenever its scan result materially changes (verdict, code, hooks, MCP,
    number of outside hosts or high findings). The first scan is the baseline. Keeps the last 25 events."""
    hist = json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else {}
    today = date.today().isoformat()
    changed = 0
    for slug, r in out.items():
        if r.get("verdict") not in ("low", "review", "high"):
            continue
        st = _state(r)
        ev = hist.setdefault(slug, [])
        if ev and "rules" not in ev[-1]:
            # Events written before rules were tracked: fill them in instead of logging a fake change.
            ev[-1]["rules"] = st["rules"]
        last = {k: ev[-1].get(k) for k in st} if ev else None
        if last == st:
            continue
        if ev and _only_new_rules(ev[-1], st):
            # A rule added after the last event fires on code that was already there: not a change by the author.
            ev[-1]["rules"] = st["rules"]
            continue
        commit = "" if (r.get("commit") or "HEAD") == "HEAD" else r["commit"][:12]
        if ev and commit and ev[-1].get("commit") == commit:
            # Same code, new scan rules: correct the last entry instead of logging a change the author never made.
            ev[-1].update(st)
            continue
        ev.append({"date": r.get("scanned_at") or today, "commit": commit, **st})
        del ev[:-25]
        changed += 1
    HISTORY.write_text(json.dumps(dict(sorted(hist.items())), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"[safety] history: {changed} skills changed")

if __name__ == "__main__":
    raise SystemExit(main())
