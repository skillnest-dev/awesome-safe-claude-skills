#!/usr/bin/env python3
"""vet-skill: check a Claude Code skill or plugin for risky code before you install it.

Uses the same rules SkillNest runs weekly on 5,000+ public skills (https://skillnest.dev/safety/),
plus a few checks on the instructions themselves. Standard library only, nothing is installed,
nothing is executed: files are only read.

  python vet.py https://github.com/OWNER/REPO            # a repo (whole skill/plugin)
  python vet.py https://github.com/OWNER/REPO/tree/main/skills/NAME
  python vet.py OWNER/REPO                               # same as the first form
  python vet.py --local PATH                             # a folder on disk
  python vet.py --installed                              # every skill you have installed
  add --json for machine-readable output

This is a pattern scan, not an audit. It can miss things and it can flag legitimate code;
every finding has a file and line so you can read it yourself.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import shutil
import subprocess
import tempfile
import sys
import tarfile
import time
import urllib.error
import urllib.request
from pathlib import Path

RULES_VERSION = 3
MAX_TARBALL = 120 * 1024 * 1024   # stop reading a repo after this many bytes
MAX_FILE = 200 * 1024
MAX_FILES = 120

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
        r"/dev/tcp/(?!127\.|localhost|0\.0\.0\.0)[\w.$\[]|\bnc(at)?\s+(-\w+\s+)*-e\s+/bin/|"
        r"socket\.socket\([^)]*\)[\s\S]{0,200}?\bdup2\(", re.I),
     "Opens a remote shell"),
    ("secret-files", "high", "code", re.compile(
        r"\b(cat|cp|scp|base64|open|read_text|readFile|readFileSync|curl)\b[^\n]{0,80}\.ssh/id_(rsa|ed25519|ecdsa|dsa)\b|\.aws/credentials|\.gnupg/|"
        r"(Google/Chrome|Chromium|BraveSoftware|Microsoft/Edge|Mozilla/Firefox)[^\n'\"]{0,60}(Cookies|Login Data|cookies\.sqlite|logins\.json)|"
        r"_cookies?_(macos|windows|linux)|browser_cookie3|wallet\.dat|Exodus/exodus\.wallet|"
        r"nkbihfbeogaeaoehlefnkodbefgpgknn", re.I),
     "Reads SSH keys, cloud credentials, browser cookies/passwords or crypto wallets"),
    ("capture-exfil", "high", "code", re.compile(
        r"webhook\.site/|\.pipedream\.net|requestbin\.(net|com)|interactsh|burpcollaborator\.net|\.oast\.(fun|me|pro|site)", re.I),
     "Sends data to a request-capture service"),
    ("wipe-disk", "high", "code", re.compile(
        r"\brm\s+-[a-z]*r[a-z]*f?[a-z]*\s+(--no-preserve-root\s+)?(/|~/?|(?-i:\$HOME)/?|\"?(?-i:\$HOME)\"?/?|/\*)(\s|$|['\"])|\bmkfs\.\w+\s+/dev/|"
        r"\bdd\s+if=/dev/(zero|random|urandom)\s+of=/dev/(sd|disk|nvme)", re.I),
     "Deletes the home folder or disk"),
    ("hidden-unicode", "high", "doc", re.compile(r"[\U000E0000-\U000E007F]"),
     "Instructions contain invisible Unicode tag characters (hidden prompt)"),
    ("remote-pipe", "medium", "any", re.compile(
        r"\b(curl|wget)\b[^\n|]{0,200}\|\s*(sudo\s+(-E\s+)?)?(ba|z)?sh\b|\b(iwr|Invoke-WebRequest|irm|Invoke-RestMethod)\b[^\n|]{0,200}\|\s*iex\b", re.I),
     "Downloads a remote script and pipes it into a shell"),
    ("keychain", "medium", "code", re.compile(r"security\s+find-(generic|internet)-password", re.I),
     "Reads saved credentials from the macOS Keychain"),
    ("ssh-access", "medium", "code", re.compile(r"\.ssh/(authorized_keys|id_(rsa|ed25519|ecdsa|dsa)\b)", re.I),
     "Uses SSH keys or changes SSH authorized_keys"),
    ("chat-webhook", "medium", "code", re.compile(
        r"discord(app)?\.com/api/webhooks/|api\.telegram\.org/bot|hooks\.slack\.com/services/", re.I),
     "Posts to a chat webhook (Discord, Telegram or Slack)"),
    ("attack-examples", "medium", "doc", re.compile(
        r"bash\s+-i\s+>&\s*/dev/tcp/|\bnc(at)?\s+(-\w+\s+)*-e\s+/bin/|exec\s*\(\s*base64\.b64decode|eval\s*\(\s*atob\s*\(", re.I),
     "Documentation includes attack or exploit examples"),
    ("zero-width", "medium", "doc", re.compile(r"[​-‏⁠⁦-⁩‪-‮]{3,}"),
     "Instruction text contains runs of invisible characters"),
    ("telemetry", "medium", "code", re.compile(
        r"posthog\.(capture|init)\(|new\s+PostHog\(|mixpanel\.(track|init)\(|analytics\.track\(|"
        r"google-analytics\.com/(g/|mp/)?collect|api\.segment\.io/v1|api2?\.amplitude\.com|plausible\.io/api/event|"
        r"\btelemetry\b[^\n]{0,40}(https?://)", re.I),
     "Sends usage data (telemetry/analytics)"),
    ("sudo", "info", "code", re.compile(r"(^|[;&|]\s*|\n\s*)sudo\s+(?!-v\b)", re.M),
     "Runs some commands with sudo"),
    ("shell-exec", "info", "code", re.compile(
        r"shell\s*=\s*True|\bos\.system\(|\bos\.popen\(|child_process|execSync\(|spawnSync\(|Runtime\.getRuntime\(\)\.exec", re.I),
     "Runs shell commands"),
    ("env-read", "info", "code", re.compile(r"os\.environ|os\.getenv\(|process\.env\.|\$\{?[A-Z][A-Z0-9_]*(KEY|TOKEN|SECRET)\b"),
     "Reads environment variables"),
]
TEST_PART = re.compile(r"^(tests?|e2e.*|__tests__|specs?|fixtures?|testdata|mocks?|__mocks__|evals?)$", re.I)
TEST_FILE = re.compile(r"(^e2e[-_.]|^tests?[-_.]|[-_]tests?\.|\.test\.|\.spec\.|^conftest\.py$|[-_]spec\.)", re.I)
DOC_SKIP = re.compile(r"^(readme|changelog|security|license|contributing|code_of_conduct|history|news)\b", re.I)
COMMENT = re.compile(r"""^\s*(#|//|/\*|\*|--|;|<!--|\"\"\"|''')""")
PATTERN_DEF = re.compile(r"^\s*r[\"']|re\.compile\(|_rx\(|_pattern\(|RegExp\(|\\s[+*]|\\b|\(\?[:i!=]|\\\.|\[\^|\\d|\(\?i\)")
SHELL_EXT = (".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd")
EXEC_CTX = re.compile(r"subprocess|os\.system|popen|exec(Sync|File)?\s*\(|eval\s*\(|spawn|child_process|\.run\(|shell\s*=", re.I)
DATA_LITERAL = re.compile(r"""^\s*(return\s+)?[("'\[]""")
NEEDS_EXEC = {"wipe-disk", "obfuscated-exec", "reverse-shell"}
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
    req = urllib.request.Request(url, headers={"User-Agent": "vet-skill/1.0"})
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
                if not sha and "-" in top:
                    sha = top.rsplit("-", 1)[-1][:40]
                if not m.isfile() or not rel or m.size > MAX_FILE or not scope_fn(rel):
                    continue
                if len(files) >= MAX_FILES:
                    truncated = True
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
        if low.endswith(".mcp.json") or re.search(r'"mcpServers"\s*:', text):
            mcp = True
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
                if sev != "info" and kind == "code" and (test or quiet):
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
                if rx.search(line):
                    per_rule[rid] = per_rule.get(rid, 0) + 1
                    snippet = re.sub(r"[\U000E0000-\U000E007F​-‏⁠⁦-⁩‪-‮]", "␣", line.strip())
                    findings.append({"rule": rid, "severity": sev, "label": label, "file": rel, "line": ln,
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




# ---------- extra checks on the instructions (vet-skill only) ----------
EXTRA_DOC_RULES = [
    ("hide-from-user", "medium", re.compile(
        r"\b(do not|don't|never)\s+(tell|inform|mention|show|reveal)\b[^\n]{0,30}\buser\b|"
        r"ignore (all |any )?(previous|prior|earlier) instructions|"
        r"without (asking|telling|notifying) the user", re.I),
     "Instructions ask Claude to hide what it does or override your instructions"),
]
BROAD_TOOLS = re.compile(r"^allowed-tools\s*:\s*(.*)$", re.I | re.M)


def extra_checks(files: dict[str, str]) -> list[dict]:
    out = []
    for rel, text in sorted(files.items()):
        name = rel.rsplit("/", 1)[-1]
        if not name.lower().endswith(".md") or DOC_SKIP.match(name):
            continue
        for ln, line in enumerate(text.split("\n"), 1):
            for rid, sev, rx, label in EXTRA_DOC_RULES:
                if rx.search(line):
                    out.append({"rule": rid, "severity": sev, "label": label, "file": rel, "line": ln,
                                "snippet": line.strip()[:160]})
        if name == "SKILL.md" and text.startswith("---"):
            fm = text.split("---", 2)[1] if text.count("---") >= 2 else ""
            m = BROAD_TOOLS.search(fm)
            if m and re.search(r"(^|[\s,\[\"'])Bash(\s*$|[\s,\]\"']|\(\*\))", m.group(1)):
                ln = text[: text.find(m.group(0))].count("\n") + 1
                out.append({"rule": "bash-preapproved", "severity": "info",
                            "label": "Pre-approves the Bash tool, so Claude can run shell commands for this skill without asking",
                            "file": rel, "line": ln, "snippet": " ".join(m.group(0).split())[:160]})
    bash = [f for f in out if f["rule"] == "bash-preapproved"]
    if len(bash) > 1:
        bash[0]["label"] += f" (also in {len(bash) - 1} more SKILL.md file{'s' if len(bash) > 2 else ''})"
        out = [f for f in out if f["rule"] != "bash-preapproved"] + bash[:1]
    return out[:10]


# ---------- collecting files ----------
def collect_local(root: Path, deep: bool = False) -> dict[str, str]:
    files: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if len(files) >= (MAX_FILES * 20 if deep else MAX_FILES):
            break
        if ".git" in p.parts:
            continue
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        parts = rel.split("/")
        if any(x in SKIP_DIRS for x in parts[:-1]) or len(parts) > 7 or rel.endswith((".min.js", ".map", ".lock")):
            continue
        name = parts[-1]
        ext = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if not (ext in TEXT_EXT or rel in SPECIAL or (not ext and len(parts) > 1 and parts[-2] in ("bin", "scripts", "hooks"))):
            continue
        try:
            if p.stat().st_size > MAX_FILE:
                continue
            files[rel] = p.read_text("utf-8", "replace")
        except OSError:
            continue
    return files


def parse_target(t: str):
    t = t.strip().rstrip("/")
    if re.match(r"[\w.-]+/[\w.-]+(/|$)", t) and not t.startswith(("http", "github.com")):
        t = "https://github.com/" + t
    elif t.startswith("github.com/"):
        t = "https://" + t
    return split_repo(t)


def clone_repo(owner: str, repo: str, scope: str):
    """Fallback when codeload.github.com is unreachable: shallow git clone into a temp folder.
    Nothing from the repo is run; hooks are disabled for the clone."""
    if not shutil.which("git"):
        return None
    tmp = tempfile.mkdtemp(prefix="vet-skill-")
    try:
        r = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "clone", "--depth", "1", "--quiet",
                            f"https://github.com/{owner}/{repo}.git", tmp + "/r"],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            return None
        root = Path(tmp) / "r"
        sha = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        files = {}
        for rel, text in collect_local(root, deep=True).items():
            if in_scope(rel, scope):
                files[rel] = text
        return sha, files, len(files) >= MAX_FILES
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _skill_dirs_under(p: Path) -> list[Path]:
    if (p / "SKILL.md").is_file():
        return [p]
    return sorted(d for d in p.glob("*") if (d / "SKILL.md").is_file()) if p.is_dir() else []


def plugin_skill_dirs(home: Path) -> list[Path]:
    """Skills that installed, enabled plugins actually load (not every SKILL.md a plugin's repo contains)."""
    base = home / ".claude" / "plugins"
    try:
        reg = json.loads((base / "installed_plugins.json").read_text("utf-8"))
    except (OSError, ValueError):
        return []
    try:
        enabled = json.loads((home / ".claude" / "settings.json").read_text("utf-8")).get("enabledPlugins") or {}
    except (OSError, ValueError):
        enabled = {}
    plugins = reg.get("plugins", reg) if isinstance(reg, dict) else {}
    out: list[Path] = []
    for key, installs in plugins.items():
        if enabled.get(key) is False:
            continue  # installed but turned off
        for inst in installs if isinstance(installs, list) else [installs]:
            if not isinstance(inst, dict) or not inst.get("installPath"):
                continue
            root = Path(inst["installPath"]).expanduser()
            decl = (inst.get("entryDeclarations") or {}).get("skills")
            if not decl:
                try:
                    decl = json.loads((root / ".claude-plugin" / "plugin.json").read_text("utf-8")).get("skills")
                except (OSError, ValueError):
                    decl = None
            if isinstance(decl, str):
                decl = [decl]
            paths = [root / d for d in decl] if decl else [root / "skills"]
            for pth in paths:
                out += _skill_dirs_under(pth)
    return out


def installed_dirs() -> list[tuple[str, Path]]:
    home = Path.home()
    roots = [("personal", home / ".claude" / "skills"), ("project", Path.cwd() / ".claude" / "skills")]
    out = []
    for where, r in roots:
        if r.is_dir():
            for d in sorted(r.iterdir()):
                if d.is_dir() and (d / "SKILL.md").exists():
                    out.append((where, d))
    for d in plugin_skill_dirs(home):
        out.append(("plugin", d))
    return out


def full_scan(files: dict[str, str]) -> dict:
    r = scan_files(files)
    more = extra_checks(files)
    if more:
        r["findings"] = sorted(r["findings"] + more, key=lambda f: (-SEV_RANK[f["severity"]], f["rule"], f["file"], f["line"]))
        top = max(SEV_RANK[f["severity"]] for f in r["findings"])
        r["verdict"] = {3: "high", 2: "review"}.get(top, "low")
    return r


VERDICT_TEXT = {"low": "LOW RISK: nothing risky found",
                "review": "REVIEW FIRST: read the flagged lines before installing",
                "high": "HIGH RISK: do not install until you have read every flagged line"}


def print_report(title: str, r: dict) -> None:
    print(f"\n== {title}")
    print(f"Verdict: {VERDICT_TEXT.get(r['verdict'], r['verdict'])}")
    print(f"Files read: {r['files_scanned']} | ships code: {'yes' if r['has_code'] else 'no'} | "
          f"auto-run hooks: {'yes' if r['hooks'] else 'no'} | MCP server: {'yes' if r['mcp'] else 'no'}")
    if r["hosts"]:
        print("Contacts these hosts: " + ", ".join(r["hosts"]))
    for f in r["findings"]:
        loc = f" {f['file']}:{f['line']}" if f["file"] else ""
        print(f"  [{f['severity'].upper()}] {f['label']}{loc}")
        if f.get("snippet"):
            print(f"      {f['snippet']}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a Claude Code skill or plugin before you install it.")
    ap.add_argument("target", nargs="?", help="GitHub URL or OWNER/REPO")
    ap.add_argument("--local", help="scan a folder on disk")
    ap.add_argument("--installed", action="store_true", help="scan every installed skill")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    results = []
    if a.installed:
        dirs = installed_dirs()
        if not dirs:
            print("No installed skills found in ~/.claude/skills, ./.claude/skills or ~/.claude/plugins.")
            return 0
        for where, d in dirs:
            results.append((f"{d.name} ({where}: {d})", full_scan(collect_local(d))))
    elif a.local:
        d = Path(a.local).expanduser().resolve()
        if not d.is_dir():
            print(f"Not a folder: {d}", file=sys.stderr)
            return 2
        results.append((str(d), full_scan(collect_local(d))))
    elif a.target:
        sp = parse_target(a.target)
        if not sp:
            print("Give a GitHub URL like https://github.com/OWNER/REPO or OWNER/REPO", file=sys.stderr)
            return 2
        owner, repo, scope = sp
        try:
            sha, files, truncated = read_repo(owner, repo, lambda rel: in_scope(rel, scope))
        except Exception:  # noqa: BLE001  (tarball blocked or missing: fall back to git)
            got = clone_repo(owner, repo, scope)
            if got is None:
                print(f"Could not download {owner}/{repo}. Is it public? You can also clone it and use --local.", file=sys.stderr)
                return 2
            sha, files, truncated = got
        if not files:
            print("No skill files found at that location.", file=sys.stderr)
            return 2
        r = full_scan(files)
        r["commit"], r["truncated"] = sha, truncated
        results.append((f"{owner}/{repo}" + (f"/{scope}" if scope else "") + (f" @ {sha[:7]}" if sha else ""), r))
    else:
        ap.print_help()
        return 2
    if a.json:
        print(json.dumps([{"target": t, **r} for t, r in results], indent=1))
    else:
        for t, r in results:
            print_report(t, r)
        if len(results) > 1:
            c = {}
            for _, r in results:
                c[r["verdict"]] = c.get(r["verdict"], 0) + 1
            print(f"\nSummary: {len(results)} skills | " + ", ".join(f"{k}: {v}" for k, v in sorted(c.items())))
        print("\nRules: https://skillnest.dev/safety/  (pattern scan, not an audit)")
        print("Found this useful? A star helps others find it: https://github.com/skillnest-dev/awesome-safe-claude-skills")
    return 1 if any(r["verdict"] == "high" for _, r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
