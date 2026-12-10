"""Live SEO audit (manual workflow): for every site, is the list of indexable pages live, and do sampled pages
really answer 200 without noindex (meta or header)? Optional: tell IndexNow engines about re-opened pages."""
import gzip, json, random, re, sys, urllib.request
SITES = ['stockanaliz.com', 'saqrmarkets.com', 'bolsacondor.com', 'borsakartal.com', 'aktienadler.com', 'bolsagaviao.com',
         'boursefaucon.com', 'borsafalco.com', 'kabutakajp.com', 'jusikmae.com', 'sahamelang.com', 'cophieudaibang.com', 'nationsmap.com']
KEYS = {'stockanaliz.com': '61a76a36b324d9427077dc4022a95953', 'saqrmarkets.com': '9a0c26a7cc2c36c767ce39e3d5bd1cf3'}
ROB = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*>', re.I)
UA = 'Mozilla/5.0 (compatible; seo-audit)'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'gzip'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            b = r.read()
            if r.headers.get('Content-Encoding') == 'gzip':
                b = gzip.decompress(b)
            return r.status, r.headers.get('X-Robots-Tag') or '', b.decode('utf-8', 'ignore')
    except urllib.error.HTTPError as e:
        return e.code, '', ''
    except Exception as e:
        return 0, '', str(e)

def reopened(d, u):
    p = u.strip('/').split('/')
    if d == 'stockanaliz.com':
        return (p[0] == 'stocks' and len(p) >= 3 and p[1] not in ('sector', 'letter')) or p[0] == 'compare' or (p[0] == 'news' and '-earnings-' in u)
    if d == 'saqrmarkets.com':
        return p[0] == 'stocks' and len(p) == 3
    return False

random.seed(29)
for d in SITES:
    st, _, body = get('https://%s/seo-index.txt' % d)
    urls = [x for x in body.split() if x.startswith('/')] if st == 200 else []
    gs, _, gj = get('https://%s/seo-guard.json' % d)
    print('AUDIT %s seo-index %s (%d urls) guard %s %s' % (d, st, len(urls), gs, gj[:160].replace('\n', ' ') if gs == 200 else ''))
    try:
        _g = json.loads(gj) if gs == 200 else {}
        if _g.get('gone_sample') or _g.get('noindex_sample'):
            print('AUDIT %s gone: %s | noindex: %s' % (d, ' '.join(_g.get('gone_sample') or []), ' '.join(_g.get('noindex_sample') or [])))
    except Exception:
        pass
    if not urls:
        st, _, sm = get('https://%s/sitemap.xml' % d)
        locs = re.findall(r'<loc>([^<]+)</loc>', sm)
        subs = [l for l in locs if l.endswith('.xml')]
        for s in subs[:4]:
            locs += re.findall(r'<loc>([^<]+)</loc>', get(s)[2])
        urls = [re.sub(r'^https?://[^/]+', '', l) for l in locs if not l.endswith('.xml')]
        print('AUDIT %s sitemap fallback %d urls' % (d, len(urls)))
    pool = [u for u in urls if reopened(d, u)] or urls
    bad = []
    sample = random.sample(pool, min(40, len(pool))) + ['/']
    for u in sample:
        st, xr, html = get('https://%s%s' % (d, u))
        m = ROB.search(html[:30000])
        if st != 200 or 'noindex' in xr.lower() or (m and 'noindex' in m.group(0).lower()):
            bad.append('%s[%s %s %s]' % (u, st, xr, m.group(0)[:60] if m else ''))
    print('AUDIT %s sampled %d, problems %d %s' % (d, len(sample), len(bad), ' '.join(bad[:8])))
    if len(sys.argv) > 1 and sys.argv[1] == 'indexnow' and d in KEYS and urls:
        lst = ['https://%s%s' % (d, u) for u in urls if reopened(d, u)]
        for i in range(0, len(lst), 9000):
            body = json.dumps({'host': d, 'key': KEYS[d], 'keyLocation': 'https://%s/%s.txt' % (d, KEYS[d]), 'urlList': lst[i:i + 9000]}).encode()
            try:
                r = urllib.request.urlopen(urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'}), timeout=60)
                print('AUDIT %s IndexNow %s for %d urls' % (d, r.status, len(lst[i:i + 9000])))
            except Exception as e:
                print('AUDIT %s IndexNow failed: %s' % (d, e))
