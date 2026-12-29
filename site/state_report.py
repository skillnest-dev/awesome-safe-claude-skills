"""State of Agent Skills 2027: an annual data report built from SkillNest.dev's own data
(skills.json, skill_meta.json, safety.json) plus public install counts from skills.sh (installs.json).
Every number is computed at build time, so the page and the downloadable JSON stay in sync
with the weekly rescans."""
from __future__ import annotations

import html
import json
import re
import statistics as st
from collections import Counter
from datetime import date
from pathlib import Path

SLUG = "state-of-agent-skills-2027"
URL = f"/{SLUG}/"
PUBLISHED = "2026-12-19"

NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
WHEN_RE = re.compile(r"(\buse (it |this |this skill )?(when|for|whenever|if|after|before|on)\b|\btriggers?\b|\bwhen(ever)?\b|\bif the user\b|\binvoke\b|\bactivate\b|时使用|使用时|時に使用|ときに|場合|때 사용|사용하세요|경우)", re.I)


def _d(s: str) -> date | None:
    try:
        y, m, d = map(int, (s or "")[:10].split("-"))
        return date(y, m, d)
    except Exception:
        return None


def _pct(a: int, b: int) -> float:
    return round(100 * a / b, 1) if b else 0.0


def compute(project: Path, listed: list[dict] | None = None) -> dict:
    data = project / "data"
    skills = json.loads((data / "skills.json").read_text(encoding="utf-8"))
    meta = json.loads((data / "skill_meta.json").read_text(encoding="utf-8"))
    safety = json.loads((data / "safety.json").read_text(encoding="utf-8"))
    installs = json.loads((data / "installs.json").read_text(encoding="utf-8"))
    if listed is not None:  # same skill set the site lists, so counts match the rest of SkillNest.dev
        keep = {x["slug"] for x in listed}
        skills = [x for x in skills if x["slug"] in keep]
        meta = {k: v for k, v in meta.items() if k in keep}
        safety = {k: v for k, v in safety.items() if k in keep}

    out: dict = {"skills_indexed": len(listed) if listed is not None else len(skills),
                 "authors": len({s.get("author") for s in skills})}

    # Repos: one row per repository (a repo can hold several skills)
    repo_stars: dict[str, int] = {}
    for s in skills:
        k = (s.get("repo_url") or "").rstrip("/").lower()
        if not k:
            continue
        repo_stars[k] = max(repo_stars.get(k, 0), int((meta.get(s["slug"]) or {}).get("repo_stars") or 0))
    stars = sorted(repo_stars.values(), reverse=True)
    R, tot = len(stars), sum(stars) or 1
    out["stars"] = {"repos": R, "median": st.median(stars) if stars else 0,
                    "zero_pct": _pct(sum(1 for v in stars if v == 0), R),
                    "under10_pct": _pct(sum(1 for v in stars if v < 10), R),
                    "repos_1000_plus": sum(1 for v in stars if v >= 1000),
                    "top1pct_share": _pct(sum(stars[:max(1, R // 100)]), tot)}

    # Installs (public all-time counts from skills.sh, summed per repo)
    irepos = installs.get("repos") or {}
    # Repos stored with skills == 0 were not found on skills.sh; they are unknown, not zero installs
    iv = sorted(((k, int(v.get("installs") or 0)) for k, v in irepos.items() if int(v.get("skills") or 0) > 0), key=lambda kv: -kv[1])
    IR, itot = len(iv), sum(v for _, v in iv) or 1
    out["installs"] = {"source": "skills.sh", "as_of": installs.get("updated", ""), "repos": IR, "total": itot,
                       "top10_share": _pct(sum(v for _, v in iv[:10]), itot),
                       "top1pct_share": _pct(sum(v for _, v in iv[:max(1, IR // 100)]), itot),
                       "under100_pct": _pct(sum(1 for _, v in iv if v < 100), IR),
                       "median": st.median([v for _, v in iv]) if iv else 0,
                       "top10": [{"repo": k, "installs": v} for k, v in iv[:10]]}

    # Maintenance and churn
    mv = list(meta.values())
    pushed = [_d(v.get("pushed_at", "")) for v in mv]
    pushed = [p for p in pushed if p]
    ref = max(pushed) if pushed else date.today()
    ages = [(ref - p).days for p in pushed]
    P = len(ages)
    buckets = [("Last 7 days", 0, 7), ("8–30 days", 8, 30), ("31–90 days", 31, 90), ("91–180 days", 91, 180), ("Over 180 days", 181, 10**6)]
    out["activity"] = {"as_of": ref.isoformat(), "repos": P,
                       "buckets": [{"label": l, "pct": _pct(sum(1 for a in ages if lo <= a <= hi), P)} for l, lo, hi in buckets],
                       "changed_30d_pct": _pct(sum(1 for a in ages if a <= 30), P),
                       "archived": sum(1 for v in mv if v.get("archived"))}

    # Licenses
    M = len(mv)
    def _lic(v: dict) -> str:
        l = v.get("license") or ""
        if l:
            return l
        fm = v.get("skill_md") if isinstance(v.get("skill_md"), dict) else {}
        return "Declared in SKILL.md only" if "license" in (fm.get("keys") or []) else "None"
    lic = Counter(_lic(v) for v in mv)
    out["licenses"] = {"repos": M, "top": [{"license": k, "pct": _pct(c, M)} for k, c in lic.most_common(6)],
                       "none_pct": _pct(lic.get("None", 0), M)}

    # SKILL.md quality vs the Agent Skills spec
    md = [v["skill_md"] for v in mv if isinstance(v.get("skill_md"), dict)]
    K = len(md)
    dl = [len(x.get("description") or "") for x in md]
    names = [x.get("name") or "" for x in md]
    bad_names = sum(1 for n in names if len(n) > 64 or not NAME_RE.fullmatch(n))
    lines = [int(x.get("lines") or 0) for x in md]
    keys = Counter(k for x in md for k in (x.get("keys") or []))
    med_desc = st.median(dl) if dl else 0
    out["skill_md"] = {"parsed": K, "desc_median_chars": med_desc,
                       "desc_median_tokens": round(med_desc / 4),
                       "context_50_skills_tokens": round(50 * med_desc / 4, -2),
                       "desc_at_cap_pct": _pct(sum(1 for d in dl if d >= 1024), K),
                       "desc_under_40_pct": _pct(sum(1 for d in dl if d < 40), K),
                       "no_when_pct": _pct(sum(1 for x in md if not WHEN_RE.search(x.get("description") or "")), K),
                       "bad_name_pct": _pct(bad_names, K),
                       "lines_median": st.median(lines) if lines else 0,
                       "over_500_lines_pct": _pct(sum(1 for l in lines if l > 500), K),
                       "field_use": {k: _pct(keys.get(k, 0), K) for k in ("license", "metadata", "compatibility", "allowed-tools", "disable-model-invocation")}}

    # What skills do on your machine (pattern scan)
    sc = [v for v in safety.values() if v.get("verdict") in ("low", "review", "high")]
    N = len(sc)
    rules = Counter(r for v in sc for r in {f["rule"] for f in v.get("findings") or []})
    verdicts = Counter(v["verdict"] for v in sc)
    dates = sorted(v.get("scanned_at", "") for v in sc if v.get("scanned_at"))
    pipe_code = sum(1 for v in sc if any(f["rule"] == "remote-pipe" and not (f.get("file") or "").lower().endswith(".md") for f in v.get("findings") or []))
    out["scan"] = {"skills": N, "remote_pipe_code_pct": _pct(pipe_code, N), "files": sum(int(v.get("files_scanned") or 0) for v in sc),
                   "first": dates[0] if dates else "", "last": dates[-1] if dates else "",
                   "ships_code_pct": _pct(sum(1 for v in sc if v.get("has_code")), N),
                   "remote_pipe_pct": _pct(rules["remote-pipe"], N),
                   "mcp_pct": _pct(rules["mcp"], N), "hooks_pct": _pct(rules["hooks"], N),
                   "env_read_pct": _pct(rules["env-read"], N), "shell_pct": _pct(rules["shell-exec"], N),
                   "external_hosts_pct": _pct(sum(1 for v in sc if v.get("hosts")), N),
                   "low_pct": _pct(verdicts["low"], N), "review_pct": _pct(verdicts["review"], N),
                   "high": verdicts["high"]}

    # Supply chain: MCP servers started from npm/PyPI (registry check by scripts/check_mcp_packages.py;
    # aggregates only, names of unpublished packages are never published)
    mp = data / "mcp-packages.json"
    if mp.exists():
        m = json.loads(mp.read_text(encoding="utf-8"))
        # MCP and unpinned counts on the same listed set as the rest of the report; the registry
        # lookup covers every scanned skill (listed or not), so it is labelled as such on the page
        mcp_n = sum(1 for v in sc if v.get("mcp"))
        unp_n = sum(1 for v in sc if any(f.get("rule") == "unpinned-mcp" for f in v.get("findings") or []))
        out["supply"] = {"skills_scanned": N, "skills_with_mcp": mcp_n, "skills_with_unpinned_mcp": unp_n,
                         "mcp_pct": _pct(mcp_n, N), "unpinned_of_mcp_pct": _pct(unp_n, mcp_n),
                         "registry": {k: v for k, v in m.items() if not k.startswith("_")},
                         "checked_at": m.get("checked_at", ""), "packages_checked": m.get("packages_checked", 0),
                         "packages_missing": m.get("packages_missing", 0),
                         "skills_with_missing_package": m.get("skills_with_missing_package", 0),
                         "all_scanned": m.get("skills_scanned", 0),
                         "missing_pct": _pct(m.get("packages_missing", 0), m.get("packages_checked", 0))}
    return out


def _bars(rows: list[tuple[str, float]], unit: str = "%", width: int = 640, maxv: float | None = None) -> str:
    """Accessible horizontal bar chart as inline SVG (no JS)."""
    maxv = maxv or max(v for _, v in rows) or 1
    h, lw, bw = 30, 200, width - 200 - 70
    parts = []
    for i, (label, v) in enumerate(rows):
        y = i * h
        w = max(2, round(bw * v / maxv))
        val = f"{v:,.1f}{unit}" if unit == "%" else f"{v:,.0f}{unit}"
        parts.append(f'<text x="{lw - 8}" y="{y + 19}" text-anchor="end" fill="#e8eaed" font-size="13">{label}</text>'
                     f'<rect x="{lw}" y="{y + 6}" width="{w}" height="18" rx="3" fill="#a78bfa"/>'
                     f'<text x="{lw + w + 6}" y="{y + 19}" fill="#9aa0a6" font-size="13">{val}</text>')
    H = len(rows) * h + 6
    alt = "; ".join(f"{l}: {v:,.1f}{unit}" if unit == "%" else f"{l}: {v:,.0f}{unit}" for l, v in rows)
    return (f'<figure style="margin:14px 0 22px"><svg viewBox="0 0 {width} {H}" width="100%" role="img" aria-label="{alt}" '
            f'style="max-width:{width}px;font-family:inherit">{"".join(parts)}</svg></figure>')


def _supply_html(sp: dict | None) -> tuple[str, str]:
    """Section 6 and its key-finding bullet. Empty when the registry check has not run yet."""
    if not sp:
        return "", ""
    sec = (f'<h2 id="supply-chain">6. Supply chain: MCP servers started from npm and PyPI</h2>\n'
           + _bars([("Ship an MCP server config", sp["mcp_pct"]),
                    ("…of those: start it unpinned (npx/uvx)", sp["unpinned_of_mcp_pct"]),
                    ("Unpinned packages never published", sp["missing_pct"])])
           + f'<p>{sp["skills_with_mcp"]:,} of {sp["skills_scanned"]:,} scanned skills ({sp["mcp_pct"]}%) ship an MCP server '
             f'configuration. {sp["skills_with_unpinned_mcp"]:,} of them start the server with <code>npx</code> or <code>uvx</code> '
             f'and no pinned version, so every launch runs whatever version the registry serves that day, without a change to the skill.</p>'
             f'<p>Across every skill we scan ({sp["all_scanned"]:,}, including ones not listed on the site), we looked up all '
             f'{sp["packages_checked"]:,} unpinned packages on npm and PyPI on {sp["checked_at"]}. '
             f'<strong>{sp["packages_missing"]} did not exist</strong>, in {sp["skills_with_missing_package"]} skills. '
             f'A config that runs <code>npx -y &lt;name&gt;</code> for a name nobody has published fails today, '
             f'and whoever registers that name first gets their code run on every machine that loads the skill, with no prompt. '
             f'We reported these to the repository owners privately and do not list them here.</p>'
             f'<p><strong>For authors:</strong> pin the version (<code>npx -y package&#64;1.2.3</code>, <code>uvx package==1.2.3</code>) '
             f'and publish or reserve the package name before the config points at it. <strong>For users:</strong> before you install a skill '
             f'that bundles an MCP server, check that the package it starts exists and is the one you expect. '
             f'The <a href="/tools/skill-safety-checker/">skill safety checker</a> flags unpinned servers.</p>\n')
    li = (f'<li><strong>Some skills start MCP servers from packages that don\'t exist.</strong> {sp["unpinned_of_mcp_pct"]}% of skills '
          f'with an MCP server start it from an unpinned npm/PyPI package; {sp["packages_missing"]} of the {sp["packages_checked"]} '
          f'packages we checked were never published, a name anyone could claim.</li>')
    return sec, li


def build(project: Path, listed: list[dict] | None = None) -> dict:
    d = compute(project, listed)
    supply_html, supply_li = _supply_html(d.get("supply"))
    _sc, _sp = d["scan"], d.get("supply")
    _q = [("#machine", f"{_sc['ships_code_pct']}% of {_sc['skills']:,} public Agent Skills ship scripts that run on your machine, and {_sc['hooks_pct']}% install hooks that run automatically."),
          ("#machine", f"{_sc['remote_pipe_code_pct']}% of public Agent Skills have a curl | sh-style install line in their scripts or config.")]
    if _sp:
        _q.append(("#supply-chain", f"{_sp['unpinned_of_mcp_pct']}% of Agent Skills that bundle an MCP server start it from an unpinned npm or PyPI package; "
                                    f"{_sp['packages_missing']} of {_sp['packages_checked']} such packages checked on {_sp['checked_at']} had never been published."))
    cite_lines = "\n".join(f'<li>&ldquo;{html.escape(t)}&rdquo; (SkillNest.dev, <a href="{URL}{a}">https://skillnest.dev{URL}{a}</a>)</li>' for a, t in _q)
    s, ins, act, md, sc, lic = d["stars"], d["installs"], d["activity"], d["skill_md"], d["scan"], d["licenses"]
    n_skills = d["skills_indexed"]
    top10_rows = [(r["repo"] if len(r["repo"]) <= 26 else r["repo"][:25] + "…", r["installs"] / 1e6) for r in ins["top10"]]
    title = "State of Agent Skills 2027"
    lede = (f"An independent look at {n_skills:,} public Agent Skills going into 2027: who gets installed, "
            f"how fast skills change, what they run on your machine and how well they follow the spec.")
    body = f"""
<p><strong>Agent Skills</strong> (folders with a <code>SKILL.md</code> file that Claude Code, Codex, Cursor and other agents load on demand) went from a new format to thousands of public repositories in about a year. This report looks at that ecosystem with data: {n_skills:,} skills from {d['authors']:,} authors indexed by SkillNest.dev, a file-level scan of {sc['skills']:,} of them ({sc['files']:,} files), and public install counts from skills.sh for the {ins['repos']:,} listed repositories we could match there. All numbers are recomputed with every weekly rescan; the <a href="/data/{SLUG}.json">full dataset is free to download</a>.</p>

<h2 id="findings">Key findings</h2>
<ol>
<li><strong>Installs are winner-take-most.</strong> The 10 most-installed repositories account for {ins['top10_share']}% of the {ins['total']/1e6:,.0f} million all-time installs we matched on skills.sh, while {ins['under100_pct']}% of matched repositories have fewer than 100.</li>
<li><strong>Most skills are tiny projects.</strong> The median skill repository has {s['median']:g} GitHub stars; {s['zero_pct']}% have none. The top 1% of repositories hold {s['top1pct_share']}% of all stars.</li>
<li><strong>Skill repositories change constantly.</strong> {act['buckets'][0]['pct']}% had a push in the last 7 days and {act['changed_30d_pct']}% in the last 30. Not every push touches the skill itself, but a skill you checked last month may not be the same today.</li>
<li><strong>About half of scanned skills ship scripts.</strong> {sc['ships_code_pct']}% include code files; {sc['hooks_pct']}% install hooks that run automatically and {sc['mcp_pct']}% reference or configure an MCP server. {sc['remote_pipe_pct']}% contain a <code>curl … | sh</code>-style install line, mostly in their docs ({sc['remote_pipe_code_pct']}% in scripts or config).</li>
{supply_li}
<li><strong>Descriptions are the weak spot.</strong> About {md['no_when_pct']:.0f}% of descriptions contain no trigger wording at all ("use when", "when…", "trigger", or the Chinese, Japanese and Korean equivalents), even though the spec asks every description to say when to use the skill.</li>
<li><strong>Skills are cheap but not free.</strong> The median description is {md['desc_median_chars']:g} characters (about {md['desc_median_tokens']} tokens). With 50 skills installed, roughly {md['context_50_skills_tokens']:,.0f} tokens of descriptions sit in context before you type anything.</li>
<li><strong>{lic['none_pct']}% of skill repositories declare no license</strong> (neither a LICENSE file GitHub recognizes nor a license field in SKILL.md), so they may not be free to copy or adapt.</li>
</ol>

<h2 id="installs">1. Installs: a few publishers take almost everything</h2>
<p>All-time installs as reported by skills.sh (not independently verified), summed per repository, in millions (as of {ins['as_of']}):</p>
{_bars(top10_rows, unit="M")}
<p>The top 1% of the {ins['repos']:,} matched repositories hold {ins['top1pct_share']}% of installs; the median matched repository has {ins['median']:,.0f}. Official vendor packs and a handful of large publishers dominate. This sample covers only skills SkillNest.dev lists and could match on skills.sh, starting with trending ones, so it is not a census of every install. For users the takeaway is simple: a leaderboard shows what is popular, not what fits your task or is safe.</p>

<h2 id="activity">2. Skills change constantly</h2>
<p>Time since each skill repository last had a push to any branch (as of {act['as_of']}):</p>
{_bars([(b['label'], b['pct']) for b in act['buckets']])}
<p>Only {act['archived']} of {act['repos']:,} repositories are archived. Fast iteration is good, but it also means a skill that looked fine when you installed it can add a script, a hook or a new network call next week. A one-time review is not enough; SkillNest.dev rescans every listed skill weekly for that reason.</p>

<h2 id="machine">3. What skills do on your machine</h2>
<p>Share of {sc['skills']:,} scanned skills in which each pattern appears at least once (scanned {sc['first']} to {sc['last']}):</p>
{_bars([("Ships code", sc['ships_code_pct']), ("Reads env variables", sc['env_read_pct']), ("Runs shell commands", sc['shell_pct']), ("Contacts other hosts", sc['external_hosts_pct']), ("References an MCP server", sc['mcp_pct']), ("Installs hooks", sc['hooks_pct']), ("curl | sh line (any file)", sc['remote_pipe_pct']), ("curl | sh line in scripts", sc['remote_pipe_code_pct'])])}
<p>Overall, {sc['low_pct']}% showed no risky pattern, {sc['review_pct']}% were worth a look before installing, and {sc['high']} matched a high-risk pattern. Details by pattern, and why stars are not a safety signal, are in the <a href="/blog/claude-code-skills-security-report/">skills security report</a>. To check one skill, paste its GitHub link into the <a href="/tools/skill-safety-checker/">Skill Safety Checker</a>.</p>

<h2 id="quality">4. How well skills follow the spec</h2>
<p>The <a href="https://agentskills.io/specification" rel="noopener">Agent Skills specification</a> asks for a lowercase <code>name</code> of up to 64 characters, a <code>description</code> of up to 1,024 characters that says what the skill does and when to use it, and a <code>SKILL.md</code> under 500 lines. Across {md['parsed']:,} parsed <code>SKILL.md</code> files:</p>
<div style="overflow-x:auto"><table class="cmp" style="width:100%;border-collapse:collapse;font-size:14px">
<tr><th>Check</th><th>Result</th></tr>
<tr><td>Description has no trigger wording at all</td><td>about {md['no_when_pct']:.0f}%</td></tr>
<tr><td>Description at the 1,024-character limit (longer text is cut there)</td><td>{md['desc_at_cap_pct']}%</td></tr>
<tr><td>Description under 40 characters</td><td>{md['desc_under_40_pct']}%</td></tr>
<tr><td>Name breaks the naming rules (case, characters, length; folder match not checked)</td><td>at least {md['bad_name_pct']}%</td></tr>
<tr><td>SKILL.md over 500 lines</td><td>{md['over_500_lines_pct']}% (median {md['lines_median']:g} lines)</td></tr>
<tr><td>Declares a <code>license</code> field / <code>allowed-tools</code> / <code>compatibility</code></td><td>{md['field_use']['license']}% / {md['field_use']['allowed-tools']}% / {md['field_use']['compatibility']}%</td></tr>
</table></div>
<p>The trigger gap matters most. An agent sees only names and descriptions until it decides to load a skill, so a description that never says when to use it is a common reason a skill "doesn't trigger". The check is a loose keyword match in English, Chinese, Japanese and Korean; descriptions in other languages or with unusual wording can be miscounted, so read it as an approximate share.</p>

<h2 id="licenses">5. Licenses</h2>
{_bars([(x['license'], x['pct']) for x in lic['top']])}
<p>Permissive licenses dominate, but {lic['none_pct']}% of repositories declare no license anywhere. Without a license the author keeps all rights by default, so public code is not automatically free to copy into your own projects.</p>

{supply_html}
<h2 id="meaning">What this means going into 2027</h2>
<ul>
<li><strong>For users:</strong> install counts and stars measure reach, not fit or safety. Read the description, check what a skill runs, and re-check skills that update often.</li>
<li><strong>For authors:</strong> the cheapest win is a description that names the task and says when to use it, in under a few hundred characters. Add a license, keep <code>SKILL.md</code> short and move reference material to separate files.</li>
<li><strong>For the ecosystem:</strong> discovery is concentrated in a few leaderboards. Independent, repeatable measurement (what a skill does, how it changes, how it behaves) is what is still missing.</li>
</ul>

<h2 id="method">Method and limits</h2>
<p>Skills come from SkillNest.dev's index of public GitHub repositories with a <code>SKILL.md</code> ({n_skills:,} skills). Repository metadata (stars, license, last push, archived) comes from the GitHub API; <code>SKILL.md</code> frontmatter was parsed for {md['parsed']:,} skills. Install counts are skills.sh's public all-time figures, summed per repository, for listed repositories we could match by name (repositories we could not match are excluded); SkillNest.dev does not measure installs itself. "Last push" is GitHub's repository-wide pushed_at, so a push may not touch the skill itself. The "curl | sh" and MCP patterns also fire on documentation and examples, which is why scripts-only figures are shown separately. The safety numbers come from SkillNest.dev's open-source <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/blob/main/scripts/scan_safety.py" rel="noopener">pattern scanner</a>, which reads only the files that belong to each skill; it is a pattern scan, not an audit, and can both miss and over-flag. Token figures assume about 4 characters per token. Stored descriptions are capped at 1,024 characters, so "at or over the limit" includes descriptions that were longer.</p>

<h2 id="cite">Data and citation</h2>
<p>Download the aggregated numbers as <a href="/data/{SLUG}.json">JSON</a>. The numbers and charts are free to reuse under <a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener">CC BY 4.0</a>: quote them, chart them, put them in your own article. The only condition is a link to this page:</p>
<pre><code>SkillNest.dev, "State of Agent Skills 2027", {PUBLISHED}. https://skillnest.dev{URL}</code></pre>
<p>Ready-to-quote figures (updated with every weekly rescan; link the section anchor if you quote one):</p>
<ul>
{cite_lines}
</ul>
"""
    faq = [
        ("How many Agent Skills are there?",
         f"SkillNest.dev indexes {n_skills:,} public skills from {d['authors']:,} authors on GitHub as of {act['as_of']}. Many more exist in private repositories."),
        ("Which Agent Skills are installed the most?",
         f"Installs are highly concentrated: among listed skills we matched on skills.sh, the 10 most-installed repositories account for {ins['top10_share']}% of all-time installs."),
        ("Are Agent Skills safe?",
         f"Most showed no risky pattern ({sc['low_pct']}% of {sc['skills']:,} scanned), but {sc['ships_code_pct']}% ship scripts and {sc['remote_pipe_code_pct']}% have a curl | sh-style install line in their scripts or config. Check a skill before installing it."),
        *([("Are MCP servers in Agent Skills safe to start?",
            f"Check the package first. Of the skills that bundle an MCP server, {d['supply']['unpinned_of_mcp_pct']}% start it with npx or uvx and no pinned version, and {d['supply']['packages_missing']} of {d['supply']['packages_checked']} such packages we checked on {d['supply']['checked_at']} had never been published, so anyone could claim the name.")]
          if d.get("supply") else []),
        ("Why doesn't my skill trigger?",
         f"Agents decide from the name and description alone. About {md['no_when_pct']:.0f}% of public skill descriptions contain no trigger wording at all; adding a clear 'Use when…' sentence with the words users actually type usually fixes it."),
    ]
    return {"slug": SLUG, "url": URL, "title": title, "lede": lede, "body": body, "faq": faq,
            "data": d, "published": PUBLISHED,
            "seo_title": f"State of Agent Skills 2027: Data on {n_skills:,} Skills",
            "description": (f"Data report on {n_skills:,} public Agent Skills: install concentration, update churn, "
                            f"what skills run on your machine and spec compliance. Free dataset.")}
