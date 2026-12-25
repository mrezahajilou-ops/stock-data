#!/usr/bin/env python3
"""Data for the portfolio contest (events/contest.js), published on the orphan branch `contest-data`.

  universe.json  {"as_of", "t": [allowed tickers], "etf": {ticker: name}}
                 US stocks with market cap >= $1B and price >= $5 (data/screener.json) plus the ETF list below.
  corp.json      {"as_of", "events": [{"t", "type": "div"|"split", "d": ex-date, "v": cash per share | split ratio}]}
                 for tickers currently held in the contest (worker GET /c/tickers), last 21 days, from Yahoo chart events.
The worker credits each dividend / applies each split once (idempotent), so re-publishing old events is harmless.

  python contest_data.py <screener.json> <outdir> [worker_url]
"""
import json, os, sys, time, datetime as dt, urllib.request, http.cookiejar

ETFS = {
    'SPY': 'S&P 500', 'VOO': 'S&P 500 (Vanguard)', 'QQQ': 'Nasdaq 100', 'DIA': 'Dow Jones', 'IWM': 'Russell 2000',
    'VTI': 'Total US market', 'VT': 'Total world', 'VXUS': 'World ex-US', 'EFA': 'Developed markets', 'EEM': 'Emerging markets',
    'GLD': 'Gold', 'IAU': 'Gold (iShares)', 'SLV': 'Silver', 'GDX': 'Gold miners', 'IBIT': 'Bitcoin', 'FBTC': 'Bitcoin (Fidelity)',
    'ETHA': 'Ethereum', 'TLT': 'US Treasuries 20y+', 'IEF': 'US Treasuries 7-10y', 'SHY': 'US Treasuries 1-3y', 'BND': 'US bonds',
    'AGG': 'US bonds (iShares)', 'LQD': 'Corporate bonds', 'HYG': 'High-yield bonds', 'VNQ': 'Real estate (REITs)',
    'XLK': 'Technology sector', 'XLF': 'Financial sector', 'XLE': 'Energy sector', 'XLV': 'Health care sector',
    'XLY': 'Consumer discretionary', 'XLP': 'Consumer staples', 'XLI': 'Industrials', 'XLU': 'Utilities', 'XLB': 'Materials',
    'XLC': 'Communication services', 'XLRE': 'Real estate sector', 'SMH': 'Semiconductors', 'SOXX': 'Semiconductors (iShares)',
    'ARKK': 'ARK Innovation', 'SCHD': 'US dividend', 'VIG': 'Dividend growth', 'VYM': 'High dividend', 'JEPI': 'Equity premium income',
    'USO': 'Oil', 'UNG': 'Natural gas', 'DBC': 'Commodities',
}
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'


OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def get_json(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json', 'Accept-Language': 'en-US,en;q=0.9'})
    with OP.open(req, timeout=timeout) as r:
        return json.loads(r.read())


def yahoo_session():
    """Yahoo answers cookie-less requests from GitHub runners with 429; the dividends workflow gets through after
    picking up Yahoo's cookies first (the same warm-up as estimates.crumb())."""
    for u in ('https://fc.yahoo.com', 'https://finance.yahoo.com/quote/AAPL'):
        try:
            OP.open(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=15).read()
        except Exception:
            pass


def branch_events(t, start_day):
    """Last resort: the weekly full-history file on the "dividends" branch (dividends.py)."""
    try:
        j = get_json('https://raw.githubusercontent.com/%s/dividends/dividends/%s.json'
                     % (os.environ.get('GITHUB_REPOSITORY', 'mrezahajilou-ops/stock-data'), t.replace('.', '-')), timeout=15)
    except Exception:
        return []
    ev = [{'t': t, 'type': 'div', 'd': d, 'v': round(float(v), 6)} for d, v in j.get('pays') or [] if d >= start_day and v]
    for d, r in j.get('splits') or []:
        try:
            a, b = [float(x) for x in str(r).split(':')[:2]]
        except ValueError:
            continue
        if d >= start_day and a > 0 and b > 0 and a != b:
            ev.append({'t': t, 'type': 'split', 'd': d, 'v': round(a / b, 6)})
    return ev


def universe(screener_path):
    s = json.load(open(screener_path))
    c = {k: i for i, k in enumerate(s['cols'])}
    out = set(ETFS)
    for r in s['rows']:
        px, mc = r[c['price']], r[c['mcap']]
        if px and mc and px >= 5 and mc >= 1e9:
            out.add(r[c['t']])
    return sorted(out)


NQ_H = {'User-Agent': UA, 'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'}


def nq_json(url, timeout=30):
    req = urllib.request.Request(url, headers=NQ_H)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def mdy(s):
    try:
        return dt.datetime.strptime(str(s).strip(), '%m/%d/%Y').strftime('%Y-%m-%d')
    except Exception:
        return None


NQ_DOWN = [0]   # consecutive Nasdaq failures; Nasdaq stalls GitHub runners (Dec 2026), so stop after 3 instead of hitting the 20-min job limit


def nasdaq_events(t, start_day):
    """Dividends from Nasdaq (Yahoo answers GitHub runners with 429)."""
    ev = []
    for ac in ('stocks', 'etf'):
        if NQ_DOWN[0] >= 3:
            return ev
        try:
            j = nq_json('https://api.nasdaq.com/api/quote/%s/dividends?assetclass=%s' % (t.replace('-', '.'), ac), timeout=10)
            NQ_DOWN[0] = 0
        except Exception as x:
            NQ_DOWN[0] += 1
            print('nasdaq div', t, ac, 'failed', x)
            continue
        rows = (((j or {}).get('data') or {}).get('dividends') or {}).get('rows') or []
        for r in rows:
            d = mdy(r.get('exOrEffDate'))
            try:
                v = float(str(r.get('amount') or '').replace('$', '').replace(',', ''))
            except ValueError:
                continue
            if d and d >= start_day and v > 0 and 'cash' in str(r.get('type') or 'cash').lower():
                ev.append({'t': t, 'type': 'div', 'd': d, 'v': round(v, 6)})
        if rows:
            break
    return ev


def nasdaq_splits(tickers, start_day):
    """Splits from Nasdaq's split calendar (recent + upcoming)."""
    ev, want = [], set(tickers)
    if NQ_DOWN[0] >= 3:
        print('nasdaq splits skipped (Nasdaq not answering)')
        return ev, False
    try:
        j = nq_json('https://api.nasdaq.com/api/calendar/splits', timeout=10)
    except Exception as x:
        print('nasdaq splits failed', x)
        return ev, False
    rows = ((j or {}).get('data') or {}).get('rows') or []
    for r in rows:
        t = str(r.get('symbol') or '').upper().replace('.', '-')
        d = mdy(r.get('executionDate'))
        ratio = str(r.get('ratio') or '')
        if t not in want or not d or d < start_day or ':' not in ratio:
            continue
        try:
            a, b = [float(x) for x in ratio.split(':')[:2]]
        except ValueError:
            continue
        if a > 0 and b > 0 and a != b:
            ev.append({'t': t, 'type': 'split', 'd': d, 'v': round(a / b, 6)})
    return ev, True


def corp_events(tickers):
    """Dividends and splits of the last 21 days for the held tickers: Yahoo chart events first, Nasdaq for whatever Yahoo refuses."""
    ev, end = [], int(time.time()) + 86400
    start = end - 22 * 86400
    start_day = dt.datetime.utcfromtimestamp(start).strftime('%Y-%m-%d')
    failed, y429 = [], 0
    for t in tickers:
        if y429 >= 5:   # Yahoo is refusing this runner (429 or timeouts): don't spend the job's time on the rest
            failed.append(t)
            continue
        e, x = None, None
        for host in ('query2', 'query1'):
            url = ('https://%s.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d&events=div%%7Csplit'
                   % (host, t.replace('.', '-'), start, end))
            try:
                j = get_json(url, timeout=15)
                e = ((j.get('chart') or {}).get('result') or [{}])[0].get('events') or {}
                break
            except Exception as err:
                x = err
        if e is None:
            print('corp', t, 'yahoo failed', x)
            y429 += 1   # 429s or timeouts in a row: Yahoo is refusing this runner
            failed.append(t)
            continue
        y429 = 0
        for d in (e.get('dividends') or {}).values():
            if d.get('amount'):
                ev.append({'t': t, 'type': 'div', 'd': dt.datetime.utcfromtimestamp(d['date']).strftime('%Y-%m-%d'), 'v': round(d['amount'], 6)})
        for s in (e.get('splits') or {}).values():
            num, den = s.get('numerator'), s.get('denominator')
            if num and den and num != den:
                ev.append({'t': t, 'type': 'split', 'd': dt.datetime.utcfromtimestamp(s['date']).strftime('%Y-%m-%d'), 'v': round(num / den, 6)})
        time.sleep(0.3)
    if failed:
        nb = 0
        for t in failed:
            b = branch_events(t, start_day)
            nb += 1 if b else 0
            ev += b
        print('dividends-branch events for', nb, 'of', len(failed), 'tickers')
        for t in failed:
            ev += nasdaq_events(t, start_day)
            time.sleep(0.3)
        sp, ok = nasdaq_splits(failed, start_day)
        ev += sp
        print('nasdaq fallback for', len(failed), 'tickers; split calendar', 'ok' if ok else 'FAILED')
    if failed:
        # events are applied once by the worker (idempotent): keep the last published ones that are still inside the window,
        # so a day when both sources refuse does not drop a dividend before it is credited
        try:
            prev = get_json('https://raw.githubusercontent.com/%s/contest-data/corp.json' % os.environ.get('GITHUB_REPOSITORY', 'mrezahajilou-ops/stock-data'), timeout=20)
            keep = [e for e in prev.get('events') or [] if e.get('t') in set(failed) and str(e.get('d', '')) >= start_day]
            ev += keep
            print('kept', len(keep), 'previous events for tickers without fresh data')
        except Exception as x:
            print('previous corp events unavailable', x)
    seen, out = set(), []
    for e in ev:
        k = (e['t'], e['type'], e['d'])
        if k not in seen:
            seen.add(k)
            out.append(e)
    return out


def main():
    screener, out = sys.argv[1], sys.argv[2]
    worker = sys.argv[3] if len(sys.argv) > 3 else ''
    os.makedirs(out, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    u = universe(screener)
    if len(u) < 1000:
        # a build without prices (2026-11-11) would shrink the list to the ETFs and block every stock buy: keep the last good list
        try:
            prev = get_json('https://raw.githubusercontent.com/%s/contest-data/universe.json' % os.environ.get('GITHUB_REPOSITORY', 'mrezahajilou-ops/stock-data'))
            if len(prev.get('t') or []) > len(u):
                print('universe too small (%d), keeping previous (%d)' % (len(u), len(prev['t'])))
                u = prev['t']
        except Exception as x:
            print('previous universe unavailable', x)
    json.dump({'as_of': now, 't': u, 'etf': ETFS}, open(os.path.join(out, 'universe.json'), 'w'), separators=(',', ':'))
    held = []
    if worker:
        try:
            held = get_json(worker.rstrip('/') + '/c/tickers').get('t') or []
        except Exception as x:
            print('held tickers failed', x)
    yahoo_session()
    ev = corp_events(held)
    json.dump({'as_of': now, 'events': ev}, open(os.path.join(out, 'corp.json'), 'w'), separators=(',', ':'))
    print('universe', len(u), 'held', len(held), 'corp events', len(ev))


if __name__ == '__main__':
    main()
