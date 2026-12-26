// Downloads SkillNest.dev's public list of scanned repos (one static JSON file) and keeps it for 12 hours.
// Nothing about the pages you visit is sent anywhere: the lookup happens locally.
const URL_REPOS = "https://skillnest.dev/api/v1/repos.json";
const MAX_AGE = 12 * 60 * 60 * 1000;
const BADGE = { low: ["✓", "#16a34a"], review: ["!", "#d97706"], high: ["!!", "#dc2626"], unscanned: ["?", "#6b7280"], unlisted: ["?", "#6b7280"] };
let pending = null;

async function getRepos() {
  const { repoCache } = await chrome.storage.local.get("repoCache");
  if (repoCache && Date.now() - repoCache.t < MAX_AGE) return repoCache.repos;
  if (!pending) {
    pending = (async () => {
      try {
        const r = await fetch(URL_REPOS, { cache: "no-cache" });
        if (!r.ok) throw new Error("HTTP " + r.status);
        const j = await r.json();
        await chrome.storage.local.set({ repoCache: { t: Date.now(), repos: j.repos } });
        return j.repos;
      } catch (e) {
        return repoCache ? repoCache.repos : null; // offline: use the last copy if there is one
      } finally {
        pending = null;
      }
    })();
  }
  return pending;
}

async function setTabState(tabId, state) {
  if (tabId == null) return;
  const key = "tab:" + tabId;
  if (state) await chrome.storage.session.set({ [key]: state });
  else await chrome.storage.session.remove(key);
  const b = state && BADGE[state.verdict];
  await chrome.action.setBadgeText({ tabId, text: b ? b[0] : "" });
  if (b) await chrome.action.setBadgeBackgroundColor({ tabId, color: b[1] });
}

chrome.runtime.onMessage.addListener((msg, sender, reply) => {
  if (!msg) return;
  if (msg.type === "lookup" && typeof msg.key === "string") {
    getRepos().then((repos) => reply({ ok: !!repos, rows: repos ? repos[msg.key] || null : null }));
    return true;
  }
  if (msg.type === "result" && sender.tab) {
    setTabState(sender.tab.id, msg.state || null).then(() => reply({ ok: true }));
    return true;
  }
});

chrome.tabs.onRemoved.addListener((tabId) => { chrome.storage.session.remove("tab:" + tabId); });
