"""2030 scenarios on every stock's forecast, EPS, revenue and net-income pages (Dec 2026), all 12 paywall stock sites.

People search for "<company> EPS 2030", "<company> stock forecast 2030", "<company> revenue 2030". Analysts publish estimates
only one or two fiscal years ahead, so the pages that rank show a model. This module adds ours, built from the same DCF
engine as the site's DCF calculator (dcf_model.py, the per-stock defaults in data/stocks/<T>.json "dcf"): EPS, revenue and
net income in three scenarios (bear / base / bull) for the next four 12-month periods after the latest reported quarter,
the assumptions, the share price at each scenario's exit P/E, and the analyst consensus next to it.

Called from every site's write(url, doc) right after page_extra.apply (one line per site):

    doc = scen2030.apply(url, doc, lang, family, SD, page_extra_dir, seg)

- url is the generator's URL (family en: /stocks/t/..., es: /acciones/t/..., pt: /acoes/t/..., tr: /hisseler/t/...,
  ar: Saqr /stocks/t/forecast/). Sites whose build renames paths afterwards (fr, it, id, vi, de, ja, ko) get the links
  renamed by that pass like every other internal link.
- A page with a hand-written page_extra file keeps only the hand-written section.
- Nothing is removed from a page; a stock without a usable model (no DCF inputs, REITs valued on cash flow, data flags,
  stale or implausible numbers, losses in the base case) is written exactly as before.
- The page title gains the year range (forecast: "... Forecast 2027-2030 ...", history pages: "... and 2030 forecast")
  only when the section is added.
"""
import datetime as dt
import html as H
import json
import os
import re
import subprocess
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.dirname(_HERE), _HERE):
    if _p not in sys.path:
        sys.path.append(_p)
import dcf_model as M      # noqa: E402
import page_extra as PE    # noqa: E402

TODAY = dt.date.today()

FAM = {
    'en': (r'^/stocks/([a-z0-9][a-z0-9.\-]*)/(forecast|eps|revenue|net-income)/$',
           {'forecast': 'f', 'eps': 'e', 'revenue': 'r', 'net-income': 'n'}, '/stocks/%s/forecast/', '/stocks/%s/eps/', '/dcf/'),
    'es': (r'^/acciones/([a-z0-9][a-z0-9.\-]*)/(precio-objetivo|bpa|ingresos|beneficio-neto)/$',
           {'precio-objetivo': 'f', 'bpa': 'e', 'ingresos': 'r', 'beneficio-neto': 'n'}, '/acciones/%s/precio-objetivo/', '/acciones/%s/bpa/', '/calculadora-dcf/'),
    'pt': (r'^/acoes/([a-z0-9][a-z0-9.\-]*)/(preco-alvo|lpa|receita|lucro-liquido)/$',
           {'preco-alvo': 'f', 'lpa': 'e', 'receita': 'r', 'lucro-liquido': 'n'}, '/acoes/%s/preco-alvo/', '/acoes/%s/lpa/', '/calculadora-dcf/'),
    'tr': (r'^/hisseler/([a-z0-9][a-z0-9.\-]*)/(tahmin|hbk|gelir|net-kar)/$',
           {'tahmin': 'f', 'hbk': 'e', 'gelir': 'r', 'net-kar': 'n'}, '/hisseler/%s/tahmin/', '/hisseler/%s/hbk/', '/dcf-hesaplama/'),
    'ar': (r'^/stocks/([a-z0-9][a-z0-9.\-]*)/(forecast)/$', {'forecast': 'f'}, '/stocks/%s/forecast/', None, '/dcf/'),
}

MONTHS = {
    'en': 'January February March April May June July August September October November December'.split(),
    'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(),
    'pt': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(),
    'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(),
    'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split(),
    'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split(),
    'tr': 'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(),
    'id': 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split(),
    'vi': ['tháng %d' % i for i in range(1, 13)],
    'ja': ['%d月' % i for i in range(1, 13)],
    'ko': ['%d월' % i for i in range(1, 13)],
    'ar': 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split(),
}


# ------------------------------------------------------------------ number formats (as on each site)
def _num(x, dec, comma):
    s = '{:,.{}f}'.format(x, dec)
    return s.replace(',', 'X').replace('.', ',').replace('X', '.') if comma else s


def money(lang, x, dec=2):
    if x is None:
        return '—'
    neg = x < 0
    x = abs(x)
    if lang in ('de', 'fr', 'it', 'id'):
        s = _num(x, dec, True) + ' $'
        if lang == 'fr':
            s = s.replace('.', ' ')
    elif lang == 'vi':
        s = _num(x, dec, True) + ' USD'
    elif lang == 'pt':
        s = 'US$ ' + _num(x, dec, True)
    elif lang == 'ja':
        s = _num(x, dec, False) + 'ドル'
    elif lang == 'ko':
        s = _num(x, dec, False) + '달러'
    else:
        s = '$' + _num(x, dec, False)
    return ('−' + s) if neg else s


def price(lang, x):
    if x is None:
        return '—'
    return money(lang, x, 0 if x >= 100 else (1 if x >= 10 else 2))


BIG = {   # (thousand-million word or suffix, trillion) per language
    'en': lambda b: '$%sB' % _num(b, 1, False),
    'es': lambda b: '$%sB' % _num(b, 1, False),
    'tr': lambda b: '$%s milyar' % _num(b, 1, False),
    'pt': lambda b: 'US$ %s bi' % _num(b, 1, True),
    'de': lambda b: '%s Mrd. $' % _num(b, 1, True),
    'fr': lambda b: '%s Md $' % _num(b, 1, True).replace('.', ' '),
    'it': lambda b: '%s mld $' % _num(b, 1, True),
    'id': lambda b: '%s miliar $' % _num(b, 1, True),
    'vi': lambda b: '%s tỷ USD' % _num(b, 1, True),
    'ja': lambda b: '{:,.0f}億ドル'.format(b * 10),
    'ko': lambda b: '{:,.0f}억 달러'.format(b * 10),
    'ar': lambda b: '%s مليار $' % _num(b, 1, False),
}


def big(lang, x):
    return '—' if x is None else (('−' if x < 0 else '') + BIG[lang](abs(x) / 1e9))


def pct(lang, x, sign=False):
    s = (('%+.1f' if x % 1 else '%+.0f') if sign else ('%.1f' if x % 1 else '%.0f')) % x
    s = s.replace('-', '−')
    if lang in ('de', 'fr', 'it', 'pt', 'id', 'vi'):
        s = s.replace('.', ',')
    if lang == 'tr':
        return (s[0] + '%' + s[1:]) if s[0] in '+−' else '%' + s
    if lang in ('de', 'fr'):
        return s + ' %'
    return s + '%'


# ------------------------------------------------------------------ data
_D, _C = {}, {}


def _git_json(sd, ref, path):
    try:
        out = subprocess.run(['git', '-C', sd, 'show', '%s:%s' % (ref, path)], capture_output=True, timeout=120).stdout
        return json.loads(out or b'{}')
    except Exception:
        return {}


def _est(sd):
    if 'est' not in _C:
        _C['est'] = (_git_json(sd, 'origin/estimates', 'est.json') or {}).get('est') or {}
    return _C['est']


def _trend(sd):
    """Estimate ranges (low/high, analyst count) from the keystats branch, when the build fetched it (stockanaliz)."""
    if 'tr' not in _C:
        _C['tr'] = {}
        try:
            import io
            import tarfile
            raw = subprocess.run(['git', '-C', sd, 'archive', 'origin/keystats'], capture_output=True, timeout=180).stdout
            if raw:
                with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
                    for mem in tf.getmembers():
                        if mem.isfile() and mem.name.endswith('.json'):
                            try:
                                k = json.load(tf.extractfile(mem))
                                tr = {x.get('p'): x for x in (k.get('trend') or []) if isinstance(x, dict)}
                                if tr:
                                    _C['tr'][os.path.basename(mem.name)[:-5]] = tr
                            except Exception:
                                pass
        except Exception:
            pass
    return _C['tr']


def _stock(sd, slug):
    if slug in _D:
        return _D[slug]
    d = None
    for t in (slug.upper(), slug.upper().replace('.', '-'), slug.upper().replace('-', '.')):
        f = os.path.join(sd, 'data', 'stocks', t + '.json')
        if os.path.exists(f):
            try:
                d = json.load(open(f, encoding='utf-8'))
            except Exception:
                d = None
            break
    _D[slug] = d
    return d


def _date(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except Exception:
        return None


SUFFIX = re.compile(r'(,?\s+(inc\.?|incorporated|corp\.?|corporation|co\.?|company|ltd\.?|limited|plc|p\.l\.c\.|s\.a\.|n\.v\.|ag|se|'
                    r'holdings?|group|l\.p\.|lp|llc|sa|nv|the))+$', re.I)


def short_name(d):
    n = (d.get('name') or d.get('ticker') or '').strip()
    n = re.sub(r'\s*\(.*?\)\s*$', '', n)
    m = SUFFIX.sub('', n).strip(' ,.')
    m = re.sub(r'\s*&\s*$', '', m).strip(' ,.')   # "JPMorgan Chase & Co." -> "JPMorgan Chase", not "JPMorgan Chase &"
    return m or n


def model(d, sd):
    """Scenario numbers for one stock, or None when the model should not be shown."""
    dc = d.get('dcf') or {}
    base, D = dc.get('base') or {}, dc.get('d') or {}
    # loss-makers, cyclicals (peak or trough profit as the base) and stale annual data make the path meaningless;
    # 'rev_drop', 'fcf_high' and 'yahoo_annual' are notes for the fair value, not reasons to hide the EPS path
    if set(dc.get('flags') or []) & {'loss', 'cyclical', 'stale'} or (dc.get('mode') or 'all') == 'cash':
        return None
    if not (base.get('rev') and base.get('ni') and dc.get('sh')) or base['rev'] <= 0:
        return None
    if any(not isinstance(D.get(k), list) or len(D[k]) < 3 for k in ('g1', 'g2', 'pm', 'fm', 'pe', 'sh')):
        return None
    end = _date(base.get('end'))
    if not end or (TODAY - end).days > 550:
        return None
    b = dict(base)
    b.update(sh=dc['sh'], payout=dc.get('payout') or 0, nc=0, mode=dc.get('mode') or 'all')
    S = []
    for i in range(3):
        p = lambda k: D[k][i] / 100.0
        ys = M.project(b, 10, p('g1'), p('g2'), p('pm'), p('fm'), p('sh'))[:4]
        eps = [y['ni'] / y['sh'] for y in ys]
        S.append(dict(eps=eps, rev=[y['rev'] for y in ys], ni=[y['ni'] for y in ys], g1=D['g1'][i], g2=D['g2'][i], pm=D['pm'][i],
                      sh=D['sh'][i], pe=D['pe'][i], px=(eps[3] * D['pe'][i]) if eps[3] > 0 else None))
    ttm = base['ni'] / dc['sh']
    e4 = S[1]['eps'][3]
    if e4 <= 0:
        return None
    if ttm > 0 and (e4 / ttm > 15 or e4 / ttm < 0.5):   # a base case far off today's profit means distorted inputs
        return None
    # share prices only where the model's exit P/E is anywhere near the market's: a P/E of 20 on a stock priced at 120x
    # earnings gives a 2030 "price" at a fraction of today's, which says more about the multiple than about the company
    pxn = (d.get('market') or {}).get('price') or dc.get('price')
    show_px = bool(pxn and S[1]['px'] and 0.4 <= S[1]['px'] / pxn <= 5 and all(x['px'] for x in S))
    if not show_px:
        for x in S:
            x['px'] = None
    # next to the analysts: a base case three times above or below their second-year EPS means the reported profit is
    # distorted (impairments, one-off gains, GAAP vs adjusted), so the path would mislead
    an = analysts(d, sd, d.get('ticker') or '')
    if 1 in an and an[1].get('eps') is not None:
        e1 = an[1]['eps']
        k = min(range(4), key=lambda j: abs((dt.date(end.year + j + 1, end.month, 1) - an[1]['fy']).days))
        b1 = S[1]['eps'][k]
        if e1 <= 0 or not (1 / 3 <= b1 / e1 <= 3):
            return None
    years = [end.year + t for t in range(1, 5)]
    return dict(S=S, years=years, month=end.month, end=end, nm0=base['ni'] / base['rev'] * 100, ttm=ttm, ty=end.year + 5)


def analysts(d, sd, ticker):
    e = _est(sd).get(ticker) or d.get('analyst') or {}
    out = {}
    for i, (kf, ke, kr) in enumerate((('fy0', 'e0', 'r0'), ('fy1', 'e1', 'r1'))):
        fy = _date(e.get(kf))
        if fy and fy > TODAY - dt.timedelta(days=30):
            out[i] = dict(fy=fy, eps=e.get(ke), rev=e.get(kr))
    tr = _trend(sd).get(ticker) or {}
    for i, p in ((0, '0y'), (1, '+1y')):
        x = tr.get(p) or {}
        if i in out and _date(x.get('end')) and _date(x['end']).year == out[i]['fy'].year:
            ee, rr = x.get('eps') or {}, x.get('rev') or {}
            if ee.get('avg') is not None:
                out[i].update(eps=ee['avg'], elo=ee.get('low'), ehi=ee.get('high'), en=ee.get('numberOfAnalysts'))
            if rr.get('avg'):
                out[i].update(rev=rr['avg'], rlo=rr.get('low'), rhi=rr.get('high'), rn=rr.get('numberOfAnalysts'))
    out['n'] = e.get('n')
    out['tgt'] = e.get('tgt')
    return out


# ------------------------------------------------------------------ texts
L = {}
L['en'] = dict(
    sc=['Bear case', 'Base case', 'Bull case'], col='Scenario', fyw='fiscal {y}', per='12 months to {m}',
    h2f='{nm} EPS and share price in {Y}: three scenarios',
    leadA=('Analysts publish earnings estimates for {nm} only up to {fy1}: about {e0} a share for {fy0} and {e1} for {fy1}. '
           'There is no consensus for {Y}, so any EPS figure for {Y} comes from a model. Below is ours, the same model that runs our DCF calculator, '
           'with every assumption shown.'),
    leadB=('No analyst consensus reaches {Y}, so any EPS figure for {Y} comes from a model. Below is ours, the same model that runs our DCF '
           'calculator, with every assumption shown.'),
    h3a='EPS in the 12 months to {m} of each year', h3b='The assumptions behind each scenario',
    colsb=['Revenue growth, first two years', 'Long-run growth', 'Net margin by {ty}', 'Share count per year'],
    how=('Growth eases every year from the near-term rate toward the long-run rate, and the net margin moves in a straight line from today’s '
         '{nm0} (last 12 months) to its target by {ty}. A shrinking share count (buybacks) lifts EPS; a growing one dilutes it.'),
    h3c='What it would mean for the share price in {Y}',
    px=('Multiply {Y} EPS by a price-to-earnings ratio and you get a share price: at a P/E of {pe0} in the bear case, {pe1} in the base case '
        'and {pe2} in the bull case, {nm} stock would trade at about {px0}, {px1} and {px2}. These are calculations from stated assumptions, '
        'not forecasts or price targets.'),
    cmp='For comparison, analysts expect {e1} for {fy1}; our base case gives {b1} for the 12 months to {m1}.',
    tail='You can change every assumption in the <a href="{dcf}">DCF calculator</a>.',
    tailE=' The EPS history is on the <a href="{epsu}">{nm} EPS page</a>.',
    note='Model inputs as of {date}; figures are recalculated with every new quarterly report.',
    qf1=('What will {nm}’s EPS be in {Y}?',
         'No analyst consensus reaches {Y}. In our model, EPS for the 12 months to {mY} comes out at about {y0} in the bear case, {y1} in the base case '
         'and {y2} in the bull case.'),
    qf2=('What could {nm} stock be worth in {Y}?',
         'At a P/E of {pe0}, {pe1} and {pe2}, the three scenarios give about {px0}, {px1} and {px2} a share. These are scenario calculations from '
         'stated assumptions, not price targets.'),
    h2e='{nm} EPS forecast: {fyy} and {Y}', h2r='{nm} revenue forecast: {fyy} and {Y}', h2n='{nm} net income in {Y}: three scenarios',
    h2e0='{nm} EPS in {Y}: three scenarios', h2r0='{nm} revenue in {Y}: three scenarios',
    h3est='Analyst estimates', colse=['Low', 'Average', 'High', 'Analysts'], colse2=['Average estimate'], fyc='Fiscal year',
    adj='EPS estimates are adjusted (non-GAAP) figures; the history above is GAAP EPS from SEC filings, so the two are not exactly comparable.',
    rngE=('For {Y}, our model gives a range instead of one number: EPS for the 12 months to {mY} of about {y0} (bear case), {y1} (base case) '
          'and {y2} (bull case).'),
    rngR=('For {Y}, our model gives revenue for the 12 months to {mY} of about {y0} (bear case), {y1} (base case) and {y2} (bull case), '
          'from {r0} over the last 12 months.'),
    rngN=('Our model gives net income for the 12 months to {mY} of about {y0} (bear case), {y1} (base case) and {y2} (bull case), '
          'from {r0} over the last 12 months.'),
    more='The assumptions and the share price these figures imply are on the <a href="{fcu}">{nm} forecast page</a>.',
    qe1=('What is {nm}’s EPS forecast for {fyy}?', 'About {e0} a share for {fy0} and about {e1} for {fy1}, according to the analyst consensus.'),
    qe2=('What will {nm}’s EPS be in {Y}?', 'Analysts do not publish {Y} estimates. Our model puts EPS for the 12 months to {mY} at about {y0}, {y1} or {y2} in the bear, base and bull cases.'),
    qr1=('What will {nm}’s revenue be in {Y}?', 'Our model puts revenue for the 12 months to {mY} at about {y0}, {y1} or {y2} in the bear, base and bull cases.'),
    qn1=('What will {nm}’s net income be in {Y}?', 'Our model puts net income for the 12 months to {mY} at about {y0}, {y1} or {y2} in the bear, base and bull cases.'),
    faq='Frequently asked questions',
    tf='{nm} ({t}) Stock Forecast {y0}-{Y}: Price Target {tgt} ({up})', tadd=' and {Y} Forecast')

L['es'] = dict(
    sc=['Escenario pesimista', 'Escenario base', 'Escenario optimista'], col='Escenario', fyw='el ejercicio {y}', per='12 meses hasta {m}',
    h2f='BPA y precio de la acción de {nm} en {Y}: tres escenarios',
    leadA=('Los analistas solo publican estimaciones de beneficio de {nm} hasta {fy1}: unos {e0} por acción para {fy0} y {e1} para {fy1}. '
           'Para {Y} no hay consenso, así que cualquier cifra de BPA para ese año sale de un modelo. Este es el nuestro, el mismo que usa nuestra calculadora DCF, '
           'con todos sus supuestos a la vista.'),
    leadB=('Ningún consenso de analistas llega hasta {Y}, así que cualquier cifra de BPA para ese año sale de un modelo. Este es el nuestro, el mismo que usa '
           'nuestra calculadora DCF, con todos sus supuestos a la vista.'),
    h3a='BPA en los 12 meses hasta {m} de cada año', h3b='Los supuestos de cada escenario',
    colsb=['Crecimiento de ingresos, dos primeros años', 'Crecimiento a largo plazo', 'Margen neto en {ty}', 'Número de acciones al año'],
    how=('El crecimiento se modera cada año desde la tasa inicial hacia la de largo plazo, y el margen neto pasa en línea recta del {nm0} actual '
         '(últimos 12 meses) a su objetivo en {ty}. Si el número de acciones baja (recompras), el BPA sube; si aumenta, se diluye.'),
    h3c='Qué supondría para el precio de la acción en {Y}',
    px=('Si se multiplica el BPA de {Y} por un PER se obtiene un precio: con un PER de {pe0} en el escenario pesimista, de {pe1} en el base y de {pe2} '
        'en el optimista, la acción de {nm} cotizaría a unos {px0}, {px1} y {px2}. Son cálculos a partir de supuestos declarados, no previsiones ni precios objetivo.'),
    cmp='Como referencia, los analistas esperan {e1} para {fy1}; nuestro escenario base da {b1} en los 12 meses hasta {m1}.',
    tail='Puede cambiar todos los supuestos en la <a href="{dcf}">calculadora DCF</a>.',
    tailE=' El historial está en la <a href="{epsu}">página del BPA de {nm}</a>.',
    note='Datos del modelo a {date}; las cifras se recalculan con cada nuevo informe trimestral.',
    qf1=('¿Cuál será el BPA de {nm} en {Y}?',
         'Ningún consenso de analistas llega hasta {Y}. En nuestro modelo, el BPA de los 12 meses hasta {mY} sale de unos {y0} en el escenario pesimista, '
         '{y1} en el base y {y2} en el optimista.'),
    qf2=('¿Cuánto podría valer la acción de {nm} en {Y}?',
         'Con un PER de {pe0}, {pe1} y {pe2}, los tres escenarios dan unos {px0}, {px1} y {px2} por acción. Son cálculos de escenarios con supuestos declarados, '
         'no precios objetivo.'),
    h2e='Previsión del BPA de {nm}: {fyy} y {Y}', h2r='Previsión de ingresos de {nm}: {fyy} y {Y}', h2n='Beneficio neto de {nm} en {Y}: tres escenarios',
    h2e0='BPA de {nm} en {Y}: tres escenarios', h2r0='Ingresos de {nm} en {Y}: tres escenarios',
    h3est='Estimaciones de los analistas', colse=['Mínimo', 'Media', 'Máximo', 'Analistas'], colse2=['Estimación media'], fyc='Ejercicio fiscal',
    adj='Las estimaciones de BPA son ajustadas (no GAAP); el historial de arriba es BPA GAAP de los informes a la SEC, así que no son del todo comparables.',
    rngE=('Para {Y}, nuestro modelo da un rango en lugar de una sola cifra: un BPA de los 12 meses hasta {mY} de unos {y0} (pesimista), {y1} (base) y {y2} (optimista).'),
    rngR=('Para {Y}, nuestro modelo da unos ingresos de los 12 meses hasta {mY} de unos {y0} (pesimista), {y1} (base) y {y2} (optimista), frente a {r0} en los últimos 12 meses.'),
    rngN=('Nuestro modelo da un beneficio neto de los 12 meses hasta {mY} de unos {y0} (pesimista), {y1} (base) y {y2} (optimista), frente a {r0} en los últimos 12 meses.'),
    more='Los supuestos y el precio que implican estas cifras están en la <a href="{fcu}">página de previsión de {nm}</a>.',
    qe1=('¿Cuál es la previsión de BPA de {nm} para {fyy}?', 'Unos {e0} por acción para {fy0} y unos {e1} para {fy1}, según el consenso de los analistas.'),
    qe2=('¿Cuál será el BPA de {nm} en {Y}?', 'Los analistas no publican estimaciones para {Y}. Nuestro modelo sitúa el BPA de los 12 meses hasta {mY} en unos {y0}, {y1} o {y2} en los escenarios pesimista, base y optimista.'),
    qr1=('¿Cuáles serán los ingresos de {nm} en {Y}?', 'Nuestro modelo sitúa los ingresos de los 12 meses hasta {mY} en unos {y0}, {y1} o {y2} en los escenarios pesimista, base y optimista.'),
    qn1=('¿Cuál será el beneficio neto de {nm} en {Y}?', 'Nuestro modelo sitúa el beneficio neto de los 12 meses hasta {mY} en unos {y0}, {y1} o {y2} en los escenarios pesimista, base y optimista.'),
    faq='Preguntas frecuentes',
    tf='{nm} ({t}) Precio Objetivo {y0} y Previsión {Y}: {tgt} ({up})', tadd=' y previsión {Y}')

L['pt'] = dict(
    sc=['Cenário pessimista', 'Cenário base', 'Cenário otimista'], col='Cenário', fyw='o ano fiscal {y}', per='12 meses até {m}',
    h2f='LPA e preço da ação da {nm} em {Y}: três cenários',
    leadA=('Os analistas só publicam estimativas de lucro da {nm} até {fy1}: cerca de {e0} por ação para {fy0} e {e1} para {fy1}. '
           'Para {Y} não há consenso, então qualquer número de LPA para esse ano vem de um modelo. Este é o nosso, o mesmo da nossa calculadora de DCF, '
           'com todas as premissas à vista.'),
    leadB=('Nenhum consenso de analistas chega a {Y}, então qualquer número de LPA para esse ano vem de um modelo. Este é o nosso, o mesmo da nossa calculadora de DCF, '
           'com todas as premissas à vista.'),
    h3a='LPA nos 12 meses até {m} de cada ano', h3b='As premissas de cada cenário',
    colsb=['Crescimento da receita, dois primeiros anos', 'Crescimento de longo prazo', 'Margem líquida em {ty}', 'Número de ações por ano'],
    how=('O crescimento desacelera a cada ano, da taxa inicial em direção à de longo prazo, e a margem líquida vai em linha reta dos {nm0} atuais (últimos 12 meses) '
         'até a meta em {ty}. Se o número de ações cai (recompras), o LPA sobe; se aumenta, é diluído.'),
    h3c='O que isso significaria para o preço da ação em {Y}',
    px=('Multiplicando o LPA de {Y} por um P/L chega-se a um preço: com P/L de {pe0} no cenário pessimista, {pe1} no base e {pe2} no otimista, a ação da {nm} '
        'valeria cerca de {px0}, {px1} e {px2}. São cálculos a partir de premissas declaradas, não previsões nem preços-alvo.'),
    cmp='Para comparar, os analistas esperam {e1} para {fy1}; nosso cenário base dá {b1} nos 12 meses até {m1}.',
    tail='Você pode mudar todas as premissas na <a href="{dcf}">calculadora de DCF</a>.',
    tailE=' O histórico está na <a href="{epsu}">página do LPA da {nm}</a>.',
    note='Dados do modelo de {date}; os números são recalculados a cada novo balanço trimestral.',
    qf1=('Qual será o LPA da {nm} em {Y}?',
         'Nenhum consenso de analistas chega a {Y}. No nosso modelo, o LPA dos 12 meses até {mY} fica em cerca de {y0} no cenário pessimista, {y1} no base e {y2} no otimista.'),
    qf2=('Quanto a ação da {nm} poderia valer em {Y}?',
         'Com P/L de {pe0}, {pe1} e {pe2}, os três cenários dão cerca de {px0}, {px1} e {px2} por ação. São cálculos de cenário com premissas declaradas, não preços-alvo.'),
    h2e='Previsão do LPA da {nm}: {fyy} e {Y}', h2r='Previsão de receita da {nm}: {fyy} e {Y}', h2n='Lucro líquido da {nm} em {Y}: três cenários',
    h2e0='LPA da {nm} em {Y}: três cenários', h2r0='Receita da {nm} em {Y}: três cenários',
    h3est='Estimativas dos analistas', colse=['Mínima', 'Média', 'Máxima', 'Analistas'], colse2=['Estimativa média'], fyc='Ano fiscal',
    adj='As estimativas de LPA são ajustadas (não GAAP); o histórico acima é o LPA GAAP dos relatórios à SEC, por isso os dois não são totalmente comparáveis.',
    rngE='Para {Y}, nosso modelo dá uma faixa em vez de um único número: LPA dos 12 meses até {mY} de cerca de {y0} (pessimista), {y1} (base) e {y2} (otimista).',
    rngR='Para {Y}, nosso modelo dá uma receita dos 12 meses até {mY} de cerca de {y0} (pessimista), {y1} (base) e {y2} (otimista), contra {r0} nos últimos 12 meses.',
    rngN='Nosso modelo dá um lucro líquido dos 12 meses até {mY} de cerca de {y0} (pessimista), {y1} (base) e {y2} (otimista), contra {r0} nos últimos 12 meses.',
    more='As premissas e o preço que esses números implicam estão na <a href="{fcu}">página de previsão da {nm}</a>.',
    qe1=('Qual é a previsão de LPA da {nm} para {fyy}?', 'Cerca de {e0} por ação para {fy0} e cerca de {e1} para {fy1}, segundo o consenso dos analistas.'),
    qe2=('Qual será o LPA da {nm} em {Y}?', 'Os analistas não publicam estimativas para {Y}. Nosso modelo coloca o LPA dos 12 meses até {mY} em cerca de {y0}, {y1} ou {y2} nos cenários pessimista, base e otimista.'),
    qr1=('Qual será a receita da {nm} em {Y}?', 'Nosso modelo coloca a receita dos 12 meses até {mY} em cerca de {y0}, {y1} ou {y2} nos cenários pessimista, base e otimista.'),
    qn1=('Qual será o lucro líquido da {nm} em {Y}?', 'Nosso modelo coloca o lucro líquido dos 12 meses até {mY} em cerca de {y0}, {y1} ou {y2} nos cenários pessimista, base e otimista.'),
    faq='Perguntas frequentes',
    tf='{nm} ({t}) Preço-Alvo {y0} e Projeção {Y}: {tgt} ({up})', tadd=' e projeção {Y}')

L['fr'] = dict(
    sc=['Scénario pessimiste', 'Scénario central', 'Scénario optimiste'], col='Scénario', fyw='l’exercice {y}', per='12 mois à fin {m}',
    h2f='BPA et cours de l’action {nm} en {Y} : trois scénarios',
    leadA=('Les analystes ne publient des estimations de bénéfice pour {nm} que jusqu’à {fy1} : environ {e0} par action pour {fy0} et {e1} pour {fy1}. '
           'Il n’existe pas de consensus pour {Y} : tout BPA annoncé pour cette année sort d’un modèle. Voici le nôtre, le même que celui de notre calculateur DCF, '
           'avec toutes ses hypothèses.'),
    leadB=('Aucun consensus d’analystes ne va jusqu’en {Y} : tout BPA annoncé pour cette année sort d’un modèle. Voici le nôtre, le même que celui de notre '
           'calculateur DCF, avec toutes ses hypothèses.'),
    h3a='BPA sur les 12 mois à fin {m} de chaque année', h3b='Les hypothèses de chaque scénario',
    colsb=['Croissance du chiffre d’affaires, deux premières années', 'Croissance à long terme', 'Marge nette en {ty}', 'Nombre d’actions par an'],
    how=('La croissance ralentit chaque année du rythme initial vers le rythme de long terme, et la marge nette passe en ligne droite de {nm0} aujourd’hui '
         '(12 derniers mois) à son objectif en {ty}. Moins d’actions (rachats) font monter le BPA ; davantage d’actions le diluent.'),
    h3c='Ce que cela donnerait pour le cours en {Y}',
    px=('Le BPA de {Y} multiplié par un PER donne un cours : avec un PER de {pe0} dans le scénario pessimiste, {pe1} dans le scénario central et {pe2} dans le scénario '
        'optimiste, l’action {nm} vaudrait environ {px0}, {px1} et {px2}. Ce sont des calculs fondés sur des hypothèses affichées, ni des prévisions ni des objectifs de cours.'),
    cmp='Pour comparaison, les analystes attendent {e1} pour {fy1} ; notre scénario central donne {b1} sur les 12 mois à fin {m1}.',
    tail='Toutes les hypothèses se modifient dans le <a href="{dcf}">calculateur DCF</a>.',
    tailE=' L’historique figure sur la <a href="{epsu}">page du BPA de {nm}</a>.',
    note='Données du modèle au {date} ; les chiffres sont recalculés à chaque nouvelle publication trimestrielle.',
    qf1=('Quel sera le BPA de {nm} en {Y} ?',
         'Aucun consensus d’analystes ne va jusqu’en {Y}. Dans notre modèle, le BPA des 12 mois à fin {mY} ressort à environ {y0} (pessimiste), {y1} (central) et {y2} (optimiste).'),
    qf2=('Combien pourrait valoir l’action {nm} en {Y} ?',
         'Avec un PER de {pe0}, {pe1} et {pe2}, les trois scénarios donnent environ {px0}, {px1} et {px2} par action. Ce sont des calculs de scénarios aux hypothèses affichées, '
         'pas des objectifs de cours.'),
    h2e='Prévision du BPA de {nm} : {fyy} et {Y}', h2r='Prévision du chiffre d’affaires de {nm} : {fyy} et {Y}', h2n='Bénéfice net de {nm} en {Y} : trois scénarios',
    h2e0='BPA de {nm} en {Y} : trois scénarios', h2r0='Chiffre d’affaires de {nm} en {Y} : trois scénarios',
    h3est='Estimations des analystes', colse=['Basse', 'Moyenne', 'Haute', 'Analystes'], colse2=['Estimation moyenne'], fyc='Exercice',
    adj='Les estimations de BPA sont ajustées (non GAAP) ; l’historique ci-dessus est le BPA GAAP des rapports à la SEC, les deux ne sont donc pas tout à fait comparables.',
    rngE='Pour {Y}, notre modèle donne une fourchette plutôt qu’un chiffre : un BPA sur les 12 mois à fin {mY} d’environ {y0} (pessimiste), {y1} (central) et {y2} (optimiste).',
    rngR='Pour {Y}, notre modèle donne un chiffre d’affaires sur les 12 mois à fin {mY} d’environ {y0} (pessimiste), {y1} (central) et {y2} (optimiste), contre {r0} sur les 12 derniers mois.',
    rngN='Notre modèle donne un bénéfice net sur les 12 mois à fin {mY} d’environ {y0} (pessimiste), {y1} (central) et {y2} (optimiste), contre {r0} sur les 12 derniers mois.',
    more='Les hypothèses et le cours qui en découle sont sur la <a href="{fcu}">page de prévision de {nm}</a>.',
    qe1=('Quelle est la prévision de BPA de {nm} pour {fyy} ?', 'Environ {e0} par action pour {fy0} et environ {e1} pour {fy1}, selon le consensus des analystes.'),
    qe2=('Quel sera le BPA de {nm} en {Y} ?', 'Les analystes ne publient pas d’estimation pour {Y}. Notre modèle situe le BPA des 12 mois à fin {mY} à environ {y0}, {y1} ou {y2} selon le scénario pessimiste, central ou optimiste.'),
    qr1=('Quel sera le chiffre d’affaires de {nm} en {Y} ?', 'Notre modèle situe le chiffre d’affaires des 12 mois à fin {mY} à environ {y0}, {y1} ou {y2} selon le scénario pessimiste, central ou optimiste.'),
    qn1=('Quel sera le bénéfice net de {nm} en {Y} ?', 'Notre modèle situe le bénéfice net des 12 mois à fin {mY} à environ {y0}, {y1} ou {y2} selon le scénario pessimiste, central ou optimiste.'),
    faq='Questions fréquentes',
    tf='{nm} ({t}) : objectif de cours {y0} et prévision {Y}, {tgt} ({up})', tadd=' et prévision {Y}')

L['it'] = dict(
    sc=['Scenario pessimistico', 'Scenario base', 'Scenario ottimistico'], col='Scenario', fyw='l’esercizio {y}', per='12 mesi a fine {m}',
    h2f='Utile per azione e prezzo dell’azione {nm} nel {Y}: tre scenari',
    leadA=('Gli analisti pubblicano stime sugli utili di {nm} solo per i prossimi due esercizi: circa {e0} per azione per {fy0} e {e1} per {fy1}. '
           'Per il {Y} non c’è un consenso, quindi qualsiasi cifra sull’utile per azione di quell’anno viene da un modello. Ecco il nostro, lo stesso del nostro '
           'calcolatore DCF, con tutte le ipotesi in chiaro.'),
    leadB=('Nessun consenso degli analisti arriva al {Y}, quindi qualsiasi cifra sull’utile per azione di quell’anno viene da un modello. Ecco il nostro, lo stesso '
           'del nostro calcolatore DCF, con tutte le ipotesi in chiaro.'),
    h3a='Utile per azione nei 12 mesi a fine {m} di ogni anno', h3b='Le ipotesi di ogni scenario',
    colsb=['Crescita dei ricavi, primi due anni', 'Crescita di lungo periodo', 'Margine netto nel {ty}', 'Numero di azioni all’anno'],
    how=('La crescita rallenta ogni anno dal ritmo iniziale verso quello di lungo periodo, e il margine netto passa in linea retta dall’attuale {nm0} '
         '(ultimi 12 mesi) all’obiettivo nel {ty}. Meno azioni (riacquisti) alzano l’utile per azione; più azioni lo diluiscono.'),
    h3c='Cosa significherebbe per il prezzo dell’azione nel {Y}',
    px=('Moltiplicando l’utile per azione del {Y} per un rapporto prezzo/utili si ottiene un prezzo: con un P/E di {pe0} nello scenario pessimistico, {pe1} in quello base '
        'e {pe2} in quello ottimistico, l’azione {nm} varrebbe circa {px0}, {px1} e {px2}. Sono calcoli da ipotesi dichiarate, non previsioni né prezzi obiettivo.'),
    cmp='Per confronto, gli analisti si aspettano {e1} per {fy1}; il nostro scenario base dà {b1} nei 12 mesi a fine {m1}.',
    tail='Tutte le ipotesi si possono cambiare nel <a href="{dcf}">calcolatore DCF</a>.',
    tailE=' Lo storico è nella <a href="{epsu}">pagina dell’utile per azione di {nm}</a>.',
    note='Dati del modello al {date}; le cifre vengono ricalcolate a ogni nuova trimestrale.',
    qf1=('Quale sarà l’utile per azione di {nm} nel {Y}?',
         'Nessun consenso degli analisti arriva al {Y}. Nel nostro modello l’utile per azione dei 12 mesi a fine {mY} risulta di circa {y0} (pessimistico), {y1} (base) e {y2} (ottimistico).'),
    qf2=('Quanto potrebbe valere l’azione {nm} nel {Y}?',
         'Con un P/E di {pe0}, {pe1} e {pe2}, i tre scenari danno circa {px0}, {px1} e {px2} per azione. Sono calcoli di scenario con ipotesi dichiarate, non prezzi obiettivo.'),
    h2e='Previsioni sull’utile per azione di {nm}: {fyy} e {Y}', h2r='Previsioni sui ricavi di {nm}: {fyy} e {Y}', h2n='Utile netto di {nm} nel {Y}: tre scenari',
    h2e0='Utile per azione di {nm} nel {Y}: tre scenari', h2r0='Ricavi di {nm} nel {Y}: tre scenari',
    h3est='Stime degli analisti', colse=['Minima', 'Media', 'Massima', 'Analisti'], colse2=['Stima media'], fyc='Esercizio',
    adj='Le stime sull’utile per azione sono rettificate (non GAAP); lo storico sopra è l’utile GAAP dei documenti depositati alla SEC, quindi i due dati non sono del tutto confrontabili.',
    rngE='Per il {Y} il nostro modello dà un intervallo invece di un solo numero: utile per azione nei 12 mesi a fine {mY} di circa {y0} (pessimistico), {y1} (base) e {y2} (ottimistico).',
    rngR='Per il {Y} il nostro modello dà ricavi nei 12 mesi a fine {mY} di circa {y0} (pessimistico), {y1} (base) e {y2} (ottimistico), contro {r0} negli ultimi 12 mesi.',
    rngN='Il nostro modello dà un utile netto nei 12 mesi a fine {mY} di circa {y0} (pessimistico), {y1} (base) e {y2} (ottimistico), contro {r0} negli ultimi 12 mesi.',
    more='Le ipotesi e il prezzo che ne deriva sono nella <a href="{fcu}">pagina del prezzo obiettivo di {nm}</a>.',
    qe1=('Qual è la previsione sull’utile per azione di {nm} per {fyy}?', 'Circa {e0} per azione per {fy0} e circa {e1} per {fy1}, secondo il consenso degli analisti.'),
    qe2=('Quale sarà l’utile per azione di {nm} nel {Y}?', 'Gli analisti non pubblicano stime per il {Y}. Il nostro modello colloca l’utile per azione dei 12 mesi a fine {mY} a circa {y0}, {y1} o {y2} negli scenari pessimistico, base e ottimistico.'),
    qr1=('Quali saranno i ricavi di {nm} nel {Y}?', 'Il nostro modello colloca i ricavi dei 12 mesi a fine {mY} a circa {y0}, {y1} o {y2} negli scenari pessimistico, base e ottimistico.'),
    qn1=('Quale sarà l’utile netto di {nm} nel {Y}?', 'Il nostro modello colloca l’utile netto dei 12 mesi a fine {mY} a circa {y0}, {y1} o {y2} negli scenari pessimistico, base e ottimistico.'),
    faq='Domande frequenti',
    tf='{nm} ({t}) target price {y0} e previsioni {Y}: {tgt} ({up})', tadd=' e previsioni {Y}')

L['de'] = dict(
    sc=['Pessimistisches Szenario', 'Basisszenario', 'Optimistisches Szenario'], col='Szenario', fyw='das Geschäftsjahr {y}', per='12 Monate bis {m}',
    h2f='{nm}: Gewinn je Aktie und Aktienkurs {Y} in drei Szenarien',
    leadA=('Analysten schätzen den Gewinn von {nm} nur bis zum Geschäftsjahr {fy1y}: rund {e0} je Aktie für {fy0} und {e1} für {fy1}. '
           'Für {Y} gibt es keinen Konsens; jede Zahl zum Gewinn je Aktie {Y} stammt aus einem Modell. Hier ist unseres, dasselbe Modell wie in unserem DCF-Rechner, '
           'mit allen Annahmen.'),
    leadB=('Kein Analystenkonsens reicht bis {Y}; jede Zahl zum Gewinn je Aktie {Y} stammt aus einem Modell. Hier ist unseres, dasselbe Modell wie in unserem '
           'DCF-Rechner, mit allen Annahmen.'),
    h3a='Gewinn je Aktie in den 12 Monaten bis {m} des jeweiligen Jahres', h3b='Die Annahmen hinter den Szenarien',
    colsb=['Umsatzwachstum, erste zwei Jahre', 'Langfristiges Wachstum', 'Nettomarge {ty}', 'Aktienanzahl pro Jahr'],
    how=('Das Wachstum sinkt jedes Jahr von der anfänglichen Rate in Richtung der langfristigen Rate, und die Nettomarge bewegt sich gleichmäßig von heute {nm0} '
         '(letzte 12 Monate) bis {ty} zum Zielwert. Sinkt die Aktienanzahl (Rückkäufe), steigt der Gewinn je Aktie; steigt sie, wird er verwässert.'),
    h3c='Was das für den Aktienkurs {Y} bedeuten würde',
    px=('Gewinn je Aktie mal KGV ergibt einen Kurs: Mit einem KGV von {pe0} im pessimistischen Szenario, {pe1} im Basisszenario und {pe2} im optimistischen '
        'Szenario läge die {nm}-Aktie bei etwa {px0}, {px1} und {px2}. Das sind Rechnungen auf Basis offengelegter Annahmen, keine Prognosen und keine Kursziele.'),
    cmp='Zum Vergleich: Analysten erwarten {e1} für {fy1}; unser Basisszenario ergibt {b1} für die 12 Monate bis {m1}.',
    tail='Alle Annahmen lassen sich im <a href="{dcf}">DCF-Rechner</a> ändern.',
    tailE=' Die Historie steht auf der Seite <a href="{epsu}">Gewinn je Aktie von {nm}</a>.',
    note='Modelldaten vom {date}; die Zahlen werden mit jedem neuen Quartalsbericht neu berechnet.',
    qf1=('Wie hoch wird der Gewinn je Aktie von {nm} {Y} sein?',
         'Kein Analystenkonsens reicht bis {Y}. In unserem Modell liegt der Gewinn je Aktie in den 12 Monaten bis {mY} bei etwa {y0} (pessimistisch), {y1} (Basis) und {y2} (optimistisch).'),
    qf2=('Was könnte die {nm}-Aktie {Y} wert sein?',
         'Mit einem KGV von {pe0}, {pe1} und {pe2} ergeben die drei Szenarien rund {px0}, {px1} und {px2} je Aktie. Das sind Szenariorechnungen mit offengelegten Annahmen, keine Kursziele.'),
    h2e='Gewinn je Aktie von {nm}: Prognose für {fyy} und {Y}', h2r='Umsatz von {nm}: Prognose für {fyy} und {Y}', h2n='Nettogewinn von {nm} {Y}: drei Szenarien',
    h2e0='Gewinn je Aktie von {nm} {Y}: drei Szenarien', h2r0='Umsatz von {nm} {Y}: drei Szenarien',
    h3est='Schätzungen der Analysten', colse=['Niedrigste', 'Durchschnitt', 'Höchste', 'Analysten'], colse2=['Durchschnittliche Schätzung'], fyc='Geschäftsjahr',
    adj='Die Schätzungen beziehen sich auf den bereinigten Gewinn je Aktie (Non-GAAP); die Historie oben ist der GAAP-Wert aus den SEC-Berichten, beide sind also nicht ganz vergleichbar.',
    rngE='Für {Y} liefert unser Modell eine Spanne statt einer Zahl: Gewinn je Aktie in den 12 Monaten bis {mY} von etwa {y0} (pessimistisch), {y1} (Basis) und {y2} (optimistisch).',
    rngR='Für {Y} liefert unser Modell einen Umsatz in den 12 Monaten bis {mY} von etwa {y0} (pessimistisch), {y1} (Basis) und {y2} (optimistisch), nach {r0} in den letzten 12 Monaten.',
    rngN='Unser Modell liefert einen Nettogewinn in den 12 Monaten bis {mY} von etwa {y0} (pessimistisch), {y1} (Basis) und {y2} (optimistisch), nach {r0} in den letzten 12 Monaten.',
    more='Annahmen und der daraus folgende Kurs stehen auf der Seite <a href="{fcu}">{nm} Kursziel und Prognose</a>.',
    qe1=('Welche Gewinnprognose gibt es für {nm} für {fyy}?', 'Rund {e0} je Aktie für {fy0} und rund {e1} für {fy1}, laut Analystenkonsens.'),
    qe2=('Wie hoch wird der Gewinn je Aktie von {nm} {Y} sein?', 'Analysten veröffentlichen keine Schätzungen für {Y}. Unser Modell kommt für die 12 Monate bis {mY} auf etwa {y0}, {y1} oder {y2} im pessimistischen, Basis- und optimistischen Szenario.'),
    qr1=('Wie hoch wird der Umsatz von {nm} {Y} sein?', 'Unser Modell kommt für die 12 Monate bis {mY} auf etwa {y0}, {y1} oder {y2} im pessimistischen, Basis- und optimistischen Szenario.'),
    qn1=('Wie hoch wird der Nettogewinn von {nm} {Y} sein?', 'Unser Modell kommt für die 12 Monate bis {mY} auf etwa {y0}, {y1} oder {y2} im pessimistischen, Basis- und optimistischen Szenario.'),
    faq='Häufige Fragen',
    tf='{nm} ({t}) Kursziel {y0} und Prognose {Y}: {tgt} ({up})', tadd=' und Prognose {Y}')

L['tr'] = dict(
    sc=['Kötümser senaryo', 'Baz senaryo', 'İyimser senaryo'], col='Senaryo', fyw='{y} mali yılı', per='{m} ayında biten 12 ay',
    h2f='{nm}: {Y} hisse başına kârı ve hisse fiyatı, üç senaryo',
    leadA=('Analistler {nm} için kâr tahminlerini yalnızca {fy1y} mali yılına kadar yayımlıyor: {fy0} için hisse başına yaklaşık {e0}, {fy1} için {e1}. '
           '{Y} için bir konsensüs yok; o yıl için verilen her hisse başına kâr (HBK) rakamı bir modelden çıkıyor. Aşağıda bizim modelimiz var: DCF hesaplama aracımızdaki '
           'modelin aynısı, tüm varsayımlarıyla birlikte.'),
    leadB=('Hiçbir analist konsensüsü {Y} yılına uzanmıyor; o yıl için verilen her HBK rakamı bir modelden çıkıyor. Aşağıda bizim modelimiz var: DCF hesaplama aracımızdaki '
           'modelin aynısı, tüm varsayımlarıyla birlikte.'),
    h3a='Her yıl {m} ayında biten 12 aylık HBK', h3b='Senaryoların varsayımları',
    colsb=['Gelir büyümesi, ilk iki yıl', 'Uzun vadeli büyüme', '{ty} net kâr marjı', 'Yıllık hisse sayısı değişimi'],
    how=('Büyüme her yıl başlangıç hızından uzun vadeli hıza doğru yavaşlıyor; net kâr marjı bugünkü {nm0} seviyesinden (son 12 ay) {ty} hedefine doğrusal olarak ilerliyor. '
         'Hisse sayısı azalırsa (geri alımlar) HBK yükselir, artarsa sulanır.'),
    h3c='{Y} hisse fiyatı için ne anlama gelir',
    px=('{Y} HBK’sı bir F/K oranıyla çarpılınca bir fiyat çıkar: kötümser senaryoda {pe0}, baz senaryoda {pe1} ve iyimser senaryoda {pe2} F/K ile {nm} hissesi '
        'yaklaşık {px0}, {px1} ve {px2} seviyesinde olurdu. Bunlar açıkça belirtilen varsayımlarla yapılmış hesaplardır; tahmin ya da hedef fiyat değildir.'),
    cmp='Karşılaştırma için: analistler {fy1} için {e1} bekliyor; baz senaryomuz {m1} ayında biten 12 ay için {b1} veriyor.',
    tail='Tüm varsayımları <a href="{dcf}">DCF hesaplama aracında</a> değiştirebilirsiniz.',
    tailE=' Geçmiş veriler <a href="{epsu}">{nm} HBK sayfasında</a>.',
    note='Model verileri {date} itibarıyla; rakamlar her yeni çeyrek raporuyla yeniden hesaplanır.',
    qf1=('{nm}’nın {Y} hisse başına kârı ne olacak?',
         'Hiçbir analist konsensüsü {Y} yılına uzanmıyor. Modelimizde {mY} ayında biten 12 ayın HBK’sı kötümser senaryoda yaklaşık {y0}, baz senaryoda {y1}, iyimser senaryoda {y2} çıkıyor.'),
    qf2=('{nm} hissesi {Y} yılında ne kadar edebilir?',
         '{pe0}, {pe1} ve {pe2} F/K ile üç senaryo hisse başına yaklaşık {px0}, {px1} ve {px2} veriyor. Bunlar belirtilen varsayımlarla yapılmış senaryo hesaplarıdır, hedef fiyat değildir.'),
    h2e='{nm} HBK tahmini: {fyy} ve {Y}', h2r='{nm} gelir tahmini: {fyy} ve {Y}', h2n='{nm} {Y} net kârı: üç senaryo',
    h2e0='{nm} {Y} HBK: üç senaryo', h2r0='{nm} {Y} geliri: üç senaryo',
    h3est='Analist tahminleri', colse=['En düşük', 'Ortalama', 'En yüksek', 'Analist'], colse2=['Ortalama tahmin'], fyc='Mali yıl',
    adj='HBK tahminleri düzeltilmiş (GAAP dışı) rakamlardır; yukarıdaki geçmiş ise SEC raporlarındaki GAAP HBK olduğundan ikisi tam olarak karşılaştırılamaz.',
    rngE='{Y} için modelimiz tek bir rakam yerine bir aralık veriyor: {mY} ayında biten 12 ayda HBK yaklaşık {y0} (kötümser), {y1} (baz) ve {y2} (iyimser).',
    rngR='{Y} için modelimiz {mY} ayında biten 12 ayın gelirini yaklaşık {y0} (kötümser), {y1} (baz) ve {y2} (iyimser) olarak veriyor; son 12 ayda gelir {r0} idi.',
    rngN='Modelimiz {mY} ayında biten 12 ayın net kârını yaklaşık {y0} (kötümser), {y1} (baz) ve {y2} (iyimser) olarak veriyor; son 12 ayda net kâr {r0} idi.',
    more='Varsayımlar ve bu rakamların işaret ettiği fiyat <a href="{fcu}">{nm} tahmin sayfasında</a>.',
    qe1=('{nm}’nın {fyy} HBK tahmini nedir?', 'Analist konsensüsüne göre {fy0} için hisse başına yaklaşık {e0}, {fy1} için yaklaşık {e1}.'),
    qe2=('{nm}’nın {Y} hisse başına kârı ne olacak?', 'Analistler {Y} için tahmin yayımlamıyor. Modelimiz {mY} ayında biten 12 ayın HBK’sını kötümser, baz ve iyimser senaryoda yaklaşık {y0}, {y1} veya {y2} olarak hesaplıyor.'),
    qr1=('{nm}’nın {Y} geliri ne olacak?', 'Modelimiz {mY} ayında biten 12 ayın gelirini kötümser, baz ve iyimser senaryoda yaklaşık {y0}, {y1} veya {y2} olarak hesaplıyor.'),
    qn1=('{nm}’nın {Y} net kârı ne olacak?', 'Modelimiz {mY} ayında biten 12 ayın net kârını kötümser, baz ve iyimser senaryoda yaklaşık {y0}, {y1} veya {y2} olarak hesaplıyor.'),
    faq='Sık sorulan sorular',
    tf='{nm} ({t}) Hedef Fiyat {y0} ve {Y} Tahmini: {tgt} ({up})', tadd=' ve {Y} tahmini')

L['ja'] = dict(
    sc=['弱気シナリオ', '基本シナリオ', '強気シナリオ'], col='シナリオ', fyw='{y}年度', per='{m}までの12カ月',
    h2f='{nm}の{Y}年のEPSと株価:3つのシナリオ',
    leadA=('アナリストが公表している{nm}の利益予想は{fy1}までです。{fy0}が1株あたり約{e0}、{fy1}が約{e1}です。'
           '{Y}年のコンセンサスはなく、{Y}年のEPSとして示される数字はすべてモデルから出ています。以下は当サイトのモデルで、DCF計算ツールと同じものです。前提はすべて公開しています。'),
    leadB=('{Y}年まで届くアナリストのコンセンサスはなく、{Y}年のEPSとして示される数字はすべてモデルから出ています。以下は当サイトのモデルで、DCF計算ツールと同じものです。'
           '前提はすべて公開しています。'),
    h3a='各年{m}までの12カ月間のEPS', h3b='各シナリオの前提',
    colsb=['売上成長率(最初の2年)', '長期成長率', '{ty}年の純利益率', '株式数の年間変化'],
    how=('成長率は毎年、当初の水準から長期の水準へと下がり、純利益率は現在の{nm0}(直近12カ月)から{ty}年の目標値まで直線的に動きます。'
         '自社株買いで株式数が減ればEPSは上がり、株式数が増えれば希薄化します。'),
    h3c='{Y}年の株価にとっての意味',
    px=('{Y}年のEPSに株価収益率(PER)を掛けると株価になります。PERを弱気シナリオで{pe0}倍、基本シナリオで{pe1}倍、強気シナリオで{pe2}倍とすると、'
        '{nm}株はそれぞれ約{px0}、{px1}、{px2}となります。これは明示した前提にもとづく計算で、予想や目標株価ではありません。'),
    cmp='比較のため:アナリストは{fy1}に{e1}を予想しています。当サイトの基本シナリオでは{m1}までの12カ月間で{b1}です。',
    tail='前提はすべて<a href="{dcf}">DCF計算ツール</a>で変更できます。',
    tailE='過去の推移は<a href="{epsu}">{nm}のEPSページ</a>にあります。',
    note='{date}時点のモデル入力です。数値は四半期決算ごとに計算し直されます。',
    qf1=('{nm}の{Y}年のEPSはいくらになりますか?',
         '{Y}年まで届くアナリストのコンセンサスはありません。当サイトのモデルでは、{mY}までの12カ月間のEPSは弱気シナリオで約{y0}、基本シナリオで{y1}、強気シナリオで{y2}です。'),
    qf2=('{nm}株は{Y}年にいくらになる可能性がありますか?',
         'PERを{pe0}倍、{pe1}倍、{pe2}倍とすると、3つのシナリオで1株あたり約{px0}、{px1}、{px2}となります。明示した前提によるシナリオ計算で、目標株価ではありません。'),
    h2e='{nm}のEPS予想:{fyy}と{Y}年', h2r='{nm}の売上高予想:{fyy}と{Y}年', h2n='{nm}の{Y}年の純利益:3つのシナリオ',
    h2e0='{nm}の{Y}年のEPS:3つのシナリオ', h2r0='{nm}の{Y}年の売上高:3つのシナリオ',
    h3est='アナリスト予想', colse=['最低', '平均', '最高', 'アナリスト数'], colse2=['平均予想'], fyc='会計年度',
    adj='EPS予想は調整後(非GAAP)の数値で、上の過去データはSEC提出書類のGAAP EPSのため、両者は厳密には比較できません。',
    rngE='{Y}年について当サイトのモデルは一つの数字ではなく幅で示します。{mY}までの12カ月間のEPSは約{y0}(弱気)、{y1}(基本)、{y2}(強気)です。',
    rngR='{Y}年について当サイトのモデルでは、{mY}までの12カ月間の売上高は約{y0}(弱気)、{y1}(基本)、{y2}(強気)で、直近12カ月は{r0}でした。',
    rngN='当サイトのモデルでは、{mY}までの12カ月間の純利益は約{y0}(弱気)、{y1}(基本)、{y2}(強気)で、直近12カ月は{r0}でした。',
    more='前提とそこから導かれる株価は<a href="{fcu}">{nm}の予想ページ</a>にあります。',
    qe1=('{nm}の{fyy}のEPS予想は?', 'アナリストのコンセンサスでは、{fy0}が1株あたり約{e0}、{fy1}が約{e1}です。'),
    qe2=('{nm}の{Y}年のEPSはいくらになりますか?', 'アナリストは{Y}年の予想を公表していません。当サイトのモデルでは、{mY}までの12カ月間のEPSは弱気・基本・強気シナリオで約{y0}、{y1}、{y2}です。'),
    qr1=('{nm}の{Y}年の売上高はいくらになりますか?', '当サイトのモデルでは、{mY}までの12カ月間の売上高は弱気・基本・強気シナリオで約{y0}、{y1}、{y2}です。'),
    qn1=('{nm}の{Y}年の純利益はいくらになりますか?', '当サイトのモデルでは、{mY}までの12カ月間の純利益は弱気・基本・強気シナリオで約{y0}、{y1}、{y2}です。'),
    faq='よくある質問',
    tf='{nm}({t})の目標株価 {y0}年と{Y}年予想:{tgt}({up})', tadd='と{Y}年予想')

L['ko'] = dict(
    sc=['비관 시나리오', '기본 시나리오', '낙관 시나리오'], col='시나리오', fyw='{y} 회계연도', per='{m}까지 12개월',
    h2f='{nm}의 {Y}년 EPS와 주가: 세 가지 시나리오',
    leadA=('애널리스트들은 {nm}의 이익 추정치를 {fy1}까지만 내놓습니다. {fy0}는 주당 약 {e0}, {fy1}는 약 {e1}입니다. '
           '{Y}년에 대한 컨센서스는 없으므로 {Y}년 EPS라고 제시되는 숫자는 모두 모델에서 나온 것입니다. 아래는 저희 모델로, DCF 계산기와 같은 모델이며 모든 가정을 공개합니다.'),
    leadB=('{Y}년까지 이어지는 애널리스트 컨센서스는 없으므로 {Y}년 EPS라고 제시되는 숫자는 모두 모델에서 나온 것입니다. 아래는 저희 모델로, DCF 계산기와 같은 모델이며 '
           '모든 가정을 공개합니다.'),
    h3a='각 연도 {m}까지 12개월 EPS', h3b='시나리오별 가정',
    colsb=['매출 성장률(처음 2년)', '장기 성장률', '{ty}년 순이익률', '연간 주식 수 변화'],
    how=('성장률은 해마다 초기 수준에서 장기 수준으로 낮아지고, 순이익률은 현재 {nm0}(최근 12개월)에서 {ty}년 목표치까지 일정하게 움직입니다. '
         '자사주 매입으로 주식 수가 줄면 EPS가 오르고, 주식 수가 늘면 희석됩니다.'),
    h3c='{Y}년 주가에 대한 의미',
    px=('{Y}년 EPS에 주가수익비율(PER)을 곱하면 주가가 나옵니다. PER을 비관 시나리오에서 {pe0}배, 기본 시나리오에서 {pe1}배, 낙관 시나리오에서 {pe2}배로 두면 '
        '{nm} 주가는 각각 약 {px0}, {px1}, {px2}가 됩니다. 이는 공개한 가정에 따른 계산일 뿐, 전망이나 목표주가가 아닙니다.'),
    cmp='비교하면, 애널리스트들은 {fy1}에 {e1}을 예상하고, 저희 기본 시나리오는 {m1}까지 12개월에 {b1}입니다.',
    tail='모든 가정은 <a href="{dcf}">DCF 계산기</a>에서 바꿀 수 있습니다.',
    tailE=' 과거 추이는 <a href="{epsu}">{nm} EPS 페이지</a>에 있습니다.',
    note='{date} 기준 모델 입력값입니다. 수치는 분기 실적이 나올 때마다 다시 계산됩니다.',
    qf1=('{nm}의 {Y}년 EPS는 얼마가 될까요?',
         '{Y}년까지 이어지는 애널리스트 컨센서스는 없습니다. 저희 모델에서 {mY}까지 12개월 EPS는 비관 시나리오 약 {y0}, 기본 시나리오 {y1}, 낙관 시나리오 {y2}입니다.'),
    qf2=('{nm} 주식은 {Y}년에 얼마가 될 수 있나요?',
         'PER {pe0}배, {pe1}배, {pe2}배를 적용하면 세 시나리오에서 주당 약 {px0}, {px1}, {px2}입니다. 공개한 가정에 따른 시나리오 계산이며 목표주가가 아닙니다.'),
    h2e='{nm} EPS 전망: {fyy}와 {Y}년', h2r='{nm} 매출 전망: {fyy}와 {Y}년', h2n='{nm}의 {Y}년 순이익: 세 가지 시나리오',
    h2e0='{nm}의 {Y}년 EPS: 세 가지 시나리오', h2r0='{nm}의 {Y}년 매출: 세 가지 시나리오',
    h3est='애널리스트 추정치', colse=['최저', '평균', '최고', '애널리스트 수'], colse2=['평균 추정치'], fyc='회계연도',
    adj='EPS 추정치는 조정(비GAAP) 수치이고, 위의 과거 수치는 SEC 제출 자료의 GAAP EPS이므로 두 값을 그대로 비교할 수는 없습니다.',
    rngE='{Y}년에 대해 저희 모델은 하나의 숫자가 아니라 범위를 제시합니다. {mY}까지 12개월 EPS는 약 {y0}(비관), {y1}(기본), {y2}(낙관)입니다.',
    rngR='{Y}년에 대해 저희 모델은 {mY}까지 12개월 매출을 약 {y0}(비관), {y1}(기본), {y2}(낙관)로 계산하며, 최근 12개월 매출은 {r0}였습니다.',
    rngN='저희 모델은 {mY}까지 12개월 순이익을 약 {y0}(비관), {y1}(기본), {y2}(낙관)로 계산하며, 최근 12개월 순이익은 {r0}였습니다.',
    more='가정과 이 수치가 의미하는 주가는 <a href="{fcu}">{nm} 전망 페이지</a>에 있습니다.',
    qe1=('{nm}의 {fyy} EPS 전망은?', '애널리스트 컨센서스에 따르면 {fy0}는 주당 약 {e0}, {fy1}는 약 {e1}입니다.'),
    qe2=('{nm}의 {Y}년 EPS는 얼마가 될까요?', '애널리스트들은 {Y}년 추정치를 내지 않습니다. 저희 모델은 {mY}까지 12개월 EPS를 비관·기본·낙관 시나리오에서 약 {y0}, {y1}, {y2}로 계산합니다.'),
    qr1=('{nm}의 {Y}년 매출은 얼마가 될까요?', '저희 모델은 {mY}까지 12개월 매출을 비관·기본·낙관 시나리오에서 약 {y0}, {y1}, {y2}로 계산합니다.'),
    qn1=('{nm}의 {Y}년 순이익은 얼마가 될까요?', '저희 모델은 {mY}까지 12개월 순이익을 비관·기본·낙관 시나리오에서 약 {y0}, {y1}, {y2}로 계산합니다.'),
    faq='자주 묻는 질문',
    tf='{nm}({t}) 목표주가 {y0}년·{Y}년 전망: {tgt} ({up})', tadd='·{Y}년 전망')

L['id'] = dict(
    sc=['Skenario pesimistis', 'Skenario dasar', 'Skenario optimistis'], col='Skenario', fyw='tahun fiskal {y}', per='12 bulan hingga {m}',
    h2f='EPS dan harga saham {nm} pada {Y}: tiga skenario',
    leadA=('Analis hanya menerbitkan perkiraan laba {nm} sampai {fy1}: sekitar {e0} per saham untuk {fy0} dan {e1} untuk {fy1}. '
           'Untuk {Y} tidak ada konsensus, jadi setiap angka EPS {Y} berasal dari sebuah model. Berikut model kami, sama dengan model di kalkulator DCF kami, dengan semua asumsinya.'),
    leadB=('Tidak ada konsensus analis yang mencapai {Y}, jadi setiap angka EPS {Y} berasal dari sebuah model. Berikut model kami, sama dengan model di kalkulator DCF kami, '
           'dengan semua asumsinya.'),
    h3a='EPS dalam 12 bulan hingga {m} setiap tahun', h3b='Asumsi di balik tiap skenario',
    colsb=['Pertumbuhan pendapatan, dua tahun pertama', 'Pertumbuhan jangka panjang', 'Margin bersih pada {ty}', 'Perubahan jumlah saham per tahun'],
    how=('Pertumbuhan melambat setiap tahun dari laju awal menuju laju jangka panjang, dan margin bersih bergerak lurus dari {nm0} saat ini (12 bulan terakhir) '
         'ke targetnya pada {ty}. Jumlah saham yang berkurang (pembelian kembali) menaikkan EPS; jumlah saham yang bertambah mengencerkannya.'),
    h3c='Artinya bagi harga saham pada {Y}',
    px=('EPS {Y} dikalikan rasio harga terhadap laba (P/E) menghasilkan harga saham: dengan P/E {pe0} pada skenario pesimistis, {pe1} pada skenario dasar, dan {pe2} '
        'pada skenario optimistis, saham {nm} akan diperdagangkan sekitar {px0}, {px1}, dan {px2}. Ini perhitungan dari asumsi yang disebutkan, bukan ramalan atau target harga.'),
    cmp='Sebagai pembanding, analis memperkirakan {e1} untuk {fy1}; skenario dasar kami memberi {b1} untuk 12 bulan hingga {m1}.',
    tail='Semua asumsi bisa diubah di <a href="{dcf}">kalkulator DCF</a>.',
    tailE=' Riwayatnya ada di <a href="{epsu}">halaman EPS {nm}</a>.',
    note='Data model per {date}; angka dihitung ulang setiap laporan kuartalan baru.',
    qf1=('Berapa EPS {nm} pada {Y}?',
         'Tidak ada konsensus analis yang mencapai {Y}. Dalam model kami, EPS 12 bulan hingga {mY} sekitar {y0} pada skenario pesimistis, {y1} pada skenario dasar, dan {y2} pada skenario optimistis.'),
    qf2=('Berapa nilai saham {nm} pada {Y}?',
         'Dengan P/E {pe0}, {pe1}, dan {pe2}, ketiga skenario menghasilkan sekitar {px0}, {px1}, dan {px2} per saham. Ini perhitungan skenario dengan asumsi yang disebutkan, bukan target harga.'),
    h2e='Perkiraan EPS {nm}: {fyy} dan {Y}', h2r='Perkiraan pendapatan {nm}: {fyy} dan {Y}', h2n='Laba bersih {nm} pada {Y}: tiga skenario',
    h2e0='EPS {nm} pada {Y}: tiga skenario', h2r0='Pendapatan {nm} pada {Y}: tiga skenario',
    h3est='Perkiraan analis', colse=['Terendah', 'Rata-rata', 'Tertinggi', 'Analis'], colse2=['Perkiraan rata-rata'], fyc='Tahun fiskal',
    adj='Perkiraan EPS adalah angka yang disesuaikan (non-GAAP), sedangkan riwayat di atas adalah EPS GAAP dari laporan ke SEC, jadi keduanya tidak sepenuhnya sebanding.',
    rngE='Untuk {Y}, model kami memberi rentang, bukan satu angka: EPS 12 bulan hingga {mY} sekitar {y0} (pesimistis), {y1} (dasar), dan {y2} (optimistis).',
    rngR='Untuk {Y}, model kami memberi pendapatan 12 bulan hingga {mY} sekitar {y0} (pesimistis), {y1} (dasar), dan {y2} (optimistis), dari {r0} dalam 12 bulan terakhir.',
    rngN='Model kami memberi laba bersih 12 bulan hingga {mY} sekitar {y0} (pesimistis), {y1} (dasar), dan {y2} (optimistis), dari {r0} dalam 12 bulan terakhir.',
    more='Asumsi dan harga saham yang tersirat dari angka itu ada di <a href="{fcu}">halaman perkiraan {nm}</a>.',
    qe1=('Berapa perkiraan EPS {nm} untuk {fyy}?', 'Sekitar {e0} per saham untuk {fy0} dan sekitar {e1} untuk {fy1}, menurut konsensus analis.'),
    qe2=('Berapa EPS {nm} pada {Y}?', 'Analis tidak menerbitkan perkiraan untuk {Y}. Model kami menempatkan EPS 12 bulan hingga {mY} sekitar {y0}, {y1}, atau {y2} pada skenario pesimistis, dasar, dan optimistis.'),
    qr1=('Berapa pendapatan {nm} pada {Y}?', 'Model kami menempatkan pendapatan 12 bulan hingga {mY} sekitar {y0}, {y1}, atau {y2} pada skenario pesimistis, dasar, dan optimistis.'),
    qn1=('Berapa laba bersih {nm} pada {Y}?', 'Model kami menempatkan laba bersih 12 bulan hingga {mY} sekitar {y0}, {y1}, atau {y2} pada skenario pesimistis, dasar, dan optimistis.'),
    faq='Pertanyaan umum',
    tf='{nm} ({t}) Target Harga {y0} dan Proyeksi {Y}: {tgt} ({up})', tadd=' dan proyeksi {Y}')

L['vi'] = dict(
    sc=['Kịch bản bi quan', 'Kịch bản cơ sở', 'Kịch bản lạc quan'], col='Kịch bản', fyw='năm tài chính {y}', per='12 tháng đến {m}',
    h2f='EPS và giá cổ phiếu {nm} năm {Y}: ba kịch bản',
    leadA=('Giới phân tích chỉ công bố dự báo lợi nhuận của {nm} đến {fy1}: khoảng {e0} mỗi cổ phiếu cho {fy0} và {e1} cho {fy1}. '
           'Năm {Y} không có dự báo đồng thuận, nên mọi con số EPS cho năm {Y} đều đến từ một mô hình. Dưới đây là mô hình của chúng tôi, cũng là mô hình trong công cụ tính DCF '
           'của chúng tôi, với đầy đủ các giả định.'),
    leadB=('Không có dự báo đồng thuận nào kéo dài đến năm {Y}, nên mọi con số EPS cho năm {Y} đều đến từ một mô hình. Dưới đây là mô hình của chúng tôi, cũng là mô hình '
           'trong công cụ tính DCF của chúng tôi, với đầy đủ các giả định.'),
    h3a='EPS trong 12 tháng đến {m} mỗi năm', h3b='Giả định của từng kịch bản',
    colsb=['Tăng trưởng doanh thu, hai năm đầu', 'Tăng trưởng dài hạn', 'Biên lợi nhuận ròng năm {ty}', 'Thay đổi số cổ phiếu mỗi năm'],
    how=('Tăng trưởng chậm dần mỗi năm từ mức ban đầu về mức dài hạn, còn biên lợi nhuận ròng đi theo đường thẳng từ {nm0} hiện nay (12 tháng gần nhất) '
         'đến mục tiêu vào năm {ty}. Số cổ phiếu giảm (mua lại) làm EPS tăng; số cổ phiếu tăng làm EPS bị pha loãng.'),
    h3c='Ý nghĩa đối với giá cổ phiếu năm {Y}',
    px=('Lấy EPS năm {Y} nhân với hệ số giá trên lợi nhuận (P/E) sẽ ra giá cổ phiếu: với P/E {pe0} ở kịch bản bi quan, {pe1} ở kịch bản cơ sở và {pe2} ở kịch bản lạc quan, '
        'cổ phiếu {nm} sẽ có giá khoảng {px0}, {px1} và {px2}. Đây là phép tính từ các giả định đã nêu, không phải dự báo hay giá mục tiêu.'),
    cmp='Để so sánh, giới phân tích kỳ vọng {e1} cho {fy1}; kịch bản cơ sở của chúng tôi cho {b1} trong 12 tháng đến {m1}.',
    tail='Bạn có thể thay đổi mọi giả định trong <a href="{dcf}">công cụ tính DCF</a>.',
    tailE=' Số liệu lịch sử có trên <a href="{epsu}">trang EPS của {nm}</a>.',
    note='Dữ liệu mô hình tính đến {date}; các con số được tính lại sau mỗi báo cáo quý mới.',
    qf1=('EPS của {nm} năm {Y} sẽ là bao nhiêu?',
         'Không có dự báo đồng thuận nào kéo dài đến năm {Y}. Trong mô hình của chúng tôi, EPS 12 tháng đến {mY} là khoảng {y0} ở kịch bản bi quan, {y1} ở kịch bản cơ sở và {y2} ở kịch bản lạc quan.'),
    qf2=('Cổ phiếu {nm} có thể đáng giá bao nhiêu vào năm {Y}?',
         'Với P/E {pe0}, {pe1} và {pe2}, ba kịch bản cho ra khoảng {px0}, {px1} và {px2} mỗi cổ phiếu. Đây là phép tính kịch bản theo các giả định đã nêu, không phải giá mục tiêu.'),
    h2e='Dự báo EPS của {nm}: {fyy} và {Y}', h2r='Dự báo doanh thu của {nm}: {fyy} và {Y}', h2n='Lợi nhuận ròng của {nm} năm {Y}: ba kịch bản',
    h2e0='EPS của {nm} năm {Y}: ba kịch bản', h2r0='Doanh thu của {nm} năm {Y}: ba kịch bản',
    h3est='Dự báo của giới phân tích', colse=['Thấp nhất', 'Trung bình', 'Cao nhất', 'Số nhà phân tích'], colse2=['Dự báo trung bình'], fyc='Năm tài chính',
    adj='Dự báo EPS là số liệu điều chỉnh (phi GAAP), còn số liệu lịch sử ở trên là EPS theo GAAP từ báo cáo gửi SEC, nên hai con số không hoàn toàn so sánh được.',
    rngE='Với năm {Y}, mô hình của chúng tôi đưa ra một khoảng thay vì một con số: EPS 12 tháng đến {mY} khoảng {y0} (bi quan), {y1} (cơ sở) và {y2} (lạc quan).',
    rngR='Với năm {Y}, mô hình của chúng tôi cho doanh thu 12 tháng đến {mY} khoảng {y0} (bi quan), {y1} (cơ sở) và {y2} (lạc quan), so với {r0} trong 12 tháng gần nhất.',
    rngN='Mô hình của chúng tôi cho lợi nhuận ròng 12 tháng đến {mY} khoảng {y0} (bi quan), {y1} (cơ sở) và {y2} (lạc quan), so với {r0} trong 12 tháng gần nhất.',
    more='Giả định và mức giá mà các con số này hàm ý có trên <a href="{fcu}">trang dự báo của {nm}</a>.',
    qe1=('Dự báo EPS của {nm} cho {fyy} là bao nhiêu?', 'Theo dự báo đồng thuận của giới phân tích, khoảng {e0} mỗi cổ phiếu cho {fy0} và khoảng {e1} cho {fy1}.'),
    qe2=('EPS của {nm} năm {Y} sẽ là bao nhiêu?', 'Giới phân tích không công bố dự báo cho năm {Y}. Mô hình của chúng tôi tính EPS 12 tháng đến {mY} khoảng {y0}, {y1} hoặc {y2} ở các kịch bản bi quan, cơ sở và lạc quan.'),
    qr1=('Doanh thu của {nm} năm {Y} sẽ là bao nhiêu?', 'Mô hình của chúng tôi tính doanh thu 12 tháng đến {mY} khoảng {y0}, {y1} hoặc {y2} ở các kịch bản bi quan, cơ sở và lạc quan.'),
    qn1=('Lợi nhuận ròng của {nm} năm {Y} sẽ là bao nhiêu?', 'Mô hình của chúng tôi tính lợi nhuận ròng 12 tháng đến {mY} khoảng {y0}, {y1} hoặc {y2} ở các kịch bản bi quan, cơ sở và lạc quan.'),
    faq='Câu hỏi thường gặp',
    tf='{nm} ({t}): Giá Mục Tiêu {y0} và Dự Báo {Y}, {tgt} ({up})', tadd=' và dự báo {Y}')

L['ar'] = dict(
    sc=['السيناريو المتشائم', 'السيناريو الأساسي', 'السيناريو المتفائل'], col='السيناريو', fyw='السنة المالية {y}', per='الاثنا عشر شهراً المنتهية في {m}',
    h2f='ربحية سهم {nm} وسعره في {Y}: ثلاثة سيناريوهات',
    leadA=('ينشر المحللون تقديرات أرباح {nm} حتى {fy1} فقط: نحو {e0} للسهم في {fy0} ونحو {e1} في {fy1}. '
           'لا يوجد إجماع للمحللين على عام {Y}، لذلك فإن أي رقم لربحية السهم في {Y} يأتي من نموذج. هذا نموذجنا، وهو النموذج نفسه المستخدم في حاسبة القيمة العادلة على الموقع، '
           'مع عرض كل افتراضاته.'),
    leadB=('لا يمتد إجماع المحللين حتى {Y}، لذلك فإن أي رقم لربحية السهم في {Y} يأتي من نموذج. هذا نموذجنا، وهو النموذج نفسه المستخدم في حاسبة القيمة العادلة على الموقع، '
           'مع عرض كل افتراضاته.'),
    h3a='ربحية السهم في الاثني عشر شهراً المنتهية في {m} من كل عام', h3b='افتراضات كل سيناريو',
    colsb=['نمو الإيرادات في أول سنتين', 'النمو طويل الأجل', 'هامش الربح الصافي في {ty}', 'تغير عدد الأسهم سنوياً'],
    how=('يتباطأ النمو كل عام من معدله الأولي نحو المعدل طويل الأجل، وينتقل هامش الربح الصافي بخط مستقيم من {nm0} اليوم (آخر 12 شهراً) إلى هدفه في {ty}. '
         'انخفاض عدد الأسهم (إعادة الشراء) يرفع ربحية السهم، وزيادته تخففها.'),
    h3c='ماذا يعني ذلك لسعر السهم في {Y}',
    px=('ضرب ربحية السهم في {Y} في مكرر الربحية يعطي سعراً للسهم: بمكرر {pe0} في السيناريو المتشائم و{pe1} في الأساسي و{pe2} في المتفائل، '
        'يكون سعر سهم {nm} نحو {px0} و{px1} و{px2}. هذه حسابات مبنية على افتراضات معلنة، وليست توقعات ولا أسعاراً مستهدفة.'),
    cmp='للمقارنة، يتوقع المحللون {e1} في {fy1}، ويعطي سيناريونا الأساسي {b1} في الاثني عشر شهراً المنتهية في {m1}.',
    tail='يمكنك تغيير كل الافتراضات في <a href="{dcf}">حاسبة القيمة العادلة</a>.',
    tailE='',
    note='بيانات النموذج حتى {date}، وتُعاد الحسابات مع كل تقرير فصلي جديد.',
    qf1=('كم ستبلغ ربحية سهم {nm} في {Y}؟',
         'لا يمتد إجماع المحللين حتى {Y}. وفي نموذجنا تبلغ ربحية السهم في الاثني عشر شهراً المنتهية في {mY} نحو {y0} في السيناريو المتشائم و{y1} في الأساسي و{y2} في المتفائل.'),
    qf2=('كم قد يساوي سهم {nm} في {Y}؟',
         'بمكرر ربحية {pe0} و{pe1} و{pe2} تعطي السيناريوهات الثلاثة نحو {px0} و{px1} و{px2} للسهم. هذه حسابات سيناريوهات بافتراضات معلنة، وليست أسعاراً مستهدفة.'),
    faq='أسئلة شائعة',
    tf='توقعات سهم {nm} ({t}) حتى {Y}: هدف {tgt} ({up})', tadd='')


def _date_text(lang, d):
    m = MONTHS[lang][d.month - 1]
    return {'en': '%s %d, %d' % (m, d.day, d.year), 'es': '%d de %s de %d' % (d.day, m, d.year), 'pt': '%d de %s de %d' % (d.day, m, d.year),
            'fr': '%d %s %d' % (d.day, m, d.year), 'it': '%d %s %d' % (d.day, m, d.year), 'de': '%d. %s %d' % (d.day, m, d.year),
            'tr': '%d %s %d' % (d.day, m, d.year), 'id': '%d %s %d' % (d.day, m, d.year), 'vi': 'ngày %d/%d/%d' % (d.day, d.month, d.year),
            'ja': '%d年%d月%d日' % (d.year, d.month, d.day), 'ko': '%d년 %d월 %d일' % (d.year, d.month, d.day),
            'ar': '%d %s %d' % (d.day, m, d.year)}[lang]


def _per(lang, month, year):
    m = MONTHS[lang][month - 1]
    if lang in ('ja',):
        return '%d年%s' % (year, m)
    if lang == 'ko':
        return '%d년 %s' % (year, m)
    if lang == 'vi':
        return '%s/%d' % (m, year)
    return '%s %d' % (m, year)


def _table(cols, rows, first, saqr):
    th = ''.join('<th>%s</th>' % c for c in [first] + cols)
    tb = ''.join('<tr><td>%s</td>%s</tr>' % (r[0], ''.join('<td>%s</td>' % v for v in r[1])) for r in rows)
    return ('<div class="tbl-wrap"><table class="fin">' if saqr else '<div class="tw"><table>') + \
        '<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, tb)


def block(kind, d, lang, fam, sd, ticker, nm):
    """HTML + FAQ for one page kind ('f', 'e', 'r', 'n'), or None."""
    md = model(d, sd)
    if not md:
        return None
    t = L[lang]
    saqr = lang == 'ar'
    an = analysts(d, sd, ticker)
    S, years = md['S'], md['years']
    Y = years[3]
    slug = ticker.lower().replace('.', '-')
    _, _, fcu, epsu, dcf = FAM[fam]
    fcu = fcu % slug
    epsu = (epsu % slug) if epsu else None
    mo = MONTHS[lang][md['month'] - 1]
    fyw = lambda dd: t['fyw'].format(y=dd.year)
    v = dict(nm=nm, Y=Y, m=mo, ty=md['ty'], nm0=pct(lang, round(md['nm0'], 1)), dcf=dcf, fcu=fcu, epsu=epsu or '',
             mY=_per(lang, md['month'], Y), date=_date_text(lang, TODAY),
             pe0=S[0]['pe'], pe1=S[1]['pe'], pe2=S[2]['pe'], px0=price(lang, S[0]['px']), px1=price(lang, S[1]['px']), px2=price(lang, S[2]['px']))
    has_an = 0 in an and 1 in an and an[0].get('eps') is not None and an[1].get('eps') is not None
    if has_an:
        v.update(e0=money(lang, an[0]['eps']), e1=money(lang, an[1]['eps']), fy0=fyw(an[0]['fy']), fy1=fyw(an[1]['fy']),
                 fy1y=an[1]['fy'].year,
                 fyy='%d–%d' % (an[0]['fy'].year, an[1]['fy'].year) if lang not in ('ja', 'ko') else ('%d・%d年度' % (an[0]['fy'].year, an[1]['fy'].year) if lang == 'ja' else '%d·%d 회계연도' % (an[0]['fy'].year, an[1]['fy'].year)))
    f = lambda s: s.format(**v)
    sec = '<section class="panel"><h2 class="sec-h">%s</h2>' if saqr else '<section class="card"><h2>%s</h2>'
    h3 = '<h3>%s</h3>'
    P = lambda s: '<p>%s</p>' % s
    end = '<p class="xnote">%s</p></section>' % f(t['note'])
    qa = []
    if kind == 'f':
        lead = t['leadA'] if has_an else t['leadB']
        rows = [(t['sc'][i], [money(lang, x) for x in S[i]['eps']]) for i in range(3)]
        ass = [(t['sc'][i], [pct(lang, S[i]['g1']), pct(lang, S[i]['g2']), pct(lang, S[i]['pm']), pct(lang, S[i]['sh'], True) if S[i]['sh'] else pct(lang, 0)])
               for i in range(3)]
        html = (sec % f(t['h2f']) + P(f(lead)) + h3 % f(t['h3a']) + _table([str(y) for y in years], rows, t['col'], saqr)
                + h3 % t['h3b'] + _table([c.format(ty=md['ty']) for c in t['colsb']], ass, t['col'], saqr) + P(f(t['how'])))
        if all(S[i]['px'] for i in range(3)):
            html += h3 % f(t['h3c']) + P(f(t['px']))
        if has_an:   # model period whose end is closest to the analysts' second fiscal year
            fy1 = an[1]['fy']
            tbest = min(range(4), key=lambda k: abs((dt.date(md['end'].year + k + 1, md['end'].month, 1) - fy1).days))
            v.update(b1=money(lang, S[1]['eps'][tbest]), m1=_per(lang, md['month'], years[tbest]))
            html += P(f(t['cmp']))
        tail = f(t['tail']) + (f(t['tailE']) if epsu and t.get('tailE') else '')
        html += P(tail) + end
        v.update(y0=money(lang, S[0]['eps'][3]), y1=money(lang, S[1]['eps'][3]), y2=money(lang, S[2]['eps'][3]))
        qa.append([f(t['qf1'][0]), f(t['qf1'][1])])
        if all(S[i]['px'] for i in range(3)):
            qa.append([f(t['qf2'][0]), f(t['qf2'][1])])
        return dict(html=html, qa=qa, faq_h=t['faq'])
    if saqr:
        return None
    if kind == 'e':
        v.update(y0=money(lang, S[0]['eps'][3]), y1=money(lang, S[1]['eps'][3]), y2=money(lang, S[2]['eps'][3]))
        html = sec % f(t['h2e'] if has_an else t['h2e0'])
        if has_an:
            rng = any(an[i].get('elo') is not None for i in (0, 1))
            if rng:
                rows = [(fyw(an[i]['fy']), [money(lang, an[i].get('elo')), money(lang, an[i]['eps']), money(lang, an[i].get('ehi')),
                                            str(an[i].get('en') or '—')]) for i in (0, 1)]
                html += h3 % t['h3est'] + _table(t['colse'], rows, t['fyc'], saqr)
            else:
                rows = [(fyw(an[i]['fy']), [money(lang, an[i]['eps'])]) for i in (0, 1)]
                html += h3 % t['h3est'] + _table(t['colse2'], rows, t['fyc'], saqr)
            html += '<p class="xnote">%s</p>' % t['adj']
            qa.append([f(t['qe1'][0]), f(t['qe1'][1])])
        html += P(f(t['rngE']) + ' ' + f(t['more'])) + end
        qa.append([f(t['qe2'][0]), f(t['qe2'][1])])
        return dict(html=html, qa=qa, faq_h=t['faq'])
    if kind == 'r':
        v.update(y0=big(lang, S[0]['rev'][3]), y1=big(lang, S[1]['rev'][3]), y2=big(lang, S[2]['rev'][3]), r0=big(lang, d['dcf']['base']['rev']))
        has_r = has_an and an[0].get('rev') and an[1].get('rev')
        html = sec % f(t['h2r'] if has_r else t['h2r0'])
        if has_r:
            rng = any(an[i].get('rlo') for i in (0, 1))
            if rng:
                rows = [(fyw(an[i]['fy']), [big(lang, an[i].get('rlo')), big(lang, an[i]['rev']), big(lang, an[i].get('rhi')),
                                            str(an[i].get('rn') or '—')]) for i in (0, 1)]
                html += h3 % t['h3est'] + _table(t['colse'], rows, t['fyc'], saqr)
            else:
                html += h3 % t['h3est'] + _table(t['colse2'], [(fyw(an[i]['fy']), [big(lang, an[i]['rev'])]) for i in (0, 1)], t['fyc'], saqr)
        rows = [(t['sc'][i], [big(lang, x) for x in S[i]['rev']]) for i in range(3)]
        html += _table([str(y) for y in years], rows, t['col'], saqr)
        html += P(f(t['rngR']) + ' ' + f(t['more'])) + end
        qa.append([f(t['qr1'][0]), f(t['qr1'][1])])
        return dict(html=html, qa=qa, faq_h=t['faq'])
    if kind == 'n':
        if d['dcf']['base']['ni'] <= 0:
            return None
        v.update(y0=big(lang, S[0]['ni'][3]), y1=big(lang, S[1]['ni'][3]), y2=big(lang, S[2]['ni'][3]), r0=big(lang, d['dcf']['base']['ni']))
        rows = [(t['sc'][i], [big(lang, x) for x in S[i]['ni']]) for i in range(3)]
        html = sec % f(t['h2n']) + _table([str(y) for y in years], rows, t['col'], saqr) + P(f(t['rngN']) + ' ' + f(t['more'])) + end
        qa.append([f(t['qn1'][0]), f(t['qn1'][1])])
        return dict(html=html, qa=qa, faq_h=t['faq'])
    return None


# ------------------------------------------------------------------ title
def _retitle(doc, new):
    m = re.search(r'<title>(.*?)</title>', doc, flags=re.S)
    if not m or not new:
        return doc
    old_h = m.group(1)
    old = H.unescape(old_h)
    new_h = H.escape(new, quote=False)
    head_end = doc.find('</head>')
    head, rest = (doc[:head_end], doc[head_end:]) if head_end > 0 else (doc, '')
    head = head.replace('<title>%s</title>' % old_h, '<title>%s</title>' % new_h, 1)
    for a, b in ((H.escape(old, quote=True), H.escape(new, quote=True)), (old_h, new_h), (json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1])):
        if a and a != b:
            head = head.replace('content="%s"' % a, 'content="%s"' % b).replace('"name": "%s"' % a, '"name": "%s"' % b).replace('"name":"%s"' % a, '"name":"%s"' % b)
    return head + rest


def new_title(kind, doc, d, lang, nm, ticker, md, an_tgt):
    m = re.search(r'<title>(.*?)</title>', doc, flags=re.S)
    if not m:
        return None
    old = H.unescape(m.group(1)).strip()
    t = L[lang]
    Y = md['years'][3]
    if kind == 'f':
        px = (d.get('market') or {}).get('price')
        if not (an_tgt and px):
            return None
        y0 = (TODAY + dt.timedelta(days=365)).year
        up = pct(lang, round((an_tgt / px - 1) * 100, 1), True)
        tgt = ('%.0f$' % an_tgt) if lang == 'ar' else price(lang, an_tgt)
        sfx = re.search(r'\s\|\s[^|0-9]{1,30}$', old)     # brand suffix some sites put in the title (Saqr: " | صقر")
        sfx = sfx.group(0) if sfx else ''
        full = t['tf'].format(nm=nm, t=ticker, y0=y0, Y=Y, tgt=tgt, up=up)
        cands = [full, re.sub(r'\s*[(（]\s*[+−-][^)）]*[)）]', '', full),   # without the upside in brackets
                 t['tf'].format(nm=ticker, t=ticker, y0=y0, Y=Y, tgt=tgt, up=up).replace('%s (%s)' % (ticker, ticker), ticker).replace('%s(%s)' % (ticker, ticker), ticker)]
        for c in cands:
            if len(c) + len(sfx) <= 70:
                return c + sfx
        return None
    add = t.get('tadd', '').format(Y=Y)
    if not add:
        return None
    mm = re.search(r'((?:19|20)\d\d)\s*[-–〜~]\s*((?:19|20)\d\d)(年)?', old)
    if not mm:
        return None
    new = old[:mm.end()] + add + old[mm.end():]
    return new if len(new) <= 75 else None


# ------------------------------------------------------------------ entry point
def apply(url, doc, lang, family, sd, cdir=None, seg=None):
    try:
        fam = FAM[family]
        mt = re.match(fam[0], url)
        if not mt or lang not in L:
            return doc
        kind = fam[1].get(mt.group(2))
        if not kind:
            return doc
        if cdir and PE.has(url, cdir, seg):
            return doc
        d = _stock(sd, mt.group(1))
        if not d:
            return doc
        ticker = d.get('ticker') or mt.group(1).upper()
        nm = short_name(d)
        if lang in ('ja', 'ko'):   # these sites write many names in their own script (テスラ, 테슬라): take it from the title
            mm = re.search(r'<title>\s*([^<(（]{1,40}?)\s?[(（]%s[)）]' % re.escape(ticker), doc)
            if mm and mm.group(1).strip():
                nm = mm.group(1).strip()
        if lang == 'ar':
            mm = re.search(r'<title>\s*توقعات سهم (.+?) \(', doc)
            if not mm:
                return doc
            nm = mm.group(1).strip()
        x = block(kind, d, lang, family, sd, ticker, nm)
        if not x:
            return doc
        doc = PE.insert(doc, x, url)
        md = model(d, sd)
        nt = new_title(kind, doc, d, lang, nm, ticker, md, analysts(d, sd, ticker).get('tgt'))
        if nt:
            doc = _retitle(doc, nt)
        return doc
    except Exception as ex:
        print('scen2030 failed on', url, ex)
        return doc
