#!/usr/bin/env python3
"""Full dividend payment history (Dec 2026, SEO upgrade of the dividend tabs on all sites).

For every company with dividends in data/stocks/<T>.json, fetch every dividend Yahoo records (ex-date and amount per share,
adjusted for stock splits) since the first one, plus splits. Output dividends/<T>.json:
    {"t": "KO", "updated": "...", "pays": [["1962-03-13", 0.0023], ...], "splits": [["2012-08-13", "2:1"], ...]}
Published by .github/workflows/dividends.yml to the orphan branch "dividends" (weekly; one commit, no history).
The next ex-date and pay date come from keystats (dates.exdiv / dates.divpay), not from here.

    python3 dividends.py ALL            (SHARD / SHARDS env for the matrix)
    python3 dividends.py KO,PEP,JNJ
"""
import datetime
import glob
import json
import os
import sys
import time
import urllib.parse

from estimates import get

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dividends')


def payers():
    out = []
    for f in glob.glob(os.path.join(ROOT, 'data', 'stocks', '*.json')):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if any((r.get('div_per_share') or 0) > 0 for r in (d.get('annual') or [])):
            out.append((-(((d.get('market') or {}).get('mcap')) or 0), d['ticker']))
    return [t for _, t in sorted(out)]


def one(t):
    sym = urllib.parse.quote(t.replace('.', '-'))
    for host in ('query2', 'query1'):
        try:
            j = json.loads(get('https://%s.finance.yahoo.com/v8/finance/chart/%s?period1=0&period2=%d&interval=1d&events=div%%2Csplit' % (host, sym, int(time.time()) + 86400)))
            break
        except Exception as e:
            err = e
    else:
        raise err
    res = ((j.get('chart') or {}).get('result') or [None])[0] or {}
    ev = res.get('events') or {}
    day = lambda ts: datetime.datetime.utcfromtimestamp(int(ts)).strftime('%Y-%m-%d')
    pays = sorted([day(v.get('date') or k), round(float(v['amount']), 6)] for k, v in (ev.get('dividends') or {}).items() if v.get('amount'))
    splits = sorted([day(v.get('date') or k), '%s:%s' % (v.get('numerator'), v.get('denominator'))] for k, v in (ev.get('splits') or {}).items())
    cur = ((res.get('meta') or {}).get('currency')) or None
    return dict(t=t, updated=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'), currency=cur, pays=pays, splits=splits)


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else 'KO'
    if arg.upper() == 'ALL':
        ts = payers()
        shard, n = int(os.environ.get('SHARD', '0')), int(os.environ.get('SHARDS', '1'))
        ts = ts[shard::n]
    else:
        ts = [x.strip().upper() for x in arg.split(',') if x.strip()]
    os.makedirs(OUT, exist_ok=True)
    print('tickers:', len(ts))
    t0, ok = time.time(), 0
    for t in ts:
        if time.time() - t0 > float(os.environ.get('MAX_SEC', '1e9')):
            print('time budget reached'); break
        try:
            o = one(t)
        except Exception as e:
            print(t, 'failed', e); continue
        if o['pays']:
            json.dump(o, open(os.path.join(OUT, t + '.json'), 'w'), separators=(',', ':'))
            ok += 1
        print(t, 'pays', len(o['pays']), 'first', o['pays'][0][0] if o['pays'] else '-', 'splits', len(o['splits']))
        time.sleep(0.25)
    print('written', ok)


if __name__ == '__main__':
    main()
