"""Live SEO audit (manual workflow): for every site, is the list of indexable pages live, and do sampled pages
really answer 200 without noindex (meta or header)? Optional: tell IndexNow engines about re-opened pages."""
import gzip, json, random, re, sys, urllib.request
SITES = ['stockanaliz.com', 'saqrmarkets.com', 'bolsacondor.com', 'borsakartal.com', 'aktienadler.com', 'bolsagaviao.com',
         'boursefaucon.com', 'borsafalco.com', 'kabutakajp.com', 'jusikmae.com', 'sahamelang.com', 'cophieudaibang.com', 'nationsmap.com']
KEYS = {'stockanaliz.com': '61a76a36b324d9427077dc4022a95953', 'saqrmarkets.com': '9a0c26a7cc2c36c767ce39e3d5bd1cf3'}
ROB = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*>', re.I)
UA = 'Mozilla/5.0 (compatible; seo-audit)'
# Pages to look at by name on each run: (path, text that must be on the page or '').  Edit freely; it only prints.
CHECK = {
 'stockanaliz.com': [('/stocks/foxa/', ''), ('/news/broadcom-stock-forecast-2030/', '2030'), ('/news/netflix-stock-forecast-2030/', '2030'), ('/news/eli-lilly-stock-forecast-2030/', 'Eli Lilly'),
                     ('/news/walmart-stock-forecast-2030/', 'Walmart Connect'), ('/news/amd-stock-forecast-2030/', 'warrant liability'), ('/news/costco-stock-forecast-2030/', 'special dividend'), ('/news/oracle-stock-forecast-2030/', 'Ampere'), ('/news/palantir-stock-forecast-2030/', '8.530 billion'), ('/news/unitedhealth-stock-forecast-2030/', '88.4%'), ('/news/asml-stock-forecast-2030/', '11,662'), ('/news/unitedhealth-stock-forecast-2030/', 'asml-stock-forecast-2030'), ('/news/palantir-stock-forecast-2030/', 'unitedhealth-stock-forecast-2030'), ('/news/nvidia-stock-forecast-2030/', 'palantir-stock-forecast-2030'), ('/news/home-depot-stock-forecast-2030/', 'Comparable sales'), ('/news/salesforce-stock-forecast-2030/', 'Informatica'), ('/news/home-depot-stock-forecast-2030/', '/news/salesforce-stock-forecast-2030/'), ('/news/oracle-stock-forecast-2030/', '/news/home-depot-stock-forecast-2030/'), ('/news/costco-stock-forecast-2030/', '/news/oracle-stock-forecast-2030/'), ('/news/amd-stock-forecast-2030/', '/news/costco-stock-forecast-2030/'), ('/news/walmart-stock-forecast-2030/', '/news/amd-stock-forecast-2030/'), ('/news/nvidia-stock-forecast-2030/', '/news/walmart-stock-forecast-2030/'),
                     ('/stocks/chd/', ''), ('/stocks/dov/', ''), ('/stocks/lscc/', ''), ('/stocks/on/', ''),
                     ('/stocks/ge/financials/ratios/', 'Ratios and Metrics'), ('/stocks/ge/financials/', ''), ('/stocks/aapl/financials/', ''),
                     ('/stocks/aapl/financials/income-statement/', 'Income Statement')],
 'aktienadler.com': [('/aktien/chd/', ''), ('/aktien/dov/', ''), ('/aktien/lscc/', ''), ('/aktien/on/', ''), ('/aktien/ship/', 'Glyfada'), ('/aktien/tlry/', 'CC Pharma'),
                     ('/aktien/hkd/', 'SpiderNet'), ('/aktien/mbi/', 'PREPA'), ('/aktien/mnro/', 'Fairport'), ('/aktien/fvrr/', 'AutoDS'), ('/aktien/shmd/', 'Freudenstadt'), ('/aktien/mgyr/', 'New Brunswick'), ('/aktien/smid/', 'J-J Hooks'), ('/aktien/huma/', 'Symvess'), ('/aktien/anna/', 'Longanesi'), ('/aktien/ccld/', 'Somerset'), ('/aktien/lenz/', 'VIZZ'), ('/aktien/duot/', 'Jacksonville'), ('/aktien/ipha/', 'Marseille'), ('/aktien/stln/', 'Cerritos'), ('/aktien/hov/', 'Matawan'), ('/aktien/twin/', 'Katsa'), ('/aktien/pzg/', 'Winnemucca'), ('/aktien/cpsh/', 'Norton'), ('/aktien/self/', 'Millbrook'), ('/aktien/aert/', 'AxAI'), ('/aktien/myo/', 'MyoPro'), ('/aktien/gaia/', 'Igniton'), ('/aktien/mny/', 'Vergleichsportale'), ('/aktien/mi/', 'Takung'), ('/aktien/bosc/', 'Rischon'), ('/aktien/yrd/', 'Wertberichtigungen'), ('/aktien/wkhs/', 'TerraPod'), ('/aktien/dxlg/', 'FullBeauty'), ('/aktien/amci/', 'Kyro'), ('/aktien/duo/', 'Shenzhen'), ('/aktien/ezgo/', 'Jiangsu'), ('/aktien/job/', 'Festvermittlung'), ('/aktien/nnox/', 'Teleradiologie'), ('/aktien/nyc/', '123 William Street'), ('/aktien/ipm/', 'Jericho'), ('/aktien/aifa/', 'Las Vegas'), ('/aktien/tmde/', 'Kuala Lumpur'), ('/aktien/foxa/', '')],
 'bolsacondor.com': [('/noticias/wall-street-semana-21-24-diciembre-2026-balance/', '50.539,15'), ('/noticias/semana-en-wall-street-28-31-diciembre-2026-agenda/', 'SIFMA'), ('/noticias/bolsa-hoy-28-diciembre-2026-cierre-cuba-ley-chips/', '7.418,97'), ('/noticias/bolsa-hoy-30-diciembre-2026-cierre-actas-fed/', '49.962,51'), ('/noticias/wall-street-2026-balance-anual-cierre-31-diciembre/', '7.265,61'), ('/noticias/semana-en-wall-street-4-8-enero-2027-agenda/', 'JOLTS'), ('/acciones/cgem/', ''), ('/acciones/angh/', ''), ('/acciones/hafn/estados-financieros/', ''),
                     ('/noticias/bolsa-hoy-23-diciembre-2026-cierre-dow-50000-chips/', '50.106,46'), ('/noticias/', 'vuelve a los 50.000')],
 'bolsagaviao.com': [('/acoes/cgem/', ''), ('/acoes/angh/', ''), ('/acoes/arco/', 'Quem pede um Big Mac'), ('/acoes/lkq/', 'maior distribuidora')],
 'boursefaucon.com': [('/actions/cgem/', ''), ('/actions/angh/', ''), ('/actions/lkq/', 'Nouveau directeur'), ('/actions/con/', 'Concentra soigne')],
 'borsafalco.com': [('/azioni/cgem/', ''), ('/azioni/angh/', ''), ('/azioni/ero/', 'Ero Copper ha sede a Vancouver'), ('/azioni/golf/', 'Fairhaven')],
 'kabutakajp.com': [('/stocks/cgem/', ''), ('/stocks/angh/', ''), ('/stocks/con/', '\u30b3\u30f3\u30bb\u30f3\u30c8\u30e9\u306f'), ('/stocks/dk/', '\u30c7\u30ec\u30afUS\u306f')],
 'jusikmae.com': [('/stocks/cgem/', ''), ('/stocks/angh/', ''), ('/stocks/golf/', '\ubbf8\uc2a4\ud1a0\ud640\ub529\uc2a4'), ('/stocks/arco/', '\uc544\ub974\ucf54\uc2a4 \ub3c4\ub77c\ub3c4\uc2a4\ub294')],
 'sahamelang.com': [('/saham/cgem/', ''), ('/saham/angh/', ''), ('/saham/wen/', 'jaringan restoran hamburger'), ('/saham/cpa/', 'maskapai penerbangan Panama')],
 'cophieudaibang.com': [('/co-phieu/cgem/', ''), ('/co-phieu/angh/', ''), ('/co-phieu/dk/', 'Delek US l\u00e0 c\u00f4ng ty l\u1ecdc d\u1ea7u'), ('/co-phieu/ero/', 'Ero Copper l\u00e0 c\u00f4ng ty khai kho\u00e1ng')],
 'borsakartal.com': [('/hisseler/angh/', ''), ('/hisseler/aos/', 'A. O. Smith (AOS)'), ('/hisseler/box/', 'Box (BOX)'), ('/hisseler/lkq/', 'alternatif yedek par\u00e7an\u0131n')],
}

FINAL = {}   # url asked for -> url answered (after redirects)

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'gzip'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            b = r.read()
            if r.headers.get('Content-Encoding') == 'gzip':
                b = gzip.decompress(b)
            FINAL[url] = r.geturl()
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
    print('AUDIT %s seo-index %s (%d urls) guard %s %s' % (d, st, len(urls), gs, gj[:900].replace('\n', ' ') if gs == 200 else ''))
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
    _in = set(urls)
    for u, marker in CHECK.get(d, []):
        st, xr, html = get('https://%s%s' % (d, u))
        m = ROB.search(html[:30000])
        rob = 'noindex' if ('noindex' in xr.lower() or (m and 'noindex' in m.group(0).lower())) else 'index'
        _f = FINAL.get('https://%s%s' % (d, u)) or ''
        _t = re.search(r'<title>([^<]*)</title>', html[:5000])
        print('AUDIT %s check %s: http %s, %s, seo-index %s%s%s | %s' % (d, u, st, rob, 'yes' if u in _in else 'no', (', text ' + ('found' if marker in html else 'MISSING')) if marker else '',
              (', REDIRECTED to ' + _f.split(d, 1)[-1]) if _f and not _f.endswith(d + u) else '', (_t.group(1)[:70] if _t else '')))
    _c = sorted(u for u in urls if '/cgem/' in u)
    if _c:
        print('AUDIT %s cgem pages in seo-index: %d %s' % (d, len(_c), ' '.join(_c[:8])))
    if len(sys.argv) > 1 and sys.argv[1] == 'indexnow' and d in KEYS and urls:
        lst = ['https://%s%s' % (d, u) for u in urls if reopened(d, u)]
        for i in range(0, len(lst), 9000):
            body = json.dumps({'host': d, 'key': KEYS[d], 'keyLocation': 'https://%s/%s.txt' % (d, KEYS[d]), 'urlList': lst[i:i + 9000]}).encode()
            try:
                r = urllib.request.urlopen(urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'}), timeout=60)
                print('AUDIT %s IndexNow %s for %d urls' % (d, r.status, len(lst[i:i + 9000])))
            except Exception as e:
                print('AUDIT %s IndexNow failed: %s' % (d, e))
