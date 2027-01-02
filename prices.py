#!/usr/bin/env python3
"""Weekly price history (10y) for every ticker in data/index.json.

Output: prices/<TICKER>.json -> {"t":"AAPL","as_of":"2026-10-03","src":"stooq","w":[["2016-10-07",26.12],...]}
Source: Nasdaq chart API https://api.nasdaq.com/api/quote/<T>/chart (daily closes, downsampled to weekly)
Published on the orphan branch `prices` so the main repo never grows.
"""
import json, os, sys, time, io, zipfile, urllib.request, urllib.error, urllib.parse, datetime as dt, concurrent.futures as cf

ROOT = os.environ.get('GITHUB_WORKSPACE', os.getcwd())
IDX = os.path.join(ROOT, 'data', 'index.json')
OUT = os.path.join(ROOT, 'prices')
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
TODAY = dt.date.today()
CUTOFF = (TODAY - dt.timedelta(days=3660)).isoformat()


def get(url, timeout=60, headers=None):
    h = {'User-Agent': UA, 'Accept': '*/*'}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def weekly(rows):
    """rows: sorted [[date_iso, close]] daily -> last close of each ISO week."""
    out, wk = [], None
    for d, c in rows:
        y, w, _ = dt.date.fromisoformat(d).isocalendar()
        key = (y, w)
        if key == wk:
            out[-1] = [d, c]
        else:
            out.append([d, c]); wk = key
    return out


# ---------- source 1: stooq bulk ----------
def stooq_bulk(wanted):
    """Return {ticker: daily rows} for tickers present in the archive."""
    url = 'https://static.stooq.com/db/h/d_us_txt.zip'
    print('downloading', url, flush=True)
    data = get(url, timeout=900)
    print('zip bytes', len(data), flush=True)
    z = zipfile.ZipFile(io.BytesIO(data))
    want = {t.lower().replace('.', '-') + '.us.txt': t for t in wanted}
    found = {}
    for name in z.namelist():
        base = name.rsplit('/', 1)[-1].lower()
        t = want.get(base)
        if not t:
            continue
        rows = []
        for line in z.open(name).read().decode('utf-8', 'ignore').splitlines()[1:]:
            p = line.split(',')
            if len(p) < 8:
                continue
            d = p[2]
            if len(d) != 8:
                continue
            d = d[:4] + '-' + d[4:6] + '-' + d[6:]
            if d < CUTOFF:
                continue
            try:
                rows.append([d, round(float(p[7]), 4)])
            except ValueError:
                pass
        if len(rows) >= 4:
            rows.sort()
            found[t] = rows
    print('stooq matched', len(found), 'of', len(wanted), flush=True)
    return found


# ---------- source 2: nasdaq per ticker ----------
def nasdaq(t, assetclass='stocks'):
    url = ('https://api.nasdaq.com/api/quote/%s/chart?assetclass=%s&fromdate=%s&todate=%s'
           % (t.replace('.', '%2E'), assetclass, CUTOFF, TODAY.isoformat()))
    j = json.loads(get(url, timeout=15, headers={'Accept': 'application/json, text/plain, */*',
                                                  'Accept-Language': 'en-US,en;q=0.9', 'Origin': 'https://www.nasdaq.com',
                                                  'Referer': 'https://www.nasdaq.com/'}))
    ch = ((j.get('data') or {}).get('chart')) or []
    rows = []
    for p in ch:
        z = p.get('z') or {}
        d, c = z.get('dateTime'), z.get('value')
        if not d or c is None:
            continue
        try:
            mm, dd, yy = d.split('/')
            rows.append(['%04d-%02d-%02d' % (int(yy), int(mm), int(dd)), round(float(str(c).replace(',', '')), 4)])
        except Exception:
            pass
    rows.sort()
    return rows


LOG = []
FILL = {'n': 0}  # closes taken from the chart meta (see yahoo())


def yahoo(t):
    """Fallback: Yahoo's chart endpoint (no crumb needed), daily closes for 10 years."""
    url = ('https://query2.finance.yahoo.com/v8/finance/chart/%s?range=10y&interval=1d&includeAdjustedClose=false'
           % urllib.parse.quote(t.replace('.', '-')))
    j = json.loads(get(url, timeout=30, headers={'Accept': 'application/json', 'User-Agent':
                   'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'}))
    r = ((j.get('chart') or {}).get('result') or [None])[0] or {}
    ts = r.get('timestamp') or []
    cl = (((r.get('indicators') or {}).get('quote') or [{}])[0]).get('close') or []
    rows = []
    for a, c in zip(ts, cl):
        if c is not None:
            rows.append([dt.datetime.utcfromtimestamp(a).date().isoformat(), round(float(c), 4)])
    rows.sort()
    # 23 Dec 2026: Yahoo's 10y daily series still carried the 22 Dec bar with a null close the next morning (open, high, low
    # and volume were there) for ~6,000 tickers, so every price file stopped at 21 Dec. Once the last regular session is
    # over, its close is meta.regularMarketPrice (regularMarketTime is the New York close), so add it for that day. Never
    # during a session: then regularMarketTime falls inside the current regular period and the price is intraday.
    try:
        m = r.get('meta') or {}
        p, rt = m.get('regularMarketPrice'), int(m.get('regularMarketTime') or 0)
        reg = (m.get('currentTradingPeriod') or {}).get('regular') or {}
        st, en = int(reg.get('start') or 0), int(reg.get('end') or 0)
        if p and p > 0 and rt and st and en and (rt < st or rt >= en - 60):
            off = int(m.get('gmtoffset') or 0)
            day = dt.datetime.utcfromtimestamp(rt + off).date().isoformat()
            if rows and day > rows[-1][0]:
                q = (((r.get('indicators') or {}).get('quote') or [{}])[0])
                hi, lo = q.get('high') or [], q.get('low') or []
                ok = True
                for a, h, l in zip(ts, hi, lo):
                    if dt.datetime.utcfromtimestamp(a).date().isoformat() == day and h and l:
                        ok = l * 0.995 <= p <= h * 1.005
                if ok:
                    rows.append([day, round(float(p), 4)])
                    FILL['n'] += 1
    except Exception as e:
        LOG.append('%s meta close %s' % (t, repr(e)[:60]))
    return rows


def nasdaq_etf(t):
    return nasdaq(t, 'etf')


# Nasdaq circuit breaker: on 18 Dec 2026 the Nasdaq chart API stopped answering (every call ran into its timeout), so each
# ticker spent ~60 s on Nasdaq before Yahoo answered and the run needed ~35 h for 6,300 tickers (cancelled after 5.5 h, no
# prices published). After 25 Nasdaq failures with no success at all, go straight to Yahoo for the rest of the run.
NAS = {'ok': 0, 'fail': 0}


def nasdaq_one(t):
    # share classes: our BRK-B is BRK.B at Nasdaq; a few NYSE names answer only with assetclass=etf
    variants = [t] + ([t.replace('-', '.'), t.replace('-', '%2F')] if '-' in t else []) + [t + '?etf']
    if NAS['ok'] == 0 and NAS['fail'] >= 25:
        variants = []
    for attempt in range(3):
        try:
            for v in variants:
                try:
                    rows = nasdaq_etf(v[:-4]) if v.endswith('?etf') else nasdaq(v)
                except urllib.error.HTTPError as e:
                    LOG.append('%s %s http %s' % (t, v, e.code)); NAS['fail'] += 1; continue
                except Exception as e:
                    LOG.append('%s %s %s' % (t, v, repr(e)[:80])); NAS['fail'] += 1; continue
                LOG.append('%s %s rows %d' % (t, v, len(rows)))
                if len(rows) >= 4:
                    NAS['ok'] += 1
                    return t, rows
            try:
                rows = yahoo(t)
                LOG.append('%s yahoo rows %d' % (t, len(rows)))
                if len(rows) >= 4:
                    return t, ('yahoo', rows)
            except Exception as e:
                LOG.append('%s yahoo %s' % (t, repr(e)[:80]))
            return t, None
        except urllib.error.HTTPError as e:
            if e.code in (429, 403):
                time.sleep(10 * (attempt + 1)); continue
            return t, None
        except Exception:
            time.sleep(2)
    return t, None


# NYSE full-day closures. 2 Jan 2027: Yahoo's daily series for 116 OTC tickers carried a bar dated 1 Jan 2027 (New Year's
# Day) with the 31 Dec close, so their files showed a trading day that never happened. A bar on a weekend or on one of
# these days is dropped when its close only repeats the previous bar (a carried bar, not a trade).
NYSE_CLOSED = {
    '2025-01-01', '2025-01-09', '2025-01-20', '2025-02-17', '2025-04-18', '2025-05-26', '2025-06-19', '2025-07-04',
    '2025-09-01', '2025-11-27', '2025-12-25',
    '2026-01-01', '2026-01-19', '2026-02-16', '2026-04-03', '2026-05-25', '2026-06-19', '2026-07-03', '2026-09-07',
    '2026-11-26', '2026-12-25',
    '2027-01-01', '2027-01-18', '2027-02-15', '2027-03-26', '2027-05-31', '2027-06-18', '2027-07-05', '2027-09-06',
    '2027-11-25', '2027-12-24',
}


def drop_carried(rows):
    out = []
    for d, c in rows:
        if out and c == out[-1][1] and (d in NYSE_CLOSED or dt.date.fromisoformat(d).weekday() >= 5):
            FILL['carried'] = FILL.get('carried', 0) + 1
            continue
        out.append([d, c])
    return out


def write(t, rows, src):
    # 'd' = the last 40 daily closes: official closes for the live-quote fix (close_fix.py), the portfolio
    # history and the stock contest; 'w' = weekly closes for the long charts
    rows = drop_carried(rows)
    json.dump({'t': t, 'as_of': TODAY.isoformat(), 'src': src, 'w': weekly(rows), 'd': rows[-40:]},
              open(os.path.join(OUT, t + '.json'), 'w'), separators=(',', ':'))


def main():
    tickers = [x['t'] for x in json.load(open(IDX)) if not x.get('a')]  # skip alias entries (secondary share classes)
    if len(sys.argv) > 1 and sys.argv[1]:
        a = sys.argv[1]
        tickers = tickers[:int(a)] if a.isdigit() else [x.strip().upper() for x in a.split(',') if x.strip()]
    os.makedirs(OUT, exist_ok=True)
    ok = {'stooq': 0, 'nasdaq': 0}
    bulk = {}  # stooq bulk archive needs a login (HTTP 401); nasdaq is the primary source for now
    for t, rows in bulk.items():
        write(t, rows, 'stooq'); ok['stooq'] += 1
    missing = [t for t in tickers if t not in bulk]
    print('fetching via nasdaq for', len(missing), flush=True)
    fail = 0
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        for i, (t, rows) in enumerate(ex.map(nasdaq_one, missing)):
            if rows and isinstance(rows, tuple):
                write(t, rows[1], rows[0]); ok[rows[0]] = ok.get(rows[0], 0) + 1
            elif rows:
                write(t, rows, 'nasdaq'); ok['nasdaq'] += 1
            else:
                fail += 1
            if i % 100 == 0:
                print('%d/%d ok=%s fail=%d %.0fs' % (i, len(missing), ok, fail, time.time() - t0), flush=True)
    json.dump({'as_of': TODAY.isoformat(), 'ok': ok, 'fail': fail, 'tickers': len(tickers), 'meta_close': FILL['n'], 'carried_dropped': FILL.get('carried', 0), 'log': LOG[-60:]},
              open(os.path.join(OUT, 'meta.json'), 'w'))
    print('done', ok, 'fail', fail, 'meta closes', FILL['n'])


if __name__ == '__main__':
    main()
