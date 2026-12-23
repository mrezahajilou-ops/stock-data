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


def facts(d, peers=None, today=None, qa=None):
    """qa: (next calendar entry, expected date) to add the question-and-answer numbers as F['qa'] (qa_facts below)."""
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
    if qa is not None:
        try:
            F['qa'] = qa_facts(d, F, qa[0], qa[1])
        except Exception:
            F['qa'] = {}
    return F


def qa_facts(d, F=None, nx=None, nxe=None, today=None):
    """Numbers for the question-and-answer block on the stock pages (23 Dec 2026): the questions people search most about
    smaller companies - earnings per share, revenue and growth, how the money comes in, the next report, what analysts
    expect, shares, cash. Numbers and dates only; every site asks and answers in its own words (voice_<lang>.py faq()).
    nx: the calendar entry of the next report (dict with 'd'), nxe: (date, exact?) when the calendar has no date yet."""
    import datetime as _dt
    F = F if F is not None else facts(d)
    today = today or _dt.date.today()
    a = [x for x in (d.get('annual') or []) if isinstance(x, dict) and isinstance(x.get('fy'), int)]
    tt, m = d.get('ttm') or {}, d.get('market') or {}
    Q = {}

    def eps_of(x):
        v = _num(x.get('eps_diluted'))
        return v if v is not None else _num(x.get('eps_basic'))
    # earnings per share: the last twelve months, the last two fiscal years, the latest quarter against a year earlier
    Q['eps_ttm'] = _num(tt.get('eps')) if str(tt.get('end') or '') >= str((a[-1] if a else {}).get('fy_end') or '') else None
    Q['eps_ttm_end'] = tt.get('end') if Q['eps_ttm'] is not None else None
    fy = [(x['fy'], x.get('fy_end'), eps_of(x)) for x in a if eps_of(x) is not None][-2:]
    if len(fy) == 2 and (fy[1][0] - fy[0][0] != 1 or (fy[0][2] and fy[1][2] and abs(fy[1][2] / fy[0][2]) > 25)):
        fy = fy[-1:]   # a share consolidation between the two years makes the older figure meaningless next to the new one
    Q['eps_fy'] = fy or None
    qs = sorted((k, _num((v or {}).get('eps'))) for k, v in (d.get('q_sec') or {}).items() if _num((v or {}).get('eps')) is not None)
    Q['eps_q'] = Q['eps_q0'] = None
    Q['eps_q_latest'] = False
    if qs:
        end, v = qs[-1]
        try:
            e = _dt.date.fromisoformat(end)
            fresh = not tt.get('end') or (_dt.date.fromisoformat(str(tt['end'])[:10]) - e).days <= 100
        except Exception:
            e, fresh = None, False
        if e and fresh:
            Q['eps_q'] = (end, v)
            ql = [x[0] for x in (d.get('quarterly') or []) if isinstance(x, list) and x]
            Q['eps_q_latest'] = (not ql) or str(max(ql))[:10] <= end
            for k0, v0 in qs[:-1]:
                try:
                    if 340 <= (e - _dt.date.fromisoformat(k0)).days <= 390:
                        Q['eps_q0'] = (k0, v0)
                except Exception:
                    pass
        # the twelve-month figure can rest on one quarter (an asset sale, a tax gain): flag it when the three latest
        # quarters all closed with a loss but the twelve months show a profit
        last3 = [v for _, v in qs[-3:]]
        Q['ttm_one_off'] = bool(Q['eps_ttm'] and Q['eps_ttm'] > 0 and len(last3) == 3 and all(x < 0 for x in last3))
    else:
        Q['ttm_one_off'] = False
    # revenue: the last two fiscal years and the latest quarter; a revenue line the company stopped reporting is no answer
    q = [x for x in (d.get('quarterly') or []) if isinstance(x, list) and len(x) > 1]
    stale = len(q) >= 2 and all(_num(x[1]) is None for x in q[-2:])
    rv = [(x['fy'], x.get('fy_end'), _num(x.get('revenue')), _num(x.get('net_income'))) for x in a if _num(x.get('revenue')) and x['revenue'] > 0][-2:]
    if len(rv) == 2 and rv[1][0] - rv[0][0] != 1:
        rv = rv[-1:]   # years apart (no revenue in between) are no comparison
    Q['rev_fy'] = rv or None
    Q['rev_ok'] = bool(F.get('rev')) and F['rev'] > 0 and not stale and 'no_revenue' not in F.get('flags', [])
    g1 = _ttm_growth(d)   # true trailing twelve months only (F['g1'] falls back to the fiscal-year rate)
    Q['g1'] = g1 if (g1 is not None and abs(g1) <= 5 and Q['rev_ok']) else None
    Q['gfy'] = None
    if Q['rev_ok'] and len(rv) == 2 and rv[0][2]:
        gf = rv[1][2] / rv[0][2] - 1
        Q['gfy'] = gf if abs(gf) <= 5 else None
    lq = F.get('lq') or {}
    Q['lq'] = lq if (lq.get('rev') and lq['rev'] > 0 and Q['rev_ok']) else None
    if Q['lq'] and Q['lq'].get('g') is not None and abs(Q['lq']['g']) > 5:
        Q['lq'] = dict(Q['lq'], g=None)
    Q['g3'] = F.get('g3') if (F.get('g3') is not None and abs(F['g3']) <= 3 and Q['rev_ok']) else None
    # next report: calendar date first, else the company's own schedule or the usual rhythm (approximate)
    Q['next'], Q['next_exact'] = None, False
    try:
        if nx and nx.get('d') and str(nx['d'])[:10] >= today.isoformat():
            Q['next'], Q['next_exact'] = str(nx['d'])[:10], True
        elif nxe and nxe[0] and str(nxe[0])[:10] >= today.isoformat():
            Q['next'], Q['next_exact'] = str(nxe[0])[:10], bool(nxe[1])
    except Exception:
        pass
    # no date yet and the next report is the annual one: when the company filed last year's annual report (10-K/20-F)
    Q['last_annual'] = None
    if not Q['next'] and a and a[-1].get('filed'):
        try:
            fe = _dt.date.fromisoformat(str(a[-1]['fy_end'])[:10])
            lastq = max([x[0] for x in q] + [k for k, _ in qs]) if (q or qs) else None
            lq_end = _dt.date.fromisoformat(str(lastq)[:10]) if lastq else None
            filed = _dt.date.fromisoformat(str(a[-1]['filed'])[:10])
            # the latest quarter is the third of the fiscal year (fiscal year end + 9 months), so the annual report is next
            if lq_end and 255 <= (lq_end - fe).days <= 285 and filed.replace(year=filed.year + 1) > today:
                Q['last_annual'] = (a[-1]['fy'], str(a[-1]['filed'])[:10])
        except Exception:
            pass
    # analysts (consensus in US dollars only; usually adjusted figures, so the voices say so)
    an = d.get('analyst') or {}
    Q['est'] = None
    if (an.get('cur') or 'USD') == 'USD' and d.get('reported_currency', 'USD') in (None, 'USD'):
        ok0 = bool(an.get('fy0')) and str(an['fy0'])[:10] >= today.isoformat()
        e0, r0 = (_num(an.get('e0')), _num(an.get('r0'))) if ok0 else (None, None)
        e1, r1 = (_num(an.get('e1')), _num(an.get('r1'))) if (an.get('fy1') and str(an['fy1'])[:10] >= today.isoformat()) else (None, None)
        n = an.get('n') if isinstance(an.get('n'), int) else (an.get('nt') if isinstance(an.get('nt'), int) else None)
        if (e0 is not None or r0) and n and n >= 2:   # one analyst is not a consensus
            Q['est'] = dict(n=n, fy0=str(an['fy0'])[:10], e0=e0, r0=r0 if (r0 and r0 > 0) else None,
                            fy1=str(an.get('fy1') or '')[:10] or None, e1=e1, r1=r1 if (r1 and r1 > 0) else None)
    # shares: the count behind the market value on the page, and the change over three fiscal years
    Q['shares'] = (F['mcap'] / F['price']) if (F.get('mcap') and F.get('price')) else None
    Q['sh3'] = F.get('sh3')
    # no cash runway here on purpose: the balance-sheet cash line often leaves out short-term securities (VNDA, SLDP),
    # so cash divided by the yearly outflow would understate how long the money lasts
    return Q


def tab_facts(d, kind, F=None, today=None):
    """Numbers for the stock-tab intros (BIG CHANGE phase 2), kind = 'forecast' | 'dividend' | 'financials'.
    Numbers and dates only - every site words them in its own voice (tools/voice_<lang>.py: tab())."""
    import datetime as _dt
    today = today or _dt.date.today().isoformat()
    F = F if F is not None else facts(d)
    m = d.get('market') or {}
    px = _num(m.get('price'))
    T = dict(kind=kind, px=px, as_of=str(m.get('as_of') or '')[:10] or None)
    a = [r for r in (d.get('annual') or []) if isinstance(r.get('fy'), int)]
    if kind == 'forecast':
        an = d.get('analyst') or {}
        tgt = _num(an.get('tgt'))
        T['n'] = an.get('nt') or an.get('n')
        if not isinstance(T['n'], int) or T['n'] < 2:
            T['n'] = None   # one analyst is not a consensus: no target sentence
        T['tgt'] = tgt
        T['up'] = (tgt / px - 1) if (tgt and px) else None
        T['lo'], T['hi'] = _num(an.get('tlo')), _num(an.get('thi'))
        T['spread'] = ((T['hi'] - T['lo']) / tgt) if (T['hi'] and T['lo'] and tgt and T['hi'] > T['lo']) else None
        rt = [x or 0 for x in (an.get('rt') or [])]
        tot = sum(rt)
        T['n_rt'] = tot or None
        T['buy'] = (sum(rt[:2]) / tot) if (tot and len(rt) >= 2) else None
        T['hold'] = (rt[2] / tot) if (tot and len(rt) >= 3) else None
        T['sell'] = (sum(rt[3:5]) / tot) if (tot and len(rt) >= 4) else None
        ok0 = bool(an.get('fy0')) and str(an['fy0'])[:10] >= today
        ok1 = bool(an.get('fy1')) and str(an['fy1'])[:10] >= today
        T['fy0'] = str(an['fy0'])[:10] if ok0 else None
        T['eps0'], T['geps0'], T['rev0'] = (_num(an.get('e0')), _num(an.get('ge0')), _num(an.get('r0'))) if ok0 else (None, None, None)
        T['fy1'] = str(an['fy1'])[:10] if ok1 else None
        T['eps1'], T['geps1'], T['rev1'] = (_num(an.get('e1')), _num(an.get('ge1')), _num(an.get('r1'))) if ok1 else (None, None, None)
        r30 = an.get('rev30') or {}
        T['rev_up'], T['rev_down'] = (r30.get('upLast30days') or 0), (r30.get('downLast30days') or 0)
        T['gap'] = F.get('gap')
    elif kind == 'dividend':
        rows = [(r['fy'], _num(r.get('div_per_share'))) for r in a if _num(r.get('div_per_share')) is not None][-11:]
        T['series'] = rows
        streak = 0
        for _, v in reversed(rows):
            if v and v > 0:
                streak += 1
            else:
                break
        T['streak'] = streak or None
        T['raises'] = sum(1 for i in range(1, len(rows)) if rows[i][1] and rows[i - 1][1] and rows[i][1] > rows[i - 1][1] * 1.001)
        T['cuts'] = sum(1 for i in range(1, len(rows)) if rows[i - 1][1] and (rows[i][1] or 0) < rows[i - 1][1] * 0.98)
        T['steps'] = max(len(rows) - 1, 0)
        pos = [v for _, v in rows if v and v > 0]
        T['cagr5'] = ((pos[-1] / pos[-6]) ** 0.2 - 1) if (len(pos) >= 6 and pos[-6] > 0) else None
        T['dps_last'], T['fy_last'] = (rows[-1][1], rows[-1][0]) if rows else (None, None)
        T['dy'], T['dyears'], T['payout_ni'], T['payout_fcf'], T['reit'] = F['dy'], F['dyears'], F['payout_ni'], F['payout_fcf'], F['reit']
        T['dps_now'] = (F['dy'] * px) if (F['dy'] and px) else None
    elif kind == 'financials':
        rows = a[-10:]
        rv = [(r['fy'], _num(r.get('revenue'))) for r in rows if _num(r.get('revenue'))]
        ni = [(r['fy'], _num(r.get('net_income'))) for r in rows if _num(r.get('net_income')) is not None]
        fc = [(r['fy'], _num(r.get('fcf'))) for r in rows if _num(r.get('fcf')) is not None]
        T['n_years'] = len(rows)
        T['fy_first'], T['fy_last'] = (rows[0]['fy'], rows[-1]['fy']) if rows else (None, None)
        T['rev_first'], T['rev_last'] = (rv[0], rv[-1]) if len(rv) >= 2 else (None, None)
        sp = (rv[-1][0] - rv[0][0]) if len(rv) >= 2 else 0
        T['rev_cagr'] = ((rv[-1][1] / rv[0][1]) ** (1 / sp) - 1) if (sp >= 3 and rv[0][1] > 0 and rv[-1][1] > 0) else None
        T['rev_peak'] = max(rv, key=lambda x: x[1]) if rv else None
        T['ni_best'] = max(ni, key=lambda x: x[1]) if ni else None
        T['ni_worst'] = min(ni, key=lambda x: x[1]) if ni else None
        T['loss_years'] = sum(1 for _, v in ni if v < 0) if ni else None
        T['ni_years'] = len(ni) or None
        T['fcf_pos'] = sum(1 for _, v in fc if v > 0) if fc else None
        T['fcf_years'] = len(fc) or None
        nm = [(r['fy'], _num(r.get('net_margin'))) for r in rows if _num(r.get('net_margin')) is not None]
        T['nm_first'], T['nm_last'] = (nm[0], nm[-1]) if len(nm) >= 2 else (None, None)
        sh = [(r['fy'], _num(r.get('shares_diluted'))) for r in rows if _num(r.get('shares_diluted'))]
        T['shares_chg'] = (sh[-1][1] / sh[0][1] - 1) if (len(sh) >= 4 and abs(sh[-1][1] / sh[0][1] - 1) < 3) else None
        T['shares_span'] = (sh[-1][0] - sh[0][0]) if len(sh) >= 4 else None
        T['fin'] = F['fin']
    return T


def metric_facts(d, key, n=12):
    """Numbers for the metric-history intros (BIG CHANGE phase 3): one annual series (revenue, net income, EPS, free cash
    flow, net margin, shares...). Numbers only - each site words them in its own voice (tools/voice_<lang>.py: metric())."""
    a = [(r['fy'], _num(r.get(key))) for r in (d.get('annual') or []) if isinstance(r.get('fy'), int) and _num(r.get(key)) is not None][-n:]
    if len(a) < 3:
        return None
    T = dict(key=key, series=a, n=len(a), fy0=a[0][0], fy1=a[-1][0])
    T['peak'] = max(a, key=lambda x: x[1])
    T['low'] = min(a, key=lambda x: x[1])
    T['ups'] = sum(1 for i in range(1, len(a)) if a[i][1] > a[i - 1][1])
    T['steps'] = len(a) - 1
    T['neg'] = sum(1 for _, v in a if v < 0)
    T['last'], T['prev'] = a[-1], a[-2]
    run = 0
    for i in range(len(a) - 1, 0, -1):
        if a[i][1] > a[i - 1][1]:
            run += 1
        else:
            break
    T['run_up'] = run
    T['at_peak'] = a[-1][0] == T['peak'][0] and a[-1][1] > a[-2][1]
    T['at_low'] = a[-1][0] == T['low'][0] and a[-1][1] < a[-2][1]
    return T


def duel(FA, FB):
    """Head-to-head numbers for the comparison pages (BIG CHANGE phase 3): [(dim, winner 'a'|'b'|None, value_a, value_b)].
    Higher wins except leverage and P/E; net cash counts as the best balance sheet. Numbers only, no text."""
    out = []

    def add(dim, va, vb, hi=True):
        if va is None or vb is None:
            return
        w = None if va == vb else (('a' if va > vb else 'b') if hi else ('a' if va < vb else 'b'))
        out.append((dim, w, va, vb))

    add('growth', FA['g5'], FB['g5'])
    add('margin', FA['nm'], FB['nm'])
    if not FA['fin'] and not FB['fin']:
        add('cash', FA['fcf_m'], FB['fcf_m'])
        lev = lambda F: -1.0 if (F['net_cash'] is not None and F['net_cash'] > 0) else F['nd_ebitda']
        add('debt', lev(FA), lev(FB), hi=False)
    add('pe', FA['pe'], FB['pe'], hi=False)
    if (FA['dy'] or 0) > 0 or (FB['dy'] or 0) > 0:
        add('dividend', FA['dy'] or 0.0, FB['dy'] or 0.0)
    add('score', FA['score'], FB['score'])
    return out


def etf_facts(kind, x):
    """Numbers for the ETF intros (BIG CHANGE phase 4): kind = 'etf' (fund page; x: rec, spy), 'etf_cmp' (two funds;
    x: a, b, A, B, ov) or 'etf_hold' (funds holding one stock; x: t, name, rows, recs). Numbers only, no text."""
    def W(r):
        return r.get('weighted') or {}

    def R(r):
        return r.get('returns') or {}

    def top10(r):
        h = r.get('holdings') or []
        return sum(_num(z.get('pct')) or 0 for z in h[:10]) / 100 if h else None

    def eq(r):
        w = W(r)
        return not (w.get('not_equity') or w.get('thin'))

    if kind == 'etf':
        r, s = x['rec'], x.get('spy') or {}
        w, ws = W(r), W(s)
        T = dict(kind=kind, t=r.get('t'), since=r.get('since'), n=_num(w.get('holdings_n')), top10=top10(r), eq=eq(r),
                 pe=_num(w.get('pe')) if eq(r) else None, pe_spy=_num(ws.get('pe')) if r.get('t') != 'SPY' else None,
                 growth=_num(w.get('revenue_growth')) if eq(r) else None, margin=_num(w.get('net_margin')) if eq(r) else None,
                 profitable=(_num(w.get('profitable_weight')) / 100) if (eq(r) and _num(w.get('profitable_weight')) is not None) else None,
                 y1=_num(R(r).get('y1')), y5=_num(R(r).get('y5')), ytd=_num(R(r).get('ytd')),
                 y1_spy=_num(R(s).get('y1')) if r.get('t') != 'SPY' else None, y5_spy=_num(R(s).get('y5')) if r.get('t') != 'SPY' else None,
                 cagr=_num(r.get('cagr')), cagr_years=_num(r.get('cagr_years')))
        h = r.get('holdings') or []
        T['top'] = (h[0].get('t') or h[0].get('name'), _num(h[0].get('pct')) / 100) if (h and _num(h[0].get('pct'))) else None
        return T
    if kind == 'etf_cmp':
        A, B = x['A'], x['B']
        return dict(kind=kind, a=x['a'], b=x['b'], ov=(_num(x.get('ov')) or 0) / 100,
                    y1a=_num(R(A).get('y1')), y1b=_num(R(B).get('y1')), y5a=_num(R(A).get('y5')), y5b=_num(R(B).get('y5')),
                    pea=_num(W(A).get('pe')) if eq(A) else None, peb=_num(W(B).get('pe')) if eq(B) else None,
                    na=_num(W(A).get('holdings_n')), nb=_num(W(B).get('holdings_n')), t10a=top10(A), t10b=top10(B))
    if kind == 'etf_hold':
        rows = [(f, _num(wt) / 100) for f, wt in (x.get('rows') or []) if _num(wt) is not None]
        if not rows:
            return None
        rows.sort(key=lambda z: -z[1])
        recs = x.get('recs') or {}
        y1 = [(f, _num(R(recs.get(f) or {}).get('y1'))) for f, _ in rows]
        y1 = [z for z in y1 if z[1] is not None]
        return dict(kind=kind, t=x.get('t'), n=len(rows), N=len(recs), top=rows[0], low=rows[-1],
                    over5=sum(1 for _, v in rows if v >= 0.05), best_y1=max(y1, key=lambda z: z[1]) if y1 else None)
    return None


def list_facts(rows):
    """Numbers for the stock-list intros (BIG CHANGE phase 4): rows are the list's companies in order, each a dict with
    t, en (name), sector, mcap, tot (score), r (ratios) and s (summary) as the list builders load them. Numbers only.
    A company the list shows but that has no data row yet (None: new listings such as SpaceX or Anthropic before their
    first 10-K) still counts in n, so the count matches the list the reader sees; the medians use the rows with data."""
    n_all = len(rows)
    rows = [x for x in rows if x]
    if len(rows) < 3:
        return None

    def med(v):
        v = sorted(z for z in v if z is not None)
        return (v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2) if v else None

    pe = [_num((x.get('r') or {}).get('pe')) for x in rows]
    pe = [z for z in pe if z is not None and 0 < z < 1000]
    sec = {}
    for x in rows:
        if x.get('sector'):
            sec[x['sector']] = sec.get(x['sector'], 0) + 1
    big = max(rows, key=lambda x: x.get('mcap') or 0)
    top_sec = max(sec.items(), key=lambda z: z[1]) if sec else None
    # the list loaders name the company 'en' on some sites and 'em' on others (de, pt, ja, ko): read both, the ticker last
    return dict(n=n_all, big=(big.get('t'), big.get('en') or big.get('em') or big.get('name') or big.get('t'), big.get('mcap')),
                pe=med(pe) if len(pe) >= 3 else None,
                g3=med([_num((x.get('s') or {}).get('rev_cagr_3y')) for x in rows]),
                nm=med([_num((x.get('s') or {}).get('net_margin_avg_3y')) for x in rows]),
                dy=med([_num((x.get('r') or {}).get('div_yield')) or 0 for x in rows]),
                payers=sum(1 for x in rows if (_num((x.get('r') or {}).get('div_yield')) or 0) > 0),
                score=med([_num(x.get('tot')) for x in rows]),
                top_sec=top_sec, n_sec=len(sec))


def earn_facts(q, nx=None):
    """Numbers for the earnings-tab intro (BIG CHANGE phase 2b): q = the last reports, newest first, as the sites load
    them (d, q, f = EPS expected, act = EPS reported, sur = surprise in %, rev, revly, rx = next-session move); nx = the
    next report if dated. Numbers only."""
    q = [x for x in (q or []) if x and x.get('act') is not None]
    if not q:
        return None
    sur = [_num(x.get('sur')) for x in q if _num(x.get('sur')) is not None]
    rg = [(x['rev'] / x['revly'] - 1) for x in q if _num(x.get('rev')) and _num(x.get('revly')) and x['revly'] > 0]
    rx = [_num(x.get('rx')) for x in q if _num(x.get('rx')) is not None]
    x0 = q[0]
    return dict(kind='earnings', n=len(q), n_sur=len(sur), beats=sum(1 for s in sur if s > 0), misses=sum(1 for s in sur if s < 0),
                last_d=str(x0.get('d') or '')[:10] or None, last_act=_num(x0.get('act')), last_f=_num(x0.get('f')),
                last_sur=(_num(x0.get('sur')) / 100) if _num(x0.get('sur')) is not None else None,
                last_rg=((x0['rev'] / x0['revly'] - 1) if (_num(x0.get('rev')) and _num(x0.get('revly')) and x0['revly'] > 0) else None),
                last_rx=_num(x0.get('rx')), avg_rx=(sum(abs(r) for r in rx) / len(rx)) if rx else None,
                big_rx=max(rx, key=abs) if rx else None, rg_up=sum(1 for g in rg if g > 0), n_rg=len(rg),
                next_d=str((nx or {}).get('d') or '')[:10] or None)


def local_facts(r, U, med, rank, today):
    """Numbers for the home-market pages (BIG CHANGE, 17 Dec 2026): one company of a local exchange, as
    local_pages.clean() leaves it (stock-data branch "local"). The same figures and the same plausibility checks as the
    page's own sentences in local_pages.page(), so a voice never says more than the data supports. Numbers only."""
    def S(k):
        return (r.get('ts') or {}).get(k) or []

    def last(k):
        return (S(k) or [[None, None]])[-1][1]

    wk = r.get('wk') or []

    def ret(weeks):
        if not wk or len(wk) <= weeks:
            return None
        a, b = wk[-1 - weeks][1], wk[-1][1]
        return (b / a - 1) if a else None

    px = r['price']
    T = dict(n=len(U), rank=rank, price=px, chg=_num(r.get('chg')), mcap=_num(r.get('mcap')), asof=r.get('pt'),
             fin=bool(r.get('fin')), usd=bool(r.get('usd')), sector=r.get('sector'),
             r1=ret(52), r5=ret(len(wk) - 1) if len(wk) > 200 else None, r5_years=round((len(wk) - 1) / 52) if len(wk) > 200 else None,
             hi52=_num(r.get('hi52')), lo52=_num(r.get('lo52')), off_hi=None, over_lo=None)
    if T['hi52'] and T['lo52']:
        T['off_hi'] = px / T['hi52'] - 1          # 0 or below: how far under the 52-week high
        T['over_lo'] = px / T['lo52'] - 1         # how far above the 52-week low
    ttm_ni = last('trailingNetIncomeCommonStockholders')
    T['pe'], T['pe_med'] = _num(r.get('pe')), _num(med.get('pe'))
    T['fpe'] = _num(r.get('fpe'))
    T['loss'] = ttm_ni if (not T['pe'] and ttm_ni is not None and ttm_ni < 0 and not r.get('pe_bad') and not r.get('pe_odd')) else None
    T['pb'], T['pb_med'] = _num(r.get('pb')), _num(med.get('pb'))
    T['divy'], T['dps'], T['divy_med'] = _num(r.get('divy')), _num(r.get('dps')), _num(med.get('divy'))
    T['roe'] = _num(r.get('roe'))
    rev, op = S('annualTotalRevenue'), S('annualOperatingIncome')
    T['rev_y'] = T['rev'] = T['rev_g'] = T['cagr'] = T['cagr_y0'] = T['om0'] = T['om1'] = None
    if len(rev) >= 2 and rev[-2][1]:
        a, b = rev[-2], rev[-1]
        T['rev_y'], T['rev'], T['rev_g'] = b[0], b[1], b[1] / a[1] - 1
        if len(rev) >= 4 and rev[0][1] and rev[0][1] > 0 and rev[-1][1] > 0:
            T['cagr'], T['cagr_y0'] = (rev[-1][1] / rev[0][1]) ** (1 / (len(rev) - 1)) - 1, rev[0][0]
        om = dict(op)
        if not r.get('fin') and not r.get('op_bad') and b[0] in om and a[0] in om and a[1] and b[1]:
            m0, m1 = om[a[0]] / a[1], om[b[0]] / b[1]
            # only when the annual margin agrees with the reported operating margin (else one of the series is off)
            if -1 < m1 < 1 and (r.get('om') is None or abs(m1 - r['om']) <= max(0.06, abs(r['om']) * 0.5)):
                T['om0'], T['om1'] = m0, m1
    q = S('quarterlyTotalRevenue')
    T['q_d'], T['q_rev'], T['q_g'] = (q[-1][0], q[-1][1], q[-1][1] / q[-5][1] - 1) if (len(q) >= 5 and q[-5][1]) else (None, None, None)
    T['tgt'], T['nt'] = (_num(r.get('tgt')), r.get('nt')) if (r.get('tgt') and r.get('nt')) else (None, None)
    T['tgt_up'] = (T['tgt'] / px - 1) if T['tgt'] else None
    T['tlo'], T['thi'], T['rec'] = _num(r.get('tlo')), _num(r.get('thi')), r.get('rec')
    nx = r.get('next')
    T['next'] = None
    if nx and isinstance(nx[0], (int, float)):
        import datetime as _dt
        d = _dt.datetime.utcfromtimestamp(nx[0]).date()
        T['next'] = d if d >= today else None
    # peers: the same sector on this exchange, by market value
    sec = [x for x in U.values() if x.get('sector') == r.get('sector') and x.get('mcap')]
    T['n_sec'] = len(sec)
    T['rank_sec'] = 1 + sum(1 for x in sec if (x.get('mcap') or 0) > (r.get('mcap') or 0))
    return T
