"""Facts for the per-site stock write-ups (BIG CHANGE, 17 Dec 2026).

Every language site writes its own text about a company in its own words and structure (tools/voice_<lang>.py in
each site repo). This module only reads one stock file and returns numbers and simple classes - no text at all - so the
sites share the arithmetic but not the writing. A value that cannot be computed from the data is None, and the
voices leave the sentence out.
"""
import datetime as _dt
import hashlib


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _med(xs):
    xs = sorted(x for x in xs if _num(x) is not None)
    if not xs:
        return None
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def pick(t, salt, n):
    """Stable variant number 0..n-1 for a ticker, so two companies do not read alike but a page does not change daily."""
    if n <= 1:
        return 0
    h = hashlib.md5(('%s|%s' % (t, salt)).encode()).hexdigest()
    return int(h[:8], 16) % n


def _ttm_growth(d):
    q = [x for x in (d.get('quarterly') or []) if isinstance(x, list) and len(x) > 1 and _num(x[1]) is not None]
    if len(q) < 8:
        return None
    try:
        span = (_dt.date.fromisoformat(q[-1][0]) - _dt.date.fromisoformat(q[-8][0])).days
    except Exception:
        return None
    a, b = sum(x[1] for x in q[-4:]), sum(x[1] for x in q[-8:-4])
    g = (a / b - 1) if (600 <= span <= 800 and b > 0) else None
    return g if (g is not None and abs(g) < 50) else None


def _last_quarter(d):
    """Latest quarter against the same quarter a year earlier: (end, revenue, growth, net income, net income a year ago)."""
    q = [x for x in (d.get('quarterly') or []) if isinstance(x, list) and len(x) > 1]
    if not q:
        return None
    end, rev = q[-1][0], _num(q[-1][1])
    ni = _num(q[-1][2]) if len(q[-1]) > 2 else None
    try:
        e = _dt.date.fromisoformat(end)
    except Exception:
        return None
    prev = None
    for x in q[:-1]:
        try:
            dd = (e - _dt.date.fromisoformat(x[0])).days
        except Exception:
            continue
        if 340 <= dd <= 390:
            prev = x
    g = None
    ni0 = None
    if prev:
        r0 = _num(prev[1])
        if rev is not None and r0 and r0 > 0:
            g = rev / r0 - 1
            if abs(g) > 50:
                g = None
        ni0 = _num(prev[2]) if len(prev) > 2 else None
    return dict(end=end, rev=rev, g=g, ni=ni, ni0=ni0)


def growth_class(g):
    if g is None:
        return None
    return 'shrink' if g < -0.01 else 'flat' if g < 0.03 else 'slow' if g < 0.08 else 'solid' if g < 0.20 else 'fast'


def margin_class(m):
    if m is None:
        return None
    return 'loss' if m < 0 else 'thin' if m < 0.05 else 'fair' if m < 0.12 else 'high' if m < 0.25 else 'very_high'


def size_class(mcap):
    if not mcap:
        return None
    return 'mega' if mcap >= 2e11 else 'large' if mcap >= 1e10 else 'mid' if mcap >= 2e9 else 'small' if mcap >= 3e8 else 'micro'


def facts(d, peers=None, today=None):
    a = [x for x in (d.get('annual') or []) if isinstance(x, dict)]
    L = a[-1] if a else {}
    s, r, m = d.get('summary') or {}, d.get('ratios') or {}, d.get('market') or {}
    an, tt, bs, sc = d.get('analyst') or {}, d.get('ttm') or {}, d.get('bs') or {}, d.get('scores') or {}
    F = dict(t=d.get('ticker'), price=_num(m.get('price')), mcap=_num(m.get('mcap')), as_of=m.get('as_of'),
             ipo=m.get('ipo'), sector=m.get('sector') or '', industry=m.get('industry') or '', fy=L.get('fy'))
    F['size'] = size_class(F['mcap'])
    try:
        y0 = int(str(F['ipo'])[:4])
        F['listed_years'] = (today or _dt.date.today()).year - y0
    except Exception:
        F['listed_years'] = None
    # the period the headline figures cover: trailing twelve months when newer than the last fiscal year
    use_ttm = bool(_num(tt.get('revenue'))) and str(tt.get('end') or '') > str(L.get('fy_end') or '')
    base = tt if use_ttm else L
    F['period'] = 'ttm' if use_ttm else 'fy'
    F['period_end'] = tt.get('end') if use_ttm else L.get('fy_end')
    F['rev'] = _num(base.get('revenue'))
    F['ni'] = _num(base.get('net_income'))
    F['fcf'] = _num(base.get('fcf')) if base is not tt else (_num(tt.get('fcf')) if 'fcf' in tt else (
        (_num(tt.get('cfo')) - _num(tt.get('capex'))) if _num(tt.get('cfo')) is not None and _num(tt.get('capex')) is not None else None))
    if F['fcf'] == 0:
        F['fcf'] = None   # exactly zero is a gap in the cash-flow data (SOLV TTM: cfo == capex), not a fact worth a sentence
    F['nm'] = (F['ni'] / F['rev']) if (F['rev'] and F['rev'] > 0 and F['ni'] is not None) else None
    F['fcf_m'] = (F['fcf'] / F['rev']) if (F['rev'] and F['rev'] > 0 and F['fcf'] is not None) else None
    # growth
    F['g1'] = _ttm_growth(d)
    if F['g1'] is None:
        F['g1'] = _num(s.get('rev_cagr_1y'))
    F['g3'], F['g5'], F['g10'] = _num(s.get('rev_cagr_3y')), _num(s.get('rev_cagr_5y')), _num(s.get('rev_cagr_10y'))
    revs = [(x.get('fy'), x['revenue']) for x in a if _num(x.get('revenue')) and x['revenue'] > 0]
    F['first'] = revs[0] if len(revs) >= 2 else None
    F['last'] = revs[-1] if len(revs) >= 2 else None
    F['span'] = (revs[-1][0] - revs[0][0]) if (len(revs) >= 2 and isinstance(revs[0][0], int) and isinstance(revs[-1][0], int)) else None
    F['long_cagr'] = ((revs[-1][1] / revs[0][1]) ** (1 / F['span']) - 1) if (F['span'] and F['span'] >= 3) else None
    tail = revs[-6:]
    F['up_years'] = sum(1 for i in range(1, len(tail)) if tail[i][1] > tail[i - 1][1]) if len(tail) >= 4 else None
    F['up_of'] = (len(tail) - 1) if len(tail) >= 4 else None
    F['gclass'] = growth_class(F['g5'] if F['g5'] is not None else F['g3'])
    F['g1class'] = growth_class(F['g1'])
    F['lq'] = _last_quarter(d)
    # profitability
    F['nm5'] = _num(s.get('net_margin_avg_5y'))
    F['nm_trend'] = _num(s.get('nm_trend'))
    F['om'], F['om5'], F['om_trend'] = _num(L.get('op_margin')), _num(s.get('op_margin_avg_5y')), _num(s.get('om_trend'))
    F['gm'], F['gm5'] = _num(L.get('gross_margin')), _num(s.get('gross_margin_avg_5y'))
    F['mclass'] = margin_class(F['nm'])
    F['profit_years'] = s.get('profit_years') if isinstance(s.get('profit_years'), int) else None
    F['years'] = min(len(a), 10) if a else None
    F['fcf_pos'] = s.get('fcf_pos_years') if isinstance(s.get('fcf_pos_years'), int) else None
    F['fcf_conv'] = _num(L.get('fcf_conv'))
    F['roic'], F['roic5'], F['roe'] = _num(L.get('roic')), _num(s.get('roic_avg_5y')), _num(L.get('roe'))
    F['rnd'] = (L['rnd'] / L['revenue']) if (_num(L.get('rnd')) and _num(L.get('revenue')) and L['revenue'] > 0) else None
    F['sbc'] = _num(L.get('sbc_pct'))
    # balance sheet (latest quarter when available)
    cash = _num(bs.get('cash')) if bs.get('cash') is not None else _num(L.get('cash'))
    if _num(bs.get('st_inv')) is None and _num(L.get('st_inv')) and not bs:
        cash = (cash or 0) + L['st_inv']
    debt = _num(bs.get('debt')) if 'debt' in bs else _num(L.get('debt'))
    F['cash'], F['debt'] = cash, debt
    F['bs_end'] = bs.get('end') if bs else L.get('fy_end')
    F['reit'] = F['sector'] == 'Real Estate'
    F['fin'] = F['sector'] == 'Finance'
    F['net_cash'] = (cash - debt) if (cash is not None and debt is not None) else None
    F['nd_ebitda'] = _num(L.get('nd_ebitda'))
    F['icov'] = _num(L.get('interest_cov'))
    F['cr'] = _num(L.get('current_ratio'))
    F['equity'] = _num(bs.get('equity')) if bs.get('equity') is not None else _num(L.get('equity'))
    # shareholders
    sh = None
    if len(a) >= 4 and _num(a[-1].get('shares_diluted')) and _num(a[-4].get('shares_diluted')):
        sh = a[-1]['shares_diluted'] / a[-4]['shares_diluted'] - 1
        if abs(sh) > 3:
            sh = None   # a reverse split or a merger, not dilution
    F['sh3'] = sh
    F['bby'], F['shy'] = _num(r.get('buyback_yield')), _num(r.get('shareholder_yield'))
    F['dy'] = _num(r.get('div_yield')) or None
    F['dyears'] = s.get('div_years') if isinstance(s.get('div_years'), int) and s.get('div_years') > 0 else None
    # dividends against net income / free cash flow of the last fiscal year (the 'payout' field in the data also counts buybacks)
    dv, ni_fy, fcf_fy = _num(L.get('dividends')), _num(L.get('net_income')), _num(L.get('fcf'))
    F['payout_ni'] = (abs(dv) / ni_fy) if (dv and ni_fy and ni_fy > 0) else None
    F['payout_fcf'] = (abs(dv) / fcf_fy) if (dv and fcf_fy and fcf_fy > 0) else None
    F['dps'] = _num(L.get('div_per_share'))
    # valuation
    for k, kk in (('pe', 'pe'), ('fpe', 'fwd_pe'), ('pfcf', 'pfcf'), ('ps', 'ps'), ('pb', 'pb'), ('evebitda', 'ev_ebitda'), ('peg', 'peg'), ('spe', 'sector_pe')):
        v = _num(r.get(kk))
        F[k] = v if (v is not None and 0 < v < 1000) else None
    # payout on today's dividend against the last twelve months of earnings (yield x P/E = dividend per share / EPS), so it
    # agrees with the yield and P/E on the page; the fiscal-year cash figure lags a dividend raise (NVDA: 1% vs ~11%)
    if F['dy'] and F['pe']:
        F['payout_ni'] = F['dy'] * F['pe']
    F['gap'] = (r['fair_mcap'] / F['mcap'] - 1) if (_num(r.get('fair_mcap')) and F['mcap']) else None
    # scores
    F['score'] = _num(sc.get('total'))
    axes = {k: _num(sc.get(k)) for k in ('value', 'future', 'past', 'health', 'capital') if _num(sc.get(k)) is not None}
    F['axes'] = axes
    F['best'] = max(axes, key=axes.get) if axes else None
    F['worst'] = min(axes, key=axes.get) if axes else None
    # analysts (US-dollar consensus only)
    F['an'] = None
    if _num(an.get('tgt')) and (an.get('cur') or 'USD') == 'USD' and F['price']:
        n = an.get('nt') or an.get('n') or 0
        F['an'] = dict(n=n, tgt=an['tgt'], up=an['tgt'] / F['price'] - 1, lo=_num(an.get('tlo')), hi=_num(an.get('thi')),
                       rec=an.get('rec') if an.get('rec') not in (None, 'none') else None,
                       e0=_num(an.get('e0')), e1=_num(an.get('e1')), fy0=an.get('fy0'), fy1=an.get('fy1'),
                       rg=(an['r1'] / an['r0'] - 1) if (_num(an.get('r0')) and _num(an.get('r1')) and an['r0'] > 0) else None)
    # peers (the same peer set the page shows)
    F['peers'] = None
    ps = [p for p in (peers or []) if isinstance(p, dict)]
    if len(ps) >= 3:
        def pnm(p):
            t2 = p.get('ttm') or {}
            b2 = t2 if _num(t2.get('revenue')) else ((p.get('annual') or [{}])[-1] or {})
            rv, ni = _num(b2.get('revenue')), _num(b2.get('net_income'))
            return (ni / rv) if (rv and rv > 0 and ni is not None) else None
        F['peers'] = dict(n=len(ps), g5=_med([(p.get('summary') or {}).get('rev_cagr_5y') for p in ps]),
                          nm=_med([pnm(p) for p in ps]), pe=_med([(p.get('ratios') or {}).get('pe') for p in ps if _num((p.get('ratios') or {}).get('pe')) and 0 < p['ratios']['pe'] < 1000]),
                          score=_med([(p.get('scores') or {}).get('total') for p in ps]),
                          names=[p.get('ticker') for p in ps[:4]])
    # simple flags the voices use for the "watch" lines
    fl = []
    if F['rev'] is None or F['rev'] == 0:
        fl.append('no_revenue')
    if F['ni'] is not None and F['ni'] < 0:
        fl.append('loss')
    if F['sh3'] is not None and F['sh3'] > 0.10:
        fl.append('dilution')
    if F['sh3'] is not None and F['sh3'] < -0.05:
        fl.append('buybacks')
    if F['nm_trend'] is not None and F['nm_trend'] < -0.03:
        fl.append('margin_down')
    if F['nm_trend'] is not None and F['nm_trend'] > 0.03:
        fl.append('margin_up')
    if F['nd_ebitda'] is not None and F['nd_ebitda'] > 3.5:
        fl.append('high_debt')
    if F['net_cash'] is not None and F['net_cash'] > 0:
        fl.append('net_cash')
    if F['g1'] is not None and F['g5'] is not None and F['g1'] < F['g5'] - 0.10:
        fl.append('slowing')
    if F['g1'] is not None and F['g5'] is not None and F['g1'] > F['g5'] + 0.10:
        fl.append('accelerating')
    if F['payout_ni'] is not None and F['payout_ni'] > 1.0 and F['dy']:
        fl.append('payout_over_100')
    if F['sbc'] is not None and F['sbc'] > 0.10:
        fl.append('high_sbc')
    F['flags'] = fl
    # the DCF gap only where the model means something: not for banks and insurers (cash flow is not what they earn), and
    # not when it lands absurdly far from the price (cyclical peaks, loss-makers) - same rule as Saqr's fair_ok()
    if F['gap'] is not None and (F['fin'] or not -0.7 <= F['gap'] <= 1.5):
        F['gap'] = None
    return F
