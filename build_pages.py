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
        'hist': hist, 'related': related,
    }
    ab = about(t)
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
    print('pages', n)


if __name__ == '__main__':
    main()
