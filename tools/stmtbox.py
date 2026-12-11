"""Financial-statements tab box for every stock site (Dec 2026 SEO upgrade, live from 15 Dec with branch seo-1215).

Search Console (10 Dec): "<company> income statement / balance sheet / cash flow" tabs sit at positions 40-90. Page one
(stockanalysis, macrotrends, wsj) states where the figures come from, shows multi-year growth and adds scores such as
Piotroski and Altman. This module adds, from our own data (data/stocks/<T>.json, annual records):

1. a source line: the 10-K (20-F for foreign filers) the latest fiscal year comes from, period end and filing date
2. a 5-year trend: compound annual growth of revenue, net income and free cash flow
3. Piotroski F-score (9 standard tests, latest year vs the year before, each shown passed/failed) and Altman Z-score
   (original 1968 formula for listed companies; not shown for sector Finance or Real Estate), each with a formula note

    import stmtbox
    doc = stmtbox.apply(url, doc, lang, sd, seg)     # in each site's write(), next to divhist.apply

Inserted before the FAQ block via page_extra.insert, with two FAQ answers. Pages without enough data are unchanged.
"""
import datetime as dt
import json
import os
import re

import page_extra

try:
    import divhist
except Exception:
    divhist = None

FINSEG = {'financials', 'estados-financieros', 'demonstracoes-financeiras', 'finanzberichte', 'bilanci', 'etats-financiers',
          'laporan-keuangan', 'bao-cao-tai-chinh', 'bilanco', 'estados-financeiros'}
_TAB = re.compile(r'^/[a-z-]+/([a-z0-9.\-]+)/([a-z-]+)/$')

T = {
 'en': dict(h='Source, 5-year trend and financial health scores',
            src='From {nm}’s {form} for fiscal {fy} (period ended {end}, filed {filed}).',
            src_nf='Latest fiscal year {fy} (period ended {end}) from {nm}’s published annual results; earlier years from its {form} filings.',
            trend='5-year trend', m='Measure', g='Per year', rev='Revenue', ni='Net income', fcf='Free cash flow', nm_='not meaningful',
            f_h='Piotroski F-score', f_v='{s}/9', f_vp='{s} of {m} tests',
            f_note='One point for each test met in fiscal {fy} compared with fiscal {fy0}. A score of 8–9 is usually read as strong, 0–2 as weak. Tests marked — cannot be computed from the filings (for example banks report no gross profit).',
            tests=['Net income positive', 'Operating cash flow positive', 'Return on assets higher than a year earlier',
                   'Operating cash flow above net income', 'Debt to assets lower than a year earlier',
                   'Current ratio higher than a year earlier', 'No increase in diluted share count',
                   'Gross margin higher than a year earlier', 'Asset turnover (sales/assets) higher than a year earlier'],
            z_h='Altman Z-score', zones=('safe zone (above 2.99)', 'grey zone (1.81–2.99)', 'distress zone (below 1.81)'),
            z_note='Z = 1.2 × working capital/assets + 1.4 × retained earnings/assets + 3.3 × operating income/assets + 0.6 × market value/liabilities + 1.0 × sales/assets (Altman’s original formula for listed companies), with fiscal {fy} figures and today’s market value.',
            z_skip='No Altman Z-score here: the formula was built for industrial companies and misreads the balance sheets of banks, insurers and real estate companies.',
            q_f='What is {nm}’s Piotroski F-score?', a_f='{s} out of 9 for fiscal {fy} against fiscal {fy0}.',
            a_fp='{s} of the {m} tests that can be computed from its filings are met for fiscal {fy} against fiscal {fy0}.',
            q_z='What is {nm}’s Altman Z-score?', a_z='{z}, in the {zone}, using fiscal {fy} figures and today’s market value.',
            k10='10-K', f20='20-F', yes='✓', no='✗'),
}
try:
    from stmtbox_i18n import T as _TI
    T.update(_TI)
except Exception:
    pass

_COMMA = {'de', 'es', 'pt', 'it', 'fr', 'tr', 'id', 'vi'}


def _num(v, d, lang):
    s = ('%.' + str(d) + 'f') % v
    return s.replace('.', ',') if lang in _COMMA else s


def _pct(v, lang):
    s = _num(abs(v) * 100, 1, lang)
    sg = '+' if v >= 0 else '−'
    if lang == 'tr':
        return sg + '%' + s
    if lang in ('de', 'fr'):
        return sg + s + ' %'
    return sg + s + '%'


def _money(v, lang):
    if v is None:
        return '—'
    sg = '−' if v < 0 else ''
    a = abs(v)
    if lang in ('ja', 'ko'):
        u1, u2, cur = ('億', '万', 'ドル') if lang == 'ja' else ('억', '만', ' 달러')
        return sg + ('{:,.0f}{}{}'.format(a / 1e8, u1, cur) if a >= 1e8 else '{:,.0f}{}{}'.format(a / 1e4, u2, cur))
    big = a >= 1e9
    x = _num(a / (1e9 if big else 1e6), 1 if big else 0, lang)
    pat = {'en': ('${}B', '${}M'), 'de': ('{} Mrd. $', '{} Mio. $'), 'fr': ('{} Md$', '{} M$'), 'es': ('{} mil M$', '{} M$'),
           'it': ('{} mld $', '{} mln $'), 'pt': ('US$ {} bi', 'US$ {} mi'), 'tr': ('{} milyar $', '{} milyon $'),
           'id': ('US${} miliar', 'US${} juta'), 'vi': ('{} tỷ USD', '{} triệu USD')}.get(lang, ('${}B', '${}M'))
    return sg + pat[0 if big else 1].format(x)


def _date(s, lang):
    try:
        d = dt.date.fromisoformat(str(s)[:10])
    except Exception:
        return str(s or '—')
    if divhist:
        try:
            return divhist._date(d, lang)
        except Exception:
            pass
    return d.strftime('%b %-d, %Y')


def _g(r, k):
    v = r.get(k)
    return v if isinstance(v, (int, float)) else None


def _div(a, b):
    return a / b if (a is not None and b) else None


def piotroski(c, p):
    """Nine tests on the latest (c) and previous (p) annual records. Returns list of True/False/None."""
    ni, cfo, ta = _g(c, 'net_income'), _g(c, 'cfo'), _g(c, 'assets')
    ni0, ta0 = _g(p, 'net_income'), _g(p, 'assets')
    roa, roa0 = _div(ni, ta), _div(ni0, ta0)
    lev, lev0 = _div(_g(c, 'debt'), ta), _div(_g(p, 'debt'), ta0)
    cr, cr0 = _div(_g(c, 'current_assets'), _g(c, 'current_liabilities')), _div(_g(p, 'current_assets'), _g(p, 'current_liabilities'))
    sh, sh0 = _g(c, 'shares_diluted'), _g(p, 'shares_diluted')
    gm, gm0 = _div(_g(c, 'gross_profit'), _g(c, 'revenue')), _div(_g(p, 'gross_profit'), _g(p, 'revenue'))
    at, at0 = _div(_g(c, 'revenue'), ta), _div(_g(p, 'revenue'), ta0)
    cmp = lambda x, y, up=True: (None if (x is None or y is None) else (x > y if up else x < y))
    return [None if ni is None else ni > 0,
            None if cfo is None else cfo > 0,
            cmp(roa, roa0),
            None if (cfo is None or ni is None) else cfo > ni,
            cmp(lev, lev0, up=False),
            cmp(cr, cr0),
            None if (sh is None or sh0 is None) else sh <= sh0,
            cmp(gm, gm0),
            cmp(at, at0)]


def altman(c, mcap):
    ta, tl = _g(c, 'assets'), _g(c, 'liabilities')
    wc = (_g(c, 'current_assets') - _g(c, 'current_liabilities')) if (_g(c, 'current_assets') is not None and _g(c, 'current_liabilities') is not None) else None
    re_, ebit, sales = _g(c, 'retained'), _g(c, 'op_income'), _g(c, 'revenue')
    if None in (ta, tl, wc, re_, ebit, sales) or not mcap or ta <= 0 or tl <= 0:
        return None
    return 1.2 * wc / ta + 1.4 * re_ / ta + 3.3 * ebit / ta + 0.6 * mcap / tl + 1.0 * sales / ta


def cagr(a, k, n=5):
    if len(a) <= n:
        return None, None, None
    x, y = _g(a[-1 - n], k), _g(a[-1], k)
    if x is None or y is None:
        return x, y, None
    if x <= 0 or y <= 0:
        return x, y, 'nm'
    return x, y, (y / x) ** (1 / n) - 1


def block(d, nm, lang='en'):
    w = T.get(lang) or T['en']
    a = [r for r in (d.get('annual') or []) if _g(r, 'revenue')]
    if len(a) < 2:
        return None
    c, p = a[-1], a[-2]
    form = w['f20'] if d.get('foreign') else w['k10']
    # source line: the latest record; a year added from published results (no SEC filing yet) says so
    if c.get('filed'):
        src = w['src'].format(nm=nm, form=form, fy=c.get('fy'), end=_date(c.get('fy_end'), lang), filed=_date(c.get('filed'), lang))
    else:
        src = w['src_nf'].format(nm=nm, form=form, fy=c.get('fy'), end=_date(c.get('fy_end'), lang))
    # 5-year trend
    rows = []
    for k in ('revenue', 'net_income', 'fcf'):
        x, y, g = cagr(a, k)
        if x is None and y is None:
            continue
        gv = _pct(g, lang) if isinstance(g, float) else w['nm_'] if g == 'nm' else '—'
        rows.append('<tr><th>%s</th><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            w[{'revenue': 'rev', 'net_income': 'ni', 'fcf': 'fcf'}[k]], _money(x, lang), _money(y, lang), gv))
    trend = ''
    if rows and len(a) > 5:
        trend = ('<h3>%s</h3><div class="tw"><table><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>'
                 % (w['trend'], w['m'], a[-6].get('fy'), c.get('fy'), w['g'], ''.join(rows)))
    # Piotroski
    res = piotroski(c, p)
    m = sum(1 for x in res if x is not None)
    s = sum(1 for x in res if x)
    fhtml, qa = '', []
    if m >= 6:
        fv = w['f_v'].format(s=s) if m == 9 else w['f_vp'].format(s=s, m=m)
        lis = ''.join('<li>%s %s</li>' % (w['yes'] if x else (w['no'] if x is False else '—'), lab) for x, lab in zip(res, w['tests']))
        fhtml = '<h3>%s%s%s</h3><ul class="chk">%s</ul><p class="note">%s</p>' % (w['f_h'], w.get('colon', ': '), fv, lis, w['f_note'].format(fy=c.get('fy'), fy0=p.get('fy')))
        qa.append((w['q_f'].format(nm=nm), (w['a_f'].format(s=s, fy=c.get('fy'), fy0=p.get('fy')) if m == 9 else
                                           w['a_fp'].format(s=s, m=m, fy=c.get('fy'), fy0=p.get('fy')))))
    # Altman (not for financials / real estate)
    sector = ((d.get('market') or {}).get('sector') or '')
    zhtml = ''
    if sector in ('Finance', 'Real Estate'):
        zhtml = '<p class="note">%s</p>' % w['z_skip']
    else:
        z = altman(c, (d.get('market') or {}).get('mcap'))
        if z is not None:
            zone = w['zones'][0] if z > 2.99 else w['zones'][1] if z >= 1.81 else w['zones'][2]
            zhtml = '<h3>%s%s%s</h3><p>%s</p><p class="note">%s</p>' % (w['z_h'], w.get('colon', ': '), _num(z, 2, lang), zone, w['z_note'].format(fy=c.get('fy')))
            qa.append((w['q_z'].format(nm=nm), w['a_z'].format(z=_num(z, 2, lang), zone=zone, fy=c.get('fy'))))
    if not (trend or fhtml or zhtml):
        return None
    html = '<section class="card"><h2>%s</h2><p class="note">%s</p>%s%s%s</section>' % (w['h'], src, trend, fhtml, zhtml)
    return dict(html=html, qa=qa)


def apply(url, doc, lang, sd, seg=None):
    try:
        u = url
        if seg:
            try:
                u = '/' + '/'.join(seg(p) for p in url.strip('/').split('/')) + '/'
            except Exception:
                u = url
        mt = _TAB.match(u) or _TAB.match(url)
        if not mt or mt.group(2) not in FINSEG:
            return doc
        t = mt.group(1).upper()
        p = os.path.join(sd, 'data', 'stocks', t + '.json')
        if not os.path.exists(p):
            return doc
        d = json.load(open(p))
        # the short name from the breadcrumb link to the stock's overview page (same name the site shows), else the ticker
        cm = re.search(r'<nav class="crumbs">.*?<a href="/[a-z-]+/%s/">([^<]+)</a>' % re.escape(t.lower()), doc, flags=re.S)
        nm = cm.group(1).strip() if cm else t
        x = block(d, nm, lang)
        return page_extra.insert(doc, x, url) if x else doc
    except Exception as ex:
        print('stmtbox failed on', url, ex)
        return doc
