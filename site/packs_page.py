"""Skill packs: hand-picked sets of low-risk skills with one install script pinned to the scanned commit.

Competitors (skills.sh Packs, skills-hub.ai Bundles, SkillsMP collections) list skills together. These
pages also say what each skill does on your machine and give a short, readable script that installs the
exact commit our scanner checked, so what you install is what was scanned.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

PACKS_PATH = Path(__file__).resolve().parent.parent / "data" / "packs.json"

COPY_BTN = ('<button type="button" data-cmd="{cmd}" style="font-size:12px;padding:4px 10px;border-radius:6px;'
            'border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">{label}</button>')

HELPER = """get() {  # folder  owner/repo  commit  path-in-repo
  dest="$HOME/.claude/skills/$1"
  if [ -e "$dest" ]; then echo "skip  $1 (already installed)"; return; fi
  tmp=$(mktemp -d)
  git -C "$tmp" init -q && git -C "$tmp" fetch -q --depth 1 "https://github.com/$2" "$3" \\
    && git -C "$tmp" checkout -q FETCH_HEAD && rm -rf "$tmp/.git" \\
    && cp -R "$tmp/$4" "$dest" && echo "ok    $1"
  rm -rf "$tmp"
}
mkdir -p "$HOME/.claude/skills\""""


PACK_CSS = '''<style>.pack .section-h{font-size:14px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:32px 0 12px;font-weight:600}.pack .long{font-size:16px;line-height:1.7;margin-bottom:14px}.pk{width:100%;border-collapse:collapse;font-size:14px}.pk th,.pk td{text-align:left;vertical-align:top;padding:10px 10px;border-bottom:1px solid #22222d;line-height:1.5}.pk th{color:var(--muted);font-weight:600;font-size:12px}.pk td:first-child{min-width:150px}.pack pre{white-space:pre;overflow-x:auto}.pack h3{font-size:17px;margin:18px 0 6px}</style>'''


def load() -> list[dict]:
    try:
        return json.loads(PACKS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def _repo(s: dict) -> str:
    m = re.search(r"github\.com/([^/]+/[^/#?]+)", s.get("repo_url") or "")
    return m.group(1).removesuffix(".git") if m else ""


def resolve(packs: list[dict], by_slug: dict) -> list[dict]:
    """Keep a member only while it is listed, indexable, fully scanned (not truncated), low risk and pinned to a commit.
    A member that drops out (new scan flags it, repo deleted) is removed; a pack under 4 skills is dropped."""
    out = []
    for p in packs:
        rows = []
        for it in p["skills"]:
            s = by_slug.get(it["slug"])
            if not s or s.get("thin"):
                continue
            r = s.get("safety") or {}
            commit = str(r.get("commit") or "")
            if r.get("verdict") != "low" or r.get("truncated") or not re.fullmatch(r"[0-9a-f]{40}", commit) or not _repo(s):
                continue
            rows.append({**it, "s": s, "commit": commit, "repo": _repo(s)})
        if len(rows) >= 4:
            out.append({**p, "rows": rows})
    return out


def script(p: dict) -> str:
    lines = [f"# SkillNest.dev {p['title']}: installs the exact commits our safety scan checked", HELPER]
    for r in p["rows"]:
        lines.append(f"get {r['name']} {r['repo']} {r['commit']} {r['path']}")
    return "\n".join(lines)


def uninstall(p: dict) -> str:
    return "cd ~/.claude/skills && rm -rf " + " ".join(r["name"] for r in p["rows"])


def _does(r: dict, esc) -> str:
    sf = r["s"].get("safety") or {}
    bits = ["Runs scripts" if sf.get("has_code") else "Instructions only"]
    hosts = sf.get("hosts") or []
    bits.append("talks to " + ", ".join(f"<code>{esc(h)}</code>" for h in hosts[:3]) + (" and more" if len(hosts) > 3 else "")
                if hosts else "no network hosts found")
    return "; ".join(bits)


def _fmt(n) -> str:
    n = int(n or 0)
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def render_pack(p: dict, packs: list[dict], layout, esc, site_name: str) -> str:
    rows = p["rows"]
    n = len(rows)
    scanned = max((str((r["s"].get("safety") or {}).get("scanned_at") or "")[:10] for r in rows), default="")
    table = "".join(
        f'<tr><td><a href="/skills/{esc(r["slug"])}/"><strong>{esc(r["s"].get("name") or r["slug"])}</strong></a>'
        f'<br><span class="muted" style="font-size:13px">/{esc(r["name"])}</span></td>'
        f'<td>{esc(r["why"])}</td><td style="white-space:nowrap">{_fmt(r["s"].get("stars"))} ★</td>'
        f'<td style="font-size:13px">{_does(r, esc)}</td></tr>' for r in rows)
    sc = script(p)
    others = " · ".join(f'<a href="/packs/{esc(o["slug"])}/">{esc(o["title"])}</a>' for o in packs if o["slug"] != p["slug"])
    faq = [
        ("Is it safe to run this script?",
         f"The script is printed in full above, so you can read it first. It only uses git and cp: for each skill it fetches one commit from GitHub into a temporary folder, copies the skill folder into <code>~/.claude/skills</code>, and deletes the temporary folder. It does not download or run any other script. All {n} skills came back Low risk in our safety scan; that means no risky patterns were found, not that the code was audited by hand."),
        ("Why does it install a fixed commit instead of the latest version?",
         "The commit is the one our scanner checked. If the author pushes a change later, you still get the version that was scanned. To update a skill later, delete its folder and run the line for that skill again after we rescan it, or pull the author's latest version yourself."),
        ("Will it overwrite skills I already have?",
         "No. If a folder with the same name already exists in <code>~/.claude/skills</code>, the script skips that skill and prints <code>skip</code>."),
        ("Does it work on Windows?",
         "Run it in Git Bash or WSL. On macOS and Linux, paste it into a terminal. For Codex, change <code>.claude/skills</code> to <code>.agents/skills</code> in the script."),
        ("How do I remove the pack?",
         f"Run <code>{esc(uninstall(p))}</code>. That deletes only these {n} folders."),
    ]
    faq_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faq)
    faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faq]})
    list_ld = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": p["title"], "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"https://skillnest.dev/skills/{r['slug']}/", "name": r["s"].get("name") or r["slug"]}
        for i, r in enumerate(rows)]})
    body = PACK_CSS + f"""<div class="wrap pack" style="max-width:960px">
<div class="breadcrumb" style="margin-top:24px"><a href="/">Home</a> › <a href="/packs/">Skill packs</a> › {esc(p['title'])}</div>
<section class="hero" style="padding:28px 0 10px">
<h1>{esc(p['title'])}: {n} safety-scanned Claude Code skills, one install</h1>
<p>For {esc(p['for'])}.</p>
</section>
<p class="long">{esc(p['intro'])}</p>
<div class="section-h">What's in the pack</div>
<div style="overflow-x:auto"><table class="pk">
<tr><th>Skill</th><th>What it does</th><th>Stars</th><th>On your machine</th></tr>
{table}</table></div>
<p class="muted" style="font-size:13px;margin-top:8px">Once installed, the whole pack adds about <strong>{sum(__import__("quality").tokens(r["s"]) for r in rows):,} tokens</strong> of names and descriptions to every session. Every skill here came back Low risk in our <a href="/safety/">safety scan</a>{f' (last scan {esc(scanned)})' if scanned else ''}. The second line under each name is the command to call it directly.</p>
<div class="section-h" id="install">Install all {n} in one go</div>
<p>Paste this into a terminal (macOS, Linux, or Git Bash on Windows). It is short on purpose so you can read it before running it.</p>
<div class="inst"><div class="inst-h"><strong>Install script</strong> {COPY_BTN.format(cmd=esc(sc), label="Copy script")}</div><pre><code>{esc(sc)}</code></pre></div>
<p>Restart Claude Code afterwards so it loads the new skills. {esc(p['use'])}</p>
<div class="section-h">Better than installing one by one</div>
<ul class="long" style="margin:0 0 6px 18px">
<li><strong>Pinned to what we scanned.</strong> Each line fetches the exact commit our scanner checked, not whatever the author pushed since.</li>
<li><strong>No surprises.</strong> No <code>curl | bash</code>, no package manager, no hooks: just git and cp.</li>
<li><strong>Safe to re-run.</strong> Skills you already have are skipped, never overwritten.</li>
<li><strong>Easy to remove.</strong> <code>{esc(uninstall(p))}</code></li>
</ul>
<div class="section-h">FAQ</div>
<div class="long">{faq_html}</div>
<p style="margin-top:28px">More packs: {others}</p>
<p class="muted" style="font-size:13px">Want one skill only? Each skill page has its own install command. Before installing anything else, run it through the free <a href="/tools/skill-safety-checker/">skill safety checker</a>.</p>
</div>"""
    title = f"{p['title']}: {n} Safe Claude Code Skills, One Install"
    if len(title) > 65:
        title = f"{p['title']}: {n} Safe Claude Code Skills"
    desc = (f"{n} hand-picked Claude Code skills for {p['for'].split(' who ')[0]}, all Low risk in our safety scan. "
            "One readable install script, pinned to the scanned commit.")
    return layout(title=title, description=desc[:165], body=body, canonical=f"/packs/{p['slug']}/",
                  extra_head=f'<script type="application/ld+json">{faq_ld}</script><script type="application/ld+json">{list_ld}</script>')


def render_index(packs: list[dict], layout, esc, site_name: str) -> str:
    cards = "".join(
        f'<article class="card"><h3><a href="/packs/{esc(p["slug"])}/">{esc(p["title"])}</a></h3>'
        f'<p>For {esc(p["for"])}.</p>'
        f'<div class="meta"><span class="chip">{len(p["rows"])} skills</span><span>'
        + esc(", ".join(r["s"].get("name") or r["slug"] for r in p["rows"][:4])) + (" …" if len(p["rows"]) > 4 else "")
        + '</span></div></article>' for p in packs)
    body = f"""<div class="wrap pack">
<section class="hero" style="padding:44px 0 16px">
<h1>Claude Code skill packs</h1>
<p>Hand-picked sets of skills for one kind of work. Every skill in a pack came back Low risk in our safety scan, and each pack installs with one short script you can read first.</p>
</section>
<section style="padding-top:8px"><div class="grid">{cards}</div></section>
<section>
<h2>How packs differ from other skill bundles</h2>
<ul class="long" style="margin:0 0 6px 18px">
<li><strong>Scanned, then pinned.</strong> The script installs the exact commit our scanner checked. If a later scan flags a skill, it leaves the pack.</li>
<li><strong>Readable install.</strong> No CLI to install and no <code>curl | bash</code>. The script is a few lines of git and cp, printed on the page.</li>
<li><strong>Says what runs.</strong> Each pack lists which skills run scripts and which hosts they talk to.</li>
<li><strong>Picked by hand.</strong> Single-purpose skills that work on their own, not whole collections of fifty.</li>
</ul>
<p>Our own free skills install as a plugin instead: <code>/plugin marketplace add skillnest-dev/awesome-safe-claude-skills</code>, then <code>/plugin install vet-skill@skillnest</code> (also <code>skill-tidy</code> and <code>skill-compare</code>).</p>
</section>
</div>"""
    return layout(title="Claude Code Skill Packs: Safety-Scanned Bundles, One Install",
                  description="Hand-picked packs of Claude Code skills for UI design, writing, video, research, slides and code understanding. All Low risk in our scan, one readable install script.",
                  body=body, canonical="/packs/")


def membership(packs: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for p in packs:
        for r in p["rows"]:
            out.setdefault(r["slug"], []).append(p)
    return out
