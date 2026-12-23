#!/usr/bin/env python3
"""Daily closes of the benchmarks (SPY, QQQ) since 2025-01-01, for the portfolio chart.
Public market data -> orphan branch `bench` (bench/bench.json: {"SPY": [[date, close], ...], ...}).

Source: Nasdaq's historical API, with Yahoo's chart API as fallback. Since 18 Dec 2026 the Nasdaq API no longer answers
GitHub runners (every call runs into its timeout), so the benchmark history stopped updating; Yahoo gives the same daily
closes (split-adjusted, not dividend-adjusted)."""
import json, os, time, datetime as dt, urllib.request, urllib.error

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'}
START = '2025-01-01'
YUA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'


def nasdaq(sym):
    to = dt.date.today().isoformat()
    url = ('https://api.nasdaq.com/api/quote/%s/historical?assetclass=etf&fromdate=%s&todate=%s&limit=9999' % (sym, START, to))
    with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=25) as r:
        rows = (((json.loads(r.read()).get('data') or {}).get('tradesTable') or {}).get('rows')) or []
    out = []
    for x in rows:
        m, d, y = x['date'].split('/')
        out.append(['%s-%s-%s' % (y, m, d), float(x['close'].replace('$', '').replace(',', ''))])
    return sorted(out)


def yahoo(sym):
    res, err = None, None
    # Yahoo answers 429 for a while after a big run from the same runner pool (prices.yml): retry on both hosts
    for attempt, host in enumerate(['query2', 'query1', 'query2', 'query1']):
        # same request as prices.py's yahoo(), which Yahoo answers for ~6,000 tickers a run (a Linux UA and period1/period2
        # got HTTP 429 on every try on 23 Dec 2026)
        url = ('https://%s.finance.yahoo.com/v8/finance/chart/%s?range=2y&interval=1d&includeAdjustedClose=false' % (host, sym))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': YUA}), timeout=60) as r:
                res = ((json.loads(r.read()).get('chart') or {}).get('result') or [None])[0] or {}
            break
        except urllib.error.HTTPError as e:
            err = e
            print(sym, host, 'HTTP', e.code)
            time.sleep(20 * (attempt + 1))
    if res is None:
        raise err
    ts = res.get('timestamp') or []
    q = (((res.get('indicators') or {}).get('quote') or [{}])[0])
    out = [[dt.datetime.utcfromtimestamp(a).date().isoformat(), round(float(c), 4)]
           for a, c in zip(ts, q.get('close') or []) if c is not None]
    out = sorted(x for x in out if x[0] >= START)
    # the newest bar's close can stay null for hours after the session (23 Dec 2026); once the regular session is over,
    # meta.regularMarketPrice is that day's close (same rule as prices.py)
    m = res.get('meta') or {}
    p, rt = m.get('regularMarketPrice'), int(m.get('regularMarketTime') or 0)
    reg = (m.get('currentTradingPeriod') or {}).get('regular') or {}
    st, en = int(reg.get('start') or 0), int(reg.get('end') or 0)
    if p and rt and st and en and (rt < st or rt >= en - 60):
        day = dt.datetime.utcfromtimestamp(rt + int(m.get('gmtoffset') or 0)).date().isoformat()
        if out and day > out[-1][0]:
            out.append([day, round(float(p), 4)])
    return out


def hist(sym):
    try:
        rows = nasdaq(sym)
        if len(rows) > 100:
            return rows, 'nasdaq'
        print(sym, 'nasdaq rows', len(rows))
    except Exception as e:
        print(sym, 'nasdaq failed:', repr(e)[:120])
    return yahoo(sym), 'yahoo'


def main():
    res, src = {}, {}
    for s in ('SPY', 'QQQ'):
        res[s], src[s] = hist(s)
    print({k: (len(v), src[k], v[-1] if v else None) for k, v in res.items()})
    if any(len(v) < 100 for v in res.values()):
        raise SystemExit('benchmark history too short; keeping the previous file')
    os.makedirs('bench', exist_ok=True)
    json.dump(res, open('bench/bench.json', 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main()
