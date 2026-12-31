// /compare/* : the old skill-vs-skill pages are gone for good (Dec 2026). A few have a real equivalent and
// keep a 301 there; every other one answers 410 Gone. Redirecting them to the /best/ hub made Google treat
// them as soft 404s, and a 410 also tells Googlebot to come back less often.
const MOVED = {
  "/compare/browser-use-vs-awesome-claude-skills/": "/skills/browser-use/",
  "/compare/claude-code-game-studios-vs-awesome-agent-skills/": "/best/game-dev/",
  "/compare/graphify-vs-oh-my-openagent/": "/skills/graphify/",
  "/compare/ppt-master-vs-ai-agent-book/": "/best/presentations/",
  "/compare/deeptutor-vs-reverse-skill/": "/skills/deeptutor/",
  "/compare/pixelfx-vs-godogen/": "/skills/pixelfx/",
  "/compare/ui-ux-pro-max-skill-vs-hallmark/": "/skills/ui-ux-pro-max-skill/",
  "/compare/ui-ux-pro-max-skill-vs-open-design/": "/skills/ui-ux-pro-max-skill/",
};

const GONE = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>This comparison was removed · SkillNest.dev</title>
<style>body{font:16px/1.6 system-ui,sans-serif;background:#0b0f17;color:#e5e7eb;max-width:640px;margin:60px auto;padding:0 20px}a{color:#7dd3fc}</style></head>
<body><h1>This comparison page was removed</h1>
<p>Side-by-side skill comparisons are no longer published. The skills are still listed:</p>
<p><a href="/best/">Best Claude Code skills by task</a> · <a href="/">Search all skills</a></p></body></html>`;

export async function onRequest({ request }) {
  const url = new URL(request.url);
  let path = url.pathname;
  if (!path.endsWith("/")) path += "/";
  const to = MOVED[path];
  if (to) return new Response(null, { status: 301, headers: { Location: to } });
  return new Response(GONE, {
    status: 410,
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=86400", "X-Robots-Tag": "noindex" },
  });
}
