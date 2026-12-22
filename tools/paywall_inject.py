#!/usr/bin/env python3
"""Paywall on Reza's stock sites (Dec 2026) - shared build step, run after a site's pages are built:

    python3 paywall_inject.py <public dir> <host>            e.g. public stockanaliz.com
    python3 paywall_inject.py <dir> <host> --assets-only     only /assets/rzpw.js and /subscription/ (Saqr: its Pages
                                                             middleware adds the script tag at the edge instead)

- writes /assets/rzpw.js: this site's words (web_src/paywall_i18n.json) + the shared script (web_src/paywall.js)
- adds <script src="/assets/rzpw.js" defer> to every HTML page (once)
- on pages that count toward the 20 free pages, adds Google's paywall markup (isAccessibleForFree=false on the page's
  main content), so Google knows the content behind the wall is the same one it crawls - not cloaking
- writes /subscription/: plans, the visitor's membership (cancel/undo) and the membership terms in the site's language
  (built from the site's own 404 page, so it has the site's header and footer; noindex)

The home page, the tools overview and the membership page are free and never count. sahamanaliz.com is not a paywall
site (it has Stock Pro on Shopify) and is refused here. Prices live in the worker (events/paywall.js), not here.
"""
import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
API = 'https://auth.stockanaliz.com'
LIMIT = 20   # free pages a day (12 until 22 Dec 2026, Reza: 'make paywall ... to 20 pages')
SITES = {   # host: (language, brand, locale)
    'stockanaliz.com': ('en', 'Stock Analiz', 'en-US'), 'saqrmarkets.com': ('ar', 'صقر', 'ar'),
    'bolsacondor.com': ('es', 'Bolsa Cóndor', 'es'), 'borsakartal.com': ('tr', 'Borsa Kartal', 'tr-TR'),
    'aktienadler.com': ('de', 'Aktienadler', 'de-DE'), 'bolsagaviao.com': ('pt', 'Bolsa Gavião', 'pt-BR'),
    'boursefaucon.com': ('fr', 'Bourse Faucon', 'fr-FR'), 'borsafalco.com': ('it', 'Borsa Falco', 'it-IT'),
    'kabutakajp.com': ('ja', '株タカ', 'ja-JP'), 'jusikmae.com': ('ko', '주식매', 'ko-KR'),
    'sahamelang.com': ('id', 'Saham Elang', 'id-ID'), 'cophieudaibang.com': ('vi', 'Cổ Phiếu Đại Bàng', 'vi-VN'),
}
# legal and info pages that never count, whatever the site calls them
ALWAYS_FREE = ['/', '/subscription/', '/impressum/', '/imprint/', '/privacy/', '/privacy-policy/', '/datenschutz/', '/about/',
               '/terms/', '/contact/', '/legal/', '/mentions-legales/', '/aviso-legal/', '/privacidad/', '/gizlilik/', '/kunye/',
               '/hakkimizda/', '/sobre/', '/a-propos/', '/chi-siamo/', '/tentang/', '/gioi-thieu/', '/methodology/']
TAG_RE = re.compile(r'<script[^>]+/assets/rzpw\.js')
LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage","isAccessibleForFree":false,'
      '"hasPart":{"@type":"WebPageElement","isAccessibleForFree":false,"cssSelector":".rzpw-c"}}</script>')


def hub_path(lang):
    if lang in ('en', 'ar'):
        return '/tools/'
    p = os.path.join(ROOT, 'content', 'i18n_tools', lang + '.json')
    try:
        return json.load(open(p, encoding='utf-8')).get('url_hub') or '/tools/'
    except Exception:
        return '/tools/'


def page_path(root, f):
    rel = '/' + os.path.relpath(f, root).replace(os.sep, '/')
    if rel.endswith('/index.html'):
        return rel[:-len('index.html')]
    return rel


def add_class(tag, cls):
    m = re.search(r'\sclass="([^"]*)"', tag)
    if m:
        return tag[:m.start(1)] + (m.group(1) + ' ' + cls).strip() + tag[m.end(1):]
    return tag[:-1] + ' class="' + cls + '">'


def subscription_page(root, lang, brand, T):
    tpl = os.path.join(root, '404.html')
    if not os.path.exists(tpl):
        return False
    s = open(tpl, encoding='utf-8', errors='surrogateescape').read()
    sub = lambda k: T[k].replace('{site}', brand).replace('{limit}', str(LIMIT))
    legal = ''.join('<h3>%s</h3><p>%s</p>' % (html.escape(sub2(h, brand)), html.escape(sub2(p, brand))) for h, p in T['legal'])
    body = ('<div class="wrap rzpw-pagewrap" style="max-width:760px;margin:0 auto;padding:28px 16px 40px">'
            '<h1 style="margin:0 0 8px">%s</h1><p style="color:#B9B4A8;margin:0 0 20px">%s</p><div id="rzpw-page"></div>'
            '<section id="terms" style="margin-top:34px;font-size:14.5px;line-height:1.65;color:#C9C4B8">'
            '<h2 style="font-size:20px">%s</h2>%s</section></div>') % (
        html.escape(sub('sp_title')), html.escape(sub('sp_lead')), html.escape(cap(sub('terms'))), legal)
    s = re.sub(r'<title>.*?</title>', '<title>%s | %s</title>' % (html.escape(sub('sp_title')), html.escape(brand)), s, count=1, flags=re.S)
    if not re.search(r'<meta[^>]+name="robots"', s):
        s = s.replace('</head>', '<meta name="robots" content="noindex,follow"></head>', 1)
    m = re.search(r'(<main\b[^>]*>)(.*?)(</main>)', s, flags=re.S)
    if m:
        s = s[:m.start(2)] + body + s[m.end(2):]
    else:
        b = re.search(r'<body\b[^>]*>', s)
        if not b:
            return False
        s = s[:b.end()] + body + s[b.end():]
    os.makedirs(os.path.join(root, 'subscription'), exist_ok=True)
    open(os.path.join(root, 'subscription', 'index.html'), 'w', encoding='utf-8', errors='surrogateescape').write(s)
    return True


def sub2(s, brand):
    return s.replace('{site}', brand).replace('{limit}', str(LIMIT))


def cap(s):
    return s[:1].upper() + s[1:]


def main(root, host, assets_only=False):
    host = host.replace('www.', '')
    if host not in SITES:
        sys.exit('paywall: %s is not a paywall site' % host)
    lang, brand, loc = SITES[host]
    T = json.load(open(os.path.join(ROOT, 'web_src', 'paywall_i18n.json'), encoding='utf-8'))[lang]
    hub = hub_path(lang)
    free = sorted(set(ALWAYS_FREE + [hub]))
    cfg = {'api': API, 'site': brand, 'limit': LIMIT, 'hl': lang, 'loc': loc, 'rtl': lang == 'ar', 'free': free,
           't': {k: v for k, v in T.items() if k != 'legal'}}
    js = 'window.RZPW_CFG=' + json.dumps(cfg, ensure_ascii=False, separators=(',', ':')) + ';\n' + \
         open(os.path.join(ROOT, 'web_src', 'paywall.js'), encoding='utf-8').read()
    os.makedirs(os.path.join(root, 'assets'), exist_ok=True)
    open(os.path.join(root, 'assets', 'rzpw.js'), 'w', encoding='utf-8').write(js)
    ver = hashlib.sha1(js.encode('utf-8')).hexdigest()[:8]
    made = subscription_page(root, lang, brand, T)
    if assets_only:
        print('paywall: assets only (%s, %s), /subscription/ %s' % (host, lang, 'written' if made else 'NOT written (no 404.html)'))
        return
    tag = '<script src="/assets/rzpw.js?v=%s" defer></script>' % ver
    done = metered = 0
    for d, _, files in os.walk(root):
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(d, f)
            s = open(p, encoding='utf-8', errors='surrogateescape').read()
            if TAG_RE.search(s) or '</head>' not in s:
                continue
            path = page_path(root, p)
            add = tag
            if path not in free and not path.endswith('/404.html') and path != '/404.html' and 'noindex' not in s[:s.find('</head>')]:
                m = re.search(r'<main\b[^>]*>', s) or re.search(r'<body\b[^>]*>', s)
                if m:
                    s = s[:m.start()] + add_class(m.group(0), 'rzpw-c') + s[m.end():]
                    add += LD
                    metered += 1
            s = s.replace('</head>', add + '</head>', 1)
            open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)
            done += 1
    print('paywall: script on %d pages (%d metered), /subscription/ %s, free: %s' % (done, metered, 'written' if made else 'NOT written', ' '.join(free)))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], '--assets-only' in sys.argv)
