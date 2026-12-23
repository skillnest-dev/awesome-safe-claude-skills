// Shows the result for the GitHub or skills.sh page in the current tab, and the corner-badge setting.
(async () => {
  const box = document.getElementById("result");
  const add = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const onGitHub = tab && /^https:\/\/(github\.com|(www\.)?skills\.sh)\//.test(tab.url || "");
  const key = tab ? "tab:" + tab.id : "";
  const state = key ? (await chrome.storage.session.get(key))[key] : null;
  if (state && onGitHub) {
    const b = add("b");
    const dot = add("span", "", "dot"); dot.style.background = state.color;
    b.append(dot, document.createTextNode(state.title));
    box.append(b, add("p", state.repo, "d"));
    if (state.why) box.append(add("p", state.why));
    if (state.detail) box.append(add("p", state.detail, "d"));
    const a = add("a", state.link); a.href = state.href; a.target = "_blank"; a.rel = "noopener";
    box.append(a);
  } else {
    box.append(add("p", onGitHub
      ? "This page is not a Claude Code skill we know about."
      : "Open a Claude Code skill's page on GitHub or skills.sh to see its safety scan result here."));
  }
  const cb = document.getElementById("showPill");
  const { showPill } = await chrome.storage.local.get("showPill");
  cb.checked = showPill !== false;
  cb.addEventListener("change", () => chrome.storage.local.set({ showPill: cb.checked }));
})();
