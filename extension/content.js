// Shows the SkillNest.dev safety scan result on GitHub repository pages and skills.sh skill pages.
(() => {
  const SITE = "https://skillnest.dev";
  const RESERVED = new Set(["settings", "orgs", "organizations", "marketplace", "topics", "explore", "notifications",
    "search", "sponsors", "features", "login", "logout", "signup", "new", "codespaces", "pulls", "issues", "trending",
    "collections", "about", "pricing", "enterprise", "apps", "users", "account", "dashboard", "stars", "watching", "readme"]);
  const ON_SKILLS_SH = /(^|\.)skills\.sh$/.test(location.hostname);
  // skills.sh pages that are not a skill (first path segment)
  const SKILLS_SH_RESERVED = new Set(["audits", "topic", "topics", "docs", "agent", "agents", "p", "official", "trending",
    "hot", "packs", "security", "about", "contact", "privacy", "terms", "search", "api", "_next"]);
  const LABEL = {
    low: ["Low risk", "#16a34a"],
    review: ["Review first", "#d97706"],
    high: ["High risk", "#dc2626"],
  };
  const RANK = { high: 3, review: 2, unscanned: 1, low: 0 };
  const WHY = {
    "remote-pipe": "pipes a remote script into a shell",
    "mcp": "bundles an MCP server",
    "unpinned-mcp": "starts an MCP server from an unpinned package",
    "hooks": "installs hooks that run automatically",
    "ssh-access": "touches SSH keys",
    "keychain": "reads macOS Keychain credentials",
    "chat-webhook": "posts to a chat webhook",
    "zero-width": "has invisible characters in its instructions",
    "hidden-unicode": "has hidden Unicode in its instructions",
    "attack-examples": "docs include exploit examples",
    "secret-files": "reads credential or wallet files",
    "obfuscated-exec": "decodes hidden code and runs it",
    "wipe-disk": "can delete your home folder or disk",
    "capture-exfil": "sends data to a request-capture service",
    "reverse-shell": "opens a remote shell",
  };
  let lastUrl = "";
  let showPill = true;
  let current = null; // what the page shows now, so the setting can be toggled live
  let timer = null;

  function alive() {
    try { return !!(chrome.runtime && chrome.runtime.id); } catch (e) { return false; }
  }

  function repoFromPath() {
    const p = location.pathname.split("/").filter(Boolean);
    if (ON_SKILLS_SH) {
      // skills.sh/<owner>/<repo>/<skill>. A source with a dot in it (e.g. something.surge.sh) is not on GitHub.
      if (!p.length || SKILLS_SH_RESERVED.has(p[0].toLowerCase())) return null;
      if (p[0].includes(".")) return { offGithub: true, source: p[0], skill: p[1] || "" };
      if (p.length < 2) return null;
      return { owner: p[0], repo: p[1], sub: "", skill: p[2] || "" };
    }
    if (p.length < 2 || RESERVED.has(p[0].toLowerCase())) return null;
    let sub = "";
    if (p[2] === "tree" && p.length > 4) sub = p.slice(4).join("/");
    let dec = sub;
    try { dec = decodeURIComponent(sub); } catch (e) {}
    return { owner: p[0], repo: p[1].replace(/\.git$/, ""), sub: dec };
  }

  function pageShowsSkillMd() {
    return !!document.querySelector('a[href$="/SKILL.md"], a[title="SKILL.md"], a[aria-label^="SKILL.md"]');
  }

  function el(tag, attrs, text) {
    const e = document.createElement(tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }

  function remove() {
    const old = document.getElementById("skillnest-pill-host");
    if (old) old.remove();
  }

  function repoKey() {
    return location.pathname.split("/").slice(1, 3).join("/").toLowerCase();
  }

  function draw() {
    remove();
    if (!current || !showPill) return;
    try { if (sessionStorage.getItem("skillnest-dismissed:" + repoKey())) return; } catch (e) {}
    const s = current;
    const host = el("div", { id: "skillnest-pill-host" });
    const root = host.attachShadow({ mode: "open" });
    const style = el("style");
    style.textContent = `
      .p{position:fixed;right:16px;bottom:16px;z-index:2147483000;display:flex;align-items:center;gap:10px;
         background:#0f0f17;color:#e8e8f0;border:1px solid #2a2a38;border-radius:12px;padding:10px 12px;
         font:13px/1.35 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;
         box-shadow:0 6px 24px rgba(0,0,0,.35);max-width:460px}
      .dot{width:10px;height:10px;border-radius:50%;flex:none}
      b{font-weight:600}.d{color:#a1a1b5;font-size:12px;white-space:nowrap}.w{color:#d4d4e0;font-size:12px}
      a{color:#a78bfa;text-decoration:none;font-weight:600;white-space:nowrap}a:hover{text-decoration:underline}
      button{background:none;border:0;color:#8b8ba0;font-size:16px;line-height:1;cursor:pointer;padding:0 0 0 4px}
      button:hover{color:#fff}`;
    const box = el("div", { class: "p", role: "status" });
    const dot = el("span", { class: "dot" }); dot.style.background = s.color;
    const txt = el("div");
    txt.append(el("b", {}, s.title));
    if (s.why) { txt.append(el("br")); txt.append(el("span", { class: "w" }, s.why)); }
    if (s.detail) { txt.append(el("br")); txt.append(el("span", { class: "d" }, s.detail)); }
    const a = el("a", { href: s.href, target: "_blank", rel: "noopener" }, s.link);
    const x = el("button", { type: "button", "aria-label": "Hide SkillNest.dev for this repository", title: "Hide for this repository" }, "×");
    x.addEventListener("click", () => {
      try { sessionStorage.setItem("skillnest-dismissed:" + repoKey(), "1"); } catch (e) {}
      remove();
    });
    box.append(dot, txt, a, x);
    root.append(style, box);
    document.documentElement.append(host);
  }

  function publish(state) {
    current = state;
    draw();
    if (!alive()) return;
    try { chrome.runtime.sendMessage({ type: "result", state }, () => void chrome.runtime.lastError); } catch (e) {}
  }

  function pick(rows, sub, skill) {
    // skills.sh names the skill, not its folder: match the listing slug or the folder's last part.
    if (skill) {
      const k = skill.toLowerCase();
      const hit = rows.filter((r) => r[0] === k || (r[3] || "").split("/").pop().toLowerCase() === k);
      if (hit.length) return hit;
    }
    // Inside a skill's folder: that skill. At the repo root: the whole-repo entry if there is one.
    if (sub) {
      const hit = rows.filter((r) => r[3] && (sub === r[3] || sub.startsWith(r[3] + "/")));
      if (hit.length) return hit;
    }
    const root = rows.filter((r) => !r[3]);
    if (!sub && root.length) return root;
    const scanned = rows.filter((r) => r[1] !== "unscanned");
    return scanned.length ? scanned : rows;
  }

  function why(row) {
    const reasons = (row[5] || []).map((c) => WHY[c]).filter(Boolean);
    if (reasons.length) return "It " + reasons.slice(0, 2).join(" and ") + ".";
    if (row[1] === "low") return row[6] ? "Runs scripts; no risky patterns found." : "Instructions only; no code runs by itself.";
    return "";
  }

  function render(info, rows) {
    // Inside a folder, scan that folder; otherwise the whole repository.
    const target = ON_SKILLS_SH ? location.origin + location.pathname
      : info.sub ? location.origin + location.pathname : info.owner + "/" + info.repo;
    const checker = `${SITE}/tools/skill-safety-checker/?repo=${encodeURIComponent(target)}`;
    const repo = info.owner + "/" + info.repo;
    if (!rows || !rows.length) {
      if (ON_SKILLS_SH || pageShowsSkillMd()) {
        publish({ verdict: "unlisted", repo, color: "#6b7280", title: "Claude skill, not in SkillNest.dev yet",
                  why: "", detail: "Scan it in your browser before installing.", href: checker, link: "Check it →" });
      } else publish(null);
      return;
    }
    rows = pick(rows, info.sub, info.skill);
    const worst = rows.reduce((w, r) => (RANK[r[1]] > RANK[w[1]] ? r : w), rows[0]);
    if (worst[1] === "unscanned" || !LABEL[worst[1]]) {
      publish({ verdict: "unscanned", repo, color: "#6b7280", title: "Listed on SkillNest.dev, not scanned yet", why: "",
                detail: "Scan it in your browser before installing.", href: checker, link: "Check it →" });
      return;
    }
    const [label, color] = LABEL[worst[1]];
    const one = rows.length === 1 && rows[0][2];
    const when = worst[4] ? `scanned ${worst[4]}` : "";
    const detail = rows.length > 1
      ? `Riskiest of ${rows.length} skills in this repo${when ? " · " + when : ""}`
      : `SkillNest.dev safety scan${when ? " · " + when : ""}`;
    publish({ verdict: worst[1], repo, color, title: label, why: why(worst), detail,
              href: one ? `${SITE}/skills/${rows[0][0]}/` : checker, link: one ? "Details →" : "Full scan →" });
  }

  function run() {
    if (!alive()) { if (timer) clearInterval(timer); return; } // extension was updated or removed
    if (location.href === lastUrl) return;
    lastUrl = location.href;
    const info = repoFromPath();
    if (!info) { publish(null); return; }
    if (info.offGithub) {
      publish({ verdict: "unlisted", repo: info.source, color: "#d97706", title: "Not hosted on GitHub",
                why: `This skill comes from ${info.source}, so SkillNest.dev cannot scan it.`,
                detail: "Read every file it installs before you run it.", href: `${SITE}/tools/skill-safety-checker/#skills-sh`, link: "Why? →" });
      return;
    }
    const url = location.href;
    try {
      chrome.runtime.sendMessage({ type: "lookup", key: (info.owner + "/" + info.repo).toLowerCase() }, (res) => {
        if (chrome.runtime.lastError || !res || !res.ok || location.href !== url) return;
        if (res.rows) { render(info, res.rows); return; }
        // GitHub renders the file list after navigation, so look for SKILL.md a few times.
        let tries = 0;
        const look = () => {
          if (location.href !== url) return;
          if (pageShowsSkillMd() || ++tries >= 5) render(info, null);
          else setTimeout(look, 700);
        };
        setTimeout(look, 500);
      });
    } catch (e) { if (timer) clearInterval(timer); }
  }

  chrome.storage.local.get("showPill").then(({ showPill: v }) => {
    showPill = v !== false;
    run();
  });
  chrome.storage.onChanged.addListener((ch, area) => {
    if (area === "local" && ch.showPill) { showPill = ch.showPill.newValue !== false; draw(); }
  });
  document.addEventListener("turbo:load", run);
  window.addEventListener("popstate", run);
  timer = setInterval(run, 1000); // GitHub changes pages without reloading; this catches every navigation
})();
