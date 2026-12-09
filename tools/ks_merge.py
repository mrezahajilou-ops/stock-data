"""Merge a fresh keystats file over the previous one (publish step of keystats.yml).
Yahoo sometimes drops fields from its statement rows for a while (3 Dec 2026: quarterly DilutedAverageShares and
DilutedEPS vanished for most companies, so the year-ago TTM share count and EPS went blank on every site).
A statement row for the same period end does not change, so a field missing from the new row is filled from the old
row with the same 'end'. New values always win; periods and fields the new file does not have are not invented."""
import json, os, sys
ROWS = ('q_inc', 'q_bal', 'q_cf', 'a_inc', 'a_bal', 'a_cf')
import datetime as _dt
def _days(a, b):
    return abs((_dt.date.fromisoformat(b[:10]) - _dt.date.fromisoformat(a[:10])).days)
def sec_fill(new, q_sec):
    """Dec 2026: Yahoo's newest quarterly rows come without diluted shares and EPS. Fill them from the 3-month figures
    the company tagged directly in its 10-Q (build.py q_sec: never derived, so never a fiscal 4th quarter), only when the
    count is within -20%/+25% of the previous quarter's (a stock split or a share-class basis difference is left blank)."""
    rows = [r for r in (new.get('q_inc') or []) if isinstance(r, dict) and r.get('end')]
    n = 0
    for i, r in enumerate(rows):
        if r.get('DilutedAverageShares') is not None or i == 0:
            continue
        hit = [v for e, v in (q_sec or {}).items() if v and v.get('sh') and _days(e, r['end']) <= 10]
        prev = rows[i - 1].get('DilutedAverageShares')
        if not hit or not prev or not 0.8 < hit[-1]['sh'] / prev < 1.25:
            continue
        r['DilutedAverageShares'] = hit[-1]['sh']; n += 1
        if r.get('DilutedEPS') is None and hit[-1].get('eps') is not None:
            r['DilutedEPS'] = hit[-1]['eps']; n += 1
    return n
def merge(old, new):
    filled = 0
    for key in ROWS:
        prev = {r.get('end'): r for r in (old.get(key) or []) if isinstance(r, dict)}
        # Dec 2026: Yahoo also drops whole period rows (every field of the quarter empty); keep the old row for
        # an end the new file no longer lists, as long as the new file still covers later periods
        have = {r.get('end') for r in (new.get(key) or []) if isinstance(r, dict)}
        newest = max([e for e in have if e] or [''])
        keep = [r for e, r in prev.items() if e and e not in have and e < newest]
        if keep and isinstance(new.get(key), list):
            new[key] = sorted(new[key] + keep, key=lambda r: r.get('end') or '')
            filled += len(keep)
        for r in new.get(key) or []:
            o = prev.get(r.get('end'))
            if not o: continue
            for f, v in o.items():
                if f not in r or r[f] is None:
                    r[f] = v; filled += 1
    return filled
if __name__ == '__main__':
    old_dir, new_dir = sys.argv[1], sys.argv[2]
    stocks_dir = sys.argv[3] if len(sys.argv) > 3 else None   # stock-data data/stocks (q_sec from build.py)
    n = tot = 0
    for f in os.listdir(new_dir):
        if not f.endswith('.json'): continue
        po = os.path.join(old_dir, f)
        if not os.path.exists(po): continue
        try:
            old = json.load(open(po)); new = json.load(open(os.path.join(new_dir, f)))
        except Exception:
            continue
        k = merge(old, new)
        ps = os.path.join(stocks_dir, f) if stocks_dir else None
        if ps and os.path.exists(ps):
            try:
                k += sec_fill(new, json.load(open(ps)).get('q_sec'))
            except Exception:
                pass
        if k:
            n += 1; tot += k
            json.dump(new, open(os.path.join(new_dir, f), 'w'), separators=(',', ':'))
    print('keystats merge: %d files, %d fields kept from the previous run' % (n, tot))
