#!/usr/bin/env python3
"""Analyst consensus estimates (forward P/E, forward P/S, price targets).

Source: Yahoo Finance quoteSummary (earningsTrend, financialData, defaultKeyStatistics), public consensus data.
Output ./estimates/est.json (branch "estimates"):
  {t: {"cur": currency, "fy0": fiscal year end (current year), "e0","e1": EPS estimate current / next fiscal year,
       "r0","r1": revenue estimate current / next fiscal year, "n": analysts, "tgt": mean price target,
       "tlo","thi": low/high target, "rec": recommendation (strong_buy..sell), "rm": recommendation mean 1-5}}
"""
import json, os, sys, time, http.cookiejar, urllib.request, urllib.parse, concurrent.futures as cf, datetime as dt

ROOT = os.environ.get('GITHUB_WORKSPACE', os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'estimates')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
CRUMB = [None]


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*', 'Accept-Language': 'en-US,en;q=0.9'})
    with OP.open(req, timeout=timeout) as r:
        return r.read()


def crumb():
    for u in ('https://fc.yahoo.com', 'https://finance.yahoo.com/quote/AAPL'):
        try:
            get(u)
        except Exception:
            pass
    for host in ('query2', 'query1'):
        try:
            c = get('https://%s.finance.yahoo.com/v1/test/getcrumb' % host).decode().strip()
            if c and '<' not in c:
                CRUMB[0] = c
                return c
        except Exception as e:
            print('crumb failed', host, e)
    return None


def raw(x):
    return x.get('raw') if isinstance(x, dict) else x


TS_TYPES = ['TotalRevenue', 'NetIncomeCommonStockholders', 'NetIncome', 'OperatingCashFlow', 'CapitalExpenditure',
            'FreeCashFlow', 'CashDividendsPaid', 'DilutedAverageShares',
            # margins: without these a TTM taken from Yahoo (a quarter the SEC feed lacks) had no gross / operating margin
            'GrossProfit', 'OperatingIncome', 'ResearchAndDevelopment', 'EBITDA',
            # Dec 2026: Yahoo stopped returning TotalRevenue, EBITDA and DilutedAverageShares (empty series); the same
            # figures still come as OperatingRevenue and NormalizedEBITDA, mapped back to the old names below
            'OperatingRevenue', 'NormalizedEBITDA']
TS_ALIAS = {'TotalRevenue': 'OperatingRevenue', 'EBITDA': 'NormalizedEBITDA'}
TS_BAL = ['CashCashEquivalentsAndShortTermInvestments', 'TotalDebt', 'StockholdersEquity', 'TotalAssets']
TS_QFLOW = ['TotalRevenue', 'NetIncomeCommonStockholders', 'OperatingRevenue']   # quarterly table for foreign filers (no quarterly XBRL at SEC)


def series(t):
    """Fundamentals time series (Yahoo): trailing twelve months, the last annual reports and the latest balance
    sheet. Used for the DCF when SEC's XBRL feed lags (foreign 20-F filers: SEC has not loaded their 2026 filings)."""
    sym = t.replace('.', '-')
    types = ['trailing' + x for x in TS_TYPES] + ['annual' + x for x in TS_TYPES] + ['quarterly' + x for x in TS_BAL] + ['quarterly' + x for x in TS_QFLOW]
    url = ('https://query2.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/%s?symbol=%s&type=%s&period1=%d&period2=%d&crumb=%s'
           % (urllib.parse.quote(sym), urllib.parse.quote(sym), ','.join(types), int(time.time()) - 7 * 365 * 86400,
              int(time.time()) + 86400, urllib.parse.quote(CRUMB[0] or '')))
    for a in range(2):
        try:
            j = json.loads(get(url))
            out = {}
            for r in ((j.get('timeseries') or {}).get('result')) or []:
                ty = ((r.get('meta') or {}).get('type') or [None])[0]
                pts = [p for p in (r.get(ty) or []) if p and isinstance(p.get('reportedValue'), dict)]
                if not ty or not pts:
                    continue
                pts.sort(key=lambda p: p.get('asOfDate') or '')
                keep = 6 if ty.startswith('annual') else 8 if ty in ('quarterly' + x for x in TS_QFLOW) else 1
                out[ty] = [[p.get('asOfDate'), p['reportedValue'].get('raw'), p.get('currencyCode')] for p in pts[-keep:]]
            for old, new in TS_ALIAS.items():
                for pre in ('trailing', 'annual', 'quarterly'):
                    if not out.get(pre + old) and out.get(pre + new):
                        out[pre + old] = out[pre + new]
                    out.pop(pre + new, None)
            return out or None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(15 * (a + 1)); continue
            return None
        except Exception:
            time.sleep(2)
    return None


def one(t):
    sym = t.replace('.', '-')
    url = ('https://query2.finance.yahoo.com/v10/finance/quoteSummary/%s?modules=earningsTrend,financialData,defaultKeyStatistics,summaryDetail,earningsHistory,recommendationTrend,earnings,calendarEvents&crumb=%s'
           % (urllib.parse.quote(sym), urllib.parse.quote(CRUMB[0] or '')))
    for a in range(3):
        try:
            j = json.loads(get(url))
            res = ((j.get('quoteSummary') or {}).get('result') or [None])[0]
            if not res:
                return t, None
            tr = (res.get('earningsTrend') or {}).get('trend') or []
            fd = res.get('financialData') or {}
            ks = res.get('defaultKeyStatistics') or {}
            sd = res.get('summaryDetail') or {}
            by = {x.get('period'): x for x in tr}
            y0, y1 = by.get('0y') or {}, by.get('+1y') or {}
            q0, q1 = by.get('0q') or {}, by.get('+1q') or {}
            o = {'cur': fd.get('financialCurrency'),
                 'fy0': y0.get('endDate'), 'fy1': y1.get('endDate'),
                 'e0': raw((y0.get('earningsEstimate') or {}).get('avg')), 'e1': raw((y1.get('earningsEstimate') or {}).get('avg')),
                 'r0': raw((y0.get('revenueEstimate') or {}).get('avg')), 'r1': raw((y1.get('revenueEstimate') or {}).get('avg')),
                 'n': raw((y0.get('earningsEstimate') or {}).get('numberOfAnalysts')),
                 'q0': q0.get('endDate'), 'q1': q1.get('endDate'),
                 'qe0': raw((q0.get('earningsEstimate') or {}).get('avg')), 'qe1': raw((q1.get('earningsEstimate') or {}).get('avg')),
                 'qr0': raw((q0.get('revenueEstimate') or {}).get('avg')), 'qr1': raw((q1.get('revenueEstimate') or {}).get('avg')),
                 'tgt': raw(fd.get('targetMeanPrice')), 'tlo': raw(fd.get('targetLowPrice')), 'thi': raw(fd.get('targetHighPrice')),
                 'nt': raw(fd.get('numberOfAnalystOpinions')), 'rec': fd.get('recommendationKey'), 'rm': raw(fd.get('recommendationMean')),
                 'fpe': raw(ks.get('forwardPE')), 'feps': raw(ks.get('forwardEps')),
                 # analysts' revenue / EPS growth expectations for the current and next year (as published)
                 'ge0': raw((y0.get('growth'))), 'ge1': raw((y1.get('growth'))),
                 'gq0': raw((q0.get('growth'))), 'gq1': raw((q1.get('growth'))),
                 # how estimates moved in the last 30 / 90 days (number of analysts raising / lowering)
                 'rev30': {k: raw((y0.get('epsRevisions') or {}).get(k)) for k in ('upLast30days', 'downLast30days')}}
            rt = ((res.get('recommendationTrend') or {}).get('trend') or [])
            rt0 = next((x for x in rt if x.get('period') == '0m'), rt[0] if rt else None)
            if rt0:
                o['rt'] = [rt0.get('strongBuy') or 0, rt0.get('buy') or 0, rt0.get('hold') or 0, rt0.get('sell') or 0, rt0.get('strongSell') or 0]
            # reference values for the nightly data check (verify_all.py); not shown on the site
            o['ref'] = {k: v for k, v in {
                'mcap': raw(sd.get('marketCap')), 'pe': raw(sd.get('trailingPE')), 'fpe': raw(sd.get('forwardPE')),
                'ps': raw(sd.get('priceToSalesTrailing12Months')), 'divy': raw(sd.get('dividendYield')), 'divr': raw(sd.get('dividendRate')),
                'pb': raw(ks.get('priceToBook')), 'evebitda': raw(ks.get('enterpriseToEbitda')), 'ev': raw(ks.get('enterpriseValue')),
                'sh': raw(ks.get('sharesOutstanding')), 'rev': raw(fd.get('totalRevenue')), 'ebitda': raw(fd.get('ebitda')),
                'fcf': raw(fd.get('freeCashflow')), 'cfo': raw(fd.get('operatingCashflow')), 'debt': raw(fd.get('totalDebt')),
                'cash': raw(fd.get('totalCash')), 'gm': raw(fd.get('grossMargins')), 'om': raw(fd.get('operatingMargins')),
                'nm': raw(fd.get('profitMargins')), 'roe': raw(fd.get('returnOnEquity')), 'price': raw(fd.get('currentPrice')),
                'teps': raw(ks.get('trailingEps')), 'ni': raw(ks.get('netIncomeToCommon'))}.items() if v is not None}
            if not any(o.get(k) for k in ('e0', 'e1', 'r0', 'tgt')) and not o['ref']:
                return t, None
            # reported quarters (Yahoo updates them hours after each earnings release, before the SEC filing)
            eh = []
            for h in (res.get('earningsHistory') or {}).get('history') or []:
                qd = raw(h.get('quarter'))
                if isinstance(qd, (int, float)) and raw(h.get('epsActual')) is not None:
                    eh.append([dt.datetime.utcfromtimestamp(qd).strftime('%Y-%m-%d'), raw(h.get('epsActual')), raw(h.get('epsEstimate'))])
            if eh:
                o['eh'] = sorted(eh)
            # revenue + net income of the last reported quarters (earnings module, refreshed with the release):
            # aligned from the end with earningsHistory, whose 'quarter' is the fiscal quarter's end date
            fc = (((res.get('earnings') or {}).get('financialsChart') or {}).get('quarterly')) or []
            fc = [x for x in fc if raw(x.get('revenue')) is not None]
            if fc and eh:
                ends = [e[0] for e in sorted(eh)]
                o['fq'] = [[ends[len(ends) - len(fc) + i], raw(x.get('revenue')), raw(x.get('earnings')), x.get('date')]
                           for i, x in enumerate(fc) if len(ends) - len(fc) + i >= 0]
            # next report date (28 Dec 2026): the earnings calendar falls back to this when Nasdaq's calendar API
            # does not answer (blocked for GitHub runners since 9 Dec 2026). ne = {d, est (date not confirmed), f}
            ce = (res.get('calendarEvents') or {}).get('earnings') or {}
            nds = [raw(x) for x in (ce.get('earningsDate') or []) if isinstance(raw(x), (int, float))]
            if nds:
                # Yahoo gives a UTC timestamp; shifting by five hours puts it on the US (New York) calendar day
                o['ne'] = {k: v for k, v in {
                    'd': dt.datetime.utcfromtimestamp(min(nds) - 5 * 3600).strftime('%Y-%m-%d'),
                    'est': bool(ce.get('isEarningsDateEstimate')), 'f': raw(ce.get('earningsAverage'))}.items() if v is not None}
            ts = series(t)
            if ts:
                o['ts'] = ts
            return t, {k: v for k, v in o.items() if v not in (None, '', {})}
        except urllib.error.HTTPError as e:
            if e.code == 401 and a == 0:
                crumb(); continue
            if e.code == 429:
                time.sleep(20 * (a + 1)); continue
            return t, None
        except Exception:
            time.sleep(2)
    return t, None


def _prev():
    """The previous full run (branch "estimates", fetched by the workflow into est_prev.json), or {}."""
    f = os.environ.get('EST_PREV') or os.path.join(ROOT, 'est_prev.json')
    try:
        p = json.load(open(f))
        return p.get('est') or {}, (p.get('as_of') or '')[:10]
    except Exception:
        return {}, ''


def main():
    os.makedirs(OUT, exist_ok=True)
    sc = json.load(open(os.path.join(ROOT, 'data', 'screener.json')))
    ci = {c: i for i, c in enumerate(sc['cols'])}
    listed = {r[ci['t']] for r in sc['rows']}
    tickers = [r[ci['t']] for r in sc['rows'] if (r[ci['mcap']] or 0) >= 2e8]
    full = len(sys.argv) <= 1
    prev, prev_day = _prev() if full else ({}, '')
    # 17 Dec 2026: a company that slips under $200M of market value keeps its estimates. Before, the nightly run left
    # it out and replaced the whole branch, so 61 companies lost their analyst data overnight after the December
    # selloff and their price-target pages disappeared from the sites (SEO audit 17 Dec: 39 pages on bolsacondor.com,
    # 25 on borsafalco.com). Companies covered last time stay in the run while they are still listed.
    if full and prev:
        have = set(tickers)
        tickers += sorted(t for t in prev if t in listed and t not in have)
    if len(sys.argv) > 1:
        tickers = sys.argv[1:] if not sys.argv[1].isdigit() else tickers[:int(sys.argv[1])]
    print('crumb:', bool(crumb()), 'tickers:', len(tickers), '(previous run: %d)' % len(prev))
    out, ok = {}, 0
    today = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d')
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        for i, (t, o) in enumerate(ex.map(one, tickers)):
            if o:
                o['d'] = today
                out[t] = o; ok += 1
            if i % 500 == 0:
                print(i, ok, round(time.time() - t0), flush=True)
    if ok < max(10, len(tickers) // 4) and len(sys.argv) <= 1:
        sys.exit('too few estimates (%d of %d) - not publishing' % (ok, len(tickers)))
    # a company whose fetch failed this time keeps last run's entry for up to 7 days (dated by "d", or by the
    # previous file's as_of for entries written before 17 Dec 2026), so one bad night does not wipe its pages
    kept = 0
    if full and prev:
        cut = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)).strftime('%Y-%m-%d')
        for t, v in prev.items():
            if t not in out and t in listed and v and (v.get('d') or prev_day) >= cut:
                out[t] = dict(v, d=v.get('d') or prev_day)
                kept += 1
    json.dump({'as_of': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'est': out},
              open(os.path.join(OUT, 'est.json'), 'w'), separators=(',', ':'))
    print('estimates:', ok, 'of', len(tickers), '- kept from the previous run:', kept)
    print('with fundamentals series:', sum(1 for v in out.values() if v.get('ts')))
    for t in ('AAPL', 'CRDO', 'TSM', 'BRK-B'):
        print(t, out.get(t))


if __name__ == '__main__':
    main()
