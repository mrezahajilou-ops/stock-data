#!/usr/bin/env python3
"""Official company websites on the stock pages (30 Dec 2026, Reza's yes in chat).

Fetch (GitHub Actions, workflow "Company websites"):
    python tools/websites.py fetch
  Source: Yahoo Finance assetProfile.website, else the "website" field of the company's SEC submissions file.
  Output data/websites.json: {TICKER: {"u": "https://www.example.com/", "d": "2026-12-30"}}  ("u": "" = none found)
  Only tickers with no entry or an entry older than REFRESH_DAYS are fetched, so a weekly run is cheap.
  data/websites_manual.json ({TICKER: url}) wins over everything (companies that write to us, e.g. ZENA).

Render (every site's build, through page_extra.apply):
    box(doc, url) -> doc with one "Official website" line under the company's <h1> on its main stock page.
  The page must be a 2-part URL (/<stock segment>/<ticker>/) whose <h1> names the ticker, so lists, guides and
  compare pages are never touched. Pages of companies without a known website are written exactly as before.
"""
import datetime as dt
import html as H
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REFRESH_DAYS = int(os.environ.get('REFRESH_DAYS', '90'))

LABEL = {'en': 'Official website', 'es': 'Sitio web oficial', 'it': 'Sito ufficiale', 'de': 'Offizielle Website',
         'fr': 'Site officiel', 'pt': 'Site oficial', 'tr': 'Resmî web sitesi', 'id': 'Situs resmi',
         'vi': 'Trang web chính thức', 'ja': '公式サイト', 'ko': '공식 웹사이트', 'ar': 'الموقع الرسمي',
         'fa': 'وب‌سایت رسمی'}


def norm(u):
    u = (u or '').strip()
    if not u:
        return ''
    if not re.match(r'^https?://', u, re.I):
        u = 'https://' + u
    m = re.match(r'^https?://([A-Za-z0-9.-]+\.[A-Za-z]{2,})(/.*)?$', u)
    if not m:
        return ''
    host = m.group(1).lower()
    path = (m.group(2) or '/').split('#')[0]
    if path.count('/') > 3:          # deep links (investor pages of a parent) are not "the" website
        path = '/'
    return 'https://' + host + path


def domain(u):
    return re.sub(r'^www\.', '', re.sub(r'^https?://', '', u).split('/')[0])


# ---------------------------------------------------------------- data
_MAP = {}


def load(sd):
    if sd not in _MAP:
        m = {}
        for f, manual in (('websites.json', False), ('websites_manual.json', True)):
            p = os.path.join(sd, 'data', f)
            if os.path.exists(p):
                try:
                    for t, x in json.load(open(p, encoding='utf-8')).items():
                        u = norm(x if manual else (x or {}).get('u'))
                        if u:
                            m[t.upper()] = u
                except Exception as ex:
                    print('websites: bad', f, ex)
        _MAP[sd] = m
    return _MAP[sd]


def url_for(sd, ticker):
    m = load(sd)
    t = (ticker or '').upper()
    return m.get(t) or m.get(t.replace('-', '.')) or m.get(t.replace('.', '-')) or ''


# ---------------------------------------------------------------- render
def _sd_guess():
    for p in (os.path.join(HERE, '..'), os.environ.get('SD', '')):
        if p and os.path.exists(os.path.join(p, 'data')):
            return os.path.abspath(p)
    return ''


def box(doc, url, sd=None):
    try:
        parts = url.strip('/').split('/')
        if len(parts) != 2 or not parts[1] or 'class="cweb"' in doc:
            return doc
        u = url_for(sd or _sd_guess(), parts[1])
        if not u:
            return doc
        t = parts[1].upper()
        h = re.search(r'<h1[^>]*>(.*?)</h1>', doc, re.S)
        if not h or not re.search(r'(?<![A-Za-z0-9])%s(?![A-Za-z0-9])' % re.escape(t), re.sub(r'<[^>]+>', ' ', h.group(1))):
            return doc
        lm = re.search(r'<html[^>]*\blang="([a-zA-Z]{2})', doc)
        lang = (lm.group(1).lower() if lm else 'en')
        rtl = lang in ('ar', 'fa')
        line = ('<p class="cweb" style="margin:.35em 0 .6em;font-size:.92em;opacity:.9">🌐 %s: '
                '<a href="%s" target="_blank" rel="noopener"><bdi dir="ltr">%s</bdi></a></p>'
                % (LABEL.get(lang, LABEL['en']), H.escape(u, quote=True), H.escape(domain(u))))
        if rtl:
            line = line.replace('<p class="cweb"', '<p class="cweb" dir="rtl"', 1)
        return doc[:h.end()] + line + doc[h.end():]
    except Exception as ex:
        print('websites.box failed on', url, ex)
        return doc


# ---------------------------------------------------------------- fetch
def fetch():
    root = os.environ.get('GITHUB_WORKSPACE', os.path.join(HERE, '..'))
    sys.path.insert(0, root)
    import estimates as Y      # Yahoo session with crumb
    import filings as F        # SEC fetch with the repo's User-Agent
    out_p = os.path.join(root, 'data', 'websites.json')
    cur = json.load(open(out_p, encoding='utf-8')) if os.path.exists(out_p) else {}
    tick = [x['t'] for x in json.load(open(os.path.join(root, 'data', 'index.json'), encoding='utf-8'))]
    today = dt.date.today()
    todo = [t for t in tick if t not in cur or
            (today - dt.date.fromisoformat(cur[t].get('d', '2000-01-01'))).days > (REFRESH_DAYS if cur[t].get('u') else 30)]
    todo = todo[:int(os.environ.get('MAX', '8000'))]
    print('websites: %d tickers, %d to fetch' % (len(tick), len(todo)))
    ciks = {}
    try:
        for x in json.loads(F.fetch('https://www.sec.gov/files/company_tickers.json') or b'{}').values():
            ciks[x['ticker'].upper()] = int(x['cik_str'])
    except Exception as ex:
        print('websites: SEC ticker map failed', ex)
    Y.crumb()
    found = 0
    for i, t in enumerate(todo):
        u = ''
        try:
            q = 'https://query2.finance.yahoo.com/v10/finance/quoteSummary/%s?modules=assetProfile&crumb=%s' % (
                t.replace('.', '-'), Y.CRUMB[0] or '')
            r = ((json.loads(Y.get(q)).get('quoteSummary') or {}).get('result') or [None])[0] or {}
            u = norm((r.get('assetProfile') or {}).get('website'))
        except Exception as ex:
            if '401' in str(ex) or '429' in str(ex):
                time.sleep(5)
                Y.crumb()
        c = ciks.get(t) or ciks.get(t.replace('-', '.'))
        if not u and c:
            try:
                s = json.loads(F.fetch('https://data.sec.gov/submissions/CIK%010d.json' % c) or b'{}')
                u = norm(s.get('website'))
            except Exception:
                pass
            time.sleep(0.12)
        cur[t] = {'u': u, 'd': str(today)}
        found += bool(u)
        time.sleep(0.25)
        if i % 500 == 499:
            print('  %d done, %d with a website' % (i + 1, found))
            json.dump(cur, open(out_p, 'w', encoding='utf-8'), separators=(',', ':'), sort_keys=True)
    json.dump(cur, open(out_p, 'w', encoding='utf-8'), separators=(',', ':'), sort_keys=True)
    print('websites: %d fetched, %d with a website; %d in file with a website'
          % (len(todo), found, sum(1 for x in cur.values() if x.get('u'))))


if __name__ == '__main__':
    if sys.argv[1:2] == ['fetch']:
        fetch()
    else:
        print(__doc__)
