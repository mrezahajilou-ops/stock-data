# -*- coding: utf-8 -*-
"""Stock book freshness check (29 Dec 2026, Reza: "update them when the facts change").

A chapter is one site's own text on one company: stockanaliz content/profiles_en/<T>.json (view/bull/bear/qa),
the Farsi site content/profiles/<T>.json (deep/faq), each language site's content/profiles/<T>.json (view/bull/bear/qa)
and Saqr's content/book_ar/<T>.json. Every chapter carries 'written' (YYYY-MM-DD, the day the facts were checked).

A chapter is stale when, after the day it was written,
  - the company published a new quarterly report (content/earnings_en/<T>/<report date>.json), or
  - its latest quarter in data/stocks/<T>.json ends later than the quarter the chapter was written on ('q'), or
  - something listed in content/book/events.json happened (CEO change, merger, split, large deal, legal case ...).
Prices alone never make a chapter stale: the valuation paragraph names its own close date.

Writes content/book/stale.json and prints a summary. The stock-book run rewrites the stale chapters first,
in every language, each in its own words (BIG CHANGE).
Usage: python3 tools/book_check.py [--root /home/claude] [--next N]"""
import datetime as dt
import glob
import json
import os
import sys

SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else os.path.dirname(SD)
LANG = ['aktienadler', 'bolsagaviao', 'borsafalco', 'boursefaucon', 'borsakartal', 'sahamelang', 'cophieudaibang', 'kabutaka',
        'jusikmae', 'bolsacondor']


def _j(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


def chapters():
    """(site, ticker, written, q) for every chapter found."""
    out = []
    for p in glob.glob(os.path.join(SD, 'content', 'profiles_en', '*.json')):
        d = _j(p)
        if d and d.get('view'):
            out.append(('stockanaliz', d.get('t') or os.path.basename(p)[:-5], d.get('written'), d.get('q')))
    for p in glob.glob(os.path.join(SD, 'content', 'profiles', '*.json')):
        d = _j(p)
        if d and d.get('deep'):
            out.append(('sahamanaliz', os.path.basename(p)[:-5], d.get('written'), d.get('q')))
    for s in LANG:
        for p in glob.glob(os.path.join(ROOT, s + '-site', 'content', 'profiles', '*.json')):
            d = _j(p)
            if d and d.get('view'):
                out.append((s, os.path.basename(p)[:-5], d.get('written'), d.get('q')))
    for p in glob.glob(os.path.join(ROOT, 'saqr-site', 'content', 'book_ar', '*.json')):
        d = _j(p)
        if d and d.get('view'):
            out.append(('saqr', os.path.basename(p)[:-5], d.get('written'), d.get('q')))
    return out


def last_report(t):
    fs = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(SD, 'content', 'earnings_en', t, '20??-??-??.json')))
    return fs[-1] if fs else None


def last_quarter(t):
    d = _j(os.path.join(SD, 'data', 'stocks', t + '.json')) or {}
    q = [x for x in (d.get('quarterly') or []) if isinstance(x, list) and x]
    return q[-1][0] if q else None


def main():
    events = (_j(os.path.join(SD, 'content', 'book', 'events.json')) or {}).get('events') or []
    stale, undated, n = [], [], 0
    for site, t, w, q in chapters():
        n += 1
        if not w:
            undated.append([site, t])
            continue
        why = []
        r = last_report(t)
        if r and r > w:
            why.append('new quarterly report %s' % r)
        lq = last_quarter(t)
        if q and lq and lq > q:
            why.append('newer quarter in the data (%s, chapter written on %s)' % (lq, q))
        for ev in events:
            if ev.get('t') == t and str(ev.get('date', '')) > w:
                why.append('event %s: %s' % (ev['date'], ev.get('what', '')))
        if why:
            stale.append(dict(site=site, t=t, written=w, why=why))
    stale.sort(key=lambda x: (x['t'], x['site']))
    out = dict(generated=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), chapters=n, stale=stale, undated=undated)
    json.dump(out, open(os.path.join(SD, 'content', 'book', 'stale.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    by = {}
    for x in chapters():
        by[x[0]] = by.get(x[0], 0) + 1
    print('chapters: %d (%s)' % (n, ', '.join('%s %d' % kv for kv in sorted(by.items()))))
    print('stale: %d; undated: %d' % (len(stale), len(undated)))
    for x in stale[:60]:
        print('  STALE %-14s %-6s written %s: %s' % (x['site'], x['t'], x['written'], '; '.join(x['why'])))


def coverage(n):
    """The next n tickers of the queue (content/book/queue.json) that still miss a chapter on some site, with those sites."""
    have = {}
    for site, t, _, _ in chapters():
        have.setdefault(t, set()).add(site)
    sites = ['stockanaliz', 'sahamanaliz', 'saqr'] + LANG
    out = []
    for t in (_j(os.path.join(SD, 'content', 'book', 'queue.json')) or {}).get('order') or []:
        miss = [s for s in sites if s not in have.get(t, set())]
        if miss:
            out.append((t, miss))
        if len(out) >= n:
            break
    for t, miss in out:
        print('  NEXT %-6s missing %2d: %s' % (t, len(miss), ' '.join(miss)))
    return out


if __name__ == '__main__':
    main()
    if '--next' in sys.argv:
        coverage(int(sys.argv[sys.argv.index('--next') + 1]))
