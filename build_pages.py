#!/usr/bin/env python3
"""Build the content of one SEO page per stock (Shopify metaobject type `rz_stock`, URL /pages/stocks/<ticker>).

Input:  data/stocks/*.json (from build.py)
Output: pages/pages.jsonl  - one JSON object per line: {"handle", "fields": {...}} ready for metaobjectUpsert
The text is written in Persian from the same numbers and checks the interactive tool uses,
so every page is unique, factual and indexable (it is rendered server-side by the theme).
"""
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'content'))
from industries_fa import IND_FA

import json, os, glob, re, datetime as dt
from collections import defaultdict

# A Latin word inside a Persian sentence flips the reading order around it, so every Latin run
# is wrapped in Unicode isolates (FSI … PDI): the run keeps its own direction and the Persian
# text around it stays right-to-left. Invisible characters, so they work in HTML and in Liquid.
_LAT = re.compile(r"[A-Za-z][A-Za-z0-9&+.\-'’]*(?:[ ][A-Za-z0-9][A-Za-z0-9&+.\-'’]*)*")


def iso(s):
    """Isolate Latin runs in Persian text so they do not break the right-to-left order."""
    if not s:
        return s
    def wrap(m):
        run = m.group(0)
        tail = ''
        while run and run[-1] in ".-'’":   # a full stop that ends the Persian sentence is not part of the name
            tail = run[-1] + tail
            run = run[:-1]
        return '⁨' + run + '⁩' + tail if run else m.group(0)
    return _LAT.sub(wrap, s)

ROOT = os.environ.get('GITHUB_WORKSPACE', os.getcwd())
SRC = os.path.join(ROOT, 'data', 'stocks')
PROF = os.path.join(ROOT, 'content', 'profiles')   # hand-written Persian company intros (content/build_profiles.py)


def about(t):
    """The company intro for the page, or None. Rivals 'Name|TICKER' become {n, t} (t only when the site covers it)."""
    try:
        p = json.load(open(os.path.join(PROF, t + '.json'), encoding='utf-8'))
    except Exception:
        return None
    rv = []
    for r in p.get('rivals') or []:
        n, _, rt = str(r).partition('|')
        rv.append({'n': n.strip(), 't': rt.strip() or None})
    return {'what': iso(p.get('what')), 'problem': iso(p.get('problem')), 'customers': iso(p.get('customers')),
            'money': [{'s': iso(m[0]), 'w': iso(m[1]) if len(m) > 1 else '', 'h': iso(m[2]) if len(m) > 2 else ''} for m in p.get('money') or []],
            'moat': iso(p.get('moat')), 'rivals': rv, 'risks': [iso(x) for x in p.get('risks') or []],
            # a written line quoting a figure (growth, margin, upside) goes stale; keep the qualitative ones
            'opportunities': [iso(x) for x in p.get('opportunities') or [] if not re.search(r'[0-9۰-۹٪%]', x)], 'watch': iso(p.get('watch')),
            'updated_fa': month_fa(p.get('updated')),
            # 21 Dec 2026: hand-written analysis and extra questions for single pages (content/profiles/<T>.json "deep": [[heading, paragraph]], "faq": [[q, a]])
            'deep': [{'h': iso(x[0]), 'p': iso(x[1])} for x in p.get('deep') or [] if len(x) == 2],
            'faq': [{'q': iso(x[0]), 'a': iso(x[1])} for x in p.get('faq') or [] if len(x) == 2],
            'deep_fa': month_fa(p.get('deep_updated')) if p.get('deep_updated') else None}


def trading_day(d):
    """The price is a close: never label it with a Saturday or Sunday (builds also run at weekends)."""
    try:
        x = dt.date.fromisoformat(str(d)[:10])
    except Exception:
        return d
    while x.weekday() >= 5:
        x -= dt.timedelta(days=1)
    return x.isoformat()


MONTHS = ['ژانویه', 'فوریه', 'مارس', 'آوریل', 'مه', 'ژوئن', 'ژوئیه', 'اوت', 'سپتامبر', 'اکتبر', 'نوامبر', 'دسامبر']


def month_fa(ym):
    """'2026-10' -> 'اکتبر ۲۰۲۶' (no Latin digits inside Persian text)."""
    try:
        y, m = str(ym).split('-')[:2]
        return MONTHS[int(m) - 1] + ' ' + str(int(y)).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
    except Exception:
        return None
OUT = os.path.join(ROOT, 'pages')


def _web(t):
    """Official company website (tools/websites.py, 30 Dec 2026); '' when unknown."""
    try:
        if os.path.join(ROOT, 'tools') not in _sys.path:
            _sys.path.append(os.path.join(ROOT, 'tools'))
        import websites
        return websites.url_for(ROOT, t)
    except Exception:
        return ''

FA_NAME = {
    'AAPL': 'اپل', 'MSFT': 'مایکروسافت', 'NVDA': 'انویدیا', 'AMZN': 'آمازون', 'GOOGL': 'آلفابت گوگل',
    'GOOG': 'آلفابت گوگل', 'META': 'متا', 'TSLA': 'تسلا', 'NFLX': 'نتفلیکس', 'AMD': 'ای‌ام‌دی',
    'INTC': 'اینتل', 'AVGO': 'برادکام', 'ORCL': 'اوراکل', 'CRM': 'سیلزفورس', 'ADBE': 'ادوبی', 'PLTR': 'پالانتیر',
    'MELI': 'مرکادولیبره', 'SE': 'سی لیمیتد', 'NKE': 'نایکی', 'MCD': 'مک‌دونالد', 'KO': 'کوکاکولا', 'PEP': 'پپسی‌کو',
    'JPM': 'جی‌پی مورگان', 'V': 'ویزا', 'MA': 'مسترکارت', 'BRK-B': 'برکشایر هاتاوی', 'BRK-A': 'برکشایر هاتاوی',
    'WMT': 'والمارت', 'COST': 'کاستکو', 'DIS': 'دیزنی', 'PYPL': 'پی‌پال', 'UBER': 'اوبر', 'ABNB': 'ایربی‌ان‌بی',
    'SBUX': 'استارباکس', 'BA': 'بوئینگ', 'XOM': 'اکسون موبیل', 'CVX': 'شورون', 'PFE': 'فایزر', 'JNJ': 'جانسون اند جانسون',
    'LLY': 'الی لیلی', 'NVO': 'نوو نوردیسک', 'UNH': 'یونایتدهلث', 'TSM': 'تی‌اس‌ام‌سی', 'ASML': 'ای‌اس‌ام‌ال',
    'QCOM': 'کوالکام', 'IBM': 'آی‌بی‌ام', 'CSCO': 'سیسکو', 'SHOP': 'شاپیفای', 'SPOT': 'اسپاتیفای', 'COIN': 'کوین‌بیس',
    'HOOD': 'رابین‌هود', 'SNOW': 'اسنوفلیک', 'MU': 'مایکرون', 'GS': 'گلدمن ساکس', 'BAC': 'بانک آو امریکا',
    'PG': 'پراکتر اند گمبل', 'HD': 'هوم دیپو', 'GE': 'جنرال الکتریک', 'F': 'فورد', 'GM': 'جنرال موتورز',
    'PODD': 'اینسولت', 'CNC': 'سنتین', 'AXP': 'امریکن اکسپرس', 'MRK': 'مرک', 'ABBV': 'اب‌وی', 'T': 'ای‌تی‌اند‌تی',
    'VZ': 'وریزون', 'TMUS': 'تی‌موبایل', 'CAT': 'کاترپیلار', 'LMT': 'لاکهید مارتین', 'RTX': 'آر‌تی‌ایکس',
}

# More Persian names (content/fa_names.json): shown small beside the English name and used in the search
# title/description, because people search "سهام لاکهید مارتین", not the ticker. FA_NAME above stays the
# short list whose Persian name replaces the English one in headings.
try:
    FA_ALT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content', 'fa_names.json')))
except Exception:
    FA_ALT = {}
FA_SECTOR = {
    'Technology': 'فناوری', 'Consumer Discretionary': 'کالاهای مصرفی غیرضروری', 'Industrials': 'صنعتی',
    'Health Care': 'سلامت و دارو', 'Finance': 'مالی', 'Telecommunications': 'مخابرات', 'Energy': 'انرژی',
    'Consumer Staples': 'کالاهای مصرفی ضروری', 'Basic Materials': 'مواد اولیه', 'Real Estate': 'املاک و مستغلات',
    'Utilities': 'خدمات عمومی', 'Miscellaneous': 'متفرقه',
}
AX = [('value', 'ارزش'), ('future', 'آینده'), ('past', 'گذشته'), ('health', 'سلامت مالی'), ('capital', 'بازگشت سرمایه')]
WHY = {
    'value': ['P/E کمتر از ۲۵', 'P/E کمتر از میانه‌ی صنعت', 'P/FCF کمتر از ۲۰', 'قیمت پایین‌تر از ارزش ذاتی (DCF با فرض متوسط)', 'PEG کمتر از ۱٫۵'],
    'future': ['رشد درآمد سال آخر بالای ۱۰٪', 'رشد سالانه‌ی درآمد ۳ ساله بالای ۱۰٪', 'حاشیه سود در حال بهبود', 'رشد سالانه‌ی جریان نقد آزاد ۳ ساله بالای ۱۰٪', 'سرمایه‌گذاری قوی در R&D یا رشد بالای ۲۰٪'],
    'past': ['رشد سالانه‌ی EPS ۵ ساله بالای ۱۰٪', 'رشد سالانه‌ی درآمد ۵ ساله بالای ۸٪', 'میانگین ROIC ۵ ساله بالای ۱۲٪', '۵ سال پیاپی سودده', 'ROE بالای ۱۵٪'],
    'health': ['نقد بیشتر از بدهی یا بدهی کم نسبت به حقوق صاحبان سهام', 'جریان نقد آزاد مثبت', 'پوشش بهره بالای ۵ برابر', 'بدهی کمتر از ۳ سال جریان نقد آزاد', 'بدهی‌ها کمتر از ۶۰٪ دارایی‌ها'],
    'capital': ['سود نقدی پرداخت می‌کنه', 'تعداد سهام در ۳ سال کم شده (بازخرید)', '۲۰ تا ۱۰۰٪ جریان نقد آزاد به سهامدار برگشته', '۳ سال پیاپی سود نقدی', 'پاداش سهامی کارکنان کمتر از ۵٪ درآمد'],
}
FD = str.maketrans('0123456789.-', '۰۱۲۳۴۵۶۷۸۹٫−')


def fa(x):
    return str(x).translate(FD)


def num(v, d=1):
    return None if v is None else round(float(v), d)


def pct(v, d=0):
    return None if v is None else fa(('%.' + str(d) + 'f') % (v * 100)) + '٪'


def big_fa(v):
    if v is None:
        return '—'
    a = abs(v)
    if a >= 1e12:
        return fa('%.2f' % (v / 1e12)) + ' هزار میلیارد دلار'
    if a >= 1e9:
        return fa('%.1f' % (v / 1e9)) + ' میلیارد دلار'
    return fa('%.0f' % (v / 1e6)) + ' میلیون دلار'


_NOTES = {}


def _fa_notes(kind):
    if kind not in _NOTES:
        out = {}
        base = os.path.join(os.environ.get('GITHUB_WORKSPACE', os.getcwd()), 'data', 'earnings_notes' if kind == 'earn' else 'movers', 'fa')
        for f in glob.glob(os.path.join(base, '*.json')):
            if f.endswith('index.json'):
                continue
            try:
                j = json.load(open(f, encoding='utf-8'))
            except Exception:
                continue
            lst = sorted(j.get('notes' if kind == 'earn' else 'moves') or [], key=lambda n: n.get('d') or '', reverse=True)
            if lst:
                out[j.get('t') or os.path.basename(f)[:-5]] = lst
        _NOTES[kind] = out
    return _NOTES[kind]


def _d_fa(s):
    try:
        y, m, d = (int(x) for x in str(s)[:10].split('-'))
        return fa(d) + ' ' + MONTHS_FA[m - 1] + ' ' + fa(y)
    except Exception:
        return ''


MONTHS_FA = ['ژانویه', 'فوریه', 'مارس', 'آوریل', 'مه', 'ژوئن', 'ژوئیه', 'اوت', 'سپتامبر', 'اکتبر', 'نوامبر', 'دسامبر']


def news_lines(t):
    """Dated lines for the top of the stock page: the last big moves and the latest quarterly report, newest first.
    Only items from the last 120 days, so an old headline never sits on top of the page."""
    cut = (dt.date.today() - dt.timedelta(days=120)).isoformat()
    items = []
    for m in (_fa_notes('move').get(t) or [])[:2]:
        if (m.get('d') or '') >= cut:
            items.append((m['d'], '📰 خبر %s: %s. %s' % (_d_fa(m['d']), m['headline'], m.get('summary') or '')))
    n = (_fa_notes('earn').get(t) or [None])[0]
    if n and (n.get('d') or '') >= cut:
        items.append((n['d'], '📊 آخرین گزارش فصلی (%s): %s. %s' % (_d_fa(n['d']), n['headline'], n.get('takeaway') or '')))
    return [x for _, x in sorted(items, reverse=True)]


def verdict(t):
    if t is None:
        return 'نامشخص'
    return 'عالی' if t >= 4 else 'خوب' if t >= 3.25 else 'متوسط' if t >= 2.5 else 'ضعیف'


def page(d, related):
    t = d['ticker']
    a, s, sc, ck = d['annual'], d.get('summary') or {}, d.get('scores') or {}, d.get('checks') or {}
    m, r, L = d.get('market') or {}, d.get('ratios') or {}, d['annual'][-1]
    nm_en = (d.get('name') or t).strip()
    nm = FA_NAME.get(t)
    fa2 = None if nm else FA_ALT.get(t)
    anyfa = nm or fa2
    label = (anyfa + ' (' + t + ')') if anyfa else (nm_en + ' (' + t + ')')
    sector_fa = FA_SECTOR.get(m.get('sector') or '', m.get('sector') or '')
    tot = sc.get('total')
    strengths, weaknesses = [], []
    for k, _ in AX:
        for i, ok in enumerate(ck.get(k) or []):
            (strengths if ok else weaknesses).append(WHY[k][i])

    # ---- text ----
    p1 = ('%s از شرکت‌های %sبورس آمریکاست%s. ' % (label, ('بخش ' + sector_fa + ' در ') if sector_fa else '',
          (' و ارزش بازارش حدود ' + big_fa(m.get('mcap')) + ' است') if m.get('mcap') else ''))
    _t = d.get('ttm') or {}
    if _t.get('revenue') and _t['revenue'] > 0 and _t.get('net_income') is not None and _t.get('end'):
        # the latest twelve months first; the fiscal year only when there is no TTM
        p1 += ('در ۱۲ ماه منتهی به %s درآمدش %s و سود خالصش %s بوده' % (month_fa(_t['end'][:7]) or fa(_t['end'][:7]), big_fa(_t['revenue']), big_fa(_t['net_income'])))
        p1 += ' که یعنی حاشیه سود خالص ' + pct(_t['net_income'] / _t['revenue'])
    else:
        p1 += ('در آخرین سال مالی (%s) درآمدش %s و سود خالصش %s بوده' % (fa(L['fy']), big_fa(L.get('revenue')), big_fa(L.get('net_income'))))
        if L.get('net_margin') is not None:
            p1 += ' که یعنی حاشیه سود خالص ' + pct(L['net_margin'])
    p1 += '.'
    if tot is not None:
        p2 = ('امتیاز کلی %s در تحلیل ما %s از ۵ است (%s). ' % (label, fa('%.1f' % tot), verdict(tot)))
        best = max(AX, key=lambda x: sc.get(x[0]) or -1)
        worst = min(AX, key=lambda x: 9 if sc.get(x[0]) is None else sc[x[0]])
        p2 += ('قوی‌ترین بخشش «%s» با %s از ۵ و ضعیف‌ترین بخشش «%s» با %s از ۵ است.' %
               (best[1], fa(sc.get(best[0])), worst[1], fa(sc.get(worst[0]))))
    else:
        p2 = 'برای این سهم داده‌ی کافی برای امتیازدهی کامل وجود ندارد.'
    bits = []
    if r.get('pe'):
        bits.append('P/E حدود ' + fa('%.1f' % r['pe']))
    if r.get('pfcf'):
        bits.append('P/FCF حدود ' + fa('%.1f' % r['pfcf']))
    if s.get('rev_cagr_5y') is not None:
        bits.append('رشد سالانه‌ی درآمد ۵ ساله ' + pct(s['rev_cagr_5y']))
    if s.get('roic_avg_5y') is not None:
        bits.append('میانگین ROIC ۵ ساله ' + pct(s['roic_avg_5y']))
    p3 = ('مهم‌ترین اعداد: ' + '، '.join(bits) + '.') if bits else ''
    if r.get('fair_mcap') and m.get('mcap'):
        g = r['fair_mcap'] / m['mcap'] - 1
        p3 += (' بر اساس DCF با فرض‌های متوسط، ارزش ذاتی تقریباً %s %s از قیمت فعلی است.' %
               (pct(abs(g)), 'بالاتر' if g >= 0 else 'پایین‌تر'))
    summary = '\n\n'.join(x for x in (p1, p2, p3) if x)
    # latest news on top (Nov 2026): the stock page is the one permanent, always-fresh page per company
    news = news_lines(t)
    if news:
        summary = '\n\n'.join(news) + '\n\n' + summary

    if anyfa:  # lead with the words people type: "سهام <نام فارسی>"
        title = 'سهام %s | تحلیل فارسی، امتیاز %s از ۵ و ارزش ذاتی' % (label, fa('%.1f' % tot) if tot is not None else '—')
    else:
        title = 'تحلیل سهام %s به فارسی | امتیاز %s از ۵، ارزش ذاتی و صورت‌های مالی' % (label, fa('%.1f' % tot) if tot is not None else '—')
    desc = ('تحلیل فارسی سهم %s: امتیاز %s از ۵ در ارزش، رشد، کارنامه، سلامت مالی و بازگشت سرمایه؛ P/E، جریان نقد آزاد، ارزش ذاتی DCF و صورت‌های مالی ۱۰ ساله از گزارش‌های رسمی SEC.'
            % (label, fa('%.1f' % tot) if tot is not None else '—'))

    hist = [{'fy': x['fy'], 'rev': x.get('revenue'), 'ni': x.get('net_income'), 'fcf': x.get('fcf'),
             'nm': num(x.get('net_margin'), 4), 'roic': num(x.get('roic'), 4)} for x in a[-6:]]
    data = {
        't': t, 'name': nm_en, 'fa': nm, 'fa2': fa2, 'sector': m.get('sector'), 'sector_fa': sector_fa, 'industry': m.get('industry'), 'industry_fa': IND_FA.get(m.get('industry') or ''),
        'price': m.get('price'), 'mcap': m.get('mcap'), 'as_of': trading_day(m.get('as_of')),
        'scores': {k: sc.get(k) for k, _ in AX}, 'total': tot, 'verdict': verdict(tot),
        'axes': [{'k': k, 'fa': f, 'v': sc.get(k)} for k, f in AX],
        'strengths': strengths[:8], 'weaknesses': weaknesses[:8],
        'ratios': {k: num(r.get(k), 2) for k in ('pe', 'pfcf', 'ps', 'pb', 'peg', 'ev_ebitda')},
        'yields': {k: num(r.get(k), 4) for k in ('div_yield', 'fcf_yield', 'shareholder_yield')},
        'fair_gap': num(r['fair_mcap'] / m['mcap'] - 1, 4) if (r.get('fair_mcap') and m.get('mcap')) else None,
        'growth': {k: num(s.get(k), 4) for k in ('rev_cagr_1y', 'rev_cagr_5y', 'eps_cagr_5y', 'fcf_cagr_3y', 'roic_avg_5y', 'net_margin_avg_5y')},
        'hist': hist, 'related': related, 'web': _web(t),
    }
    ab = about(t)
    try:   # 23 Dec 2026: the questions people search, answered with this company's numbers (qa_fa below)
        q_ = qa_fa(d, label, ab)
        if q_:
            data['qa'] = q_
    except Exception as ex:
        print('qa_fa: skip', t, ex)
    if ab:
        data['about'] = ab
        # the meta description leads with what the company does (what searchers ask first), then the numbers
        desc = ab['what'] + ' ' + desc
        if len(desc) > 300:
            desc = desc[:300].rsplit(' ', 1)[0] + '…'
    fields = {'ticker': t, 'name': nm_en, 'sector': sector_fa or '', 'seo_title': title[:255], 'seo_description': desc,
              'summary': summary, 'data': json.dumps(data, ensure_ascii=False, separators=(',', ':')),
              'updated': dt.date.today().isoformat()}
    if tot is not None:
        fields['score_total'] = str(tot)
    return {'handle': t.lower(), 'fields': fields}


def qa_fa(d, label, ab):
    """پرسش‌های سهام آنالیز برای هر سهم، از جمله شرکت‌های کوچک (۲۳ دسامبر ۲۰۲۶): درآمد سالانه، سود هر سهم، رشد،
    منبع درآمد، سودده بودن، گزارش بعدی، پیش‌بینی تحلیلگران و تعداد سهام. عددها از stock-data/tools/narr_facts.py
    (qa_facts) می‌آیند؛ انتخاب، ترتیب و متن پرسش‌ها مال همین سایت است."""
    if os.path.join(ROOT, 'tools') not in _sys.path:
        _sys.path.append(os.path.join(ROOT, 'tools'))
    import narr_facts as _NF
    F = _NF.facts(d, qa=(None, None))
    Q = F.get('qa') or {}
    lb = iso(label)
    A = {}

    def dl(v):   # dollars per share, Persian digits
        return fa('%.2f' % abs(v)) + ' دلار'

    def sdl(v):
        return ('منفی ' if v < 0 else '') + dl(v)

    def sm(y, end):
        return ('سال مالی %s' % fa(y)) if str(end or '')[5:7] == '12' else ('سال مالی منتهی به %s' % _d_fa(end))

    def sp(v, d_=1):
        return ('+' if v >= 0 else '−') + pct(abs(v), d_)

    def cnt(v):
        return (fa('%.2f' % (v / 1e9)) + ' میلیارد') if v >= 1e9 else (fa('%.1f' % (v / 1e6)) + ' میلیون')

    rv = Q.get('rev_fy') or []
    if Q.get('rev_ok') and rv:
        y, end, r1 = rv[-1][0], rv[-1][1], rv[-1][2]
        a = 'درآمد شرکت در %s به %s رسید' % (sm(y, end), big_fa(r1))
        if len(rv) == 2 and rv[0][2]:
            ch = r1 / rv[0][2] - 1
            a += '؛ یعنی %s %s نسبت به %s (%s)' % (pct(abs(ch), 1), 'رشد' if ch >= 0 else 'کاهش', sm(rv[0][0], rv[0][1]), big_fa(rv[0][2]))
        a += '.'
        if F.get('period') == 'ttm' and F.get('rev') and str(F.get('period_end') or '') > str(end or ''):
            a += ' در ۱۲ ماه منتهی به %s درآمد %s بوده است.' % (_d_fa(F['period_end']), big_fa(F['rev']))
        A['rev'] = ('درآمد سالانه‌ی %s چقدر است؟' % lb, a)
    fe = Q.get('eps_fy') or []
    if Q.get('eps_ttm') is not None or fe:
        a, v = [], Q.get('eps_ttm')
        same = bool(fe) and str(fe[-1][1]) == str(Q.get('eps_ttm_end'))
        if v is not None and not same:
            a.append(('در ۱۲ ماه منتهی به %s، سود رقیق‌شده‌ی هر سهم %s بوده است.' % (_d_fa(Q['eps_ttm_end']), dl(v))) if v >= 0 else
                     ('در ۱۲ ماه منتهی به %s، شرکت به ازای هر سهم %s زیان داده است.' % (_d_fa(Q['eps_ttm_end']), dl(v))))
        if len(fe) == 2:
            a.append('در %s، سود هر سهم %s بود، در برابر %s در %s.' % (sm(fe[1][0], fe[1][1]), sdl(fe[1][2]), sdl(fe[0][2]), sm(fe[0][0], fe[0][1])))
        elif fe:
            a.append('در %s، سود هر سهم %s بود.' % (sm(fe[0][0], fe[0][1]), sdl(fe[0][2])))
        if Q.get('eps_q'):
            a.append(('در آخرین فصل (منتهی به %s) این عدد %s بود%s.' if Q.get('eps_q_latest') else 'در فصل منتهی به %s این عدد %s بود%s.') % (
                _d_fa(Q['eps_q'][0]), sdl(Q['eps_q'][1]), ('، در برابر %s در همان فصل سال قبل' % sdl(Q['eps_q0'][1])) if Q.get('eps_q0') else ''))
        if Q.get('ttm_one_off'):
            a.append('سود ۱۲ ماهه به یک فصل قبلی تکیه دارد و هر سه فصل اخیر با زیان بسته شده‌اند.')
        if a:
            A['eps'] = ('سود هر سهم (%s) %s چقدر است؟' % (iso('EPS'), lb), ' '.join(a))
    g, gf, lq = Q.get('g1'), Q.get('gfy'), Q.get('lq') or {}
    if g is not None or gf is not None or lq.get('g') is not None:
        a, x = [], g if g is not None else gf
        if x is not None:
            a.append(('بله. ' if x >= 0.03 else 'تقریباً نه. ' if x >= -0.01 else 'نه. ') + (
                ('درآمد ۱۲ ماه اخیر %s %s از ۱۲ ماه قبل از آن است.' % (pct(abs(g), 1), 'بیشتر' if g >= 0 else 'کمتر')) if g is not None else
                ('درآمد %s %s %s از سال قبل بود.' % (sm(rv[-1][0], rv[-1][1]), pct(abs(gf), 1), 'بیشتر' if gf >= 0 else 'کمتر'))))
        if lq.get('g') is not None:
            a.append('در فصل منتهی به %s درآمد %s بود؛ %s نسبت به همان فصل سال قبل.' % (_d_fa(lq['end']), big_fa(lq['rev']), sp(lq['g'])))
        if Q.get('g3') is not None:
            a.append('میانگین رشد سه سال مالی اخیر %s در سال است.' % sp(Q['g3']))
        A['growth'] = ('آیا درآمد %s رشد می‌کند؟' % lb, ' '.join(a))
    rows = [m for m in ((ab or {}).get('money') or []) if m.get('s') and m.get('h') and not re.search(r'[0-9۰-۹].*(دلار|میلیون|میلیارد)', m.get('w') or '')]
    if rows:
        A['money'] = ('%s از کجا پول درمی‌آورد؟' % lb, 'ترکیب کسب‌وکار شرکت: %s.' % '؛ '.join(
            ('%s (%s): %s' % (m['s'], m['w'], m['h'].rstrip('.'))) if m.get('w') and m['w'] not in m['s'] else ('%s: %s' % (m['s'], m['h'].rstrip('.'))) for m in rows[:4]))
    if F.get('ni') is not None:
        if Q.get('ttm_one_off'):
            a = 'فقط روی کاغذ: ۱۲ ماه اخیر %s سود نشان می‌دهد، اما این سود از یک فصل قبلی آمده و هر سه فصل اخیر با زیان بسته شده‌اند.' % big_fa(F['ni'])
        elif F['ni'] >= 0 and F.get('nm') is not None:
            a = 'بله؛ حاشیه‌ی سود خالص در دوره‌ی اخیر %s بوده است' % pct(F['nm'], 1)
        elif F['ni'] >= 0:
            a = 'بله؛ سود خالص دوره‌ی اخیر %s بوده است' % big_fa(F['ni'])
        else:
            a = 'نه؛ شرکت در دوره‌ی اخیر %s زیان داده است' % big_fa(-F['ni'])
        if not Q.get('ttm_one_off'):
            if F.get('profit_years') is not None and F.get('years'):
                a += ('؛ در %s سال از %s سالی که دنبال می‌کنیم سودده بوده است.' % (fa(F['profit_years']), fa(F['years']))) if F['profit_years'] else \
                     ('؛ در هیچ‌کدام از %s سالی که دنبال می‌کنیم سودده نبوده است.' % fa(F['years']))
            else:
                a += '.'
        A['profit'] = ('آیا %s سودده است؟' % lb, a)
    if Q.get('next'):
        A['next'] = ('گزارش مالی بعدی %s کی منتشر می‌شود؟' % lb, ('طبق تقویم گزارش‌ها، %s.' % _d_fa(Q['next'])) if Q.get('next_exact') else
                     ('حدود %s، بر اساس روال همیشگی شرکت؛ تاریخ هنوز قطعی نشده است.' % _d_fa(Q['next'])))
    elif Q.get('last_annual'):
        A['next'] = ('گزارش مالی بعدی %s کی منتشر می‌شود؟' % lb, 'گزارش بعدی، گزارش سالانه است و هنوز تاریخی برایش اعلام نشده. سال گذشته شرکت گزارش سالانه‌ی سال مالی %s را در %s به کمیسیون بورس آمریکا (%s) تحویل داد.' % (
                     fa(Q['last_annual'][0]), _d_fa(Q['last_annual'][1]), iso('SEC')))
    es = Q.get('est')
    if es:
        bits = []
        if es.get('e0') is not None:
            bits.append(('سود %s به ازای هر سهم' % dl(es['e0'])) if es['e0'] >= 0 else ('زیان %s به ازای هر سهم' % dl(es['e0'])))
        if es.get('r0') and es['r0'] >= 1e6:
            bits.append('درآمد %s' % big_fa(es['r0']))
        if bits:
            a = 'برای سال مالی منتهی به %s، میانگین پیش‌بینی %s تحلیلگر در داده‌های ما %s است.' % (_d_fa(es['fy0']), fa(es['n']), ' و '.join(bits))
            if es.get('e1') is not None and es.get('fy1'):
                a += ' برای سال بعد از آن، میانگین پیش‌بینی %s به ازای هر سهم است.' % sdl(es['e1'])
            a += ' تحلیلگران معمولاً عددهای تعدیل‌شده را پیش‌بینی می‌کنند که ممکن است با نتایج رسمی فرق داشته باشد.'
            A['est'] = ('تحلیلگران برای %s چه پیش‌بینی می‌کنند؟' % lb, a)
    if Q.get('shares') and F.get('price') and F.get('mcap'):
        a = 'حدود %s سهم؛ با قیمت %s برای هر سهم، ارزش بازار شرکت %s می‌شود.' % (cnt(Q['shares']), dl(F['price']), big_fa(F['mcap']))
        if Q.get('sh3') is not None and abs(Q['sh3']) >= 0.03:
            a += ' تعداد سهام رقیق‌شده نسبت به سه سال مالی پیش %s %s یافته است%s.' % (pct(abs(Q['sh3'])), 'افزایش' if Q['sh3'] > 0 else 'کاهش',
                                                                                    '، یعنی سهم هر سهامدار کوچک‌تر شده' if Q['sh3'] > 0 else '، به لطف بازخرید سهام')
        A['shares'] = ('%s چند سهم دارد؟' % lb, a)
    return [{'q': q, 'a': a} for q, a in (A[k] for k in ('rev', 'eps', 'growth', 'money', 'profit', 'next', 'est', 'shares') if k in A)]


# ---- recent listings without a first annual report (22 Dec 2026) ----
# data/newlist/<T>.json (build.py) holds quarterly figures for companies that have no data/stocks file yet. Until today
# the Persian site had no page for them at all (SpaceX, Anthropic, Bending Spoons). They get a reduced page: price,
# quarterly results, cash and debt, no score and no fair value. The theme renders it with snippets/rz-stock-newlist.
try:
    NL_FA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content', 'newlist_fa.json'), encoding='utf-8'))
except Exception:
    NL_FA = {}


def usd_s(v, d=1):
    """$780M / $29.1B: for left-to-right cells (tables, figures)."""
    if v is None:
        return '—'
    a, sg = abs(v), ('-' if v < 0 else '')
    if a >= 1e12:
        return sg + '$%.2fT' % (a / 1e12)
    if a >= 1e9:
        return sg + ('$%.' + str(d) + 'fB') % (a / 1e9)
    return sg + '$%.0fM' % (a / 1e6)


def _profit_fa(v):
    """سود خالص ۹۰ میلیون دلار / زیان خالص ۳۸ میلیون دلار."""
    return ('سود خالص ' if v >= 0 else 'زیان خالص ') + big_fa(abs(v))


def _nl_quarters(nl):
    """Quarter rows; a missing quarter is worked out from a year-to-date figure (first half minus the second quarter)."""
    q = {x['end']: dict(x) for x in nl.get('q') or [] if x.get('end')}
    for y in nl.get('ytd') or []:
        last = q.get(y.get('end'))
        if not last or not last.get('start'):
            continue
        end = (dt.date.fromisoformat(last['start']) - dt.timedelta(days=1)).isoformat()
        span = (dt.date.fromisoformat(end) - dt.date.fromisoformat(y['start'])).days
        if 80 <= span <= 100 and end not in q and y.get('revenue') is not None and last.get('revenue') is not None:
            row = {'start': y['start'], 'end': end, 'derived': True}
            for k in ('revenue', 'op_income', 'net_income'):
                if y.get(k) is not None and last.get(k) is not None:
                    row[k] = y[k] - last[k]
            q[end] = row
    return [q[k] for k in sorted(q)]


def newlist_page(nl):
    t = nl['ticker']
    info = NL_FA.get(t) or {}
    m = nl.get('market') or {}
    nm_en = re.sub(r'\s+', ' ', (nl.get('name') or t)).strip()
    nm = info.get('fa')
    label = (nm + ' (' + t + ')') if nm else (nm_en + ' (' + t + ')')
    sector_fa = FA_SECTOR.get(m.get('sector') or '', m.get('sector') or '')
    price, mcap = m.get('price'), nl.get('mcap') or m.get('mcap')
    Q = _nl_quarters(nl)
    last = Q[-1]
    day = lambda a, b: abs(abs((dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days) - 365) <= 10
    ya = next((x for x in Q if day(x['end'], last['end'])), None)
    yoy = (last['revenue'] / ya['revenue'] - 1) if (ya and ya.get('revenue') and last.get('revenue')) else None
    ytd = sorted(nl.get('ytd') or [], key=lambda x: (x['end'], x['start']))
    cur = ytd[-1] if ytd else None
    span = lambda y: (dt.date.fromisoformat(y['end']) - dt.date.fromisoformat(y['start'])).days
    prev = next((y for y in ytd if cur and day(y['end'], cur['end']) and abs(span(y) - span(cur)) <= 10), None)
    inst = nl.get('inst') or {}
    cash, debt = (inst.get('cash') or [None, None]), (inst.get('debt') or [None, None])
    form = nl.get('annual_form') or '10-K'
    qm = lambda e_: month_fa(e_[:7]) or fa(e_[:7])

    note = ('%s تازه وارد بورس آمریکا شده و هنوز اولین گزارش سالانه‌اش (%s) را منتشر نکرده است. امتیاز، ارزش ذاتی و تاریخچه‌ی ۱۰ ساله '
            'بعد از انتشار آن گزارش به این صفحه اضافه می‌شود. اعداد این صفحه از گزارش‌های فصلی و امیدنامه‌ی خود شرکت است.' % (label, form))
    ps = []
    if last.get('revenue') is not None:
        p = 'در آخرین فصل (منتهی به %s) درآمد %s %s بود' % (qm(last['end']), label, big_fa(last['revenue']))
        if last.get('net_income') is not None:
            p += ' و شرکت %s ثبت کرد' % _profit_fa(last['net_income'])
        p += '.'
        if yoy is not None:
            p += ' درآمد نسبت به همان فصل سال قبل %s %s.' % (pct(abs(yoy)), 'بیشتر شد' if yoy >= 0 else 'کمتر شد')
        ps.append(p)
    if cur and prev and cur.get('revenue') and prev.get('revenue'):
        months = round(span(cur) / 30.4)
        p = ('در %s ماه اول سال %s درآمد شرکت %s بود، در برابر %s در مدت مشابه سال قبل.' % (fa(months), fa(cur['end'][:4]), big_fa(cur['revenue']), big_fa(prev['revenue'])))
        if cur.get('net_income') is not None:
            p += ' نتیجه‌ی این دوره %s بود.' % _profit_fa(cur['net_income'])
        if cur.get('cfo') is not None and cur.get('capex') is not None:
            p += ' جریان نقد عملیاتی %s و هزینه‌ی سرمایه‌ای %s بود.' % (big_fa(cur['cfo']), big_fa(cur['capex']))
        ps.append(p)
    if cash[1] is not None and debt[1] is not None:
        ps.append('در پایان %s شرکت %s نقد و %s بدهی داشت.' % (qm(cash[0]), big_fa(cash[1]), big_fa(debt[1])))
    if info.get('extra'):
        ps.append(info['extra'])
    summary = '\n\n'.join(iso(x) for x in ps)

    kpis = [{'k': 'ارزش بازار', 'v': usd_s(mcap), 'id': 'rzx-m'}]
    if info.get('ipo_price'):
        kpis.append({'k': 'قیمت عرضه‌ی اولیه', 'v': '$%.2f' % info['ipo_price']})
    if last.get('revenue') is not None:
        kpis.append({'k': 'درآمد آخرین فصل', 'v': usd_s(last['revenue'])})
    if yoy is not None:
        kpis.append({'k': 'رشد درآمد نسبت به سال قبل', 'v': '%+.1f%%' % (yoy * 100)})
    if last.get('net_income') is not None:
        kpis.append({'k': 'سود خالص آخرین فصل', 'v': usd_s(last['net_income'])})
    # one box for cash and debt: six boxes fill the row on a desktop and make three even rows on a phone (seven left one alone)
    if cash[1] is not None and debt[1] is not None:
        kpis.append({'k': 'نقد / بدهی', 'v': usd_s(cash[1]) + ' / ' + usd_s(debt[1])})
    elif cash[1] is not None:
        kpis.append({'k': 'نقد', 'v': usd_s(cash[1])})
    elif debt[1] is not None:
        kpis.append({'k': 'بدهی', 'v': usd_s(debt[1])})
    rows = [{'q': qm(x['end']) + ('*' if x.get('derived') else ''), 'rev': usd_s(x.get('revenue')), 'op': usd_s(x.get('op_income')), 'ni': usd_s(x.get('net_income')),
             'eps': ('%s$%.2f' % ('-' if x['eps'] < 0 else '', abs(x['eps']))) if x.get('eps') is not None else '—'} for x in reversed(Q)]
    listed = info.get('listed')
    ex = info.get('exchange')
    faq = [('آیا سهام %s در بورس آمریکا معامله می‌شود؟' % label,
            'بله. این سهم با نماد %s%s%s معامله می‌شود.' % (t, (' در ' + ex) if ex else ' در بورس آمریکا', (' از ' + _d_fa(listed)) if listed else ''))]
    if info.get('ipo_price'):
        faq.append(('قیمت عرضه‌ی اولیه‌ی %s چقدر بود؟' % label, 'هر سهم در عرضه‌ی اولیه %s دلار قیمت‌گذاری شد.' % fa('%.2f' % info['ipo_price'])))
    if last.get('net_income') is not None:
        faq.append(('آیا %s سودده است؟' % label, 'در آخرین فصل (منتهی به %s) شرکت %s ثبت کرد.' % (qm(last['end']), _profit_fa(last['net_income']))))
    faq.append(('چرا این صفحه امتیاز و ارزش ذاتی ندارد؟',
                'چون شرکت هنوز اولین گزارش سالانه‌اش (%s) را منتشر نکرده است. تحلیل کامل بعد از انتشار آن گزارش اضافه می‌شود.' % form))

    title = 'سهام %s | قیمت، نتایج فصلی و ارزش بازار' % label
    desc = ('سهم %s در بورس آمریکا: قیمت، ارزش بازار، درآمد و سود هر فصل از گزارش‌های رسمی شرکت، و نقد و بدهی.' % label)
    if info.get('about'):
        desc = info['about'].split('. ')[0].rstrip('.') + '. ' + desc
        if len(desc) > 300:
            desc = desc[:300].rsplit(' ', 1)[0] + '…'
    # iso() starts a Latin run at a letter, so "20-F" would be split after the digits: keep the form name in one run
    _form = lambda x: x.replace(form[:-1] + '\u2068' + form[-1] + '\u2069', '\u2068' + form + '\u2069')
    data = {'t': t, 'name': nm_en, 'fa': nm, 'newlist': True, 'sector': m.get('sector'), 'sector_fa': sector_fa,
            'industry': m.get('industry'), 'industry_fa': IND_FA.get(m.get('industry') or ''),
            'price': price, 'mcap': mcap, 'as_of': trading_day(m['px_date']) if m.get('px_date') else '',
            'listed_fa': (('در %s از %s' % (ex or 'بورس آمریکا', _d_fa(listed))) if listed else 'عرضه‌ی تازه'),
            'note': _form(iso(note)), 'kpis': kpis, 'rows': rows, 'derived': any(x.get('derived') for x in Q),
            'about_text': iso(info.get('about')) if info.get('about') else None,
            'faq': [{'q': iso(q_), 'a': _form(iso(a_))} for q_, a_ in faq]}
    fields = {'ticker': t, 'name': nm_en, 'sector': sector_fa or '', 'seo_title': iso(title)[:255], 'seo_description': iso(desc),
              'summary': summary, 'data': json.dumps(data, ensure_ascii=False, separators=(',', ':')),
              'updated': dt.date.today().isoformat()}
    return {'handle': t.lower(), 'fields': fields}


def main():
    docs = []
    for f in sorted(glob.glob(os.path.join(SRC, '*.json'))):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if not d.get('annual') or not (d.get('market') or {}).get('mcap'):
            continue  # pages only for listed stocks with a market value
        docs.append(d)
    by_ind = defaultdict(list)
    for d in docs:
        by_ind[(d['market'].get('industry') or d['market'].get('sector') or '')].append(d)
    os.makedirs(OUT, exist_ok=True)
    n = 0
    with open(os.path.join(OUT, 'pages.jsonl'), 'w') as out:
        for d in docs:
            peers = sorted((x for x in by_ind[(d['market'].get('industry') or d['market'].get('sector') or '')] if x['ticker'] != d['ticker']),
                           key=lambda x: -(x['market'].get('mcap') or 0))[:6]
            related = [{'t': x['ticker'], 'n': FA_NAME.get(x['ticker']) or x.get('name'), 's': (x.get('scores') or {}).get('total')} for x in peers]
            out.write(json.dumps(page(d, related), ensure_ascii=False) + '\n')
            n += 1
        # recent listings (reduced page); one bad file must never stop the stock pages
        have, nn = {d['ticker'] for d in docs}, 0
        for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'newlist', '*.json'))):
            try:
                nl = json.load(open(f, encoding='utf-8'))
                nl.setdefault('ticker', os.path.basename(f)[:-5])
                if nl['ticker'] in have:
                    continue
                line = json.dumps(newlist_page(nl), ensure_ascii=False)
            except Exception as ex:
                print('newlist page skipped', f, repr(ex)[:200])
                continue
            out.write(line + '\n')
            nn += 1
        print('new-listing pages', nn)
    print('pages', n)


if __name__ == '__main__':
    main()
