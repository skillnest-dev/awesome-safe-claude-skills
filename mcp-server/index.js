#!/usr/bin/env node
// SkillNest MCP server: search safety-scanned Claude Code skills, read one skill's scan and install
// command, and look up any GitHub repo. Read-only: it only downloads SkillNest's public JSON files
// (https://skillnest.dev/api/), never runs commands, never writes files and sends nothing about you.
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const API = process.env.SKILLNEST_API || "https://skillnest.dev/api/v1";
const SITE = "https://skillnest.dev";
const TTL = 12 * 60 * 60 * 1000;
const VERDICT = { low: "Low risk", review: "Review first", high: "High risk", not_scanned: "Not scanned", unscanned: "Not scanned" };
const cache = new Map();

async function getJson(path, { ttl = TTL } = {}) {
  const hit = cache.get(path);
  if (hit && Date.now() - hit.t < ttl) return hit.v;
  const r = await fetch(`${API}/${path}`, { headers: { "user-agent": "skillnest-mcp/1.0" } });
  if (r.status === 404) return null;
  if (!r.ok) throw new Error(`SkillNest API returned ${r.status} for ${path}`);
  const v = await r.json();
  cache.set(path, { t: Date.now(), v });
  return v;
}

const text = (s) => ({ content: [{ type: "text", text: s }] });
// Network problems become a readable answer instead of a protocol error.
const safe = (fn) => async (args) => {
  try { return await fn(args); } catch (e) {
    return { ...text(`Could not reach SkillNest (${e.cause?.code || e.message}). Check your connection and try again, or open https://skillnest.dev/.`), isError: true };
  }
};
const fmtStars = (n) => (n >= 1000 ? `${(n / 1000).toFixed(1).replace(/\.0$/, "")}k` : String(n || 0));
const STOP = new Set(["a", "an", "the", "for", "with", "from", "to", "of", "in", "on", "and", "or", "my", "me", "i", "it", "that", "this",
  "make", "makes", "making", "write", "writing", "create", "build", "use", "using", "help", "want", "need", "how", "do", "can", "some",
  "skill", "skills", "claude", "code", "agent", "agents", "ai", "tool", "tools"]);
const stem = (w) => w.replace(/(ies)$/, "y").replace(/([^s])s$/, "$1");
const words = (s) => (String(s || "").toLowerCase().match(/[a-z0-9][a-z0-9+#.-]*/g) || [])
  .filter((w) => w.length > 1 && !STOP.has(w)).map(stem);

function score(skill, terms, phrase) {
  if (!terms.length) return 0;
  const name = `${skill.name || ""} ${skill.slug || ""}`.toLowerCase().replace(/-/g, " ");
  const desc = String(skill.description || "").toLowerCase();
  const tags = (skill.tags || []).map((t) => String(t).toLowerCase().replace(/-/g, " "));
  let s = 0, matched = 0;
  for (const w of terms) {
    const inName = name.includes(w), inTags = tags.some((t) => t.includes(w)), inDesc = desc.includes(w);
    if (inName) s += 4;
    if (inTags) s += 2.5;
    if (inDesc) s += 1.5;
    if (inName || inTags || inDesc) matched++;
  }
  if (!matched || matched < Math.ceil(terms.length / 2)) return 0;
  if (phrase && name.includes(phrase)) s += 6;
  const coverage = matched / terms.length;
  return s * coverage + Math.log10((skill.stars || 0) + 1) * 2.2;
}

const server = new McpServer({ name: "skillnest", version: "1.0.0" });

server.registerTool(
  "search_skills",
  {
    title: "Search safety-scanned Claude Code skills",
    description:
      "Find Claude Code / agent skills on SkillNest for a task (e.g. 'write unit tests', 'make slides', 'pixel art'). " +
      "By default returns only skills whose automated safety scan found no risky patterns (Low risk). " +
      "Each result has a slug to pass to get_skill for the install command and scan details.",
    inputSchema: {
      query: z.string().min(2).describe("What the skill should do, or its name"),
      limit: z.number().int().min(1).max(25).optional().describe("How many results (default 8)"),
      include_flagged: z.boolean().optional().describe("Also return skills marked Review first or High risk (default false)"),
    },
    annotations: { readOnlyHint: true, openWorldHint: true },
  },
  safe(async ({ query, limit = 8, include_flagged = false }) => {
    const idx = await getJson("index.json");
    if (!idx) return text("SkillNest's index is not available right now. Try again later or browse https://skillnest.dev/.");
    const terms = [...new Set(words(query))];
    const phrase = query.toLowerCase().replace(/-/g, " ").trim();
    const hits = idx.skills
      .filter((s) => include_flagged || s.verdict === "low")
      .map((s) => [score(s, terms, phrase), s])
      .filter(([sc]) => sc > 0)
      .sort((a, b) => b[0] - a[0])
      .slice(0, limit)
      .map(([, s]) => s);
    if (!hits.length) {
      return text(`No ${include_flagged ? "" : "Low-risk "}skills on SkillNest match "${query}". ` +
        (include_flagged ? "" : "Try include_flagged: true, ") + "try other words, or browse https://skillnest.dev/best/.");
    }
    const lines = hits.map((s, i) =>
      `${i + 1}. ${s.name} (slug: ${s.slug}) — ${VERDICT[s.verdict] || s.verdict}, ${fmtStars(s.stars)} GitHub stars\n   ${s.description || ""}`);
    return text(`SkillNest results for "${query}"${include_flagged ? "" : " (Low risk only)"}:\n\n${lines.join("\n")}\n\n` +
      "Call get_skill with a slug for the install command, what it runs on your machine and its scan findings. " +
      "The scan is automated pattern matching, not a security audit.");
  }),
);

server.registerTool(
  "get_skill",
  {
    title: "Get a skill's install command and safety scan",
    description:
      "Details for one skill on SkillNest by slug (from search_skills): what it does, GitHub repo, license, last commit, " +
      "safety scan result with the flagged behaviours and outside hosts, and the install commands.",
    inputSchema: { slug: z.string().regex(/^[a-z0-9][a-z0-9._-]*$/i).describe("Skill slug, e.g. 'humanizer'") },
    annotations: { readOnlyHint: true, openWorldHint: true },
  },
  safe(async ({ slug }) => {
    const s = await getJson(`skills/${encodeURIComponent(slug.toLowerCase())}.json`);
    if (!s) return text(`No skill with slug "${slug}" on SkillNest. Use search_skills to find the slug.`);
    const sf = s.safety || {};
    const out = [`${s.name} by ${s.author || "unknown"}`, s.description || ""];
    if (s.trigger_description) out.push(`When it triggers: ${s.trigger_description}`);
    out.push(`GitHub: ${s.repo_url} · ${fmtStars(s.stars)} stars · license ${s.license || "not stated"} · last commit ${s.last_commit || "unknown"}`);
    out.push("", `Safety scan: ${VERDICT[sf.verdict] || sf.verdict}${sf.scanned_at ? ` (scanned ${sf.scanned_at})` : ""}`);
    if (sf.verdict && sf.verdict !== "not_scanned") {
      out.push(`- ${sf.runs_code ? "Ships scripts that can run on your machine" : "Instructions only, no scripts"}`);
      if (sf.hooks) out.push("- Installs hooks that run automatically");
      if (sf.mcp) out.push("- Bundles an MCP server");
      for (const f of sf.flags || []) out.push(`- [${f.severity}] ${f.label}`);
      if ((sf.hosts || []).length) out.push(`- Talks to: ${sf.hosts.slice(0, 8).join(", ")}`);
    }
    const ins = s.install || {};
    out.push("", "Install (read the scan above first):");
    if (ins.plugin_marketplace) out.push(`- Claude Code plugin: ${ins.plugin_marketplace}`);
    if (ins.skills_cli) out.push(`- Any agent: ${ins.skills_cli}`);
    if (ins.claude_code) out.push(`- Copy the folder:\n${ins.claude_code}`);
    out.push("", `More: ${s.url || `${SITE}/tools/skill-safety-checker/?repo=${encodeURIComponent((s.repo_url || "").replace("https://github.com/", ""))}`}`);
    out.push("This is an automated pattern scan, not a security audit. It can miss things and can flag harmless code.");
    return text(out.join("\n"));
  }),
);

server.registerTool(
  "check_repo",
  {
    title: "Look up a GitHub repo on SkillNest",
    description:
      "Check whether a GitHub repository (owner/repo or a github.com URL) holds skills listed on SkillNest, and their safety scan results. " +
      "Use before installing a skill someone linked you to.",
    inputSchema: { repo: z.string().min(3).describe("owner/repo or https://github.com/owner/repo[/tree/branch/path]") },
    annotations: { readOnlyHint: true, openWorldHint: true },
  },
  safe(async ({ repo }) => {
    const m = repo.trim().match(/^(?:https?:\/\/github\.com\/)?([A-Za-z0-9_.-]+)\/([A-Za-z0-9_.-]+?)(?:\.git)?(?:\/tree\/[^/]+\/(.+?))?\/?$/);
    if (!m) return text(`"${repo}" is not a GitHub repository. Pass owner/repo or a github.com link.`);
    const key = `${m[1]}/${m[2]}`.toLowerCase();
    const data = await getJson("repos.json");
    const rows = data && data.repos ? data.repos[key] : null;
    const checker = `${SITE}/tools/skill-safety-checker/?repo=${encodeURIComponent(repo.trim())}`;
    if (!rows) {
      return text(`${key} is not listed on SkillNest. Scan it yourself in the browser before installing: ${checker}\n` +
        "Or, in Claude Code, the free vet-skill plugin checks it locally: /plugin marketplace add skillnest-dev/awesome-safe-claude-skills");
    }
    const lines = rows.map(([slug, verdict, hasPage, path, scanned, reasons]) =>
      `- ${slug}${path ? ` (${path})` : ""}: ${VERDICT[verdict] || verdict}${scanned ? `, scanned ${scanned}` : ""}` +
      `${(reasons || []).length ? `; flagged: ${reasons.join(", ")}` : ""}${hasPage ? ` — ${SITE}/skills/${slug}/` : ""}`);
    return text(`${key} on SkillNest:\n${lines.join("\n")}\n\nCall get_skill with a slug for install commands and details.`);
  }),
);

await server.connect(new StdioServerTransport());
