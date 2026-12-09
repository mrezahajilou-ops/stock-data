"""Post-build safety net for the language sites (Dec 2026): internal links that point at a page the build did not
produce. Articles written for one site and adapted for another kept the source site's stock path (/acciones/nvda/
on the German, Turkish and Japanese sites, /acoes/aapl/ on the Italian, French and Indonesian ones), preview articles
that were later dropped stayed linked, and the shareholder-yield tool linked share classes without a page.

1. A stock link with another site's stock folder is moved to this site's folder when that page exists.
2. Any other internal link whose target does not exist becomes plain text (no 404 for visitors or crawlers).
Only <a href="/..."> anchors are touched; assets, feeds and external links are left alone.
"""
import os
import re

STOCK_DIRS = ("acciones", "acoes", "aktien", "stocks", "actions", "azioni", "saham", "co-phieu", "hisseler")
_A = re.compile(r'<a href="(/[^"#?]*)"([^>]*)>(.*?)</a>', re.S)
_SKIP = ("/assets/", "/cdn-cgi/", "/api/")


def _exists(out, path):
    p = os.path.join(out, path.strip("/"))
    return path == "/" or os.path.isfile(p) or os.path.isfile(os.path.join(p, "index.html"))


def run(out, stock_dir):
    moved = unlinked = 0
    cache = {}

    def ok(path):
        if path not in cache:
            cache[path] = _exists(out, path)
        return cache[path]

    for dp, _, fs in os.walk(out):
        for f in fs:
            if not f.endswith(".html"):
                continue
            fp = os.path.join(dp, f)
            h = open(fp, encoding="utf-8").read()

            def rep(m):
                nonlocal moved, unlinked
                href, attrs, text = m.group(1), m.group(2), m.group(3)
                if href.startswith(_SKIP) or ok(href):
                    return m.group(0)
                parts = href.strip("/").split("/")
                if parts and parts[0] in STOCK_DIRS and parts[0] != stock_dir:
                    alt = "/" + "/".join([stock_dir] + parts[1:]) + ("/" if href.endswith("/") else "")
                    if ok(alt):
                        moved += 1
                        return '<a href="%s"%s>%s</a>' % (alt, attrs, text)
                unlinked += 1
                return text

            h2 = _A.sub(rep, h)
            if h2 != h:
                open(fp, "w", encoding="utf-8").write(h2)
    print("link_repair: %d stock links moved to /%s/, %d dead links unlinked" % (moved, stock_dir, unlinked))
    return moved, unlinked
