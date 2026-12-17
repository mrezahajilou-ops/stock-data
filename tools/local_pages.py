"""Home-market stock pages for the language sites (Dec 2026): Frankfurt on aktienadler.com, Paris on boursefaucon.com,
Milan on borsafalco.com, Madrid and Mexico City on bolsacondor.com, Istanbul on borsakartal.com, Jakarta on sahamelang.com,
Ho Chi Minh City on cophieudaibang.com, Riyadh and Abu Dhabi/Dubai on saqrmarkets.com.

One engine, one language pack per edition (tools/local_pages_i18n.py). Same rules as the Tokyo/Seoul/Sao Paulo pages
(kabutaka local_ja.py, jusikmae local_ko.py, bolsagaviao local_pt.py), which this generalises:
  - data: stock-data branch "local", <market>.json, written after each trading day by local.py (end-of-day, not live);
  - money in the company's own trading currency; a company that reports in US dollars is converted at the day's rate;
  - P/E from market value / last-12-month net income, P/B from market value / latest equity (immune to share-class and
    split errors of the data provider); implausible values are dropped and the reason is written under the table;
  - no row of dashes for a missing figure: the note under the table says why it is missing;
  - market news style: what the numbers are, no advice.
Numbers are written in the US format (1,234.5); each site's numloc pass rewrites them into the local convention, except
multiples (5.2x), which numloc leaves alone and are therefore written in the local decimal style here.

build(sd, lang, market, helpers, paged) -> [dict(url, title, desc, html, ld, date)]
  helpers: dict(fecha=fn(date) -> local date text, TODAY=date, MONTH=text, bars=fn(title, vals, fmt[, color]) -> svg html)
"""
import json, subprocess, statistics, hashlib, html as H, datetime as dt, time

from local_pages_i18n import PACKS, MARKET

e = lambda s: H.escape(str(s if s is not None else ''), quote=True)


def _load(sd, market, tries=3):
    """Read <market>.json from the stock-data branch "local". The site build scripts fetch that branch with "|| true",
    so one failed fetch used to publish the site without its home-market pages (16 Dec 2026: 48 Jakarta pages vanished
    from sahamelang.com in one build). When the data is missing, fetch the branch again before giving up."""
    for i in range(tries):
        try:
            d = json.loads(subprocess.run(['git', '-C', sd, 'show', 'origin/local:%s.json' % market],
                                          capture_output=True, timeout=60).stdout or b'null')
        except Exception:
            d = None
        if d and d.get('rows'):
            return d
        if i + 1 < tries:
            print('local_pages %s: data branch missing, fetching it again (try %d)' % (market, i + 2))
            try:
                subprocess.run(['git', '-C', sd, 'fetch', '-q', '--depth', '1', 'origin', '+local:refs/remotes/origin/local'],
                               capture_output=True, timeout=180)
            except Exception:
                pass
            time.sleep(5 * (i + 1))
    return None


def series(r, k):
    return (r.get('ts') or {}).get(k) or []


def last(r, k):
    return (series(r, k) or [[None, None]])[-1][1]


def ret(wk, weeks):
    if not wk or len(wk) <= weeks:
        return None
    a, b = wk[-1 - weeks][1], wk[-1][1]
    return (b / a - 1) if a else None


def pick(code, *opts):
    return opts[int(hashlib.md5(code.encode()).hexdigest(), 16) % len(opts)]


class Fmt:
    """Number writing for one edition and one market's currency."""

    def __init__(self, L, M):
        self.L, self.M = L, M

    def money(self, v):
        if v is None:
            return None
        a, sg = abs(v), ('−' if v < 0 else '')
        for lim, key in ((1e12, 'T'), (1e9, 'B'), (1e6, 'M')):
            if a >= lim:
                u = self.M['units'][key]
                if u is None:
                    continue
                n = a / lim
                num = ('%.2f' % n) if n < 10 else ('%.1f' % n) if n < 1000 else '{:,.0f}'.format(n)
                return sg + self.M['big'] % dict(n=num, u=u)
        return sg + self.M['small'] % dict(n='{:,.0f}'.format(a))

    def px(self, v):
        if v is None:
            return None
        a = abs(v)
        d = 0 if self.M.get('pxd', 2) == 0 else (4 if a < 1 else 2)
        num = ('{:,.%df}' % d).format(a)
        if d == 4:   # 0.4900 -> 0.49, 0.3245 stays
            num = num.rstrip('0')
            num = num + '0' * max(0, 2 - len(num.split('.')[1]))
        out = self.M['price'] % dict(n=num)
        return (('\u2066−\u2069' if self.L.get('rtl') else '−') + out) if v < 0 else out

    def pc(self, v, d=1, sign=False):
        if v is None:
            return None
        s = ('%.' + str(d) + 'f') % (abs(v) * 100)
        s = self.L.get('pct', '%s%%') % s
        out = (('+' if v >= 0 else '−') if sign else ('−' if v < 0 else '')) + s
        return ('\u2066%s\u2069' % out) if (self.L.get('rtl') and out[:1] in '+−') else out

    def x(self, v):
        if v is None:
            return None
        return ('%.1f' % v).replace('.', self.L['dec']) + self.L.get('xs', 'x')


def clean(r, fx, cur):
    # a company that reports in US dollars: convert its statements into the trading currency at the day's rate
    r['usd'] = bool(fx and r.get('fcur') == 'USD' and cur != 'USD')
    if r['usd']:
        # revenue comes from another source than the other series and is sometimes already in the trading currency
        # (Turkish Airlines): convert it only if that brings it in line with market value / price-to-sales
        rv = last(r, 'annualTotalRevenue')
        tgt = (r['mcap'] / r['ps']) if (r.get('ps') and r.get('mcap')) else None
        conv_rev = True
        if rv and tgt and rv > 0:
            import math
            conv_rev = abs(math.log(rv * fx / tgt)) < abs(math.log(rv / tgt))
        for key, pts in (r.get('ts') or {}).items():
            if key.endswith('DilutedEPS') or (key.endswith('TotalRevenue') and not conv_rev):
                continue
            r['ts'][key] = [[d, v * fx] for d, v in pts]
    r['pe_y'] = r.get('pe')   # the provider's own price / earnings per share, kept for the market-value check in build()
    ni = last(r, 'trailingNetIncomeCommonStockholders')
    if r.get('sh') and r.get('mcap') and r.get('price') and ni and ni > 0 and r['pe_y'] and r['pe_y'] > 0:
        # market value wrong = it matches neither price x shares nor the provider's own price/earnings (Lindt: a second share
        # class counted at the first one's price). Either test alone is normal: several share classes (Volkswagen) or one-off
        # profits (BASF)
        r['mcap_bad'] = (not 0.75 <= r['price'] * r['sh'] / r['mcap'] <= 1.33) and not 0.6 <= (r['mcap'] / ni) / r['pe_y'] <= 1.67
    q = [v for _, v in series(r, 'quarterlyNetIncomeCommonStockholders')]
    if ni and len(q) >= 4 and sum(q[-4:]) and not 0.75 <= ni / sum(q[-4:]) <= 1.33:
        # the provider's 12-month profit does not match its own last four quarters: no P/E rather than a wrong one
        r['pe_bad'] = True
        r.pop('pe', None); r.pop('fpe', None)
        ni = None
    if ni and ni > 0 and r.get('mcap'):
        r['pe'] = r['mcap'] / ni
    elif ni is not None and ni <= 0:
        r.pop('pe', None)
    if r.get('pe') is not None and (r['pe'] <= 0 or r['pe'] > 500):
        r.pop('pe')
    eq = last(r, 'quarterlyStockholdersEquity')
    if eq and eq > 0 and r.get('mcap'):
        pb = r['mcap'] / eq
        if r.get('pb') is None or not 0.7 <= r['pb'] / pb <= 1.4:
            r['pb'] = pb
    if r.get('pb') is not None and not 0 < r['pb'] < 200:
        r.pop('pb')
    if r.get('pe') and r.get('fpe') and r['fpe'] > 0 and len(q) < 4 and not 0.3 <= r['fpe'] / r['pe'] <= 2.2:
        # half-yearly reporters have no quarters to check the 12-month profit against; when it is this far from the
        # expected profit (spin-offs, write-downs: Holcim after Amrize) neither P/E is shown
        r['pe_odd'] = True
        r.pop('pe', None); r.pop('fpe', None)
    if r.get('fpe') is not None and (r['fpe'] <= 0 or (r.get('pe') and not 0.3 <= r['fpe'] / r['pe'] <= 2.2)):
        r['fpe_bad' if r['fpe'] > 0 else 'fpe_neg'] = True
        r.pop('fpe')
    paid = last(r, 'annualCashDividendsPaid')
    if paid and r.get('mcap'):
        real = abs(paid) / r['mcap']
        if not r.get('divy') or r['divy'] > real * 4 or r['divy'] < real / 4:
            r['divy'], r['dps'], r['div_real'] = real, real * r['price'], True
    if (r.get('divy') or 0) > 0.25:
        r.pop('divy', None); r.pop('dps', None)
    if r.get('roe') is not None and not -2 < r['roe'] < 2:
        r.pop('roe')
    w = [c for _, c in (r.get('wk') or [])[-52:]]
    if w and (r.get('hi52') is None or not (max(w) * 0.95 <= r['hi52'] <= max(w) * 1.25)):
        r['hi52'] = max(w + [r['price']])
    if w and (r.get('lo52') is None or not (min(w) * 0.8 <= r['lo52'] <= min(w) * 1.05)):
        r['lo52'] = min(w + [r['price']])
    if r.get('tgt') and not 0.4 <= r['tgt'] / r['price'] <= 3:
        r.pop('tgt', None)
    r['fin'] = r.get('sector') == 'Financial Services'
    if r['fin']:
        r.pop('om', None)
    # operating income series that disagrees with the reported operating margin (utilities such as Enel show impairments
    # and hedging there): not shown, net income is shown instead
    rv, op = dict(series(r, 'annualTotalRevenue')), dict(series(r, 'annualOperatingIncome'))
    d = max(set(rv) & set(op), default=None)
    r['op_bad'] = bool(d and rv[d] and r.get('om') is not None and abs(op[d] / rv[d] - r['om']) > max(0.06, abs(r['om']) * 0.5))
    return r


def cap1(s):
    return s[:1].upper() + s[1:] if s else s


# ---------------------------------------------------------------- 5-year price line
def line(wk, title, F, L):
    if not wk or len(wk) < 20:
        return ''
    W, Hh, p = 620, 200, 22
    vs = [c for _, c in wk]
    lo, hi = min(vs), max(vs)
    sp = (hi - lo) or 1
    pts = ['%.1f,%.1f' % (10 + i * (W - 20) / (len(vs) - 1), p + (hi - v) / sp * (Hh - 2 * p)) for i, v in enumerate(vs)]
    col = '#4FA37A' if vs[-1] >= vs[0] else '#C8534F'
    yrs, lab, lastx = set(), [], -999
    for i, (d, _) in enumerate(wk):
        if d[:4] not in yrs:
            yrs.add(d[:4])
            x = 10 + i * (W - 20) / (len(vs) - 1)
            if x - lastx < 80 or x < 30 or x > W - 70:   # year labels must not touch
                continue
            lastx = x
            lab.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" class="ax0" stroke-dasharray="2 4"/><text x="%.1f" y="%d" class="yl">%s</text>'
                       % (x, x, p, Hh - p, x + 4, Hh - 4, d[:4]))
    anc, xx = ('start', 8) if L.get('rtl') else ('end', W - 8)
    return ('<figure class="fch"><figcaption>%s</figcaption><svg viewBox="0 0 %d %d" role="img" aria-label="%s" style="direction:ltr">%s'
            '<polyline fill="none" stroke="%s" stroke-width="2.4" points="%s"/>'
            '<text x="%d" y="16" text-anchor="%s" class="yl">%s</text><text x="%d" y="%d" text-anchor="%s" class="yl">%s</text></svg></figure>'
            % (title, W, Hh, title, ''.join(lab), col, ' '.join(pts), xx, anc, e(L['ch_hi'] % F.px(hi)), xx, Hh - p - 6, anc, e(L['ch_lo'] % F.px(lo))))



def bars(title, vals, fmt, color='#C9A961'):
    """Small bar chart without script (same drawing as the language sites' newlist _bars), for editions that have none."""
    vs = [(y, v) for y, v in vals if v is not None]
    if len(vs) < 2:
        return ''
    hi = max(max(v for _, v in vs), 0)
    lo = min(min(v for _, v in vs), 0)
    span = (hi - lo) or 1
    W, Hh, pad = 620, 200, 38
    bw = (W - 20) / len(vs)
    zero = pad + (hi / span) * (Hh - 2 * pad)
    out = []
    for i, (y, v) in enumerate(vs):
        h = abs(v) / span * (Hh - 2 * pad)
        x = 10 + i * bw + bw * 0.15
        top = zero - h if v >= 0 else zero
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s"><title>%s: %s</title></rect>' % (x, top, bw * 0.7, max(h, 1), color if v >= 0 else '#C8534F', y, fmt(v)))
        out.append('<text x="%.1f" y="%d" text-anchor="middle" class="yl">%s</text>' % (x + bw * 0.35, Hh - 6, y))
    last = vs[-1]
    out.append('<text x="%.1f" y="%.1f" text-anchor="end" class="vl">%s</text>' % (min(W - 4, 10 + (len(vs) - 1) * bw + bw * 0.85), (zero - abs(last[1]) / span * (Hh - 2 * pad) - 8) if last[1] >= 0 else min(Hh - 22, zero + abs(last[1]) / span * (Hh - 2 * pad) + 24), fmt(last[1])))
    return ('<figure class="fch"><figcaption>%s</figcaption><svg viewBox="0 0 %d %d" role="img" aria-label="%s" style="direction:ltr">'
            '<line x1="10" x2="%d" y1="%.1f" y2="%.1f" class="ax0"/>%s</svg></figure>' % (title, W, Hh, title, W - 10, zero, zero, ''.join(out)))


# chart and key-figure styles for editions whose stylesheet lacks them (Saqr)
CSS = ('<style>.sa-stk .fgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}'
       '.sa-stk .fch{margin:0;border:1px solid var(--line);border-radius:12px;padding:10px 12px 6px}'
       '.sa-stk .fch figcaption{font-weight:600;font-size:14.5px;margin-bottom:4px}.sa-stk .fch svg{width:100%;height:auto;display:block}'
       '.sa-stk .fch .yl{fill:var(--muted);font-size:17px}.sa-stk .fch .vl{fill:currentColor;font-size:19px;font-weight:700}'
       '.sa-stk .fch .ax0{stroke:var(--line);stroke-width:1.5}.sa-stk .kv small{display:block;font-size:12.5px;color:var(--muted)}'
       '.sa-stk .top{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}.sa-stk .px b{font-size:24px;display:block}'
       '.sa-stk .kv{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}'
       '.sa-stk .kv div{border:1px solid var(--line);border-radius:10px;padding:9px 12px}.sa-stk .kv b{display:block;font-size:16px}'
       '.sa-stk .px span{display:block;font-size:14px;color:var(--muted)}.sa-stk .px em{font-style:normal;font-weight:700;color:inherit}'
       '.sa-stk .px i{font-style:normal;font-size:16px;margin-inline-end:8px}.sa-stk .px .up,.sa-stk td.up{color:#4FA37A}.sa-stk .px .dn,.sa-stk td.dn{color:#C8534F}'
       '@media(max-width:600px){.sa-stk .fch .yl{font-size:24px}.sa-stk .fch .vl{font-size:27px}}'
       '@media(max-width:700px){.sa-stk .fgrid{grid-template-columns:1fr;gap:10px}}</style>')

# ---------------------------------------------------------------- one company
def page(code, r, U, med, rank, paged, L, M, F, h):
    fecha = h['fecha']
    name = r['name']
    T = lambda _key, **kw: L[_key].format(**kw)
    sec = L['sector'].get(r.get('sector'), L['other'])
    rev, op, ni = series(r, 'annualTotalRevenue'), series(r, 'annualOperatingIncome'), series(r, 'annualNetIncomeCommonStockholders')
    qrev = series(r, 'quarterlyTotalRevenue')
    ttm_ni = last(r, 'trailingNetIncomeCommonStockholders')
    asof = r.get('pt') or h['TODAY'].isoformat()
    wk = r.get('wk') or []
    r1, r5 = ret(wk, 52), (ret(wk, len(wk) - 1) if len(wk) > 200 else None)
    fy = lambda d: (d[:4] if d[5:7] == '12' else L['fy_odd'].format(m=d[5:7], y=d[:4]))
    base, exch, n = M['base'], M['exch'], len(U)

    K = L['kv']
    kv = [(K[0], F.px(r['price'])), (K[1], F.pc(r.get('chg'), 2, True)), (K[2], F.money(r.get('mcap'))),
          (K[3], F.x(r.get('pe'))), (K[4], F.x(r.get('fpe'))), (K[5], F.x(r.get('pb'))),
          (K[6], F.pc(r.get('divy'), 2)), (K[7], F.px(r.get('dps'))), (K[8], F.pc(r.get('roe'))),
          (K[9], F.pc(r.get('om')) if not r['fin'] else ''), (K[10], F.px(r.get('hi52'))), (K[11], F.px(r.get('lo52')))]
    gone = [a for a, b in kv if b is None]
    kv = [x for x in kv if x[1]]
    why = []
    if K[3] in gone:
        why.append(L['why_pe_bad'] if r.get('pe_bad') else L['why_pe_odd'] if r.get('pe_odd') else L['why_pe_loss'] if (ttm_ni is not None and ttm_ni < 0) else L['why_pe_none'])
        if (r.get('pe_bad') or r.get('pe_odd')) and K[4] in gone:
            gone.remove(K[4])
    if K[6] in gone:
        why.append(L['why_div'])
    if r.get('fpe_neg') and K[4] in gone:
        gone.remove(K[4]); why.append(L['why_fpe_neg'])
    if r.get('fpe_bad') and K[4] in gone:
        gone.remove(K[4]); why.append(L['why_fpe_bad'])
    rest = [g for g in gone if g not in (K[3], K[6], K[7])]
    if rest:
        why.append(L['why_none'].format(x=L['list_sep'].join(rest)))
    if r.get('div_real'):
        why.append(L['why_divreal'])
    if r['usd']:
        why.append(L['why_usd'])
    keyn = ('<section class="card"><h2>%s</h2><div class="kv">%s</div>%s</section>'
            % (L['h_key'], ''.join('<div><small>%s</small><b>%s</b></div>' % x for x in kv),
               ('<p class="note">%s%s</p>' % (cap1(' · '.join(why)), L['stop'])) if why else ''))

    P = []
    rk = L['rank1'] if rank == 1 else L['rankn'].format(k=rank)
    P.append(pick(code, T('p_open1', name=e(name), code=code, date=fecha(asof), px=F.px(r['price']), mcap=F.money(r.get('mcap')), n=n, exch=exch, rank=rk),
                  T('p_open2', name=e(name), code=code, date=fecha(asof), px=F.px(r['price']), mcap=F.money(r.get('mcap')), n=n, exch=exch, rank=rk)))
    if r1 is not None:
        s = T('ret_up' if r1 >= 0 else 'ret_dn', p=F.pc(abs(r1)))
        if r5 is not None:
            s += T('ret5', p=F.pc(r5, 0, True))
        s += L['stop'] + ' '
        if r.get('hi52') and r.get('lo52'):
            off = r['price'] / r['hi52'] - 1
            s += T('off_hi', p=F.pc(-off), hi=F.px(r['hi52'])) if off < -0.02 else T('near_hi', hi=F.px(r['hi52']))
            gap = r['price'] / r['lo52'] - 1
            s += T('above_lo', p=F.pc(gap), lo=F.px(r['lo52'])) if gap >= 0.005 else T('at_lo', lo=F.px(r['lo52']))
        P.append(s.strip())
    v = []
    if r.get('pe') and med.get('pe'):
        rel = r['pe'] / med['pe']
        v.append(T('pe_rel', pe=F.x(r['pe']), rel=L['above'] if rel > 1.3 else L['below'] if rel < 0.75 else L['near'], med=F.x(med['pe']), n=n))
    elif ttm_ni is not None and ttm_ni < 0 and not r.get('pe_bad') and not r.get('pe_odd'):
        v.append(T('pe_loss', loss=F.money(ttm_ni)))
    if r.get('pb') is not None:
        v.append(T('pb_lt1' if r['pb'] < 1 else 'pb_gt4' if r['pb'] > 4 else 'pb_mid', pb=F.x(r['pb'])))
    if v:
        P.append(cap1(L['clause_sep'].join(v)) + L['stop'])
    if r.get('divy'):
        s = T('div', dy=F.pc(r['divy'], 2), dps=F.px(r.get('dps')))
        if med.get('divy'):
            rel = L['d_above'] if r['divy'] > med['divy'] * 1.25 else L['d_below'] if r['divy'] < med['divy'] * 0.75 else L['d_inline']
            s += T('div_med', rel=rel, med=F.pc(med['divy'], 2))
        P.append(s + L['stop'])
    if len(rev) >= 2 and rev[-2][1]:
        a, b = rev[-2], rev[-1]
        g = b[1] / a[1] - 1
        s = T('rev', y=fy(b[0]), lab=L['rev_fin'] if r['fin'] else L['rev_lab'], v=F.money(b[1]), dir=L['up'] if g >= 0 else L['down'], p=F.pc(abs(g))) + ' '
        if len(rev) >= 4 and rev[0][1] and rev[0][1] > 0 and rev[-1][1] > 0:
            cagr = (rev[-1][1] / rev[0][1]) ** (1 / (len(rev) - 1)) - 1
            s += T('cagr', y0=fy(rev[0][0]), p=F.pc(cagr, 1, True)) + ' '
        om = dict(op)
        ok_m = False
        if not r['fin'] and not r['op_bad'] and b[0] in om and a[0] in om and a[1] and b[1]:
            m0, m1 = om[a[0]] / a[1], om[b[0]] / b[1]
            # only when the annual margin agrees with the reported operating margin (else one of the series is off)
            ok_m = -1 < m1 < 1 and (r.get('om') is None or abs(m1 - r['om']) <= max(0.06, abs(r['om']) * 0.5))
        if ok_m:
            s += T('om_up' if m1 > m0 + 0.005 else 'om_dn' if m1 < m0 - 0.005 else 'om_flat', a=F.pc(m0), b=F.pc(m1))
        P.append(s.strip())
    if len(qrev) >= 5 and qrev[-5][1]:
        gq = qrev[-1][1] / qrev[-5][1] - 1
        P.append(T('q', date=fecha(qrev[-1][0]), v=F.money(qrev[-1][1]), p=F.pc(gq, 1, True)))
    if r.get('tgt') and r.get('nt'):
        up = r['tgt'] / r['price'] - 1
        P.append(T('tgt', nt=r['nt'], tgt=F.px(r['tgt']), up=F.pc(up, 1, True), rec=L['rec'].get(r.get('rec'), L['rec']['hold']),
                   lo=F.px(r.get('tlo')) or '—', hi=F.px(r.get('thi')) or '—'))
    nx = r.get('next')
    if nx and isinstance(nx[0], (int, float)):
        d = dt.datetime.utcfromtimestamp(nx[0]).date()
        if d >= h['TODAY']:
            P.append(T('next', date=fecha(d)))
    adr = M.get('adr', {}).get(code)
    if adr and adr in paged:
        P.append(T('adr', name=e(name), t=adr, url=M['us_url'] % adr.lower()))
    about = '<section class="card"><h2>%s</h2>%s</section>' % (T('h_about', code=code), ''.join('<p>%s</p>' % x for x in P))
    # BIG CHANGE (17 Dec 2026): each site reads the company in its own words (tools/voice_<lang>.py local(), numbers from
    # narr_facts.local_facts()); the shared sentences above remain only for an edition without its own reading
    vo = h.get('voice')
    if vo is not None and hasattr(vo, 'local'):
        try:
            import narr_facts as _NF
            _v = vo.local(_NF.local_facts(r, U, med, rank, h['TODAY']), dict(
                code=code, name=e(name), exch=exch, idx=M.get('idx'), sec=sec, px=F.px, money=F.money, pc=F.pc, x=F.x,
                fecha=fecha, fy=fy, rec=lambda k: L['rec'].get(k) or '',
                adr=(adr, M['us_url'] % adr.lower()) if (adr and adr in paged) else None))
            if _v:
                about = _v
        except Exception as _ex:
            print('local voice: skip', code, repr(_ex))

    bars = h['bars']
    charts = ''.join(x for x in (
        line(wk, L['ch_px'], F, L),
        bars(L['rev_fin_h'] if r['fin'] else L['rev_h'], [(fy(d), x) for d, x in rev], F.money),
        bars(L['ni_h'] if (r['fin'] or r['op_bad']) else L['op_h'], [(fy(d), x) for d, x in (ni if (r['fin'] or r['op_bad']) else op)], F.money, '#7DBB8E')) if x)
    years = [d for d, _ in rev] or [d for d, _ in ni]
    Mx = {k: dict(series(r, k)) for k in ('annualTotalRevenue', 'annualOperatingIncome', 'annualNetIncomeCommonStockholders', 'annualFreeCashFlow')}
    cols = [(L['rev_fin_h'] if r['fin'] else L['rev_h'], 'annualTotalRevenue')]
    if not r['fin'] and not r['op_bad']:
        cols.append((L['op_h'], 'annualOperatingIncome'))
    cols.append((L['ni_h'], 'annualNetIncomeCommonStockholders'))
    if not r['fin']:
        cols.append((L['fcf_h'], 'annualFreeCashFlow'))
    rows, holes = '', False
    for d in reversed(years):
        cells = [F.money(Mx[k].get(d)) for _, k in cols]
        holes = holes or any(c is None for c in cells)
        rows += '<tr><th>%s</th>%s</tr>' % (fy(d), ''.join('<td>%s</td>' % (c or '—') for c in cells))
    notes = []
    if r['fin']:
        notes.append(L['note_fin'])
    if r['usd']:
        notes.append(T('note_usd', date=fecha(asof)))
    if holes:
        notes.append(L['note_holes'])
    tbl = ''
    if rows:
        tbl = ('<section class="card"><h2>%s</h2><div class="tw"><table><thead><tr><th>%s</th>%s</tr></thead><tbody>%s</tbody></table></div>%s</section>'
               % (L['h_results'], L['th_fy'], ''.join('<th>%s</th>' % c[0] for c in cols), rows, ''.join('<p class="note">%s</p>' % x for x in notes)))

    peers = sorted([(c, x) for c, x in U.items() if x.get('sector') == r.get('sector') and c != code], key=lambda z: -(z[1].get('mcap') or 0))[:8]
    peer = ''
    if peers:
        peer = ('<section class="card"><h2>%s</h2><div class="tw"><table><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>'
                '<p class="note">%s</p></section>'
                % (T('h_peers', sec=sec), L['th_stock'], L['th_px'], L['th_mcap'], L['th_pe'], L['th_pb'],
                   ''.join('<tr><th><a href="%s%s/">%s</a> <small>%s</small></th><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                           % (base, c.lower(), c, e(x['name']), F.px(x['price']), F.money(x.get('mcap')), F.x(x.get('pe')) or '—', F.x(x.get('pb')) or '—') for c, x in peers),
                   L['note_peers']))

    qa = [(T('q_ticker', name=e(name)), T('a_ticker', code=code, exch=exch)),
          (T('q_px', code=code), T('a_px', date=fecha(asof), px=F.px(r['price']), chg=F.pc(r.get('chg'), 2, True) or '—'))]
    if r.get('divy'):
        qa.append((T('q_div', code=code), T('a_div', dy=F.pc(r['divy'], 2), dps=F.px(r.get('dps')))))
    if r.get('pe'):
        qa.append((T('q_pe', code=code), T('a_pe', pe=F.x(r['pe'])) + (T('a_pe_f', fpe=F.x(r['fpe'])) if r.get('fpe') else '') + L['stop']))
    if r.get('tgt'):
        qa.append((T('q_tgt', code=code), T('a_tgt', tgt=F.px(r['tgt']), nt=r.get('nt') or 0)))
    faq = '<section class="card"><h2>%s</h2>%s</section>' % (L['h_faq'], ''.join('<details><summary>%s</summary><p>%s</p></details>' % x for x in qa))

    head = ('<nav class="crumbs"><a href="/">%s</a> › <a href="%s">%s</a> › %s</nav><div class="top"><div><h1>%s <span class="tk">%s</span></h1>'
            '<p class="sub">%s</p></div><div class="px"><b>%s</b><i class="%s">%s</i><span>%s <em>%s</em></span></div></div>'
            % (L['home'], base, M['hub_name'], code, e(name), code, T('sub_page', sec=sec, exch=exch, date=fecha(asof)),
               F.px(r['price']), 'up' if (r.get('chg') or 0) >= 0 else 'dn', F.pc(r.get('chg'), 2, True) or '', L['th_mcap'], F.money(r.get('mcap'))))
    body = ('<article class="sa-list sa-stk">%s%s%s%s%s%s%s<p class="dis">%s</p></article>'
            % (head, keyn, about, ('<section class="card"><h2>%s</h2><div class="fgrid">%s</div></section>' % (L['h_charts'], charts)) if charts else '',
               tbl, peer, faq, L['dis_page']))
    title = T('title', code=code, name=name, month=h['MONTH'])
    desc = T('desc', code=code, name=name, px=F.px(r['price']), mcap=F.money(r.get('mcap')),
             pe=T('desc_pe', pe=F.x(r['pe'])) if r.get('pe') else '', dy=T('desc_dy', dy=F.pc(r['divy'], 2)) if r.get('divy') else '', date=fecha(asof))
    url = base + code.lower() + '/'
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
              {'@type': 'Question', 'name': H.unescape(q), 'acceptedAnswer': {'@type': 'Answer', 'text': H.unescape(a)}} for q, a in qa]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': L['home'], 'item': M['site'] + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': M['hub_name'], 'item': M['site'] + base},
              {'@type': 'ListItem', 'position': 3, 'name': code, 'item': M['site'] + url}]},
          {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': M['site'] + url, 'inLanguage': L['ietf'],
           'dateModified': asof, 'about': {'@type': 'Corporation', 'name': name, 'tickerSymbol': code}}]
    return dict(url=url, title=title, desc=desc[:300], html=body, ld=ld, date=asof)


# ---------------------------------------------------------------- the market hub
def hub(U, med, asof, L, M, F, h):
    fecha = h['fecha']
    T = lambda _key, **kw: L[_key].format(**kw)
    base = M['base']
    order = sorted(U.items(), key=lambda z: -(z[1].get('mcap') or 0))
    rows = ''.join('<tr><th><a href="%s%s/">%s</a> <small>%s</small></th><td>%s</td><td class="%s">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                   % (base, c.lower(), c, e(r['name']), F.px(r['price']), 'up' if (r.get('chg') or 0) >= 0 else 'dn', F.pc(r.get('chg'), 2, True) or '—',
                      F.money(r.get('mcap')), F.x(r.get('pe')) or '—', F.x(r.get('pb')) or '—', F.pc(r.get('divy'), 2) or '—') for c, r in order)
    tot = sum(r.get('mcap') or 0 for r in U.values())
    up = sum(1 for r in U.values() if (r.get('chg') or 0) > 0)
    dn = sum(1 for r in U.values() if (r.get('chg') or 0) < 0)
    n_dy = sum(1 for r in U.values() if (r.get('divy') or 0) >= 0.05)
    movers = sorted([x for x in U.items() if x[1].get('chg') is not None], key=lambda z: z[1]['chg'])
    by = {}
    for c, r in order:
        by.setdefault(L['sector'].get(r.get('sector'), L['other']), []).append((c, r))
    secs = ''.join('<h3>%s (%d)</h3><div class="chips">%s</div>' % (s, len(v), ''.join('<a href="%s%s/">%s</a>' % (base, c.lower(), c) for c, r in v))
                   for s, v in sorted(by.items(), key=lambda z: -sum(r.get('mcap') or 0 for _, r in z[1])))
    intro = '<p>%s</p>' % T('hub_p1', n=len(U), exch=M['exch'], idx=M['idx'], names=M['examples'], tot=F.money(tot))
    if movers:
        best, worst = movers[-1], movers[0]
        intro += '<p>%s</p>' % T('hub_p2', date=fecha(asof), up=up, dn=dn, b=e(best[1]['name']), bp=F.pc(best[1]['chg'], 2, True), w=e(worst[1]['name']), wp=F.pc(worst[1]['chg'], 2, True))
    intro += '<p>%s</p>' % T('hub_p3', pe=F.x(med.get('pe')) or '—', pb=F.x(med.get('pb')) or '—', dy=F.pc(med.get('divy'), 2) or '—', k=n_dy)
    qa = [(L['hq1'], T('ha1', exch=M['exch'])), (L['hq2'], T('ha2', n=len(U), exch=M['exch'], idx=M['idx'])), (L['hq3'], L['ha3'])]
    body = ('<article class="sa-list sa-stk"><nav class="crumbs"><a href="/">%s</a> › %s</nav><h1>%s</h1><p class="sub">%s</p>%s'
            '<section class="card"><h2>%s</h2><div class="tw"><table><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead>'
            '<tbody>%s</tbody></table></div><p class="note">%s</p></section>'
            '<section class="card"><h2>%s</h2>%s</section>'
            '%s<section class="card"><h2>%s</h2><p>%s</p></section>'
            '<section class="card"><h2>%s</h2>%s</section><p class="dis">%s</p></article>'
            % (L['home'], M['hub_name'], M['h1'], T('hub_sub', date=fecha(asof), n=len(U)), intro,
               L['h_bymcap'], L['th_stock'], L['th_px'], L['th_day'], L['th_mcap'], L['th_pe'], L['th_pb'], L['th_dy'], rows, L['note_hub'],
               L['h_bysec'], secs,
               ('<section class="card"><h2>%s</h2><div class="chips">%s</div></section>' % (M['sib_h'], ''.join('<a href="%s">%s</a>' % (u, e(n)) for u, n in M['sib'] if u != base))) if M.get('sib') else '',
               L['h_us'], L['us_txt'], L['h_faq'], ''.join('<details><summary>%s</summary><p>%s</p></details>' % x for x in qa), L['dis_page']))
    title = M['title'].format(month=h['MONTH'])
    desc = T('hub_desc', n=len(U), exch=M['exch'], k=n_dy, date=fecha(asof))
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
              {'@type': 'Question', 'name': H.unescape(q), 'acceptedAnswer': {'@type': 'Answer', 'text': H.unescape(a)}} for q, a in qa]},
          {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': M['site'] + base, 'inLanguage': L['ietf'], 'dateModified': asof}]
    return dict(url=base, title=title, desc=desc[:300], html=body, ld=ld, date=asof)


def build(sd, lang, market, helpers, paged=()):
    L, M = PACKS[lang], MARKET[market]
    F = Fmt(L, M)
    try:   # the edition's own voice (BIG CHANGE): voice_<lang>.py of the site being built, when it has local()
        helpers = dict(helpers, voice=__import__('voice_' + lang))
    except Exception:
        helpers = dict(helpers, voice=None)
    d = _load(sd, market)
    if not d or not d.get('rows'):
        print('local_pages %s/%s: no data' % (lang, market))
        return []
    fx, cur = d.get('usd_fx'), d.get('cur')
    U = {c: clean(r, fx, cur) for c, r in d['rows'].items() if r.get('price') and r.get('mcap')}
    # market value that contradicts the provider's own price/earnings (share classes counted wrong: Lindt): no page at all
    gone = sorted(c for c, r in U.items() if r.get('mcap_bad'))
    if gone:
        print('local_pages %s/%s: left out, market value inconsistent: %s' % (lang, market, ' '.join(gone)))
    U = {c: r for c, r in U.items() if not r.get('mcap_bad')}
    # the same company twice (two share classes): keep the first in the list (the main line)
    seen, keep = set(), {}
    for c, r in U.items():
        if r['name'] in seen:
            continue
        seen.add(r['name']); keep[c] = r
    U = keep
    if len(U) < 10:
        print('local_pages %s/%s: only %d companies, not published' % (lang, market, len(U)))
        return []
    med = {k: statistics.median(v) for k in ('pe', 'pb', 'divy') for v in [[r[k] for r in U.values() if r.get(k)]] if v}
    rank = {c: i + 1 for i, (c, _) in enumerate(sorted(U.items(), key=lambda z: -(z[1].get('mcap') or 0)))}
    asof = max((r.get('pt') or '') for r in U.values()) or helpers['TODAY'].isoformat()
    paged = {p.upper() for p in paged}
    out = [hub(U, med, asof, L, M, F, helpers)]
    for c, r in U.items():
        try:
            out.append(page(c, r, U, med, rank[c], paged, L, M, F, helpers))
        except Exception as ex:
            print('local_pages: skip', market, c, ex)
    print('local_pages %s/%s: pages %d fx %s' % (lang, market, len(out), fx))
    return out
