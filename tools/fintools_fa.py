#!/usr/bin/env python3
"""Farsi calculators for sahamanaliz.com (Shopify). Writes, into OUT:
  fa-<page handle>.html  the body of each tool page (hub + 10 tools), loaded by the theme template page.fintools.liquid
  assets/...              the data the tools read in the browser (monthly prices, dividend picker, CPI per country, search)
Published to the data branch "fatools" by .github/workflows/fatools.yml; the pages load it from raw.githubusercontent.com.
Usage: fintools_fa.py <stock-data dir> <out dir>"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fintools

RAW = "https://raw.githubusercontent.com/mrezahajilou-ops/stock-data/fatools"
SEC = {'Technology': 'تکنولوژی', 'Health Care': 'سلامت', 'Finance': 'مالی', 'Industrials': 'صنعتی', 'Energy': 'انرژی',
       'Utilities': 'خدمات عمومی', 'Consumer Discretionary': 'کالاهای غیرضروری', 'Consumer Staples': 'کالاهای ضروری',
       'Real Estate': 'املاک', 'Basic Materials': 'مواد اولیه', 'Telecommunications': 'مخابرات', 'Miscellaneous': 'سایر'}


def main(sd, out):
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    srch = []
    for f in glob.glob(os.path.join(sd, "data", "stocks", "*.json")):
        try:
            s = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        mc = (s.get("market") or {}).get("mcap") or 0
        if s.get("ticker") and s.get("name") and mc:
            srch.append((mc, {"t": s["ticker"], "n": s["name"]}))
    json.dump([x for _, x in sorted(srch, key=lambda x: -x[0])], open(os.path.join(out, "assets", "search.json"), "w"), separators=(",", ":"))
    bodies = {}

    def shell(u, t, d, body, feature="", seo="", schema=None):
        return body

    def write(u, body):
        bodies[u] = body

    r = fintools.build(sd, out, "fa", "", None, shell, write, "https://sahamanaliz.com", "/pages/return-calculator",
                       lambda t: "/pages/stock#" + t.upper(), search=RAW + "/assets/search.json",
                       sector_label=lambda s: SEC.get(s, s), assets_base=RAW)
    L = r["L"]
    meta = {}
    for u, b in bodies.items():
        h = u.rsplit("/", 1)[-1]
        open(os.path.join(out, "fa-%s.html" % h), "w", encoding="utf-8").write(b)
    for k in fintools.KEYS:
        meta[L["url_" + k].rsplit("/", 1)[-1]] = {"name": L["n_" + k], "title": L["t_" + k], "desc": L["m_" + k]}
    meta[L["url_hub"].rsplit("/", 1)[-1]] = {"name": L["home_card"], "title": L["hub_title"], "desc": L["hub_desc"]}
    json.dump(meta, open(os.path.join(out, "fa-pages.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("fintools_fa:", len(bodies), "pages")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
