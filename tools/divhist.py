"""Dividend history section for the dividend tab of every stock site (Dec 2026 SEO upgrade, live from 15 Dec).

Search Console (10 Dec): dividend tabs averaged positions 50-90 for "<company> dividend", "<company> dividend history".
Page one (macrotrends, gurufocus, HL) shows the complete payment history since the first dividend, the number of years of
increases, and the next ex-dividend and payment dates. This module adds exactly that, from our own data:

- every payment (ex-date, amount per share, split-adjusted): stock-data branch "dividends" (dividends.py, weekly)
- next ex-dividend date and payment date: branch "keystats" (dates.exdiv / dates.divpay)

    import divhist
    doc = divhist.apply(url, doc, lang, sd, seg)     # in each site's write(), next to page_extra.apply

It inserts one section before the FAQ block (via page_extra.insert) and three FAQ answers. A page with no data is unchanged.
facts(t, sd) returns the numbers for titles and descriptions.
"""
import datetime as dt
import io
import json
import os
import re
import subprocess
import tarfile

import page_extra

_D, _K, _LOADED, _SD = {}, {}, [False], [None]
DIVSEG = {'dividend', 'dividends', 'dividendos', 'dividende', 'dividendi', 'dividendes', 'dividen', 'co-tuc', 'temettu',
          'temettuler', 'haitou', 'baedang', 'baedanggeum'}


def _archive(sd, branch):
    try:
        raw = subprocess.run(['git', '-C', sd, 'archive', 'origin/' + branch], capture_output=True, timeout=180).stdout
        return tarfile.open(fileobj=io.BytesIO(raw)) if raw else None
    except Exception as ex:
        print('divhist: no branch', branch, ex)
        return None


def load(sd):
    _SD[0] = _SD[0] or sd
    if _LOADED[0]:
        return
    _LOADED[0] = True
    tf = _archive(sd, 'dividends')
    if tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.endswith('.json'):
                try:
                    _D[os.path.basename(m.name)[:-5]] = json.load(tf.extractfile(m))
                except Exception:
                    pass
    tf = _archive(sd, 'keystats')
    if tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.endswith('.json'):
                t = os.path.basename(m.name)[:-5]
                if t in _D:
                    try:
                        _K[t] = json.load(tf.extractfile(m)).get('dates') or {}
                    except Exception:
                        pass
    print('divhist: payment histories', len(_D), 'with dates', len(_K))


def _exact(t, pays, splits, sd):
    """Yahoo rounds recent amounts to 3 decimals (AT&T 0.2775 -> 0.278). The SEC build keeps each quarter's dividend per
    share as the company tags it (data/stocks/<T>.json "dps_q"): a payment after the last split whose 3-decimal amount is
    that exact figure rounded takes the exact figure. Nothing else changes."""
    sd = sd or _SD[0]
    try:
        q = json.load(open(os.path.join(sd, 'data', 'stocks', t + '.json'))).get('dps_q') if sd else None
    except Exception:
        q = None
    if not q:
        return pays
    last_split = max((dt.date.fromisoformat(d) for d, r in splits), default=dt.date(1900, 1, 1))
    exact = [(dt.date.fromisoformat(e), v) for s0, e, v in q if abs(v * 1000 - round(v * 1000)) > 1e-6]
    out = []
    for d, a in pays:
        if d > last_split and abs(a * 1000 - round(a * 1000)) < 1e-6:
            for e, v in exact:
                if -120 <= (d - e).days <= 200 and int(v * 1000 + 0.5 + 1e-9) / 1000.0 == round(a, 3):
                    a = round(v, 6)
                    break
        out.append((d, a))
    return out


def facts(t, sd=None, today=None):
    """Numbers for one company, or None. Specials (a payment above 2.5x the median of its year's payments, or above 2.5x
    the previous regular payment) are kept in the payment list but left out of the yearly rate and the streak."""
    if sd:
        load(sd)
    x = _D.get(t)
    if not x or not x.get('pays'):
        return None
    today = today or dt.date.today()
    pays = [(dt.date.fromisoformat(d), a) for d, a in x['pays'] if a and a > 0]
    if len(pays) < 4:
        return None
    # duplicate records: two payments within 10 days - keep the one closer to its neighbours' level
    clean = []
    for i, (d, a) in enumerate(pays):
        if clean and (d - clean[-1][0]).days <= 10:
            ref = clean[-2][1] if len(clean) >= 2 else (pays[i + 1][1] if i + 1 < len(pays) else a)
            if abs(a - ref) < abs(clean[-1][1] - ref):
                clean[-1] = (d, a)
            continue
        clean.append((d, a))
    pays = clean
    pays = _exact(t, pays, x.get('splits') or [], sd)
    reg = []
    for i, (d, a) in enumerate(pays):
        prev = pays[i - 1][1] if i else None
        nxt = pays[i + 1][1] if i + 1 < len(pays) else None
        # a one-off: well above both neighbours (a resumed dividend or a big raise is followed by similar amounts)
        special = bool(prev and a > 1.6 * prev and (nxt is None or a > 1.6 * nxt))
        reg.append((d, a, special))
    years = {}
    for d, a, sp in reg:
        y = years.setdefault(d.year, {'total': 0.0, 'n': 0, 'last': None, 'special': 0.0, 'rs': 0.0, 'rn': 0})
        y['total'] += a
        y['n'] += 1
        if sp:
            y['special'] += a
        else:
            y['last'] = a
            y['rs'] += a
            y['rn'] += 1
    for yy, y in years.items():
        rp = sorted(a for d, a, sp in reg if d.year == yy and not sp)
        y['mean'] = (rp[len(rp) // 2] if len(rp) % 2 else (rp[len(rp) // 2 - 1] + rp[len(rp) // 2]) / 2) if rp else None   # median
    cur = today.year
    full = sorted(y for y in years if y < cur)
    # streak: consecutive complete years whose median regular payment is higher than the year before. Old amounts are
    # tiny after split adjustment and stored with little precision, so the check only goes back to START; a run that
    # reaches it is shown as "at least".
    START = 1995
    streak, since, capped = 0, None, False
    for i in range(len(full) - 1, 0, -1):
        a, b = years[full[i]], years[full[i - 1]]
        if full[i - 1] < START:
            capped = True
            break
        if full[i] - full[i - 1] != 1 or not a['mean'] or not b['mean'] or a['mean'] <= b['mean'] * 1.0005:
            break
        streak += 1
        since = full[i - 1]
    last10 = [y for y in full[-11:]]
    raised10 = sum(1 for i in range(1, len(last10)) if last10[i] - last10[i - 1] == 1 and years[last10[i]]['mean'] and years[last10[i - 1]]['mean']
                   and years[last10[i]]['mean'] > years[last10[i - 1]]['mean'] * 1.0005)
    # years paid in a row up to now (gaps of a whole calendar year break it)
    paid = 0
    ys = sorted(years)
    for i in range(len(ys) - 1, -1, -1):
        if i < len(ys) - 1 and ys[i + 1] - ys[i] != 1:
            break
        paid += 1
    # the run reaches our first record: Yahoo's history starts in the 1960s-80s for old payers (Coca-Cola: 1970, paying since 1920)
    # (or starts after a gap in the sparse old records: NextEra 1973, then 1983 on); "at least" stays true either way
    paid_from = ys[len(ys) - paid] if paid else None
    paid_cap = bool(paid_from and paid_from <= 1990)
    k = _K.get(t) or {}
    nxt_ex = dt.datetime.utcfromtimestamp(k['exdiv']).date() if k.get('exdiv') else None
    nxt_pay = dt.datetime.utcfromtimestamp(k['divpay']).date() if k.get('divpay') else None
    last_d, last_a = pays[-1]
    if nxt_ex and nxt_ex <= last_d - dt.timedelta(days=1):
        nxt_ex = None
    freq = years.get(full[-1], {}).get('n') if full else None
    return dict(t=t, first=pays[0][0], n=len(pays), pays=reg, years=years, full=full, streak=streak, since=since, capped=capped,
                raised10=raised10, of10=max(len(last10) - 1, 0), paid_years=paid, paid_cap=paid_cap, paid_from=paid_from,
                last=(last_d, last_a), next_ex=nxt_ex if (nxt_ex and nxt_ex >= today) else None,
                next_pay=nxt_pay if (nxt_pay and nxt_pay >= today) else None, freq=freq,
                currency=x.get('currency') or 'USD', splits=x.get('splits') or [])


# ---------------------------------------------------------------- words per site language
T = {
 'en': dict(h='Every dividend payment since {first}', streak='Years of dividend increases', streak_v='{n} in a row (since {y})', streak_cap='at least {n} in a row (we check back to 1995)', streak_0='no unbroken run',
            paid_cap='at least {n} (our unbroken records start in {y})',
            paid='Years paying without a break', nex='Next ex-dividend date', npay='Next payment date', last='Latest payment', unk='not announced yet',
            yh='Dividend per share by year', y='Year', tot='Total per share', chg='Change', n='Payments', ph='Last 12 payments', exd='Ex-dividend date', amt='Amount',
            all='All {n} payments since {first}', part='{y} (so far)', spec='incl. special {a}',
            note='Per-share amounts adjusted for stock splits ({sp}); ex-dividend dates as recorded by the exchange. "Years of increases" is our count of complete calendar years in which the regular dividend rate at year end was higher than a year earlier; special dividends are left out. Companies count their own streaks in slightly different ways.',
            q1='How many years in a row has {nm} raised its dividend?', a1='By our count {n} complete years in a row, since {y}: the regular dividend at the end of each year was higher than a year earlier.',
            a1cap='At least {n} complete years in a row: our reliable records go back to 1995 and the run continues before that. The company may count more years in its own announcements.',
            a1z='{nm} has not raised its regular dividend in each of the last complete years, so there is no unbroken run of increases right now.',
            q2='When is {nm}’s next ex-dividend date?', a2='{d}. You must own the shares before that date to receive the next dividend{p}.', a2p=', which is paid on {d}',
            a2u='The next ex-dividend date has not been announced yet. The latest payment was {a} per share, ex-dividend on {d}.',
            q3='Since when has {nm} paid a dividend?', a3='Our records start with a payment on {d}; {n} payments in total since then.', nosplit='none'),
}
# other languages: filled in tools/divhist_i18n.py (same keys) so this file stays readable
try:
    from divhist_i18n import T as _TI
    T.update(_TI)
except Exception:
    pass


# sites whose build ends with numloc.tree(): they turn English numbers into the local form themselves, and would read a
# local 0,278 as the English thousands 0,278 -> 0.278. Give them English numbers.
NUMLOC = {'de', 'pt', 'it', 'fr', 'id', 'vi'}


def _pct(c, lang):
    s = '%.1f' % (abs(c) * 100)
    sg = '+' if c >= 0 else '−'
    if T.get(lang, {}).get('pct_before'):
        return sg + '%' + s
    return sg + s + '%'


def _money(v, cur, lang):
    s = ('%.4f' % v).rstrip('0')
    if s.endswith('.'):
        s += '00'
    elif len(s.split('.')[1]) == 1:
        s += '0'
    if lang in NUMLOC:
        return {'USD': '$'}.get(cur, cur + ' ') + s
    if lang not in ('en', 'ja', 'ko', 'ar') and lang in T and T[lang].get('dec') == ',':
        s = s.replace('.', ',')
    sym = {'USD': '$'}.get(cur, cur + ' ')
    return (s + ' ' + sym.strip()) if T.get(lang, {}).get('sym_after') else (sym + s)


def _date(d, lang):
    f = T.get(lang, {}).get('datefmt')
    if f:
        return f(d)
    return d.strftime('%b %-d, %Y')


def block(f, nm, lang='en'):
    w = T.get(lang) or T['en']
    cur = f['currency']
    m = lambda v: _money(v, cur, lang)
    D = lambda d: _date(d, lang)
    if f['streak'] and f.get('capped'):
        sv = w.get('streak_cap', T['en']['streak_cap']).format(n=f['streak'])
    elif f['streak']:
        sv = w['streak_v'].format(n=f['streak'], y=f['since'])
    else:
        sv = w['streak_0']
    kv = [(w['streak'], sv),
          (w['paid'], w.get('paid_cap', T['en']['paid_cap']).format(n=f['paid_years'], y=f['paid_from']) if f.get('paid_cap') else str(f['paid_years'])),
          (w['nex'], D(f['next_ex']) if f['next_ex'] else w['unk']),
          (w['npay'], D(f['next_pay']) if f['next_pay'] else w['unk']),
          (w['last'], '%s · %s' % (m(f['last'][1]), D(f['last'][0])))]
    yrs = sorted(f['years'], reverse=True)
    rows = []
    for i, y in enumerate(yrs):
        v = f['years'][y]
        pv = f['years'].get(y - 1)
        chg = (v['total'] / pv['total'] - 1) if (pv and pv['total'] and y < dt.date.today().year) else None
        lab = w['part'].format(y=y) if y >= dt.date.today().year else str(y)
        sp = (' <small>(%s)</small>' % w['spec'].format(a=m(v['special']))) if v['special'] else ''
        rows.append('<tr><th>%s</th><td>%s%s</td><td>%s</td><td>%d</td></tr>' % (
            lab, m(v['total']), sp, _pct(chg, lang) if chg is not None else '—', v['n']))
    head = '<tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>' % (w['y'], w['tot'], w['chg'], w['n'])
    show, rest = rows[:15], rows[15:]
    ytab = '<div class="tw"><table><thead>%s</thead><tbody>%s</tbody></table></div>' % (head, ''.join(show))
    if rest:
        ytab += '<details><summary>%s</summary><div class="tw"><table><thead>%s</thead><tbody>%s</tbody></table></div></details>' % (
            w['all'].format(n=f['n'], first=f['first'].year), head, ''.join(rest))
    last12 = f['pays'][-12:][::-1]
    prow = []
    for i, (d, a, sp) in enumerate(last12):
        nxt = last12[i + 1] if i + 1 < len(last12) else None
        chg = (a / nxt[1] - 1) if (nxt and nxt[1] and not sp and not nxt[2]) else None
        prow.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (D(d), m(a), _pct(chg, lang) if chg else '—'))
    ptab = '<div class="tw"><table><thead><tr><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>' % (
        w['exd'], w['amt'], w['chg'], ''.join(prow))
    sp = ', '.join('%s %s' % (D(dt.date.fromisoformat(d)), r.replace('.0', '')) for d, r in f['splits']) or w['nosplit']
    html = ('<section class="card"><h2>%s</h2><div class="kv">%s</div><h3>%s</h3>%s<h3>%s</h3>%s<p class="note">%s</p></section>'
            % (w['h'].format(first=f['first'].year), ''.join('<div><small>%s</small><b>%s</b></div>' % x for x in kv),
               w['yh'], ytab, w['ph'], ptab, w['note'].format(sp=sp)))
    if f['streak'] and f.get('capped'):
        a1 = w.get('a1cap', T['en']['a1cap']).format(n=f['streak'])
    elif f['streak']:
        a1 = w['a1'].format(n=f['streak'], y=f['since'])
    else:
        a1 = w['a1z'].format(nm=nm)
    qa = [(w['q1'].format(nm=nm), a1)]
    if f['next_ex']:
        qa.append((w['q2'].format(nm=nm), w['a2'].format(d=D(f['next_ex']), p=w['a2p'].format(d=D(f['next_pay'])) if f['next_pay'] else '')))
    else:
        qa.append((w['q2'].format(nm=nm), w['a2u'].format(a=m(f['last'][1]), d=D(f['last'][0]))))
    qa.append((w['q3'].format(nm=nm), w['a3'].format(d=D(f['first']), n=f['n'])))
    return dict(html=html, qa=qa)


_TAB = re.compile(r'^/[a-z-]+/([a-z0-9.\-]+)/([a-z-]+)/$')


def apply(url, doc, lang, sd, seg=None, name_of=None):
    """Add the section to a dividend tab page. name_of(ticker) -> display name (default: the page's h1 up to ' (')."""
    try:
        u = url
        if seg:
            try:
                u = '/' + '/'.join(seg(p) for p in url.strip('/').split('/')) + '/'
            except Exception:
                u = url
        mt = _TAB.match(u) or _TAB.match(url)
        if not mt or mt.group(2) not in DIVSEG:
            return doc
        t = mt.group(1).upper()
        load(sd)
        f = facts(t)
        if not f:
            return doc
        nm = name_of(t) if name_of else None
        if not nm:
            h = re.search(r'<h1[^>]*>(.*?)</h1>', doc, flags=re.S)
            nm = re.sub(r'<[^>]+>', '', h.group(1)).split(' (')[0].strip() if h else t
        b = block(f, nm, lang)
        # block() returns {html, qa}: the calculator links go inside its html (adding a str to the dict raised on every page, 15-16 Dec)
        b = dict(b, html=b.get('html', '') + calc_links(sd, lang, t))
        return page_extra.insert(doc, b, url)
    except Exception as ex:
        print('divhist failed on', url, ex)
        return doc


_CL = {}


def _esc(s):
    import html
    return html.escape(s, quote=False)


def calc_links(sd, lang, t):
    """Links from a dividend tab to the site's own dividend-income and stock-return calculators, pre-filled with the ticker
    (15 Dec 2026: the calculators had no links from stock pages and no Google impressions). Not on the Arabic/Farsi sites,
    where a Latin ticker would sit inside the right-to-left text."""
    if lang in ('ar', 'fa'):
        return ''
    try:
        if lang not in _CL:
            import fintools
            _CL[lang] = fintools.strings(sd, lang)
        L = _CL[lang]
        return ('<p class="calc-links" style="margin:14px 0 0">🧮 <a href="%s#%s">%s: %s</a> · <a href="%s#%s">%s: %s</a></p>'
                % (L["url_div"], t, _esc(L["n_div"]), t, L["url_sret"], t, _esc(L["n_sret"]), t))
    except Exception as ex:
        print('divhist calc links', lang, ex)
        return ''


# ---------------------------------------------------------------- dividend tab title (Dec 2026, branch seo-1215)
TITLE = {
 'en': '{nm} ({t}) Dividend History: {n} Years, {y} Yield',
 'es': '{nm} ({t}): historial de dividendos, {n} años, {y}',
 'de': '{nm} ({t}) Dividenden-Historie: {n} Jahre, {y} Rendite',
 'pt': '{nm} ({t}): histórico de dividendos, {n} anos, DY {y}',
 'it': '{nm} ({t}): dividendi da {n} anni, rendimento {y}',
 'fr': '{nm} ({t}) : historique des dividendes, {n} ans, {y}',
 'tr': '{nm} ({t}) temettü geçmişi: {n} yıl, {y} verim',
 'id': 'Riwayat dividen {nm} ({t}): {n} tahun, yield {y}',
 'vi': 'Lịch sử cổ tức {nm} ({t}): {n} năm, tỷ suất {y}',
 'ja': '{nm}（{t}）配当履歴：{n}年連続、利回り{y}',
 'ko': '{nm}({t}) 배당 내역: {n}년 연속, 수익률 {y}',
}


def title(t, nm, lang, yld, max_len=62):
    """'<Name> (<T>) Dividend History: <years paid in a row> Years, <yield> Yield' in the site language, or None when the
    facts are missing or the title would be longer than max_len (the caller then keeps its current title).
    yld is the yield already formatted by the site (e.g. '2.8%', '2,8 %')."""
    try:
        load(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        f = facts(t)
        if not f or not f.get('paid_years') or not yld or yld in ('—', '-', 'n/a'):
            return None
        s = TITLE.get(lang, TITLE['en']).format(nm=nm, t=t, n=f['paid_years'], y=yld)
        return s if len(s) <= max_len else None
    except Exception:
        return None
