"""Formula box, dated live example, calculator, limitations and FAQ for the learn/guide pages of every stock site
(Dec 2026 SEO upgrade, part 3, live from 15 Dec with branch seo-1215).

The guides already explain each metric in prose with worked examples. Page one for "p/e ratio formula", "how to calculate
ROIC", "free cash flow formula" ... also shows the formula on its own, a calculator and the metric's limits. This module adds,
for the 15 guides that are about one formula:

1. the formula in a box
2. a live example computed from data/stocks/<T>.json, naming the company and the date of the price and filings
3. a small calculator (inline JS, no libraries, works offline), pre-filled with the example's numbers
4. two limitations of the metric
5. two FAQ answers (how to calculate it, with the live numbers; what it does not tell you), merged into the page's FAQ

    import learnbox
    doc = learnbox.apply(url, doc, lang, sd, seg)    # in each site's write(), next to stmtbox.apply

Pages it does not know, or without enough data, are returned unchanged.
"""
import datetime as dt
import html as H
import json
import os
import re

# guide slugs in each site's generator (source paths, before slugmap renames them) -> metric key
_EN = ['pe-ratio', 'eps', 'forward-pe', 'peg-ratio', 'price-to-sales', 'price-to-book', 'ev-ebitda', 'free-cash-flow', 'roic',
       'profit-margin', 'dividend', 'payout-ratio', 'debt-to-equity', 'market-cap', 'compound-interest']
KEYS = ['pe', 'eps', 'fpe', 'peg', 'ps', 'pb', 'ev', 'fcf', 'roic', 'pm', 'dy', 'po', 'de', 'mc', 'ci']
_ES = ['per', 'beneficio-por-accion', 'per-futuro', 'ratio-peg', 'precio-ventas', 'precio-valor-contable', 'ev-ebitda',
       'flujo-de-caja-libre', 'que-es-el-roic', 'margen-de-beneficio', 'que-es-un-dividendo', 'payout', 'ratio-deuda-patrimonio',
       'capitalizacion-bursatil', 'interes-compuesto']
_PT = ['p-l', 'lucro-por-acao', 'p-l-projetado', 'indice-peg', 'preco-receita', 'preco-valor-patrimonial', 'ev-ebitda',
       'fluxo-de-caixa-livre', 'o-que-e-roic', 'margem-de-lucro', 'o-que-e-dividendo', 'payout', 'divida-patrimonio',
       'valor-de-mercado', 'juros-compostos']
_TR = ['fk-orani', 'hisse-basina-kar', 'ileriye-donuk-fk', 'peg-orani', 'fiyat-satis-orani', 'piyasa-degeri-defter-degeri',
       'fd-favok', 'serbest-nakit-akisi', 'roic-nedir', 'kar-marji', 'temettu-nedir', 'temettu-dagitim-orani',
       'borc-ozsermaye-orani', 'piyasa-degeri', 'bilesik-getiri']
SLUGS = {'en': ('learn', _EN), 'es': ('aprende', _ES), 'it': ('aprende', _ES), 'fr': ('aprende', _ES), 'id': ('aprende', _ES),
         'vi': ('aprende', _ES), 'pt': ('aprenda', _PT), 'de': ('aprenda', _PT), 'ja': ('aprenda', _PT), 'ko': ('aprenda', _PT),
         'tr': ('egitim', _TR)}

# inputs of each metric: (term, unit) ; unit: usd = dollars per share, bn = money in the language's big unit, pct, x = plain number, n = count in big units, yr = years
INPUTS = {
    'pe': [('price', 'usd'), ('eps_ttm', 'usd')],
    'eps': [('ni', 'bn'), ('shares', 'n')],
    'fpe': [('price', 'usd'), ('fwd_eps', 'usd')],
    'peg': [('pe', 'x'), ('growth', 'pct')],
    'ps': [('mcap', 'bn'), ('rev', 'bn')],
    'pb': [('mcap', 'bn'), ('equity', 'bn')],
    'ev': [('mcap', 'bn'), ('debt', 'bn'), ('cash', 'bn'), ('ebitda', 'bn')],
    'fcf': [('cfo', 'bn'), ('capex', 'bn')],
    'roic': [('opinc', 'bn'), ('tax', 'pct'), ('ic', 'bn')],
    'pm': [('ni', 'bn'), ('rev', 'bn')],
    'dy': [('dps', 'usd'), ('price', 'usd')],
    'po': [('dps', 'usd'), ('eps_ttm', 'usd')],
    'de': [('debt', 'bn'), ('equity', 'bn')],
    'mc': [('price', 'usd'), ('shares', 'n')],
    'ci': [('start', 'bn'), ('rate', 'pct'), ('years', 'yr')],
}
OUT = {'pe': 'x', 'eps': 'usd', 'fpe': 'x', 'peg': 'x', 'ps': 'x', 'pb': 'x', 'ev': 'x', 'fcf': 'bn', 'roic': 'pct', 'pm': 'pct',
       'dy': 'pct', 'po': 'pct', 'de': 'x', 'mc': 'bn', 'ci': 'bn'}
OP = {'pe': '÷', 'eps': '÷', 'fpe': '÷', 'peg': '÷', 'ps': '÷', 'pb': '÷', 'fcf': '−', 'pm': '÷', 'dy': '÷', 'po': '÷', 'de': '÷', 'mc': '×'}

T = {
 'en': dict(
    h='Formula, live example and calculator', f='Formula', ex='Live example: {co}, data as of {date}',
    ex_note='Price of {date}; company figures from its latest reported results ({per}). They update automatically.',
    calc='Calculate it yourself', calc_note='Change any number; the result updates as you type.', res='Result',
    lim='Limitations', q1='How do you calculate {name}?', a1='{formula}. Example with {co} ({date}): {calc}.',
    q2='What does {name} not tell you?', ttm='last twelve months to {d}', fy='fiscal {y}', bs='balance sheet of {d}',
    yrs='{a} to {b}', u=dict(usd='$', bn='bn $', pct='%', x='', n='bn', yr='years'),
    co=dict(MSFT='Microsoft', KO='Coca-Cola'),
    t=dict(price='Share price', eps_ttm='Earnings per share (last 12 months)', ni='Net income', shares='Diluted shares',
           fwd_eps='Expected EPS (next 12 months)', pe='P/E ratio', growth='EPS growth per year (5 years)', mcap='Market value',
           rev='Revenue', equity='Shareholders’ equity', debt='Total debt', cash='Cash and investments', ebitda='EBITDA',
           cfo='Operating cash flow', capex='Capital expenditures', opinc='Operating income', tax='Tax rate',
           ic='Invested capital (debt + equity)', dps='Dividends per share (last 12 months)', start='Starting amount',
           rate='Growth per year', years='Years'),
    m={
     'pe': ('the P/E ratio', 'P/E = share price ÷ earnings per share (last 12 months)',
            ['One-off gains or charges in the last twelve months can make the P/E look much lower or higher than the business deserves.',
             'A company with losses has no meaningful P/E, and a low P/E can simply reflect profits the market expects to fall.']),
     'eps': ('earnings per share', 'EPS = net income ÷ diluted shares outstanding',
             ['EPS can rise through buybacks alone, without the business earning more.',
              'Reported EPS includes one-off items; companies’ “adjusted” EPS leaves out costs such as stock-based pay.']),
     'fpe': ('forward P/E', 'Forward P/E = share price ÷ analysts’ expected EPS for the next twelve months',
             ['It is only as good as the analysts’ forecast, and estimates tend to follow the share price.',
              'Estimates are usually “adjusted” earnings, which are higher than the profit under accounting rules.']),
     'peg': ('the PEG ratio', 'PEG = P/E ÷ yearly EPS growth in percent',
             ['The result depends heavily on which growth rate is used: past, expected, three or five years.',
              'It ignores debt, dividends and how reliable the growth is.']),
     'ps': ('the price-to-sales ratio', 'P/S = market value ÷ revenue (last 12 months)',
            ['Revenue is not profit: two companies with the same P/S can have very different margins.',
             'It ignores debt, so a heavily indebted company can look cheap.']),
     'pb': ('the price-to-book ratio', 'P/B = market value ÷ shareholders’ equity (book value)',
            ['Book value misses brands, software and know-how, so asset-light companies always look expensive.',
             'Buybacks and write-downs shrink equity and can push P/B very high or even negative.']),
     'ev': ('EV/EBITDA', 'EV/EBITDA = (market value + debt − cash) ÷ EBITDA (last 12 months)',
            ['EBITDA leaves out capital spending, which is a real cost for factories, networks and data centres.',
             'It is not meaningful for banks and insurers, whose debt is part of the business.']),
     'fcf': ('free cash flow', 'Free cash flow = cash from operations − capital expenditures',
             ['Stock-based pay is added back in operating cash flow, so free cash flow can overstate the cash the company keeps.',
              'One year can swing on working capital or a big investment; look at several years.']),
     'roic': ('ROIC', 'ROIC = operating income × (1 − tax rate) ÷ invested capital (debt + equity)',
              ['Definitions differ: some subtract cash or goodwill from invested capital, so sources rarely agree.',
               'Buybacks and write-downs shrink equity and can make ROIC look higher without any change in the business.']),
     'pm': ('net profit margin', 'Net margin = net income ÷ revenue',
            ['Margins differ widely by industry; compare a company with its own history and direct competitors.',
             'One-off gains or tax effects can lift net margin for a single year.']),
     'dy': ('dividend yield', 'Dividend yield = dividends per share (last 12 months) ÷ share price',
            ['A high yield can come from a falling share price before a dividend cut.',
             'Past dividends say nothing certain about future ones; the board decides each payment.']),
     'po': ('the payout ratio', 'Payout ratio = dividends per share ÷ earnings per share',
            ['A ratio above 100% means the company pays out more than it earns, which cannot last forever.',
             'Earnings include non-cash items; payouts compared with free cash flow can tell a different story.']),
     'de': ('the debt-to-equity ratio', 'Debt-to-equity = total debt ÷ shareholders’ equity',
            ['Buybacks shrink equity and raise the ratio even if debt is unchanged; some strong companies have negative equity.',
             'It says nothing about when the debt matures or the interest rate on it.']),
     'mc': ('market capitalization', 'Market cap = share price × shares outstanding',
            ['It ignores debt and cash; enterprise value adds them.',
             'It moves with the share price every second, so it measures the market’s view, not the value of the business.']),
     'ci': ('compound growth', 'Future value = starting amount × (1 + growth rate) ^ years',
            ['A constant rate is a simplification: real returns and business growth vary from year to year.',
             'Inflation, fees and taxes reduce what you actually keep.']),
    }),
}
try:
    from learnbox_i18n import T as _TI
    T.update(_TI)
except Exception:
    pass

_LOC = {'en': 'en-US', 'es': 'es-ES', 'de': 'de-DE', 'pt': 'pt-BR', 'it': 'it-IT', 'fr': 'fr-FR', 'tr': 'tr-TR', 'id': 'id-ID',
        'vi': 'vi-VN', 'ja': 'ja-JP', 'ko': 'ko-KR'}
_DOT = {'en', 'ja', 'ko'}
# calculator result prefix/suffix for dollars per share and big amounts, matching _usd() and _big()
_PS = {'en': (('$', ''), ('$', 'B')), 'pt': (('US$ ', ''), ('US$ ', ' bi')), 'id': (('US$', ''), ('US$', ' miliar')),
       'vi': (('', ' USD'), ('', ' tỷ USD')), 'ja': (('', 'ドル'), ('', '億ドル')), 'ko': (('', '달러'), ('', '억 달러')),
       'de': (('', ' $'), ('', ' Mrd. $')), 'fr': (('', ' $'), ('', ' Md$')), 'es': (('', ' $'), ('', ' mil M$')),
       'it': (('', ' $'), ('', ' mld $')), 'tr': (('', ' $'), ('', ' milyar $'))}
e = lambda s: H.escape(str(s), quote=True)


def _n(v, d, lang):
    s = '{:,.{}f}'.format(v, d)
    if lang in _DOT:
        return s
    if lang == 'fr':
        return s.replace(',', ' ').replace('.', ',')
    return s.replace(',', '\x00').replace('.', ',').replace('\x00', '.')


def _scale(lang):
    return 1e8 if lang in ('ja', 'ko') else 1e9


def _usd(v, lang):
    x = _n(v, 2, lang)
    return {'en': '$' + x, 'pt': 'US$ ' + x, 'id': 'US$' + x, 'vi': x + ' USD', 'ja': x + 'ドル', 'ko': x + '달러'}.get(lang, x + ' $')


def _big(v, lang):
    a = v / _scale(lang)
    if lang in ('ja', 'ko'):
        return _n(a, 0, lang) + ('億ドル' if lang == 'ja' else '억 달러')
    x = _n(a, 1, lang)
    pat = {'en': '${}B', 'de': '{} Mrd. $', 'fr': '{} Md$', 'es': '{} mil M$', 'it': '{} mld $', 'pt': 'US$ {} bi',
           'tr': '{} milyar $', 'id': 'US${} miliar', 'vi': '{} tỷ USD'}[lang]
    return pat.format(x)


def _cnt(v, lang):
    a = v / _scale(lang)
    if lang in ('ja', 'ko'):
        return _n(a, 1, lang) + ('億株' if lang == 'ja' else '억 주')
    w = {'en': 'billion', 'de': 'Mrd.', 'fr': 'milliards', 'es': 'mil millones', 'it': 'miliardi', 'pt': 'bilhões', 'tr': 'milyar',
         'id': 'miliar', 'vi': 'tỷ cổ phiếu'}[lang]
    return _n(a, 3, lang) + ' ' + w


def _pc(v, lang, d=1):
    x = _n(v * 100, d, lang)
    return '%' + x if lang == 'tr' else (x + ' %' if lang in ('de', 'fr') else x + '%')


def _x(v, lang, unit=True):
    x = _n(v, 2, lang)
    if not unit:
        return x
    return x + ('倍' if lang == 'ja' else '배' if lang == 'ko' else '×')


def fmt(v, u, lang):
    if u == 'usd':
        return _usd(v, lang)
    if u == 'bn':
        return _big(v, lang)
    if u == 'n':
        return _cnt(v, lang)
    if u == 'pct':
        return _pc(v, lang)
    if u == 'yr':
        return str(int(v))
    return _x(v, lang, unit=False)


def _date(s, lang):
    try:
        import stmtbox
        return stmtbox._date(s, lang)
    except Exception:
        return str(s)


def _load(sd, t):
    try:
        return json.load(open(os.path.join(sd, 'data', 'stocks', t + '.json')))
    except Exception:
        return None


def example(sd, key, lang):
    """-> (company, price date, period text, [input values], result) or None. Values in base units (dollars, shares, fractions)."""
    w = T.get(lang) or T['en']
    t = 'KO' if key in ('dy', 'po', 'de') else 'MSFT'
    d = _load(sd, t)
    if not d:
        return None
    m, tt, an, s = d.get('market') or {}, d.get('ttm') or {}, d.get('analyst') or {}, d.get('summary') or {}
    bs = d.get('bs') if isinstance(d.get('bs'), dict) else {}
    a = [r for r in (d.get('annual') or []) if r.get('revenue')]
    px, mc = m.get('price'), m.get('mcap')
    ttm = w['ttm'].format(d=_date(tt.get('end'), lang)) if tt.get('end') else ''
    bsd = w['bs'].format(d=_date(bs.get('end'), lang)) if bs.get('end') else ''
    L = a[-1] if a else {}
    fy = w['fy'].format(y=L.get('fy')) if L else ''
    try:
        if key == 'pe':
            v, per = [px, tt['eps']], ttm
            r = v[0] / v[1]
        elif key == 'eps':
            v, per = [tt['net_income'], tt['shares_diluted']], ttm
            r = v[0] / v[1]
        elif key == 'fpe':
            v, per = [px, an['fwd_eps']], ttm
            r = v[0] / v[1]
        elif key == 'peg':
            pe = px / tt['eps']
            v, per = [pe, s['eps_cagr_5y']], ttm
            r = pe / (s['eps_cagr_5y'] * 100)
        elif key == 'ps':
            v, per = [mc, tt['revenue']], ttm
            r = v[0] / v[1]
        elif key == 'pb':
            v, per = [mc, bs['equity']], bsd
            r = v[0] / v[1]
        elif key == 'ev':
            v, per = [mc, bs['debt'], bs['cash'], tt['ebitda']], ttm + ('、' if lang == 'ja' else '; ') + bsd
            r = (v[0] + v[1] - v[2]) / v[3]
        elif key == 'fcf':
            v, per = [tt['cfo'], tt['capex']], ttm
            r = v[0] - v[1]
        elif key == 'roic':
            tax = L['tax'] / L['pretax']
            v, per = [L['op_income'], tax, L['debt'] + L['equity']], fy
            r = L['op_income'] * (1 - tax) / v[2]
        elif key == 'pm':
            v, per = [tt['net_income'], tt['revenue']], ttm
            r = v[0] / v[1]
        elif key == 'dy':
            v, per = [tt['dps'], px], ttm
            r = v[0] / v[1]
        elif key == 'po':
            v, per = [tt['dps'], tt['eps']], ttm
            r = v[0] / v[1]
        elif key == 'de':
            v, per = [bs['debt'], bs['equity']], bsd
            r = v[0] / v[1]
        elif key == 'mc':
            v, per = [px, mc / px], ''
            r = mc
        elif key == 'ci':
            if len(a) < 11:
                return None
            b0, b1 = a[-11], a[-1]
            g = (b1['revenue'] / b0['revenue']) ** (1 / 10) - 1
            v, per = [b0['revenue'], g, 10], w['yrs'].format(a=w['fy'].format(y=b0.get('fy')), b=w['fy'].format(y=b1.get('fy')))
            r = b1['revenue']
        else:
            return None
    except (KeyError, TypeError, ZeroDivisionError):
        return None
    if any(x is None for x in v) or r is None or (key not in ('fcf',) and r <= 0):
        return None
    return (w['co'].get(t, d.get('name') or t), m.get('as_of'), per, v, r)


_JS = ('<script>(function(){var b=document.currentScript.previousElementSibling;if(!b)return;'
       'var ins=b.querySelectorAll("input"),o=b.querySelector("output"),m=b.getAttribute("data-m"),L=b.getAttribute("data-l"),'
       'pre=b.getAttribute("data-pre")||"",suf=b.getAttribute("data-suf")||"",dg=+(b.getAttribute("data-d")||2);'
       'function f(){var v=[];for(var i=0;i<ins.length;i++){v.push(parseFloat(ins[i].value));}var a=v[0],c=v[1],d=v[2],e=v[3],r=NaN;'
       'switch(m){case "fcf":r=a-c;break;case "mc":r=a*c;break;case "ev":r=(a+c-d)/e;break;'
       'case "roic":r=a*(1-c/100)/d*100;break;case "pm":case "dy":case "po":r=a/c*100;break;'
       'case "ci":r=a*Math.pow(1+c/100,d);break;default:r=a/c;}'
       'o.textContent=isFinite(r)?pre+r.toLocaleString(L,{minimumFractionDigits:dg,maximumFractionDigits:dg})+suf:"—";}'
       'for(var j=0;j<ins.length;j++){ins[j].addEventListener("input",f);}f();})();</script>')


def _inval(v, u, lang):
    """calculator default (string with dot decimals) for value v in base units."""
    if u == 'bn':
        return '%.2f' % (v / _scale(lang))
    if u == 'n':
        return '%.3f' % (v / _scale(lang))
    if u == 'pct':
        return '%.2f' % (v * 100)
    if u == 'yr':
        return str(int(v))
    return '%.2f' % v


def _unit(u, w):
    s = w['u'].get(u, '')
    return ' (%s)' % s if s else ''


def block(sd, key, lang):
    w = T.get(lang) or T['en']
    if key not in w['m']:
        return None
    ex = example(sd, key, lang)
    if not ex:
        return None
    co, date, per, vals, res = ex
    name, formula, lims = w['m'][key]
    ds = _date(date, lang)
    terms = INPUTS[key]
    ou = OUT[key]
    rs = _pc(res, lang, 2) if key == 'dy' else (fmt(res, ou, lang) if ou != 'x' else _x(res, lang))
    if key == 'ci':
        co = w.get('sep', ', ').join((co, w['t']['rev'] if lang in ('de', 'ja', 'ko') else w['t']['rev'].lower(), per))
    # example lines
    rows = ''.join('<tr><th>%s</th><td>%s</td></tr>' % (e(w['t'][tm]), e(fmt(v, u, lang) if u != 'x' else _x(v, lang)))
                   for (tm, u), v in zip(terms, vals))
    rows += '<tr><th>%s</th><td><b>%s</b></td></tr>' % (e(w['res']), e(rs))
    note = w['ex_note'].format(date=ds, per=per) if per else w['ex_note'].split(';')[0].format(date=ds, per='') + '.'
    if key == 'ci':
        calc = '%s × (1 + %s) ^ %d = %s' % (fmt(vals[0], 'bn', lang), _pc(vals[1], lang), vals[2], rs)
    elif key == 'ev':
        calc = '(%s + %s − %s) ÷ %s = %s' % (tuple(fmt(v, 'bn', lang) for v in vals) + (rs,))
    elif key == 'roic':
        calc = '%s × (1 − %s) ÷ %s = %s' % (fmt(vals[0], 'bn', lang), _pc(vals[1], lang), fmt(vals[2], 'bn', lang), rs)
    elif key == 'peg':
        calc = '%s ÷ %s = %s' % (_x(vals[0], lang, False), _n(vals[1] * 100, 1, lang), rs)
    else:
        calc = ' %s '.join(fmt(v, u, lang) if u != 'x' else _x(v, lang) for (tm, u), v in zip(terms, vals)) % OP[key] + ' = ' + rs
    # calculator
    pre, suf, dg = '', '', 2
    if ou == 'x':
        suf = '倍' if lang == 'ja' else '배' if lang == 'ko' else '×'
    elif ou == 'pct':
        suf, dg = (' %' if lang in ('de', 'fr') else '%'), (2 if key == 'dy' else 1)
        if lang == 'tr':
            pre, suf = '%', ''
    elif ou in ('bn', 'usd'):
        pre, suf = _PS[lang][0 if ou == 'usd' else 1]
        if ou == 'bn':
            dg = 0 if lang in ('ja', 'ko') else 1
    fields = ''.join('<label style="display:block;margin:.3em 0">%s%s<br><input type="number" step="any" inputmode="decimal" value="%s" style="width:11em;max-width:100%%"></label>'
                     % (e(w['t'][tm]), e(_unit(u, w)), _inval(v, u, lang)) for (tm, u), v in zip(terms, vals))
    box = ('<div class="lbcalc" data-m="%s" data-l="%s" data-pre="%s" data-suf="%s" data-d="%d">%s'
           '<p>%s%s<output style="font-weight:700">%s</output></p></div>' % (key, _LOC[lang], e(pre), e(suf), dg, fields, e(w['res']), e(w.get('colon', ': ')), e(rs)))
    html = ('<section class="card lbox"><h2>%s</h2><p><b>%s%s</b><code style="white-space:normal">%s</code></p>'
            '<h3>%s</h3><div class="tw"><table><tbody>%s</tbody></table></div><p class="note">%s</p>'
            '<h3>%s</h3><p class="note">%s</p>%s%s<h3>%s</h3><ul>%s</ul></section>'
            % (e(w['h']), e(w['f']), e(w.get('colon', ': ')), e(formula), e(w['ex'].format(co=co, date=ds)), rows, e(note),
               e(w['calc']), e(w['calc_note']), box, _JS, e(w['lim']), ''.join('<li>%s</li>' % e(x) for x in lims)))
    qa = [(w['q1'].format(name=name), w['a1'].format(formula=formula, co=co, date=ds, calc=calc)),
          (w['q2'].format(name=name), lims[0])]
    cap = lambda q: (('İ' if lang == 'tr' and q[0] == 'i' else q[0].upper()) + q[1:]) if q else q
    return dict(html=html, qa=[(e(cap(q)), e(a)) for q, a in qa])


def _strip(s):
    return H.unescape(re.sub(r'<[^>]+>', '', s))


def insert(doc, x):
    """Box before the guide's FAQ heading, answers at the top of that FAQ; FAQPage JSON-LD extended."""
    faq = None
    for mm in re.finditer(r'<h2>[^<]*</h2>(?=<details>)', doc):
        faq = mm
    det = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in x['qa'])
    if faq:
        doc = doc[:faq.start()] + x['html'] + doc[faq.start():faq.end()] + det + doc[faq.end():]
    else:
        i = doc.find('<p class="dis">')
        if i < 0:
            return doc
        doc = doc[:i] + x['html'] + doc[i:]
        return doc
    ents = [{'@type': 'Question', 'name': _strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': _strip(a)}} for q, a in x['qa']]
    for mm in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', doc, flags=re.S):
        try:
            j = json.loads(mm.group(1))
        except Exception:
            continue
        items = j if isinstance(j, list) else [j]
        for it in items:
            if isinstance(it, dict) and it.get('@type') == 'FAQPage':
                it['mainEntity'] = ents + (it.get('mainEntity') or [])
                return doc[:mm.start(1)] + json.dumps(j, ensure_ascii=False) + doc[mm.end(1):]
    return doc


def apply(url, doc, lang, sd, seg=None):
    try:
        if lang not in SLUGS or 'lbcalc' in doc:
            return doc
        hub, sl = SLUGS[lang]
        mt = re.match(r'^/%s/([a-z0-9-]+)/$' % hub, url)
        if not mt or mt.group(1) not in sl:
            return doc
        key = KEYS[sl.index(mt.group(1))]
        x = block(sd, key, lang)
        return insert(doc, x) if x else doc
    except Exception as ex:
        print('learnbox failed on', url, ex)
        return doc
