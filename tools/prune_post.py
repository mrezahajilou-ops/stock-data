"""Search pruning after the build (30 Dec 2026, Reza's explicit yes in chat to the SEO recovery plan, step 2:
"بیرون بردن صفحه‌های خودکار کم‌متن از ایندکس گوگل" ... "do it").

Same rule as the 22 Dec pruning on aktienadler.com and stockanaliz.com (their build_site.py pruned()), done here on the
finished output so every language site can share it:
automatic pages (stock main pages, stock tabs, comparisons, ETF pages) that had no Google impression in the last 90 days
stay online for visitors but get noindex and leave the sitemaps, so Google judges the site by its strongest pages.
Kept indexable:
  - every page in content/seo/keep.txt (pages with impressions in the last 90 days, from Search Console) and in the
    SEO guard's protect list,
  - the main pages of the 500 largest companies, of the 500 stock-book companies (content/book/queue.json) and of every
    company with a written profile on this site (content/profiles/<T>.json),
  - all hand-made pages (lists, news, learn, tools, hubs and directories): only the four automatic groups are touched.
Without keep.txt (or with PRUNE_OFF=1) nothing changes. Pages already noindex stay as they are.

Usage: python3 $SD/tools/prune_post.py public <domain> [site repo dir, default .]
"""
import glob
import json
import os
import re
import sys

# final URL segments per site: stock pages, comparisons, ETF pages
SEGS = {
    'bolsagaviao.com': ('acoes', 'comparar-acoes', 'etfs'),
    'borsafalco.com': ('azioni', 'confronta-azioni', 'etfs'),
    'boursefaucon.com': ('actions', 'comparer-actions', 'etfs'),
    'borsakartal.com': ('hisseler', 'karsilastir', 'etfler'),
    'sahamelang.com': ('saham', 'bandingkan-saham', 'etfs'),
    'cophieudaibang.com': ('co-phieu', 'so-sanh-co-phieu', 'etfs'),
    'kabutakajp.com': ('stocks', 'compare-stocks', 'etfs'),
    'jusikmae.com': ('stocks', 'compare-stocks', 'etfs'),
    'bolsacondor.com': ('acciones', 'comparar-acciones', 'etfs'),
}
ROBOTS = re.compile(r'<meta name="robots" content="index,follow[^"]*">')
NOINDEX = '<meta name="robots" content="noindex,follow">'


def slug(t):
    return t.lower().replace('.', '-')


def load_keep(repo):
    base = os.path.join(repo, 'content', 'seo')
    keep = set()
    f = os.path.join(base, 'keep.txt')
    if not os.path.exists(f):
        return keep
    for x in open(f, encoding='utf-8'):
        x = re.sub(r'^https?://[^/]+', '', x.strip())
        if x.startswith('/'):
            keep.add(x if x.endswith('/') else x + '/')
    pf = os.path.join(base, 'protect.txt')
    if os.path.exists(pf):
        for tok in open(pf, encoding='utf-8').read().split():
            p = re.sub(r'^https?://(www\.)?[^/]+', '', tok)
            if p.startswith('/'):
                keep.add(p if p.endswith('/') else p + '/')
    return keep


def main_keep(sd, repo, seg):
    """Main stock pages kept regardless of impressions: 500 largest, 500 stock-book companies, written profiles."""
    mc = {}
    for f in glob.glob(os.path.join(sd, 'data', 'stocks', '*.json')):
        try:
            d = json.load(open(f, encoding='utf-8'))
            mc[os.path.basename(f)[:-5]] = (d.get('market') or {}).get('mcap') or 0
        except Exception:
            pass
    tickers = {t for t, _ in sorted(mc.items(), key=lambda x: -x[1])[:500]}
    try:
        tickers |= set(json.load(open(os.path.join(sd, 'content', 'book', 'queue.json'), encoding='utf-8')).get('order') or [])
    except Exception as ex:
        print('prune: book order unavailable', ex)
    for f in glob.glob(os.path.join(repo, 'content', 'profiles', '*.json')):
        tickers.add(os.path.basename(f)[:-5])
    return {'/%s/%s/' % (seg, slug(t)) for t in tickers}, {slug(t) for t in mc}


def main():
    out, domain = sys.argv[1], sys.argv[2]
    repo = sys.argv[3] if len(sys.argv) > 3 else '.'
    sd = os.environ.get('SD', '/tmp/sd')
    if os.environ.get('PRUNE_OFF') or domain not in SEGS:
        print('prune: off for', domain)
        return
    keep = load_keep(repo)
    if not keep:
        print('prune: no keep list, nothing changed')
        return
    seg, cmp_seg, etf_seg = SEGS[domain]
    keep_main, known = main_keep(sd, repo, seg)
    # automatic tab types: tab folder names that appear under many stock pages
    counts = {}
    for p in glob.glob(os.path.join(out, seg, '*', '*', 'index.html')):
        parts = p[len(out):].strip('/').split('/')
        if parts[1] in known:
            counts[parts[2]] = counts.get(parts[2], 0) + 1
    tabs = {k for k, v in counts.items() if v >= 50}
    print('prune: %s keep list %d, kept main pages %d, automatic tabs %s' % (domain, len(keep), len(keep_main), sorted(tabs)))

    def automatic(url):
        parts = url.strip('/').split('/')
        if parts[0] == seg and len(parts) == 2 and parts[1] in known:
            return url not in keep_main
        if parts[0] == seg and len(parts) == 3 and parts[1] in known and parts[2] in tabs:
            return True
        return parts[0] in (cmp_seg, etf_seg) and len(parts) >= 2

    pruned, n = set(), {}
    for p in glob.glob(os.path.join(out, '**', 'index.html'), recursive=True):
        url = '/' + os.path.relpath(os.path.dirname(p), out).replace(os.sep, '/') + '/'
        if url == '/./':
            continue
        if url in keep or not automatic(url):
            continue
        doc = open(p, encoding='utf-8').read()
        new, k = ROBOTS.subn(NOINDEX, doc, count=1)
        if k:
            open(p, 'w', encoding='utf-8').write(new)
            pruned.add(url)
            g = url.strip('/').split('/')[0] if len(url.strip('/').split('/')) != 3 else 'tab'
            n[g] = n.get(g, 0) + 1
    # sitemaps: drop the pruned URLs
    site = 'https://' + domain
    dropped = 0
    for f in glob.glob(os.path.join(out, 'sitemap*.xml')):
        x = open(f, encoding='utf-8').read()
        if '<urlset' not in x:
            continue

        def keep_url(m):
            loc = re.search(r'<loc>([^<]+)</loc>', m.group(0))
            path = re.sub(r'^https?://[^/]+', '', loc.group(1)) if loc else ''
            return '' if path in pruned else m.group(0)
        y = re.sub(r'<url>.*?</url>', keep_url, x, flags=re.S)
        if y != x:
            dropped += x.count('<url>') - y.count('<url>')
            open(f, 'w', encoding='utf-8').write(y)
    print('prune: %d pages now noindex %s; %d sitemap entries removed (%s)' % (len(pruned), n, dropped, site))


if __name__ == '__main__':
    main()
