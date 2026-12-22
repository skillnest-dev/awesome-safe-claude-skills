// Downloads SkillNest's public list of scanned repos (one static JSON file) and keeps it for 12 hours.
// Nothing about the pages you visit is sent anywhere: the lookup happens locally in the content script.
const URL_REPOS = "https://skillnest.dev/api/v1/repos.json";
const MAX_AGE = 12 * 60 * 60 * 1000;

async function getRepos() {
  const { repoCache } = await chrome.storage.local.get("repoCache");
  if (repoCache && Date.now() - repoCache.t < MAX_AGE) return repoCache.repos;
  try {
    const r = await fetch(URL_REPOS, { cache: "no-cache" });
    if (!r.ok) throw new Error("HTTP " + r.status);
    const j = await r.json();
    await chrome.storage.local.set({ repoCache: { t: Date.now(), repos: j.repos } });
    return j.repos;
  } catch (e) {
    return repoCache ? repoCache.repos : null; // offline: use the last copy if there is one
  }
}

chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  if (msg && msg.type === "lookup" && typeof msg.key === "string") {
    getRepos().then((repos) => reply({ ok: !!repos, rows: repos ? repos[msg.key] || null : null }));
    return true;
  }
});
