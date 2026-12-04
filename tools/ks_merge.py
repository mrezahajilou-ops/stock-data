"""Merge a fresh keystats file over the previous one (publish step of keystats.yml).
Yahoo sometimes drops fields from its statement rows for a while (3 Dec 2026: quarterly DilutedAverageShares and
DilutedEPS vanished for most companies, so the year-ago TTM share count and EPS went blank on every site).
A statement row for the same period end does not change, so a field missing from the new row is filled from the old
row with the same 'end'. New values always win; periods and fields the new file does not have are not invented."""
import json, os, sys
ROWS = ('q_inc', 'q_bal', 'q_cf', 'a_inc', 'a_bal', 'a_cf')
def merge(old, new):
    filled = 0
    for key in ROWS:
        prev = {r.get('end'): r for r in (old.get(key) or []) if isinstance(r, dict)}
        for r in new.get(key) or []:
            o = prev.get(r.get('end'))
            if not o: continue
            for f, v in o.items():
                if f not in r or r[f] is None:
                    r[f] = v; filled += 1
    return filled
if __name__ == '__main__':
    old_dir, new_dir = sys.argv[1], sys.argv[2]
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
        if k:
            n += 1; tot += k
            json.dump(new, open(os.path.join(new_dir, f), 'w'), separators=(',', ':'))
    print('keystats merge: %d files, %d fields kept from the previous run' % (n, tot))
