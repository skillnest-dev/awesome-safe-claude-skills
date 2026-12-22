// Starts the server over stdio and calls every tool against the live SkillNest API.
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import assert from "node:assert/strict";

const client = new Client({ name: "test", version: "1.0.0" });
await client.connect(new StdioClientTransport({ command: "node", args: ["index.js"], env: { ...process.env } }));
const call = async (name, args) => (await client.callTool({ name, arguments: args })).content[0].text;
let n = 0;
const ok = (cond, msg, extra = "") => { assert.ok(cond, msg + (extra ? `\n${extra}` : "")); console.log("PASS", msg); n++; };

const tools = (await client.listTools()).tools.map((t) => t.name).sort();
ok(JSON.stringify(tools) === JSON.stringify(["check_repo", "get_skill", "search_skills"]), "lists 3 tools");
ok((await client.listTools()).tools.every((t) => t.annotations && t.annotations.readOnlyHint), "all tools are marked read-only");

let r = await call("search_skills", { query: "humanize ai writing" });
ok(/Humanizer/.test(r) && /Low risk/.test(r) && !/Review first|High risk/.test(r), "search returns Low-risk humanizer skills only", r.slice(0, 400));
r = await call("search_skills", { query: "superpowers", include_flagged: true, limit: 3 });
ok(/Superpowers/.test(r) && /Review first/.test(r), "include_flagged returns flagged skills with their label", r.slice(0, 300));
r = await call("search_skills", { query: "zzqqxxnonexistent" });
ok(/No Low-risk skills/.test(r), "no match explains what to do");

r = await call("get_skill", { slug: "humanizer" });
ok(/blader\/humanizer/.test(r) && /git clone/.test(r) && /Safety scan: Low risk/.test(r), "get_skill gives repo, install and scan", r.slice(0, 500));
r = await call("get_skill", { slug: "obra-superpowers-not-a-slug" });
ok(/No skill with slug/.test(r), "unknown slug is handled");

r = await call("check_repo", { repo: "https://github.com/obra/superpowers" });
ok(/Review first/.test(r) && /hooks/.test(r), "check_repo by URL shows verdict and reasons", r);
r = await call("check_repo", { repo: "openai/skills" });
ok(/not listed/.test(r) && /skill-safety-checker/.test(r), "unlisted repo points to the checker");
r = await call("check_repo", { repo: "not a repo" });
ok(/not a GitHub repository/.test(r), "bad input is handled");

// Offline: the tool answers with a readable error instead of crashing.
const off = new Client({ name: "test-offline", version: "1.0.0" });
await off.connect(new StdioClientTransport({ command: "node", args: ["index.js"], env: { ...process.env, SKILLNEST_API: "https://127.0.0.1:9/api" } }));
const res = await off.callTool({ name: "search_skills", arguments: { query: "slides" } });
ok(res.isError && /Could not reach SkillNest/.test(res.content[0].text), "offline gives a readable error", res.content[0].text);
await off.close();

await client.close();
console.log(`\n${n}/${n} passed`);
