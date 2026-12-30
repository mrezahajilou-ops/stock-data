"""Hand-written, page-specific additions (Dec 2026).

Each site keeps files in <site>/content/page_extra/, one per page, named after the URL path with "/" -> "__"
(/acciones/nvda/resultados-trimestrales/ -> acciones__nvda__resultados-trimestrales.json):

    {"html": "<section class=\"card\">...</section>",       # inserted just before the page's FAQ block
     "qa": [["question", "answer"], ...],                     # added at the top of the FAQ and of its FAQPage data
     "faq_h": "Preguntas frecuentes",                         # heading if the page has no FAQ block yet
     "until": "2027-03-31",                                   # optional: after this date the file is ignored
     "title": "...", "desc": "..."}                           # optional: this page's own title / meta description

Used to answer, on a company's own page, what people actually search for (Search Console queries) with facts
about that company. A page with no file is written exactly as before; nothing is ever removed from a page.
"""
import datetime
import html as H
import json
import os
import re

_CACHE = {}


def _load(cdir):
    if cdir not in _CACHE:
        m = {}
        if os.path.isdir(cdir):
            for f in os.listdir(cdir):
                if f.endswith('.json'):
                    try:
                        m['/' + f[:-5].replace('__', '/').strip('/') + '/'] = json.load(open(os.path.join(cdir, f), encoding='utf-8'))
                    except Exception as ex:
                        print('page_extra: bad file', f, ex)
        _CACHE[cdir] = m
    return _CACHE[cdir]


def _strip(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', H.unescape(s))).strip()


def apply(url, doc, cdir, seg=None):
    """seg: the site's slug-map function (sites built from another site's generators write e.g. /acciones/e/estados-financieros/
    and rename it to /azioni/e/bilanci/ afterwards); files may be named after either URL."""
    try:   # official company website under the <h1> of main stock pages (30 Dec 2026): tools/websites.py
        import websites
        doc = websites.box(doc, url)
    except Exception as _we:
        print('page_extra: websites failed on', url, _we)
    m = _load(cdir)
    x = m.get(url)
    if not x and seg:
        try:
            x = m.get('/' + '/'.join(seg(p) for p in url.strip('/').split('/')) + '/')
        except Exception:
            x = None
    if not x:
        return doc
    if x.get('until') and str(datetime.date.today()) > x['until']:
        return doc
    if (x.get('title') or x.get('desc')) and not (x.get('title_until') and str(datetime.date.today()) > x['title_until']):
        doc = meta(doc, x.get('title'), x.get('desc'))   # title_until: a dated title expires before the page's other additions
    if not (x.get('html') or x.get('qa')):
        return doc
    return insert(doc, x, url)


def meta(doc, title=None, desc=None):
    """Single-page title / description (15 Dec 2026, after the SEO freeze): "title" and "desc" in a page's file replace
    <title>, the meta description and their Open Graph / Twitter copies. Written from that page's Search Console queries."""
    def sub(pat, val, d):
        return re.sub(pat, lambda m: m.group(1) + H.escape(val, quote=True) + m.group(2), d, count=1)
    if title:
        doc = re.sub(r'<title>[^<]*</title>', lambda m: '<title>' + H.escape(title, quote=False) + '</title>', doc, count=1)
        doc = sub(r'(<meta property="og:title" content=")[^"]*(")', title, doc)
        doc = sub(r'(<meta name="twitter:title" content=")[^"]*(")', title, doc)
    if desc:
        doc = sub(r'(<meta name="description" content=")[^"]*(")', desc, doc)
        doc = sub(r'(<meta property="og:description" content=")[^"]*(")', desc, doc)
        doc = sub(r'(<meta name="twitter:description" content=")[^"]*(")', desc, doc)
    return doc


def has(url, cdir, seg=None):
    """True when a hand-written file exists for this page (generated sections then stay out)."""
    m = _load(cdir)
    x = m.get(url)
    if not x and seg:
        try:
            x = m.get('/' + '/'.join(seg(p) for p in url.strip('/').split('/')) + '/')
        except Exception:
            x = None
    # a file that only sets the title / description (15 Dec 2026) adds no section, so generated sections stay in
    return bool(x and (x.get('html') or x.get('qa')))


def insert(doc, x, url=''):
    """Insert x = {html, qa, faq_h} just before the page's FAQ block (shared with generated sections, scen2030.py)."""
    add, qa = x.get('html', ''), [tuple(q) for q in x.get('qa', [])]
    # the FAQ block: the last card/panel whose heading is directly followed by <details> (saqr: panel + details.faq)
    faq = None
    for m in re.finditer(r'<section class="(?:card|panel)"><h2[^>]*>[^<]*</h2>(?=<details[ >])', doc):
        faq = m
    tag = re.match(r'<details[^>]*>', doc[faq.end():]).group(0) if faq else '<details>'
    det = ''.join('%s<summary>%s</summary><p>%s</p></details>' % (tag, q, a) for q, a in qa)
    if faq:
        doc = doc[:faq.start()] + add + doc[faq.start():faq.end()] + det + doc[faq.end():]
    else:
        blk = add + ('<section class="card"><h2>%s</h2>%s</section>' % (x.get('faq_h', 'FAQ'), det) if qa else '')
        i = doc.find('<p class="dis">')
        if i < 0:
            i = doc.find('</article>')
        if i < 0:
            print('page_extra: no place to insert on', url)
            return doc
        doc = doc[:i] + blk + doc[i:]
    if qa:
        ents = [{'@type': 'Question', 'name': _strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': _strip(a)}} for q, a in qa]
        done = False
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', doc, flags=re.S):
            try:
                j = json.loads(m.group(1))
            except Exception:
                continue
            if isinstance(j, dict) and j.get('@type') == 'FAQPage':
                j['mainEntity'] = ents + j.get('mainEntity', [])
                doc = doc[:m.start(1)] + json.dumps(j, ensure_ascii=False) + doc[m.end(1):]
                done = True
                break
        if not done:
            s = '<script type="application/ld+json">%s</script>' % json.dumps(
                {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': ents}, ensure_ascii=False)
            doc = doc.replace('</head>', s + '</head>', 1)
    return doc
