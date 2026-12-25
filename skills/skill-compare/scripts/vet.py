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
def _load_rules() -> dict:
    """Detection patterns live in rules.json next to this script, as data."""
    raw = json.loads((Path(__file__).resolve().parent / "rules.json").read_text("utf-8"))

    def rx(d: dict) -> re.Pattern:
        f = 0
        for x in d.get("flags", []):
            f |= {"I": re.I, "M": re.M}[x]
        return re.compile(d["pattern"], f)
    return {
        "rules": [(r["id"], r["severity"], r["applies_to"], rx(r), r["label"]) for r in raw["rules"]],
        "extra": [(r["id"], r["severity"], rx(r), r["label"]) for r in raw["extra_doc_rules"]],
        "exec": rx(raw["exec_context"]),
        "flag_tags": rx(raw["flag_tags"]),
        "invisible": rx(raw["invisible_chars"]),
    }


_R = _load_rules()
RULES: list[tuple[str, str, str, re.Pattern, str]] = _R["rules"]
TEST_PART = re.compile(r"^(tests?|e2e.*|__tests__|specs?|fixtures?|testdata|mocks?|__mocks__|evals?)$", re.I)
TEST_FILE = re.compile(r"(^e2e[-_.]|^tests?[-_.]|[-_]tests?\.|\.test\.|\.spec\.|^conftest\.py$|[-_]spec\.)", re.I)
DOC_SKIP = re.compile(r"^(readme|changelog|security|license|contributing|code_of_conduct|history|news)\b", re.I)
COMMENT = re.compile(r"""^\s*(#|//|/\*|\*|--|;|<!--|\"\"\"|''')""")
PATTERN_DEF = re.compile(r"^\s*r[\"']|re\.compile\(|_rx\(|_pattern\(|RegExp\(|\\s[+*]|\\b|\(\?[:i!=]|\\\.|\[\^|\\d|\(\?i\)")
SHELL_EXT = (".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd")
EXEC_CTX = _R["exec"]
DATA_LITERAL = re.compile(r"""^\s*(return\s+)?[("'\[]""")
NEEDS_EXEC = {"wipe-disk", "obfuscated-exec", "reverse-shell"}
FLAG_TAGS = _R["flag_tags"]
INVISIBLE = _R["invisible"]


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


SEEN_PATHS: set[str] = set()  # every file path seen while reading, including ones not read (for .sig / evals checks)


def read_repo(owner: str, repo: str, scope_fn) -> tuple[str, dict[str, str], bool]:
    SEEN_PATHS.clear()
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
                if m.isfile() and rel:
                    SEEN_PATHS.add(rel)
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
                    snippet = INVISIBLE.sub("\u2423", line.strip())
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
EXTRA_DOC_RULES = _R["extra"]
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


# ---------- Agent Skills format and cost (agentskills.io/specification) ----------
NAME_OK = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
WHEN_RX = re.compile(r"\b(use (this |it )?(skill )?(when|whenever|for|to|if|after|before)|when (the )?(user|you)|whenever|trigger)", re.I)
SIG_RX = re.compile(r"(^|/)(skill\.oms\.sig|[^/]+\.sigstore(\.json)?|[^/]+\.bundle\.json|SIGNATURE[^/]*|[^/]+\.sig)$", re.I)
EVALS_RX = re.compile(r"(^|/)(evals?)/[^/]+\.(json|ya?ml|jsonl)$", re.I)


def _frontmatter(text: str) -> dict:
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text or "", re.S)
    if not m:
        return {}
    fm, key = {}, None
    for line in m.group(1).split("\n"):
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if km:
            key, val = km.group(1), km.group(2).strip()
            fm[key] = "" if val in ("|", ">", "|-", ">-") else val.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm


def spec_report(files: dict[str, str]) -> dict:
    """Checks every SKILL.md against the Agent Skills format rules, plus what it costs to keep installed."""
    out = []
    for rel in sorted(p for p in files if p.rsplit("/", 1)[-1] == "SKILL.md"):
        text = files[rel]
        fm = _frontmatter(text)
        folder = rel.rsplit("/", 2)[-2] if "/" in rel else ""
        name, desc = fm.get("name", ""), fm.get("description", "")
        issues = []
        if not fm:
            issues.append("no frontmatter (--- name / description ---), so agents may not load it")
        else:
            if not name:
                issues.append("no name field")
            elif len(name) > 64 or not NAME_OK.match(name):
                issues.append(f"name '{name}' must be 1-64 lowercase letters, digits and single hyphens")
            elif folder and name != folder:
                issues.append(f"name '{name}' does not match its folder '{folder}'")
            if not desc:
                issues.append("no description, so the agent cannot tell when to use it")
            elif len(desc) > 1024:
                issues.append(f"description is {len(desc)} characters (limit 1024)")
            elif not WHEN_RX.search(desc):
                issues.append("description never says when to use it (add a 'Use when ...' sentence)")
            if len(fm.get("compatibility", "")) > 500:
                issues.append("compatibility is over 500 characters")
        body_lines = text.count("\n") + 1
        if body_lines > 500:
            issues.append(f"SKILL.md is {body_lines} lines; the spec suggests under 500 and moving detail to references/")
        base = rel[: -len("SKILL.md")]
        seen = SEEN_PATHS or set(files)
        out.append({
            "file": rel, "name": name, "issues": issues, "lines": body_lines,
            # name + description are loaded in every session for every installed skill (~4 characters per token)
            "always_on_tokens": round((len(name) + len(desc)) / 4) + 8,
            "has_evals": any(EVALS_RX.search(p[len(base):]) for p in seen if p.startswith(base)),
            "signed": any(SIG_RX.search(p[len(base):]) for p in seen if p.startswith(base) and p[len(base):].count("/") == 0),
        })
    return {"skills": out, "always_on_tokens": sum(x["always_on_tokens"] for x in out)}


# ---------- collecting files ----------
def collect_local(root: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    SEEN_PATHS.clear()
    for p in sorted(root.rglob("*")):
        if p.is_file() and ".git" not in p.parts:
            SEEN_PATHS.add(p.relative_to(root).as_posix())
        if len(files) >= MAX_FILES:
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
    r["spec"] = spec_report(files)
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
    sp = r.get("spec") or {}
    if sp.get("skills"):
        print(f"Format and cost: {len(sp['skills'])} SKILL.md, about {sp['always_on_tokens']:,} tokens loaded in every session once installed")
        for s in sp["skills"]:
            extra = [x for x, on in (("has evals", s["has_evals"]), ("signed", s["signed"])) if on]
            print(f"  {s['file']}: {s['lines']} lines, ~{s['always_on_tokens']} tokens always on" + (f" ({', '.join(extra)})" if extra else ""))
            for i in s["issues"]:
                print(f"    - {i}")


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
        except Exception as e:  # noqa: BLE001
            print(f"Could not download {owner}/{repo} ({type(e).__name__}). If it is public and downloads are blocked here, "
                  f"clone it yourself and run: vet.py --local PATH" + (f"/{scope}" if scope else ""), file=sys.stderr)
            return 2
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
