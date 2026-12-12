"""Pull MCP servers from the official MCP Registry and work out the Claude Code install command.

Writes data/mcp.json: a list of servers (latest active version only) with description, repo,
GitHub stars, transport, required environment variables and a ready `claude mcp add` command.

Usage: GH_TOKEN=... python scripts/mcp_registry.py [--max-stars-lookups N]
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "mcp.json"
REG = "https://registry.modelcontextprotocol.io/v0.1/servers"
UA = {"User-Agent": "skillnest.dev mcp sync (+https://skillnest.dev)"}


def get_json(url: str, headers: dict | None = None):
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={**UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < 2:
                time.sleep(min(int(e.headers.get("Retry-After") or 5), 20))
                continue
            return None
        except Exception:
            time.sleep(2)
    return None


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:80] or "server"


def shq(v: str) -> str:
    return v if re.fullmatch(r"[A-Za-z0-9_@%+=:,./-]+", v) else "'" + v.replace("'", "'\\''") + "'"


def install(server: dict, short: str) -> dict:
    """Pick the best way to run the server and build the Claude Code command."""
    remotes = server.get("remotes") or []
    pkgs = server.get("packages") or []
    for p in pkgs:
        kind = p.get("registryType")
        ident = p.get("identifier") or ""
        if not ident or (p.get("transport") or {}).get("type", "stdio") != "stdio":
            continue
        envs = [e for e in (p.get("environmentVariables") or []) if e.get("name")]
        req = [e for e in envs if e.get("isRequired")]
        env_flags = " ".join(f"--env {e['name']}=YOUR_{e['name'].upper()}" if e.get("isSecret") else f"--env {e['name']}=<value>" for e in req)
        if kind == "npm":
            run = f"npx -y {shq(ident)}"
        elif kind == "pypi":
            run = f"uvx {shq(ident)}"
        elif kind == "oci":
            run = f"docker run -i --rm {shq(ident)}"
        else:
            continue
        cmd = "claude mcp add " + (env_flags + " " if env_flags else "") + f"{short} -- {run}"
        cfg = {"command": run.split(" ")[0], "args": run.split(" ")[1:]}
        if req:
            cfg["env"] = {e["name"]: "" for e in req}
        return {"kind": kind, "transport": "stdio", "package": ident, "command": cmd, "config": cfg,
                "env": [{"name": e["name"], "required": bool(e.get("isRequired")), "secret": bool(e.get("isSecret")),
                         "description": (e.get("description") or "")[:200], "default": e.get("default")} for e in envs][:25],
                "has_args": bool(p.get("packageArguments"))}
    for r in remotes:
        url = r.get("url") or ""
        if not url.startswith("https://") or "{" in url:
            continue
        t = "sse" if r.get("type") == "sse" else "http"
        headers = [h.get("name") for h in (r.get("headers") or []) if h.get("name")]
        hflags = " ".join(f'--header "{h}: <value>"' for h in headers)
        cmd = f"claude mcp add --transport {t} " + (hflags + " " if hflags else "") + f"{short} {url}"
        return {"kind": "remote", "transport": t, "url": url, "command": cmd,
                "config": {"type": t, "url": url}, "env": [], "headers": headers, "has_args": False}
    return {}


def main() -> int:
    max_stars = int(sys.argv[sys.argv.index("--max-stars-lookups") + 1]) if "--max-stars-lookups" in sys.argv else 3000
    prev = {s["name"]: s for s in json.loads(OUT.read_text(encoding="utf-8"))} if OUT.exists() else {}

    latest: dict[str, dict] = {}
    cursor, pages = None, 0
    while pages < 400:
        url = REG + "?limit=100" + (f"&cursor={urllib.parse.quote(cursor)}" if cursor else "")
        data = get_json(url)
        if not data:
            break
        for item in data.get("servers") or []:
            meta = (item.get("_meta") or {}).get("io.modelcontextprotocol.registry/official") or {}
            srv = item.get("server") or {}
            if meta.get("status") == "active" and meta.get("isLatest") and srv.get("name"):
                srv["_updated"] = (meta.get("updatedAt") or "")[:10]
                latest[srv["name"]] = srv
        cursor = (data.get("metadata") or {}).get("nextCursor")
        pages += 1
        if not cursor:
            break
        time.sleep(0.2)
    print(f"[mcp] {len(latest)} active servers from {pages} pages")
    if len(latest) < 100:
        print("[mcp] registry fetch looks incomplete, keeping previous data")
        return 0

    tok = os.environ.get("GH_TOKEN", "").strip()
    gh_headers = {"Authorization": f"Bearer {tok}"} if tok else None
    star_cache: dict[str, int] = {}
    for s in prev.values():
        if s.get("repo_key") and s.get("stars") is not None:
            star_cache[s["repo_key"]] = s["stars"]

    out, seen_slugs, lookups = [], set(), 0
    t0 = time.time()
    for name, srv in sorted(latest.items()):
        repo_url = ((srv.get("repository") or {}).get("url") or "").rstrip("/").removesuffix(".git")
        m = re.search(r"github\.com/([^/]+)/([^/#?]+)", repo_url)
        repo_key = f"{m.group(1)}/{m.group(2)}".lower() if m else ""
        if repo_key and repo_key not in star_cache and lookups < max_stars and time.time() - t0 < 15 * 60:
            info = get_json(f"https://api.github.com/repos/{repo_key}", gh_headers)
            lookups += 1
            star_cache[repo_key] = int((info or {}).get("stargazers_count") or 0)
        short = slugify(name.split("/")[-1])[:40]
        if short in ("mcp", "server", "mcp-server"):
            short = slugify(name.split("/")[0].split(".")[-1] + "-" + short)[:40]
        slug = short if short not in seen_slugs else slugify(name)
        if slug in seen_slugs:
            continue
        seen_slugs.add(slug)
        inst = install(srv, short)
        if not inst:
            continue
        out.append({
            "slug": slug, "name": name, "title": (srv.get("title") or "").strip()[:120],
            "description": (srv.get("description") or "").strip()[:400], "version": srv.get("version") or "",
            "website": srv.get("websiteUrl") or "", "repo_url": repo_url,
            "subfolder": (srv.get("repository") or {}).get("subfolder") or "",
            "repo_key": repo_key, "stars": star_cache.get(repo_key), "updated": srv.get("_updated"),
            "install": inst,
        })
    print(f"[mcp] {len(out)} servers with an install command ({lookups} star lookups)")
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
