#!/usr/bin/env python3
"""Earnings calendar: last 7 days + next 28 days (Nasdaq earnings calendar API).

Output: calendar/earnings.json on the orphan branch `calendar`:
  {"as_of": "...", "days": {"2026-10-14": [{"t","n","time","mcap","q","f","ly","act","sur","s"}, ...]}}
  time: pre | after | na ; f = consensus EPS forecast, ly = last year's EPS, act/sur = reported EPS / surprise %
  s = our total score (0-5) when the stock is covered on the site.
"""
import json, os, time, datetime as dt, urllib.request

ROOT = os.environ.get('GITHUB_WORKSPACE', os.getcwd())
OUT = os.path.join(ROOT, 'calendar')
STOCKS = os.path.join(ROOT, 'data', 'stocks')
HDR = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
       'Accept': 'application/json, text/plain, */*', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'}
TIME = {'time-pre-market': 'pre', 'time-after-hours': 'after'}


def num(s):
    if s in (None, '', 'N/A'):
        return None
    s = str(s).replace('$', '').replace(',', '').replace('%', '').strip()
    neg = s.startswith('(') and s.endswith(')')
    try:
        v = float(s.strip('()'))
    except ValueError:
        return None
    return -v if neg else v


def day(d):
    """rows for one date; None when Nasdaq did not answer (so main() can stop early instead of hanging)"""
    url = 'https://api.nasdaq.com/api/calendar/earnings?date=' + d
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=15) as r:
                return ((json.loads(r.read()).get('data') or {}).get('rows')) or []
        except Exception:
            time.sleep(2 * (a + 1))
    return None


def score(t):
    try:
        return (json.load(open(os.path.join(STOCKS, t + '.json'))).get('scores') or {}).get('total')
    except Exception:
        return None


def from_estimates(today):
    """Fallback (28 Dec 2026) when Nasdaq does not answer: next report dates from the estimates feed (Yahoo
    calendarEvents, est.json cloned into ./est_prev/est.json) for covered companies of at least $300M, plus the
    last 7 days from the earnings feed (./earnings_prev/e). Same row format as day()."""
    days = {}
    ok = lambda d: d.weekday() < 5 and -7 <= (d - today).days <= 28
    try:
        est = json.load(open(os.path.join(ROOT, 'est_prev', 'est.json'))).get('est') or {}
    except Exception as ex:
        print('estimates fallback: no est.json', repr(ex)[:80])
        est = {}
    meta = {}
    def info(t):
        if t not in meta:
            try:
                d = json.load(open(os.path.join(STOCKS, t + '.json')))
                meta[t] = (d.get('name') or t, (d.get('market') or {}).get('mcap') or 0, (d.get('scores') or {}).get('total'))
            except Exception:
                meta[t] = None
        return meta[t]
    for t, v in est.items():
        ne = (v or {}).get('ne') or {}
        try:
            d = dt.date.fromisoformat(ne.get('d') or '')
        except ValueError:
            continue
        if d < today or not ok(d):
            continue
        m = info(t)
        if not m or m[1] < 3e8:
            continue
        days.setdefault(d.isoformat(), []).append({'t': t, 'n': m[0], 'time': 'na', 'mcap': m[1], 'q': None, 'f': ne.get('f'),
                                                   'ly': None, 'act': None, 'sur': None, 's': m[2], 'src': 'est'})
    EP = os.path.join(ROOT, 'earnings_prev', 'e')
    if os.path.isdir(EP):
        for f in os.listdir(EP):
            if not f.endswith('.json'):
                continue
            t = f[:-5]
            try:
                q = json.load(open(os.path.join(EP, f))).get('q') or []
            except Exception:
                continue
            for x in q[:2]:
                try:
                    d = dt.date.fromisoformat(x.get('d') or '')
                except ValueError:
                    continue
                if d > today or not ok(d):
                    continue
                m = info(t)
                if not m or m[1] < 3e8:
                    continue
                days.setdefault(d.isoformat(), []).append({'t': t, 'n': m[0], 'time': x.get('tm') if x.get('tm') in ('pre', 'after') else 'na',
                                                           'mcap': m[1], 'q': None, 'f': x.get('f'), 'ly': None, 'act': x.get('act'),
                                                           'sur': x.get('sur'), 's': m[2], 'src': 'yahoo'})
                break
    for d in list(days):
        seen, rows = set(), []
        for r in sorted(days[d], key=lambda x: -x['mcap']):
            if r['t'] not in seen:
                seen.add(r['t']); rows.append(r)
        days[d] = rows[:200]
    return dict(sorted(days.items()))


def main():
    today = dt.date.today()
    days = {}
    t0, fails, got = time.time(), 0, 0
    for k in range(-7, 29):
        d = today + dt.timedelta(days=k)
        if d.weekday() >= 5:
            continue
        rows = []
        if fails >= 3 or time.time() - t0 > 480:
            break  # Nasdaq is not answering: stop instead of burning the job's 15 minutes
        got_rows = day(d.isoformat())
        if got_rows is None:
            fails += 1
            continue
        fails, got = 0, got + 1
        for r in got_rows:
            t = (r.get('symbol') or '').strip().upper().replace('.', '-').replace('/', '-')
            mc = num(r.get('marketCap'))
            if not t or not mc or mc < 3e8:  # skip micro caps
                continue
            rows.append({'t': t, 'n': (r.get('name') or '').strip(), 'time': TIME.get(r.get('time'), 'na'), 'mcap': mc,
                         'q': r.get('fiscalQuarterEnding'), 'f': num(r.get('epsForecast')), 'ly': num(r.get('lastYearEPS')),
                         'act': num(r.get('eps')), 'sur': num(r.get('surprise')), 's': score(t)})
        rows.sort(key=lambda x: -x['mcap'])
        days[d.isoformat()] = rows[:200]
        time.sleep(0.4)
    if not got:
        days = from_estimates(today)
        if not days:
            print('Nasdaq calendar API did not answer and no estimates fallback; keeping the previous earnings.json')
            return
        print('Nasdaq calendar API did not answer; built from the estimates feed instead:', sum(len(v) for v in days.values()), 'events')
    # Nasdaq posts reported EPS a day late; our earnings feed (branch `earnings`, Yahoo fallback) has it within hours.
    # Fill today's / yesterday's gaps from there (workflow clones that branch into ./earnings_prev).
    EP = os.path.join(ROOT, 'earnings_prev', 'e')
    filled = 0
    if os.path.isdir(EP):
        for d, rows in days.items():
            if d > today.isoformat():
                continue
            for e in rows:
                try:
                    q = json.load(open(os.path.join(EP, e['t'] + '.json'))).get('q') or []
                except Exception:
                    continue
                # one set of numbers on every page: where the earnings feed has this report, the calendar shows its time
                # of day (Nasdaq drops it once the report is out) and its surprise (worked out from the unrounded estimate)
                for x in q[:2]:
                    if x.get('d') and abs((dt.date.fromisoformat(x['d']) - dt.date.fromisoformat(d)).days) <= 4:
                        if e.get('time', 'na') == 'na' and x.get('tm') in ('pre', 'after'):
                            e['time'] = x['tm']
                        if e.get('act') is not None and x.get('act') is not None and abs(e['act'] - x['act']) < 0.006 and x.get('f') is not None and x.get('sur') is not None:
                            e['f'], e['sur'] = x['f'], x['sur']
                        break
                if e.get('act') is not None:
                    continue
                for x in q[:2]:
                    if x.get('act') is None or not x.get('d'):
                        continue
                    if abs((dt.date.fromisoformat(x['d']) - dt.date.fromisoformat(d)).days) <= 4:
                        e['act'] = x['act']
                        if x.get('f') is not None:
                            e['f'] = x['f']
                        e['sur'] = x.get('sur') if x.get('sur') is not None else (round((x['act'] / x['f'] - 1) * 100, 2) if x.get('f') else None)
                        e['src'] = 'yahoo'
                        filled += 1
                        break
    print('actuals filled from earnings feed:', filled)
    os.makedirs(OUT, exist_ok=True)
    json.dump({'as_of': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'days': days},
              open(os.path.join(OUT, 'earnings.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    print('days', len(days), 'events', sum(len(v) for v in days.values()))


if __name__ == '__main__':
    main()
