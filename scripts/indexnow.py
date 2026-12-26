#!/usr/bin/env python3
"""Submit skillnest.dev URLs to IndexNow (Bing, Yandex, Seznam, Naver and others share it).

Usage:
  python scripts/indexnow.py                 # every URL in the live sitemap
  python scripts/indexnow.py /skills/looper/ /tag/seo/   # only these paths
Standard library only. The key file must be live at https://skillnest.dev/<KEY>.txt.
"""
import json
import re
import sys
import urllib.request

SITE = "https://skillnest.dev"
KEY = "e33b9eaee844da66f9e785d5f65d9cbe"


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "skillnest-indexnow/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def sitemap_urls() -> list[str]:
    urls, index = [], get(f"{SITE}/sitemap.xml")
    for sm in re.findall(r"<loc>([^<]+\.xml)</loc>", index) or [f"{SITE}/sitemap.xml"]:
        urls += [u for u in re.findall(r"<loc>([^<]+)</loc>", get(sm)) if not u.endswith(".xml")]
    return sorted(set(urls))


def main() -> int:
    urls = [SITE + p if p.startswith("/") else p for p in sys.argv[1:]] or sitemap_urls()
    body = json.dumps({"host": "skillnest.dev", "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt",
                       "urlList": urls[:10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: submitted {len(urls)} URLs, HTTP {r.status} (200/202 = accepted)")
            return 0
    except urllib.error.HTTPError as e:
        print(f"IndexNow: HTTP {e.code} {e.reason}: {e.read()[:300]!r}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
