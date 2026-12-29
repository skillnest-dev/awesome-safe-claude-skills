"""IndexNow on every deploy (Bing, Yandex, Seznam, Naver, Yep; DuckDuckGo and Copilot read Bing).

Google does not use IndexNow. For Google keep using Search Console "Request indexing".

  python3 scripts/indexnow_auto.py prepare HOST KEY   # after build, BEFORE deploy
  python3 scripts/indexnow_auto.py submit  HOST KEY   # AFTER deploy

prepare: hashes the readable content (title, description, visible text) of every URL in
dist/sitemap*.xml into dist/indexnow-hashes.json, downloads the previous file from the live
site, and keeps only URLs that are new, changed or removed (removed = 301/404 now).
First run (no live file yet): every sitemap URL. submit: checks the key file is live, then
sends the list. Never fails the deploy.
"""
import hashlib, html, json, pathlib, re, sys, urllib.request

import os
DIST = pathlib.Path(os.environ.get("INDEXNOW_DIST", "dist"))
PENDING = pathlib.Path(".indexnow-pending.json")
UA = {"User-Agent": "indexnow-auto/1.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def sitemap_urls():
    urls = set()
    for sm in DIST.glob("sitemap*.xml"):
        urls |= {u for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm.read_text()) if not u.endswith(".xml")}
    return sorted(urls)


def page_file(url):
    path = re.sub(r"^https?://[^/]+", "", url).split("?")[0].strip("/")
    f = DIST / path / "index.html" if path else DIST / "index.html"
    if not f.exists() and (DIST / path).is_file():
        f = DIST / path
    return f


def fingerprint(f):
    s = f.read_text("utf-8", "replace")
    title = " ".join(re.findall(r"<title[^>]*>(.*?)</title>", s, re.S))
    desc = " ".join(re.findall(r'<meta name="description" content="([^"]*)"', s))
    body = re.sub(r"<(script|style|noscript|svg)\b.*?</\1>", " ", s, flags=re.S | re.I)
    m = re.search(r"<main\b.*?</main>", body, re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", m.group(0) if m else body)
    text = re.sub(r"\s+", " ", html.unescape(f"{title} | {desc} | {text}")).strip()
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def write_hashes():
    now = {}
    for u in sitemap_urls():
        f = page_file(u)
        if f.exists():
            now[u] = fingerprint(f)
    (DIST / "indexnow-hashes.json").write_text(json.dumps(now, separators=(",", ":")))
    return now


def prepare(host):
    now = write_hashes()
    try:
        old = json.loads(get(f"https://{host}/indexnow-hashes.json"))
    except Exception as e:
        print(f"IndexNow: no previous hashes on the live site ({e}); first run sends every sitemap URL")
        old = {}
    changed = [u for u, h in now.items() if old.get(u) != h]
    removed = [u for u in old if u not in now]
    PENDING.write_text(json.dumps(changed + removed))
    print(f"IndexNow: {len(now)} sitemap URLs, {len(changed)} new or changed, {len(removed)} removed")


def submit(host, key):
    urls = json.loads(PENDING.read_text()) if PENDING.exists() else []
    if not urls:
        print("IndexNow: nothing changed, nothing sent")
        return
    try:
        live = get(f"https://{host}/{key}.txt").strip()
        if live != key:
            print(f"IndexNow: key file on the live site does not match ({live[:40]!r}); not sending")
            return
    except Exception as e:
        print(f"IndexNow: key file not reachable ({e}); not sending")
        return
    for i in range(0, len(urls), 10000):
        body = json.dumps({"host": host, "key": key, "keyLocation": f"https://{host}/{key}.txt",
                           "urlList": urls[i:i + 10000]}).encode()
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                     headers={**UA, "Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"IndexNow: sent {len(urls[i:i + 10000])} URLs, HTTP {r.status}")
        except urllib.error.HTTPError as e:
            print(f"IndexNow: HTTP {e.code} {e.reason} (200/202 = accepted; 403 = key not valid; 422 = URL not on host; 429 = too many)")
        except Exception as e:
            print(f"IndexNow: ping failed ({e})")
    for u in urls[:15]:
        print("  ", u)


if __name__ == "__main__":
    try:
        cmd = sys.argv[1]
        if cmd == "hashes":
            print(f"IndexNow: wrote hashes for {len(write_hashes())} URLs")
        elif cmd == "wait":  # wait until the live site serves this build's hashes (Cloudflare Pages deploys on its own)
            import time
            want = (DIST / "indexnow-hashes.json").read_text()
            for _ in range(40):
                try:
                    if get(f"https://{sys.argv[2]}/indexnow-hashes.json").strip() == want.strip():
                        print("IndexNow: live site has this build"); break
                except Exception:
                    pass
                time.sleep(20)
            else:
                print("IndexNow: live site did not update within ~13 min; sending anyway")
        else:
            host = sys.argv[2]
            prepare(host) if cmd == "prepare" else submit(host, sys.argv[3])
    except Exception as e:  # never fail a deploy over IndexNow
        print(f"IndexNow: skipped ({e})")
