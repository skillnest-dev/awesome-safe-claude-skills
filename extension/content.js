// Shows a small SkillNest safety pill on GitHub repository pages.
(() => {
  const SITE = "https://skillnest.dev";
  const RESERVED = new Set(["settings", "orgs", "organizations", "marketplace", "topics", "explore", "notifications",
    "search", "sponsors", "features", "login", "logout", "signup", "new", "codespaces", "pulls", "issues", "trending",
    "collections", "about", "pricing", "enterprise", "apps", "users", "account", "dashboard", "stars", "watching", "readme"]);
  const LABEL = {
    low: ["Low risk", "#16a34a"],
    review: ["Review first", "#d97706"],
    high: ["High risk", "#dc2626"],
    unscanned: ["Listed, not scanned", "#6b7280"],
  };
  const RANK = { high: 3, review: 2, unscanned: 1, low: 0 };
  let lastUrl = "";

  function repoFromPath() {
    const p = location.pathname.split("/").filter(Boolean);
    if (p.length < 2 || RESERVED.has(p[0].toLowerCase())) return null;
    let sub = "";
    if (p[2] === "tree" && p.length > 4) sub = p.slice(4).join("/");
    return { owner: p[0], repo: p[1].replace(/\.git$/, ""), sub: decodeURIComponent(sub) };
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

  function show({ color, title, detail, href, linkText }) {
    remove();
    const key = "skillnest-dismissed:" + location.pathname.split("/").slice(1, 3).join("/").toLowerCase();
    try { if (sessionStorage.getItem(key)) return; } catch (e) {}
    const host = el("div", { id: "skillnest-pill-host" });
    const root = host.attachShadow({ mode: "closed" });
    const style = el("style");
    style.textContent = `
      .p{position:fixed;right:16px;bottom:16px;z-index:2147483000;display:flex;align-items:center;gap:10px;
         background:#0f0f17;color:#e8e8f0;border:1px solid #2a2a38;border-radius:12px;padding:10px 12px;
         font:13px/1.35 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;
         box-shadow:0 6px 24px rgba(0,0,0,.35);max-width:440px}
      .dot{width:10px;height:10px;border-radius:50%;flex:none}
      b{font-weight:600}.d{color:#a1a1b5;font-size:12px;white-space:nowrap}
      a{color:#a78bfa;text-decoration:none;font-weight:600;white-space:nowrap}a:hover{text-decoration:underline}
      button{background:none;border:0;color:#8b8ba0;font-size:16px;line-height:1;cursor:pointer;padding:0 0 0 4px}
      button:hover{color:#fff}`;
    const box = el("div", { class: "p", role: "status" });
    const dot = el("span", { class: "dot" }); dot.style.background = color;
    const txt = el("div");
    txt.append(el("b", {}, title));
    if (detail) { txt.append(el("br")); txt.append(el("span", { class: "d" }, detail)); }
    const a = el("a", { href, target: "_blank", rel: "noopener" }, linkText);
    const x = el("button", { type: "button", "aria-label": "Hide SkillNest for this repository" }, "×");
    x.addEventListener("click", () => { try { sessionStorage.setItem(key, "1"); } catch (e) {} remove(); });
    box.append(dot, txt, a, x);
    root.append(style, box);
    document.documentElement.append(host);
  }

  function pick(rows, sub) {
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

  function render(info, rows) {
    // Inside a folder, scan that folder; otherwise the whole repository.
    const target = info.sub ? location.origin + location.pathname : info.owner + "/" + info.repo;
    const checker = `${SITE}/tools/skill-safety-checker/?repo=${encodeURIComponent(target)}`;
    if (!rows || !rows.length) {
      if (pageShowsSkillMd()) {
        show({ color: "#6b7280", title: "Claude skill, not in SkillNest yet", detail: "Scan it in your browser before installing.",
               href: checker, linkText: "Check it →" });
      } else remove();
      return;
    }
    rows = pick(rows, info.sub);
    const worst = rows.reduce((w, r) => (RANK[r[1]] > RANK[w[1]] ? r : w), rows[0]);
    const [label, color] = LABEL[worst[1]] || LABEL.unscanned;
    if (worst[1] === "unscanned") {
      show({ color, title: "Listed on SkillNest, not scanned yet", detail: "Scan it in your browser before installing.",
             href: checker, linkText: "Check it →" });
      return;
    }
    const page = rows.length === 1 && rows[0][2] ? `${SITE}/skills/${rows[0][0]}/` : checker;
    const when = worst[4] ? `scanned ${worst[4]}` : "";
    const detail = rows.length > 1
      ? `Riskiest of ${rows.length} skills in this repo${when ? " · " + when : ""}`
      : `SkillNest safety scan${when ? " · " + when : ""}`;
    show({ color, title: label, detail, href: page, linkText: rows.length === 1 && rows[0][2] ? "Details →" : "Full scan →" });
  }

  function run() {
    if (location.href === lastUrl) return;
    lastUrl = location.href;
    const info = repoFromPath();
    if (!info) { remove(); return; }
    const key = (info.owner + "/" + info.repo).toLowerCase();
    try {
      chrome.runtime.sendMessage({ type: "lookup", key }, (res) => {
        if (chrome.runtime.lastError || !res || !res.ok) return;
        if (res.rows) { render(info, res.rows); return; }
        // GitHub renders the file list after navigation, so look for SKILL.md a few times.
        const url = location.href;
        let tries = 0;
        const look = () => {
          if (location.href !== url) return;
          if (pageShowsSkillMd() || ++tries >= 5) render(info, null);
          else setTimeout(look, 700);
        };
        setTimeout(look, 500);
      });
    } catch (e) { /* extension was reloaded; the page will pick it up on the next load */ }
  }

  run();
  document.addEventListener("turbo:load", run);
  window.addEventListener("popstate", run);
  setInterval(run, 1000); // GitHub changes pages without reloading; this catches every navigation
})();
