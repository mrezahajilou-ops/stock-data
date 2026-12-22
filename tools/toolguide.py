"""Guides under the financial calculators (15 Dec 2026, SEO plan: 'bring each financial service higher on Google').

The calculators ranked for nothing: 150-250 words each, no FAQ, no worked example. The pages that win these searches
(Omni, DQYDJ, NerdWallet, small niche sites) put the calculator on top and a full guide under it: how to use it, the
formula, a worked example with real numbers, how to read the result, limits, FAQ, methodology and a last-updated line.

guide(sd, lang, key, ctx) -> (html, [json-ld]) or ("", []) when content/toolguide/<lang>.json has no entry for the tool,
so a language without a translation simply keeps its page as it is. Example numbers are computed here from the same
data the calculators use (CPI, the 30-year mortgage rate, Coca-Cola's dividend and price), so they move with the data.
"""
import datetime as dt
import html as H
import json
import os

KEYS = ["sret", "div", "ci", "inf", "sy", "mtg", "fire", "avg", "cgt", "goal"]


def _load(sd, lang):
    p = os.path.join(sd, "content", "toolguide", lang + ".json")
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None


def _num(v, dec, loc):
    s = f"{v:,.{dec}f}"
    lg = loc.split("-")[0]
    if lg in ("de", "it", "id", "vi", "tr", "pt", "es"):
        s = s.replace(",", "\0").replace(".", ",").replace("\0", ".")
    elif lg == "fr":
        s = s.replace(",", " ").replace(".", ",")
    elif lg == "fa":   # Persian digits and separators, as sahamanaliz.com's own usd() writes them (22 Dec 2026)
        s = s.translate(str.maketrans("0123456789,.", "۰۱۲۳۴۵۶۷۸۹٬٫"))
    return s


MONTHS_FA = "ژانویه فوریه مارس آوریل مه ژوئن ژوئیه اوت سپتامبر اکتبر نوامبر دسامبر".split()
MONTHS_DE = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
MONTHS_ES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
MONTHS_EN = "January February March April May June July August September October November December".split()
MONTHS_PT = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
MONTHS_FR = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
MONTHS_IT = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
MONTHS_ID = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()
MONTHS_AR = "يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر".split()
MONTHS_TR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()


def _d(s, loc, day=True):
    """'2026-12-10' -> 'December 10, 2026' in English; other languages keep the ISO form their guide text expects."""
    try:
        y, m = int(s[:4]), int(s[5:7])
        if loc.startswith("en"):
            return ("%s %d, %d" % (MONTHS_EN[m - 1], int(s[8:10]), y)) if day and len(s) >= 10 else "%s %d" % (MONTHS_EN[m - 1], y)
        if loc.startswith("de"):
            mn = MONTHS_DE[m - 1]
            return ("%d. %s %d" % (int(s[8:10]), mn, y)) if day and len(s) >= 10 else "%s %d" % (mn, y)
        if loc.startswith("es"):
            mn = MONTHS_ES[m - 1]
            return ("%d de %s de %d" % (int(s[8:10]), mn, y)) if day and len(s) >= 10 else "%s de %d" % (mn, y)
        if loc.startswith("pt"):
            mn = MONTHS_PT[m - 1]
            return ("%d de %s de %d" % (int(s[8:10]), mn, y)) if day and len(s) >= 10 else "%s de %d" % (mn, y)
        if loc.startswith("fr"):
            mn = MONTHS_FR[m - 1]
            dd = int(s[8:10]) if len(s) >= 10 else 0
            return ("%s %s %d" % ("1er" if dd == 1 else str(dd), mn, y)) if day and dd else "%s %d" % (mn, y)
        if loc.startswith("it"):
            mn = MONTHS_IT[m - 1]
            dd = int(s[8:10]) if len(s) >= 10 else 0
            return ("%s %s %d" % ("1º" if dd == 1 else str(dd), mn, y)) if day and dd else "%s %d" % (mn, y)
        if loc.startswith("id"):
            mn = MONTHS_ID[m - 1]
            return ("%d %s %d" % (int(s[8:10]), mn, y)) if day and len(s) >= 10 else "%s %d" % (mn, y)
        if loc.startswith("vi"):   # ngày 18 tháng 12 năm 2026 / tháng 12 năm 2026
            return ("ngày %d tháng %d năm %d" % (int(s[8:10]), m, y)) if day and len(s) >= 10 else "tháng %d năm %d" % (m, y)
        if loc.startswith("ko"):   # 2026년 12월 20일 / 2026년 12월
            return ("%d년 %d월 %d일" % (y, m, int(s[8:10]))) if day and len(s) >= 10 else "%d년 %d월" % (y, m)
        if loc.startswith("ja"):   # 2026年12月17日 / 2026年12月
            return ("%d年%d月%d日" % (y, m, int(s[8:10]))) if day and len(s) >= 10 else "%d年%d月" % (y, m)
        if loc.startswith("fa"):   # ۲۲ دسامبر ۲۰۲۶ / نوامبر ۲۰۲۶ (Gregorian, Persian digits, as Intl fa-u-ca-gregory writes it)
            fd = lambda x: str(x).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
            mn = MONTHS_FA[m - 1]
            return ("%s %s %s" % (fd(int(s[8:10])), mn, fd(y))) if day and len(s) >= 10 else "%s %s" % (mn, fd(y))
        if loc.startswith("ar"):   # 21 ديسمبر 2026 / ديسمبر 2026 (Gregorian month names as saqrmarkets.com writes them)
            mn = MONTHS_AR[m - 1]
            return ("%d %s %d" % (int(s[8:10]), mn, y)) if day and len(s) >= 10 else "%s %d" % (mn, y)
        if loc.startswith("tr"):
            mn = MONTHS_TR[m - 1]
            return ("%d %s %d" % (int(s[8:10]), mn, y)) if day and len(s) >= 10 else "%s %d" % (mn, y)
    except Exception:
        pass
    return s


def examples(sd, ctx, loc):
    """Numbers for the worked examples, formatted for the site's locale. Amounts are US dollars."""
    out = {}
    # Turkish (17 Dec 2026): amount first and the percent sign in front, as borsakartal.com's numloc writes them
    # ("93,25 $", "%2,61"); "$93,25" would be split by numloc into "93 $,25"
    # Vietnamese (18 Dec 2026): "93,25 USD" as cophieudaibang.com's numloc writes amounts; "$93,25" would be split into "93 USD,25".
    # Indonesian keeps "$93,25": sahamelang.com's numloc turns it into "US$93,25" and leaves local thousands (10.000) alone.
    # Arabic (21 Dec 2026): "93.25 دولار", the way saqrmarkets.com writes amounts in its own text (no Latin "$" in the guide)
    money = lambda v, d=0: ("$" + _num(v, d, loc) if loc.split("-")[0] in ("en", "ja", "ko", "pt", "es", "id", "fa")
                            else _num(v, d, loc) + ("\u00a0USD" if loc.startswith("vi") else "\u00a0دولار" if loc.startswith("ar") else "\u00a0$"))
    pct = lambda v, d=2: ("%" + _num(v * 100, d, loc)) if loc.startswith("tr") else _num(v * 100, d, loc) + ("\u00a0%" if loc.split("-")[0] in ("de", "fr") else "٪" if loc.startswith("fa") else "%")
    num = lambda v, d=0: _num(v, d, loc)
    # mortgage: $400,000 home, 20% down, 30 years at the latest US 30-year rate
    r30 = float(ctx["mr"]["r30"]); L0 = 320000.0; r = r30 / 1200; n = 360
    pay = L0 * r / (1 - (1 + r) ** -n)
    out.update(mtg_rate=num(r30, 2) + ("\u00a0%" if loc.split("-")[0] in ("de", "fr") else "%"), mtg_date=_d(ctx["mr"].get("d", ""), loc), mtg_pay=money(pay, 2), mtg_int=money(pay * n - L0), mtg_tot=money(pay * n))
    # compound interest: $10,000 + $500 a month, 7% a year compounded monthly, 20 years
    P, Mo, i, m = 10000.0, 500.0, 0.07 / 12, 240
    fv = P * (1 + i) ** m + Mo * ((1 + i) ** m - 1) / i
    out.update(ci_fv=money(fv), ci_in=money(P + Mo * m), ci_gain=money(fv - P - Mo * m))
    # inflation: $100 in January 2000 -> latest CPI month
    cp = dict((a, b) for a, b in ctx["cpi"])
    last_m, last_v = ctx["cpi"][-1]
    if "2000-01" in cp:
        out.update(inf_val=money(100 * last_v / cp["2000-01"], 2), inf_pct=pct(last_v / cp["2000-01"] - 1, 1), inf_last=_d(last_m, loc, day=False))
    # dividend income: Coca-Cola, $10,000 at the latest price and trailing dividend per share
    try:
        k = json.load(open(os.path.join(sd, "data", "stocks", "KO.json"), encoding="utf-8"))
        px, dps = float(k["market"]["price"]), float(k["ttm"]["dps"])
        sh = 10000 / px
        out.update(div_px=money(px, 2), div_dps=money(dps, 2), div_yld=pct(dps / px), div_sh=num(sh, 0), div_inc=money(sh * dps, 2),
                   div_mo=money(sh * dps / 12, 2), div_asof=_d(str(k["market"].get("as_of", ""))[:10], loc))
    except Exception:
        pass
    # retirement: $40,000 a year of spending, 4% rule
    out.update(fire_spend=money(40000), fire_need=money(1000000))
    # savings goal: $20,000 in 3 years at 4% a year, monthly deposits
    i, m = 0.04 / 12, 36
    out.update(goal_mo=money(20000 * i / ((1 + i) ** m - 1), 2), goal_mo0=money(20000 / 36, 2))
    # average cost: the calculator's own default buys
    buys = [(50, 182.40), (30, 141.10), (20, 118.75)]
    sh = sum(s for s, _ in buys); cost = sum(s * p for s, p in buys)
    out.update(avg_cost=money(cost, 2), avg_avg=money(cost / sh, 2))
    # capital gains: single filer, $60,000 salary, $20,000 gain, 2026 federal rules (fintools.TAX['s'])
    out.update(cgt_lt=money(2167.50, 2), cgt_st=money(3750), cgt_lt_eff=pct(2167.50 / 20000, 1), cgt_st_eff=pct(3750 / 20000, 1))
    return out


def guide(sd, lang, key, ctx, L, site):
    C = _load(sd, lang)
    if not C or key not in C:
        return "", []
    g = C[key]
    loc = L.get("_loc", "en-US")
    ex = examples(sd, ctx, loc)

    def f(s):
        try:
            return s.format(**ex)
        except (KeyError, IndexError):
            return ""   # a number this example needs is missing today: drop the sentence rather than print a gap
    e = lambda s: H.escape(s, quote=False)
    parts = []
    parts.append('<h2>%s</h2><ol>%s</ol>' % (e(C["_how"]), "".join("<li>%s</li>" % f(x) for x in g["how"])))
    if g.get("formula"):
        parts.append('<h2>%s</h2><p class="fx">%s</p>%s' % (e(C["_formula"]), g["formula"], "".join("<p>%s</p>" % f(x) for x in g.get("formula_p", []))))
    exs = [f(x) for x in g.get("example", [])]
    if exs and all(exs):
        parts.append('<h2>%s</h2>%s' % (e(C["_example"]), "".join("<p>%s</p>" % x for x in exs)))
    if g.get("read"):
        parts.append('<h2>%s</h2><ul>%s</ul>' % (e(C["_read"]), "".join("<li>%s</li>" % f(x) for x in g["read"])))
    if g.get("limits"):
        parts.append('<h2>%s</h2><ul>%s</ul>' % (e(C["_limits"]), "".join("<li>%s</li>" % f(x) for x in g["limits"])))
    faq = [(q, f(a)) for q, a in g.get("faq", [])]
    faq = [(q, a) for q, a in faq if a]
    if faq:
        parts.append('<h2>%s</h2>%s' % (e(C["_faq"]), "".join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), a) for q, a in faq)))
    rel = [k for k in g.get("related", []) if ("url_" + k) in L]
    if rel:
        parts.append('<h2>%s</h2><p class="rel">%s</p>' % (e(C["_related"]), " · ".join('<a href="%s">%s</a>' % (L["url_" + k], e(L["n_" + k])) for k in rel)))
    parts.append('<p class="upd">%s</p>' % C["_updated"].replace("{date}", _d(dt.date.today().isoformat(), loc)))
    css = ('<style>#rzr .tg{max-width:860px;margin:26px auto 0;line-height:1.65}#rzr .tg h2{font-size:20px;margin:26px 0 8px}'
           '#rzr .tg .fx{font-family:ui-monospace,Menlo,monospace;background:var(--card2,rgba(127,127,127,.08));padding:10px 12px;border-radius:10px;overflow-x:auto}'
           '#rzr .tg details{border-top:1px solid var(--line,rgba(127,127,127,.25));padding:10px 0}#rzr .tg summary{cursor:pointer;font-weight:700}'
           '#rzr .tg .upd{color:var(--mut);font-size:13px;margin-top:22px}#rzr .tg ol li,#rzr .tg ul li{margin:4px 0}</style>')
    htm = css + '<section class="tg">%s</section>' % "".join(parts)
    ld = []
    if faq:
        import re
        strip = lambda s: re.sub(r"<[^>]+>", "", s)
        ld.append({"@context": "https://schema.org", "@type": "FAQPage",
                   "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faq]})
    ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": C.get("_home", "Home"), "item": site + "/"},
        {"@type": "ListItem", "position": 2, "name": L.get("home_card", "Tools"), "item": site + L["url_hub"]},
        {"@type": "ListItem", "position": 3, "name": L["n_" + key], "item": site + L["url_" + key]}]})
    return htm, ld
